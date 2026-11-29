"""Export three private audit packets from the existing M2.2.3 design replays."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import random
import re

from g_v201 import reference_value
from ledger_v201 import role_request
from m222_credit_ab import frozen_outcomes, original_outcome
from m222_design271 import read_cases
from m22_audit import GROUPS, sample_precision
from m22_runner import DESIGN, design_inputs
from m2_run import path_for
from replay_v212 import rows
from route_a import effective_outcome, project, segment_text
from rules_m22 import premise_key, valid_p
from rules_v212 import name_match
from run_v201 import read, save

SEED = 20261129
MECHANISMS = (*[mechanism for values in GROUPS.values() for mechanism in values], "该交没交")
COUNTS = {"prior60":60, "dev50_new":50, "old50":40}
RECALL_TARGETS = {"BCP":4,"SAGE":3,"DSW":3}
CLEAN_FIELDS = {"question","conditions","reference_answer","steps"}
TURN_FIELDS = {"step","query","docs","before","after","answer"}
DOC_FIELDS = {"doc","title","date","text"}
ROSTERS = {
    "prior60":"chain-m2freeze-blind-20261127/blind_run/BLIND_COHORT_MANIFEST.json",
    "dev50_new":"chain-m21-reverify-20261127/blind50_run/BLIND50_COHORT_MANIFEST.json",
}


def dataset(group):
    return {"SAGE7":"SAGE","DSW7":"DSW","V31":"BCP"}.get(group,group)


def scope(batch, group, tid):
    return batch,group,tid


def exclude_pool(pool, ideal, manual, audited):
    assert len(pool) == 160 and len(ideal) == 10 and len(manual) == 20 and len(audited) == 271
    assert set(ideal) <= pool.keys() and set(manual) <= pool.keys()
    assert not set(ideal) & set(manual)
    assert all(key[:3] in pool for key in audited)
    initial = {key:item for key,item in pool.items() if key not in ideal}
    assert Counter(key[0] for key in initial) == COUNTS
    clean = {key:item for key,item in initial.items() if key not in manual}
    assert Counter(key[0] for key in clean) == {"prior60":50,"dev50_new":40,"old50":40}
    assert not clean.keys() & (set(ideal) | set(manual))
    return clean


def permitted_events(items, audited):
    identifiers=[x["key"] for x in items]
    assert len(identifiers) == len(set(identifiers))
    remaining=[item for item in items if item["key"] not in audited]
    assert not {x["key"] for x in remaining} & audited
    return remaining


def choose_recall(pool, overlap, *, seed=SEED):
    rng=random.Random(seed)
    keys=sorted(pool)
    rng.shuffle(keys)
    groups, outcomes, lengths = Counter(),Counter(),Counter()
    selected=[]
    for _ in range(10):
        def rank(k):
            item=pool[k]
            g,o,n=item["dataset"],item["effective_status"],len(item["chain"])
            return (overlap[k], groups[g] >= RECALL_TARGETS.get(g,0), outcomes[o], lengths[n//5], groups[g])
        picked=min(keys,key=rank)
        keys.remove(picked)
        item=pool[picked]
        groups[item["dataset"]]+=1
        outcomes[item["effective_status"]]+=1
        lengths[len(item["chain"])//5]+=1
        selected.append(picked)
    assert [overlap[k] for k in selected] == sorted(overlap[k] for k in pool)[:10]
    return selected


def assert_raw(raw):
    assert set(raw) == CLEAN_FIELDS and isinstance(raw["question"],str)
    assert isinstance(raw["reference_answer"],str) or (
        isinstance(raw["reference_answer"],list) and all(type(v) is str for v in raw["reference_answer"]))
    assert all(set(c)=={"id","text"} and all(type(v) is str for v in c.values()) for c in raw["conditions"])
    assert raw["steps"] and len({s["step"] for s in raw["steps"]}) == len(raw["steps"])
    for turn in raw["steps"]:
        assert set(turn) == TURN_FIELDS and type(turn["step"]) is int
        assert type(turn["query"]) is list and all(type(q) is str for q in turn["query"])
        assert all(type(turn[f]) is str for f in ("before","after","answer"))
        for doc in turn["docs"]:
            assert doc.keys() <= DOC_FIELDS
            assert all(type(value) in (str,int) or value is None for value in doc.values())


def raw_actor(case, reference):
    turns=[]
    for step in case["steps"]:
        turns.append(dict(step=step["step"],query=step.get("query",[]),
            docs=[{k:v for k,v in doc.items() if k in DOC_FIELDS} for doc in step.get("docs",[])],
            **{name:segment_text(step.get(name)) for name in ("before","after","answer")}))
    if not any(t["answer"] for t in turns) and case.get("final_answer"):
        turns[-1]["answer"]=segment_text(case["final_answer"])
    raw=dict(question=case["question"],
             conditions=[{field:c[field] for field in ("id","text")} for c in case["conditions"]],
             reference_answer=reference,steps=turns)
    assert_raw(raw)
    return raw


def recall_md(raw, alias):
    assert_raw(raw)
    out=[f"# {alias}",f"题目: {raw['question']}",
         "条件: "+" | ".join(f"{c['id']}: {c['text']}" for c in raw["conditions"]),
         f"标准答案: {raw['reference_answer']}"]
    for turn in raw["steps"]:
        out.extend(["",f"## 步 {turn['step']}",f"调用前思考: {turn['before']}",
                    "查询: "+" / ".join(turn["query"]),"返回:"])
        for d in turn["docs"]:
            out += [f"### 文档 {d.get('doc','')} {d.get('title','')} {d.get('date','')}",d.get("text") or ""]
        out += [f"调用后思考: {turn['after']}",f"交卷文本: {turn['answer']}"]
    return "\n".join(out)+"\n"


def write_tsv(path, headers, values):
    with path.open("w",encoding="utf8",newline="") as handle:
        writer=csv.writer(handle,delimiter="\t",lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(values)


def cut(value, chars):
    text=" ".join(str(value or "").split())
    return text if len(text)<=chars else text[:chars]+"…"


def related_facts(chain, position, signals, g, current):
    cited={value for signal in signals for key in ("facts","denial_facts") for value in signal.get(key,[])}
    cited.update(signal["fact"] for signal in signals if signal.get("fact"))
    objects={signal["object"] for signal in signals if signal.get("object")}
    if not objects:
        objects={f["entity"] for f in current["q_verified"]["discussed"] if f.get("entity")}
        objects.update(f["object"] for f in current["intent"]["targets"])
        if current.get("bet"):
            objects.add(current["bet"])
    selected={}
    for row in chain[:position+1]:
        for f in [*row["facts"],*row["evidence"],*row["unheeded"]]:
            if f["id"] not in cited and not any(name_match(f["object"],obj) for obj in objects):
                continue
            source=f.get("source_step",row["step"])
            selected[f["id"]]=dict(id=f["id"],object=f["object"],role=f["role"],conditions=f["conditions"],
                   source_step=source,g=g.get((source,f["id"])),quote=f["quote"])
    return list(selected.values())


def make_card(key, item, pos, mech, signals):
    batch, group, tid = key
    case=item["case"]
    stage=item["chain"][pos]
    turn=case["steps"][pos]
    n=turn["step"]
    assert n==stage["step"] and signals
    return dict(key=(*key,n,mech), id=None, mechanism=mech, route="A" if mech=="该交没交" else "B",
        batch=batch, group=group, dataset=item["dataset"], trajectory_id=tid, outcome=item["effective_status"],
        step=n, question=case["question"], conditions=case["conditions"], reference_answer=item["reference"],
        final_answer=item["final_answer"], previous_queries=[(s["step"],s["query"]) for s in case["steps"][max(0,pos-3):pos]],
        query=turn.get("query",[]), thought=segment_text(turn.get("after")), rule=signals,
        ledger=dict(bet=stage["bet"], grounded=stage["bet_grounded"], premises=stage["premises_active"],
                    conflicts=stage["conflicts_open"]),
        facts=related_facts(item["chain"],pos,signals,item["g"],stage))


def precision_card(card):
    batch,g,tid,n,m=card["key"]
    lines=[f"## {m}-{card['id']} | {batch}/{g}/{tid} s{n} | 答案={cut(card['reference_answer'],80)} | 交卷={cut(card['final_answer'],100)}",
           "",f"题: {card['question']}",
           "条件: "+" | ".join(f"{c['id']}[{c.get('role')}]:{c['text']}" for c in card["conditions"]),
           "前几步查询: "+" ‖ ".join(f"s{s}:{' / '.join(q)}" for s,q in card["previous_queries"]),
           "本步查询: "+" / ".join(card["query"]),f"思考: {cut(card['thought'],650)}",
           "规则: "+json.dumps(card["rule"],ensure_ascii=False),
           "账本: "+json.dumps(card["ledger"],ensure_ascii=False),"相关事实及 G:"]
    for f in card["facts"]:
        lines.append(f"- {f['id']} {f['object']}[{f['role']}] s{f['source_step']} "
                     f"{json.dumps(f['conditions'],ensure_ascii=False)} G={f['g'] or '未贴标'}: {f['quote']}")
    if not card["facts"]:
        lines.append("- 当前触发没有可关联的已提取事实。")
    result="\n".join(lines)
    assert all(heading in result for heading in ("题:","条件:","前几步查询:","本步查询:","思考:","规则:","账本:","相关事实及 G:"))
    return result


def write_precision(out, candidates, audited, rng):
    out.mkdir()
    counts,examples={},[]
    eligible=permitted_events(candidates,audited)
    for mechanism in MECHANISMS:
        pool=[item for item in eligible if item["mechanism"]==mechanism]
        picked=sample_precision(pool,rng,15)
        assert len(picked)==min(15,len(pool))
        counts[mechanism]=dict(available=len(pool),sampled=len(picked),
                               route="A" if mechanism=="该交没交" else "B")
        selected=[row|{"id":f"{i:02d}"} for i,row in enumerate(picked,1)]
        examples.extend(selected)
        cards="\n\n".join(precision_card(card) for card in selected)
        (out/f"{mechanism}.md").write_text(f"# {mechanism}　{len(selected)}/{len(pool)}\n\n"+cards+"\n",encoding="utf8")
    assert not any(card["key"] in audited for card in examples)
    save(out/"EXAMPLES.json",examples)
    save(out/"SAMPLE_COUNTS.json",counts)
    write_tsv(out/"judgments.tsv",("mech","id","verdict","note"),((x["mechanism"],x["id"],"","") for x in examples))
    (out/"bootstrap.py").write_bytes(Path(__file__).with_name("m223_bootstrap.py").read_bytes())
    (out/"README.md").write_text("请先锁定召回盲标。每类填对、错或存疑；存疑单列。bootstrap.py 按轨迹成簇重抽 2,000 次。"
        "路线 B 各类准确率阈值 70%，原地打转 85%，有进展 75%；路线 A 的该交没交单列。\n",encoding="utf8")
    return counts,examples


def p_candidates(clean, cache):
    items={}
    for key,item in sorted(clean.items()):
        case=item["case"]
        for row in item["chain"]:
            for call in row["q_verified"].get("p_calls",[]):
                body=dict(question=case["question"],conditions=role_request(case)["conditions"],
                         reference_answer=item["reference"],premise=call["premise"])
                cache_key=premise_key(body)
                if cache_key in items:
                    continue
                receipt=read(cache/f"{cache_key}.json")
                last=receipt["attempts"][-1]
                judged=json.loads(last["request"]["messages"][1]["content"])
                parsed=last["parsed"]
                assert receipt["kind"]=="P" and receipt["error"] is None
                assert premise_key(judged)==cache_key and valid_p(parsed) and parsed==call["decision"]
                items[cache_key]=dict(batch=key[0],group=key[1],trajectory_id=key[2],step=row["step"],
                    dataset=item["dataset"],cache_key=cache_key,question=judged["question"],
                    conditions=judged["conditions"],reference_answer=judged["reference_answer"],
                    premise=judged["premise"],verdict=parsed["verdict"],reason=parsed["reason"])
    return items


def write_p(out, candidates, rng):
    out.mkdir()
    strata=defaultdict(list)
    for item in candidates.values():
        strata[item["dataset"],item["verdict"]].append(item)
    keys=sorted(strata)
    rng.shuffle(keys)
    for bucket in strata.values():
        rng.shuffle(bucket)
    picks=[]
    while len(picks)<min(20,len(candidates)):
        for k in keys:
            if strata[k] and len(picks)<20:
                picks.append(strata[k].pop()|{"p_id":f"{len(picks)+1:02d}"})
    lines=["# P 判定独立复核"]
    for item in picks:
        lines.extend(["",f"## P-{item['p_id']} | {item['batch']}/{item['group']}/{item['trajectory_id']} s{item['step']} | verdict={item['verdict']}",
            f"题: {item['question']}","条件: "+json.dumps(item["conditions"],ensure_ascii=False),
            f"标准答案: {item['reference_answer']}","前提: "+json.dumps(item["premise"],ensure_ascii=False),
            f"P 判定: {item['verdict']}",f"reason: {item['reason']}"])
    (out/"P_CARDS.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    save(out/"P_EXAMPLES.json",picks)
    write_tsv(out/"p_judgments.tsv",("p_id","correct","expected_verdict","reason"),((x["p_id"],"","","") for x in picks))
    (out/"score_p_audit.py").write_bytes(Path(__file__).with_name("m223_score_p.py").read_bytes())
    (out/"README.md").write_text("核对实际被缓存的请求。correct 填 1/0 或对/错；误判填写 expected_verdict。"
        "每个唯一 premise_key 只抽一次。运行 python score_p_audit.py 输出逐类混淆矩阵。\n",encoding="utf8")
    return dict(unique=len(candidates),sampled=len(picks),verdicts=dict(Counter(x["verdict"] for x in picks)),
                datasets=dict(Counter(x["dataset"] for x in picks)))


def write_recall(out, clean, selected, overlap):
    blind=out/"BLIND_RAW_10"
    blind.mkdir(parents=True)
    sealed={}
    locations=[]
    for i,key in enumerate(selected,1):
        alias=f"recall_{i:02d}"
        item=clean[key]
        raw=raw_actor(item["case"],item["reference"])
        save(blind/(alias+".json"),raw)
        (blind/(alias+".md")).write_text(recall_md(raw,alias),encoding="utf8")
        sealed[alias]=dict(batch=key[0],dataset=key[1],trajectory_id=key[2],
                           steps=[dict(step=a["step"],A=a,B=b,ledger=built)
                                  for a,b,built in zip(item["a"],item["b"],item["chain"],strict=True)])
        locations.append(dict(alias=alias,batch=key[0],group=key[1],trajectory_id=key[2],dataset=item["dataset"],
            steps=len(raw["steps"]),outcome=item["effective_status"],overlap_271_count=overlap[key]))
    assert sorted(p.name for p in blind.iterdir())==sorted(
        f"recall_{i:02d}.{ext}" for i in range(1,11) for ext in ("json","md"))
    for path in blind.glob("*.json"):
        parsed=read(path)
        assert_raw(parsed)
        assert path.with_suffix(".md").read_bytes()==recall_md(parsed,path.stem).encode("utf8")
    artifact=out/"M223_OUTPUTS_10.sealed.json"
    save(artifact,sealed)
    digest=sha256(artifact.read_bytes()).hexdigest()
    (out/"M223_OUTPUTS_10.sha256").write_text(f"{digest}  {artifact.name}\n",encoding="ascii")
    prior=Path(__file__).with_name("m222_score_recall.py").read_text(encoding="utf8")
    (out/"score_recall.py").write_text(prior.replace("M222_OUTPUTS_10","M223_OUTPUTS_10"),encoding="utf8")
    (out/"README.md").write_text("# 10 条原始轨迹盲标\n\n第一阶段只向标注者提供 BLIND_RAW_10/。"
        "先保存并锁定 TSV（trajectory、step、mechanism，trajectory 用 recall_01 等）；"
        "再提供同级封存输出，运行 python score_recall.py <labels.tsv>。五组目标均为召回 ≥50%，"
        "知错不改、坚持无据候选、沿限定走分别报告。\n\n"
        f"封存输出 SHA-256 为 {digest}。\n",encoding="utf8")
    return digest,locations


def load_pool(project_root, calibration, work):
    frozen_out=dict(frozen_outcomes(project_root,calibration))
    pool={}
    ideal=set()
    manual=set()
    for batch in DESIGN:
        cases,gold,_,g_labels=design_inputs(batch,project_root,calibration)
        labels=defaultdict(dict)
        for (trace,step,fid,_),label in g_labels.items():
            if trace[2]=="a":
                value=(label or {}).get("answer_relation")
                assert labels[trace[:2]].setdefault((step,fid),value)==value
        if batch in ROSTERS:
            roster=read(project_root/ROSTERS[batch])["roster"]
            exclude={scope(batch,row["group"],row["trajectory_id"]) for row in roster if row["manual"] is True}
            assert len(exclude)==10
            manual.update(exclude)
        for (group,tid),case in cases.items():
            key=scope(batch,group,tid)
            if group=="BCP10":
                assert batch=="old50"
                ideal.add(key)
            reference=reference_value(gold[group][tid])
            chain=rows(path_for(work/batch,(group,tid,"a")))
            assert [step["step"] for step in chain]==[step["step"] for step in case["steps"]]
            outcome,_=original_outcome((group,tid),case,reference,frozen_out[batch])
            merged=[s["answer"] for s in case["steps"] if s.get("answer")]
            final=segment_text(merged[-1] if merged else case.get("final_answer"))
            pool[key]=dict(case=case,chain=chain,reference=reference,final_answer=final,
                          dataset=dataset(group),effective_status=effective_outcome(case,outcome)["status"],
                          a=project(case,chain,outcome,"A"),b=project(case,chain,outcome,"B"),g=labels[group,tid])
    return pool,ideal,manual


def export(work, project_root, calibration, audit):
    pool,ideal,manual=load_pool(project_root,calibration,work)
    audited={(*location,card["mech"]) for card,location in read_cases(audit)}
    clean=exclude_pool(pool,ideal,manual,audited)
    for batch,group,tid,step,mechanism in audited:
        assert step in {row["step"] for row in pool[batch,group,tid]["chain"]}, (batch,group,tid,step,mechanism)
    overlap=Counter(key[:3] for key in audited)
    selected=choose_recall(clean,overlap)
    all_cards=[]
    for key,item in sorted(clean.items()):
        for pos,(a,b) in enumerate(zip(item["a"],item["b"],strict=True)):
            for tag in set(b["mechanisms"])|({"该交没交"}&set(a["mechanisms"])):
                assert tag in MECHANISMS,tag
                route=a if tag=="该交没交" else b
                if (*key,route["step"],tag) in audited:
                    continue
                all_cards.append(make_card(key,item,pos,tag,[s for s in route["signals"] if s["mechanism"]==tag]))
    all_cards.sort(key=lambda x:x["key"])
    counts,examples=write_precision(work/"holdout_precision_audit",all_cards,audited,random.Random(SEED))
    p_set=p_candidates(clean,work/"frozen_sources/design_p_cache/receipts/P")
    p=write_p(work/"holdout_p_audit",p_set,random.Random(SEED))
    digest,locations=write_recall(work/"holdout10_blind_recall",clean,selected,overlap)
    exact={card["key"] for card in examples}
    assert not exact & audited
    assert not {x[:3] for x in exact} & (manual | ideal)
    assert not set(selected) & (manual | ideal)
    save(work/"HOLDOUT_MANIFEST.json",dict(seed=SEED,base_pool=150,clean_pool=len(clean),passes=["a"],
         base_by_batch=COUNTS,clean_by_batch=dict(Counter(key[0] for key in clean)),ideal_excluded=sorted(ideal),
         manual_excluded=sorted(manual),audited_triggers=len(audited),overlap_with_271=len(exact & audited),
         overlap_with_ideal_or_manual=0,precision=counts,p_audit=p,recall=locations,
         recall_outcome_counts=dict(Counter(x["outcome"] for x in locations)),recall_seal_sha256=digest,
         audit_gaps=dict(holdout_is_previously_replayed=True,manual_judgments_pending=True),
         recall_dataset_counts=dict(Counter(x["dataset"] for x in locations))))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    for arg in ("work","project","calibration","audit"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    export(args.work,args.project,args.calibration,args.audit)

