"""Build the V31 stage table from sealed chains and frozen deletion labels."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

FIXED_SHA="09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f"
PRIOR_COMMIT="fc3939815b160af06ca26d5de62f3c32c9be7b7e"


def read(path):
    return json.loads(path.read_bytes())


def records(path):
    with path.open(encoding="utf-8-sig") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def stages(path, case):
    rows=records(path)
    index={}
    for i,r in enumerate(rows,1):
        index.setdefault(r["step"],[]).append(i)
    assert sorted(index)==[s["step"] for s in case["steps"]]
    assert all(len(lines)==1 for lines in index.values())
    return {step:items[0] for step,items in index.items()}


def table(headers, rows):
    return "\n".join(["| "+" | ".join(headers)+" |","|"+"---|"*len(headers),
                      *["| "+" | ".join(map(str,row))+" |" for row in rows]])


def is_context(receipt):
    if receipt.get("http_status")!=400:
        return False
    raw=receipt.get("raw_response")
    if isinstance(raw,str):
        try:
            raw=json.loads(raw)
        except ValueError:
            return "maximum context length" in raw.casefold()
    err=(raw or {}).get("error") or {}
    message=err.get("message","").casefold()
    return err.get("param")=="input_tokens" or any(s in message for s in ("maximum context length","context length exceeded"))


def context_a(call_path,case,q,variant):
    triggered=[]
    t_step=[s["step"] for s in case["steps"] for _ in range(3)]
    dg_step=[s["step"] for s in case["steps"] for d in s["docs"] if d["status"]=="新"]
    q_step=t_step
    by_kind={"T":t_step,"DG":dg_step,"Q":q_step}
    counts=Counter()
    recent=None
    for call in records(call_path):
        kind=call["kind"]
        step=by_kind[kind][counts[kind]] if kind in by_kind else recent
        counts[kind]+=1
        if kind=="Q":
            recent=step
        for pos,receipt in enumerate(call["receipts"],1):
            if is_context(receipt):
                triggered.append(dict(arm="A",group="V31",trajectory=q,variant=variant,
                                      step=step,kind=kind,attempt=pos))
    return triggered


def main(args):
    work=args.work
    end=read(work/"HANDOFF_DONE.json")
    a_dir=work/"results_A_v163"
    b_dir=work/"results_B_v201"
    a,b=read(a_dir/"SUMMARY.json"),read(b_dir/"SUMMARY.json")
    av,bv=read(a_dir/"A_READY.json"),read(b_dir/"B_READY.json")
    assert end["workload_exit"]==0 and end["original_ports_reused"] and end["recovered_replicas"]==4
    assert end["arm_a_sealed"] and end["arm_b_sealed"] and read(work/"RESTORE_SMOKE.json")["passed"]==4
    assert av["chains"]==52 and av["steps"]==648 and av["inconsistencies"]==0
    assert bv["chains"]==26 and bv["steps"]==324 and bv["inconsistencies"]==0 and b["passes"]==["b"]
    assert a["completed"]=={"a":26,"b":26} and b["completed"]=={"V31":26}
    assert av["summary_sha256"]==sha(a_dir/"SUMMARY.json")
    assert sha(args.input)==a["input_sha256"]==b["input_sha256"]==FIXED_SHA
    cases=read(args.input)["V31"]
    assert len(cases)==26 and sum(len(c["steps"]) for c in cases.values())==324
    prior=args.prior
    aligned=read(prior/"V31_ALIGNED.json")
    prior_audit=read(prior/"V31_INPUT_ACTION_AUDIT.json")
    assert sha(prior/"V31_ALIGNED.json")==prior_audit["frozen_inputs_verified"]["v31_alignment_sha256"]
    # Only now open the deletion labels and use the existing frozen-stage round mapping.
    assert sha(args.labels)==aligned["labels_sha256"]
    stage_round={(r["trajectory_id"],r["stage_id"]):r["round"] for r in aligned["items"]}
    labels=records(args.labels)
    absent_medians=sum("median_saved_valid" not in row for row in labels)
    prior_units={(r["trajectory_id"],r["stage_id"]):r for r in read(prior/"V31_UNIT_COMPARISONS.json")}
    assert len(labels)==len(stage_round)==len(prior_units)==162
    assert set(stage_round)==set(prior_units)

    indexed={}
    context=[]
    for q,case in cases.items():
        home=a_dir/"V31"/q
        paths={"A_a":home/"CHAIN_a.jsonl","A_b":home/"CHAIN_b.jsonl",
               "B_a":prior/"holdout42"/"results"/"V31"/q/"a.jsonl",
               "B_b":b_dir/"results"/"V31"/q/"b.jsonl"}
        assert sha(paths["B_a"])==b["b_a_sha256"][q]
        found={}
        for mode,file in paths.items():
            if mode=="B_a":
                loc="../"+prior.name+"/"+file.relative_to(prior).as_posix()
            else:
                loc=file.relative_to(work).as_posix()
            found[mode]=(loc,stages(file,case))
        indexed[q]=found
        for v in ("a","b"):
            context.extend(context_a(home/f"calls_{v}.jsonl",case,q,v))
    context.extend({"arm":"B"}|x for x in bv["context_overflows"])

    output=[]
    unmatched=[]
    multiple=[]
    used=set()
    for lab in labels:
        q,sid=key=(lab["trajectory_id"],lab["stage_id"])
        assert key not in used
        used.add(key)
        rnd=stage_round[key]
        if "round" in lab:
            assert lab["round"]==rnd
        matches=[s["step"] for s in cases[q]["steps"] if s["round_id"]==rnd]
        row={k:lab[k] for k in ("trajectory_id","stage_id","class","original","subtype")}
        row.update(round=rnd,steps=matches,median_saved_valid=lab.get("median_saved_valid"))
        row["branches_summary"]=[{k:x[k] for k in ("replicate","valid","state","votes")}|{"same_product":x.get("same_product")}
                                  for x in lab["branches"]]
        unit=prior_units[key]
        row["v201_frozen_label"]={"truth":unit["truth"],"No-Gold":unit["A"],"Answer-Aware":unit["B"]}
        for mode,(loc,index) in indexed[q].items():
            row[mode]=[dict(file=loc,line=index[s]) for s in matches]
        if not matches:
            unmatched.append(dict(trajectory=q,stage=sid,round=rnd,reason="原始回合在修复归档中无对应步"))
        if len(matches)>1:
            multiple.append(dict(trajectory=q,stage=sid,round=rnd,steps=matches))
        output.append(row)
    assert used==set(stage_round)
    (work/"STAGE_TABLE.internal.jsonl").write_bytes(
        "".join(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n" for row in output).encode("utf8"))
    prior_eval=read(prior/"V31_METRICS.json")
    counts_a={k:{x:sum(a["counts"][v][k].get(x,0) for v in ("a","b"))
                 for x in ("calls","unjudged","truncated")} for k in ("T","DG","Q","V")}
    no_majority={k:sum(a["no_majority"][v][k] for v in ("a","b")) for k in ("T","Q")}
    b_r0=b["counts"]["R0"]
    by_kind=[("A",k,x["calls"],x["unjudged"],x["truncated"]) for k,x in counts_a.items()]
    by_kind += [("B",k,x.get("new_requests",0),x.get("unjudged",0),x.get("truncated",0))
                for k,x in b["counts"].items()]
    out=["# V31 两臂重跑","",
         f"A 在既有 gpt-oss-120b 上完成 26 条 × 2 遍、648 步，采集耗时 {a['seconds']:.2f} 秒。"
         f"B 仅补跑 b 遍 26 条、324 步，耗时 {b['seconds']:.2f} 秒。"
         "B a 遍复用冻结 v31fix 产物。此轮没有运行 G 或评估器。原 4 端口恢复冒烟 4/4。",
         (f"A 首次驱动在 DG 计划阶段中断，本次共计首次步骤 {a['restart_seconds']} 秒和续跑 {a['resumed_seconds']:.2f} 秒。"
          "续跑逐条复用已落盘的 T 回执。" if a.get("restart_seconds") else ""),
         "",
         "## 请求与投票","",
         table(("臂","kind","实际请求","未判","截断"),by_kind),"",
         f"A 无过半 T {no_majority['T']}（a {a['no_majority']['a']['T']}，b {a['no_majority']['b']['T']}），"
         f"Q {no_majority['Q']}（a {a['no_majority']['a']['Q']}，b {a['no_majority']['b']['Q']}）。"
         f"B 的 {b_r0['reused_requests']} 份 R0 回执全部复用，实际 R0 请求 0。"
         "请求数含原配置允许的重试，服务冒烟单计。","",
         "## 上下文超限",""]
    if context:
        out.append(table(("臂","组","轨迹","遍","步","kind"),[(x["arm"],x["group"],x["trajectory"],
                       x["variant"],x["step"],x["kind"]) for x in context]))
    else:
        out.append("两臂均未出现上下文超限。")
    out += ["","## 对齐","",
            f"冻结标注 {len(output)} 步，有匹配 {len(output)-len(unmatched)} 步，未匹配 {len(unmatched)} 步，"
            f"一对多 {len(multiple)} 步。表内行号从 1 开始，B a 引用旧工作目录。",
            f"冻结标注有 {absent_medians} 行未提供 median_saved_valid，输出记为 null。"]
    for item in unmatched+multiple:
        out.append(f"- {item}")
    out += ["",f"GitHub 上的 B a 可在原提交 `{PRIOR_COMMIT}` 的 "
            "`sync/ledgercredit-v201-v31fix/04_ALL50_COMPACT_JSONL/holdout42/V31/` 找到，同一轨迹的行号可对应。","",
            "## 复用的 v31fix B a 评估",""]
    for mode,mat in prior_eval["matrix"].items():
        out += [f"### {mode}","",
                table(("冻结角色","预测 C","预测 R","预测 K"),[
                    (g,*(mat[g][r] for r in ("C","R","K"))) for g in ("C","R","K")]),"",
                f"必需步被标 R {mat['C']['R']}/{sum(mat['C'].values())} "
                f"（{mat['C']['R']/sum(mat['C'].values()):.1%}）。",""]
    (work/"REPORT.md").write_text("\n".join(out)+"\n",encoding="utf8",newline="\n")
    (work/"ALIGNMENT_SUMMARY.json").write_bytes((json.dumps(dict(
        labeled=len(output),matched=len(output)-len(unmatched),unmatched=unmatched,multiple=multiple,
        source_missing_median_saved_valid=absent_medians,
        source_label_sha256=aligned["labels_sha256"],alignment_sha256=sha(prior/"V31_ALIGNED.json"),
        arm_a_seconds=a["seconds"],arm_b_seconds=b["seconds"],calls_a=counts_a,calls_b=b["counts"],
        a_no_majority=no_majority,context_overflows=context,b_a_source_commit=PRIOR_COMMIT),
        ensure_ascii=False,indent=2)+"\n").encode("utf8"))
    print("Aligned",len(output)-len(unmatched),"of",len(output),"; multiple",len(multiple))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("work","input","prior","labels"):
        p.add_argument("--"+name,type=Path,required=True)
    main(p.parse_args())
