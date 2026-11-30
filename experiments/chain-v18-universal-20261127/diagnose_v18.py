"""Verify the universal run and render a dataset-crossed offline review."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from html import escape
import json
import re
from pathlib import Path
from statistics import median

from ledger_v18 import document_sentences, key, named_segments, new_document, norm, same, usable
from run_v18 import FORBIDDEN, KINDS, component, load_cases, read, save


def read_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def walk_keys(data):
    if isinstance(data, dict):
        yield from data
        for value in data.values():
            yield from walk_keys(value)
    elif isinstance(data, list):
        for value in data:
            yield from walk_keys(value)


def rate(a, b):
    return f"{a}/{b}（{a/b:.1%}）" if b else "无可比样本"


def load_runs(work, cases, passes):
    return {(g,q):{p:read_lines(work/"results"/component(g)/component(q)/f"{p}.jsonl") for p in passes}
            for g,q in cases}


def verify(work, cases, runs, summary):
    receipts, checked = Counter(), Counter()
    request_latency = {k:[] for k in KINDS}
    for path in (work/"receipts").rglob("*.json"):
        rr = read(path)
        kind = rr["kind"]
        assert kind in KINDS and 1 <= len(rr["attempts"]) <= 2
        if rr["parse_retry"]:
            first = rr["attempts"][0]
            assert len(rr["attempts"]) == 2 and first["http_status"] == 200 and first["error"] == "json_parse_failed"
        receipts["logical"] += 1
        receipts["actual"] += len(rr["attempts"])
        receipts["unjudged"] += bool(rr["error"])
        receipts["parse_retries"] += rr["parse_retry"]
        for attempt in rr["attempts"]:
            body = json.loads(attempt["request"]["messages"][1]["content"])
            assert not (FORBIDDEN & set(walk_keys(body)))
            request_latency[kind].append(attempt["elapsed_seconds"])
            if kind == "T":
                assert set(body) == {"conditions","queries","prior","prior_entity_clues"}
    assert receipts["actual"] == summary["requests"]
    assert all(len(request_latency[k]) == summary["counts"][k].get("requests",0) for k in KINDS)
    assert receipts["logical"] == sum(summary["counts"][k].get("logical",0) for k in KINDS)

    for k, variants in runs.items():
        for pass_name, chain in variants.items():
            case = cases[k]
            cached, t_count, d_count = {}, 0, 0
            for row, st in zip(chain, case["steps"], strict=True):
                n = st["step"]
                assert n == row["step"]
                checked["rows"] += 1
                by_index = {i:d for i,d in enumerate(st["docs"],1) if new_document(d)}
                slices = {i:{s["id"]:s["text"] for s in document_sentences(d["text"])}
                          for i,d in by_index.items()}
                segments = named_segments(st)
                said = {s["id"]:s["text"] for s in segments}
                q = row["verified_q"]
                t_count += row["intent"]["action"] in {"search","mixed"}
                d_count += len(row["calls"]["D"])
                assert len(row["calls"]["D"]) == len(by_index)
                if row["intent"]["action"] == "open":
                    assert row["calls"]["T"] is None
                    rp = work / "receipts" / component(k[0]) / component(k[1]) / pass_name
                    assert not (rp / str(n) / "T.json").exists()
                for i, d in by_index.items():
                    assert "".join(slices[i].values()) == d["text"]
                    checked["documents_partitioned"] += 1
                for f in row["got"]:
                    assert f["source_step"] == n and f["id"] not in cached
                    assert f["doc"] == str(by_index[f["document_index"]]["doc"])
                    assert f["spans"] == [slices[f["document_index"]][i] for i in f["sent_ids"]]
                    checked["facts_restored"] += 1
                returned_old = {str(d["doc"]) for d in st["docs"] if not new_document(d)}
                assert len(row["evidence"]) <= 8
                assert [f["eid"] for f in row["evidence"]] == [f"E{i}" for i in range(1,len(row["evidence"])+1)]
                for f in row["evidence"]:
                    assert sum(same(f["object"],x["object"]) for x in row["evidence"]) <= 2
                    if f["old"]:
                        assert f["doc"] in returned_old and f["source_step"] < n and f["id"] in cached
                        assert f["sent_ids"] == cached[f["id"]]["sent_ids"]
                        assert f["quote"] == cached[f["id"]]["quote"]
                        checked["old_evidence_returned"] += 1
                    else:
                        assert f["source_step"] == n and any(x["id"] == f["id"] for x in row["got"])
                for r in list(q["reactions"].values()) + q["memory"] + q["conflicts"]:
                    if r.get("reaction") != "没提":
                        assert r["quote"] == said[r["said_in"]]
                        checked["located_q"] += 1
                for f in row["unheeded"]:
                    assert not f["old"] and q["reactions"][f["eid"]]["reaction"] == "没提"
                for e in row["state_changes"]:
                    if e["type"] in {"确认","回头采纳"}:
                        f = next(f for f in row["evidence"] if f["id"] == e["fact"])
                        assert q["reactions"][f["eid"]]["reaction"] == "采纳"
                        assert f["old"] == (e["type"] == "回头采纳")
                        checked["back_reference_adoptions" if f["old"] else "new_adoptions"] += 1
                for call in row["calls"]["V"]:
                    i = next(i for i,s in enumerate(segments) if s["id"] == call["said_in"])
                    assert call["context"] == segments[i:i+2]
                    checked["v_contexts"] += 1
                cached.update({f["id"]:f for f in row["got"]})
            folder = work / "receipts" / component(k[0]) / component(k[1]) / pass_name
            assert len(list(folder.glob("*/T.json"))) == t_count
            assert len(list(folder.glob("*/Q.json"))) == len(chain)
            assert len(list(folder.glob("*/D*.json"))) == d_count

    assert checked["rows"] == summary["roster"]["steps"] * len(summary["passes"])
    timings = {k:{"median_seconds":round(median(v),3) if v else None,"requests":len(v)}
               for k,v in request_latency.items()}
    return {"verified":True,"receipts":dict(receipts),"invariants":dict(checked),"timings":timings}


def fact_key(f):
    return (f["doc"],key(f["object"]),norm(f["quote"]),tuple(sorted((x["id"],x["effect"]) for x in f["conditions"])))


def document_outcome(row):
    return {(i,c["doc"]):frozenset(fact_key(f) for f in c["facts"]) for i,c in enumerate(row["calls"]["D"])}


def q_outcome(row):
    observed = row["verified_q"]["reactions"]
    return {fact_key(f):observed.get(f["eid"], {}).get("reaction") for f in row["evidence"]}


def v_outcome(row):
    return {key(c["object"]): c["verdict"] for c in row["calls"]["V"]}


def t_shape(row):
    t = row["intent"]
    return (t["action"],tuple(sorted((key(x["object"]),tuple(sorted(x["conditions"]))) for x in t["targets"])),
            t["repeat_of"],tuple(sorted(key(p) for p in t["premises"])))


def agreement(rows):
    out = Counter()
    for a,b in rows:
        out.update(stages=1, repeat=int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"]),
                   t=int(t_shape(a)==t_shape(b)),
                   q_bet=int((a["parsed"]["bet"] is None and b["parsed"]["bet"] is None)
                             or same(a["parsed"]["bet"],b["parsed"]["bet"])))
        if a["parsed"]["repeat_of"] is not None or b["parsed"]["repeat_of"] is not None:
            out["repeat_positive_total"] += 1
            out["repeat_positive"] += int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"])
        m1,m2 = document_outcome(a),document_outcome(b)
        for i in m1.keys() | m2.keys():
            if m1.get(i) or m2.get(i):
                out["d_total"] += 1
                out["d"] += m1.get(i)==m2.get(i)
        q1,q2 = q_outcome(a),q_outcome(b)
        v1,v2 = v_outcome(a),v_outcome(b)
        for tag,left,right in (("q",q1,q2),("v",v1,v2)):
            out[f"{tag}_union"] += len(left.keys() | right.keys())
            out[f"{tag}_common"] += len(left.keys() & right.keys())
            for j in left.keys() & right.keys():
                if left[j] is not None and right[j] is not None:
                    out[f"{tag}_total"] += 1
                    out[tag] += left[j]==right[j]
    return out


def review_counts(runs):
    states, premises = Counter(), []
    for (g,q),variants in runs.items():
        for v,rows in variants.items():
            for r in rows:
                t = r["intent"]
                states[t["action"]] += 1
                states.update(t["audit"])
                states.update(r["audit"])
                states.update(r["verified_q"]["audit"])
                states["missing_reactions"] += len(r["verified_q"]["missing_reactions"])
                states["unheeded"] += len(r["unheeded"])
                for d in r["calls"]["D"]:
                    states.update(d["audit"])
                for p in t["premises"]:
                    premises.append(dict(group=g,id=q,step=r["step"],variant=v,phrase=p))
    return states,premises


def ideal_items(cases, runs, ideal):
    for (g,q),case in cases.items():
        if q not in ideal:
            continue
        for step in case["steps"]:
            n = step["step"]
            old = ideal[q].get(str(n),{})
            got = old.get("拿到什么","")
            cited = set(re.findall(r"\[([^\[\]]+)\]",got))
            for doc in sorted(cited & {str(d["doc"]) for d in step["docs"] if new_document(d)}):
                for v,rows in runs[g,q].items():
                    row = next(row for row in rows if row["step"]==n)
                    fs = [f for f in row["got"] if f["doc"] == doc]
                    yield dict(group=g,id=q,step=n,doc=doc,variant=v,reference=got,
                               doc_recalled=bool(fs),facts=fs)


def safe_cell(text, limit=None):
    text = re.sub(r"\s+"," ",str(text or "—")).strip()
    if limit and len(text)>limit:
        text = text[:limit]+"…"
    return escape(text,quote=False).replace("|","&#124;").replace("[","&#91;").replace("]","&#93;")


def chain_card(row):
    t = row["intent"]
    if t["action"] == "open":
        ask = "打开 " + "、".join(f"{o['doc']} @ {o['offset']}" for o in t["opens"])
    else:
        ask = "、".join(f"{x['object']} ({','.join(x['conditions']) or '—'})" for x in t["targets"]) or "—"
        if t["opens"]:
            ask += "；打开 " + "、".join(f"{o['doc']} @ {o['offset']}" for o in t["opens"])
    if t["repeat_of"] is not None:
        ask += f"；同第 {t['repeat_of']} 步"
    if t["premises"]:
        ask += "；额外限定 " + "、".join(t["premises"])
    displayed = []
    for f in row["evidence"]:
        links = "/".join(x["id"]+("+" if x["effect"]=="支持" else "−") for x in f["conditions"])
        source = f"旧{s}" if (s:=f["source_step"]) and f["old"] else "新"
        displayed.append(" ".join([safe_cell(f"{f['eid']} {source}/{f['doc']} {f['object']} {links}"),
                                  safe_cell(f["quote"],125)]))
    unseen = sum(f["id"] not in {e["id"] for e in row["evidence"]} for f in row["got"])
    if unseen:
        displayed.append(f"另有 {unseen} 条新文档事实未送 Q")
    turns = [f"{e['type']} {e['object']}" + (f" {e['condition']}" if e.get("condition") else "")
             + (f"（V {e['verdict']}）" if e.get("verdict") else "") for e in row["state_changes"]]
    turns += [f"没理会 {f['eid']} {f['object']}" for f in row["unheeded"]]
    if row["verified_q"]["missing_reactions"]:
        turns.append("未判 " + "、".join(row["verified_q"]["missing_reactions"]))
    return safe_cell(ask), "<br>".join(displayed) or "—", safe_cell("；".join(turns) or "—")


def render_chains(cases,runs,ideal):
    out = ["# LedgerCredit v18 逐步建链", "",
           "每节为 a 遍的完整步骤。引文为按句号还原的原文节选。判定未通过定位校验时标为未判。", ""]
    for (group,qid),case in cases.items():
        ref = ideal.get(qid)
        out += [f"## {safe_cell(group)} · {safe_cell(qid)}", "",
                f"| 步 | 想做什么 | 拿到什么 | 转折 | {'Claude 理想链（想 / 得 / 转）' if ref else '原始查询摘要'} |",
                "|---:|---|---|---|---|"]
        for st,row in zip(case["steps"],runs[group,qid]["a"],strict=True):
            a,b,c = chain_card(row)
            item = ref.get(str(st["step"]),{}) if ref else None
            cross = ("<br>".join(safe_cell(item.get(k)) for k in ("想做什么","拿到什么","转折"))
                     if item is not None else safe_cell("；".join(str(q) for q in st["query"]),160))
            out.append(f"| {row['step']} | {a} | {b} | {c} | {cross} |")
        out.append("")
    return "\n".join(out)+"\n"


def render_report(summary, verified, counts, agreements, premises, recall, audit, findings):
    inv = verified["invariants"]
    out = ["# LedgerCredit v18 四环节体检", "",
           f"[已验证] 实测 {summary['roster']['total']} 条、{summary['roster']['steps']} 步，两遍共 "
           f"{inv['rows']} 行。耗时 {summary['seconds']:.1f} 秒，{summary['requests']} 次 Judge 请求。", "",
           "| 模块 | 请求 | 未判 | JSON 解析重试 | 单请求耗时中位数（秒） |",
           "|---|---:|---:|---:|---:|"]
    for k in KINDS:
        stats = summary["counts"][k]
        dt = verified["timings"][k]["median_seconds"]
        out.append(f"| {k} | {stats.get('requests',0)} | {stats.get('unjudged',0)} | {stats.get('parse_retries',0)} | {dt if dt is not None else '—'} |")
    out += ["", "## 1. T 查询字面与重复", "",
            f"[已验证] 拦下 {counts['outside_query_objects']} 个词外对象和 {counts['filtered_objects']} 个复述或泛指候选。"
            f"两遍共 {counts['open']} 个纯打开步骤，无 T 请求。另有 {counts['mixed']} 个混合步骤。"
            f"最终保留 {len(premises)} 条额外限定供人工审阅。", ""]
    for p in premises:
        out.append(f"- {p['group']} / {p['id']}，{p['variant']} 遍第 {p['step']} 步，{safe_cell(p['phrase'])}")
    out += ["", "## 2. D 句号还原及选证", "",
            f"[已验证] 文档句号还原 {rate(counts['restored'],counts['id_candidates'])}。"
            f"因主体无效过滤 {counts['invalid_object']} 条。"
            f"路人队列共检查 {counts['bystander_seen']} 个事实项，硬否定排除 {counts['bystander_denied']} 个对象步，"
            f"支持不足排除 {counts['bystander_insufficient']} 个事实项。"
            f"旧文档回流 {inv.get('old_evidence_returned',0)} 条，实际回头确认 {inv.get('back_reference_adoptions',0)} 条。", ""]
    if recall:
        hit = sum(r["doc_recalled"] for r in recall)
        out.append(f"[已验证] 理想链明确引用且本步新投喂的 DocID 覆盖 {rate(hit,len(recall))}。")
        if audit:
            all_ids = {f"{r['id']}/{r['step']}/{r['doc']}/{r['variant']}" for r in recall}
            assert {r["key"] for r in audit} == all_ids
            out.append(f"[已验证] 人工对照关键事实 {rate(sum(r['hit'] for r in audit),len(audit))}。"
                       "按理想链该文档的主要事实核对，逐项理由见 RECALL_REVIEW.json。")
        else:
            out.append("关键事实的人工核对尚未合并。")
    out += ["", "## 3. Q / V 定位与入账", "",
            f"[已验证] Q 定位通过 {rate(counts['locator_valid'],counts['locator_attempted'])}，"
            f"E/S 串号 {counts['locator_wrong_namespace']}，其他无效定位 {counts['locator_unknown']}，"
            f"缺有效反应 {counts['missing_reactions']} 条。V 共触发 {inv.get('v_contexts',0)} 次，"
            "逐条核对了原分句和紧邻下一句。", "",
            "## 4. 两遍一致性", "",
            "| 范围 | T 结构 | 最近重复步 | 至少一遍重复 | D 非空文档事实 | Q bet | Q 共同事实反应 | V 共同核对 |",
            "|---|---|---|---|---|---|---|---|"]
    for group,a in agreements.items():
        pairs = [(a["t"],a["stages"]),(a["repeat"],a["stages"]),(a["repeat_positive"],a["repeat_positive_total"]),
                 (a["d"],a["d_total"]),(a["q_bet"],a["stages"]),(a["q"],a["q_total"]),(a["v"],a["v_total"])]
        out.append(f"| {group} | " + " | ".join(rate(*p) for p in pairs) + " |")
    z = agreements["全部"]
    out += ["", "[已验证] D 按还原后事实集合全等比较。Q 和 V 的一致率只计算两遍均有效的共同项。"
            f"Q 共同事实/并集 {z['q_common']}/{z['q_union']}，V 共同对象步/并集 {z['v_common']}/{z['v_union']}。"]
    if findings:
        out += ["",findings.strip()]
    return "\n".join(out)+"\n"


def main(args):
    summary = read(args.work/"SUMMARY.json")
    roster = summary["roster"]
    cases = load_cases(args.input,roster["subset"],args.subsets,args.conditions_dir)
    assert sha256(args.input.read_bytes()).hexdigest() == summary["input_sha256"]
    assert list(cases) == [(r["group"],r["id"]) for r in roster["items"]]
    runs = load_runs(args.work,cases,summary["passes"])
    verified = verify(args.work,cases,runs,summary)
    counts,premises = review_counts(runs)
    by_group = {g:[] for g,q in cases}
    for (g,q),pack in runs.items():
        by_group[g].extend(zip(pack["a"],pack["b"],strict=True))
    agreements = {"全部":agreement(p for pairs in by_group.values() for p in pairs)}
    agreements.update({g:agreement(pairs) for g,pairs in by_group.items()})
    ideal = read(args.ideal)["chains"]
    references = list(ideal_items(cases,runs,ideal))
    audit = read(args.review) if args.review else None
    findings = args.findings.read_text(encoding="utf-8") if args.findings else None
    save(args.work/"VERIFIED.json",verified)
    save(args.work/"DIAGNOSIS_METRICS.json",dict(counts=counts,premises=premises,agreement=agreements))
    save(args.work/"RECALL_PACKET.json",references)
    (args.work/"DIAGNOSIS_v18.md").write_text(render_report(summary,verified,counts,agreements,premises,references,audit,findings),encoding="utf-8")
    (args.work/"CHAIN_LINES_v18.md").write_text(render_chains(cases,runs,ideal),encoding="utf-8")
    print(json.dumps(verified,ensure_ascii=False))


if __name__ == "__main__":
    p=ArgumentParser(description=__doc__)
    for arg in ("work","input","subsets","conditions-dir","ideal"):
        p.add_argument(f"--{arg}",type=Path,required=True)
    p.add_argument("--review",type=Path)
    p.add_argument("--findings",type=Path)
    main(p.parse_args())
