"""Build the private comparison directly from verified per-step receipts."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import json

from v12_runner import calls_of, atomic, dump
from v112_runner import IDS


def read(path):
    return json.loads(path.read_bytes())


def compare_inputs(root, receipt, output):
    checked=read(receipt)["files"]
    files={r.relative_to(root).as_posix():sha256(r.read_bytes()).hexdigest() for r in root.rglob("*") if r.is_file()}
    assert files==checked
    necessary={f"{folder}/{qid}__rep1/{variant}.{ext}"
               for folder,ext in (("CHAIN","md"),("STATE","jsonl"))
               for qid in IDS for variant in ("a","b")}
    assert necessary <= files.keys()
    for relative in sorted(necessary):
        dest=output/relative
        dest.parent.mkdir(parents=True,exist_ok=True)
        copyfile(root/relative,dest)
        assert sha256(dest.read_bytes()).hexdigest()==files[relative]


def usage_of(receipt):
    raw=receipt.get("raw_response")
    try:
        usage=json.loads(raw)["usage"]
    except (TypeError,ValueError,KeyError):
        return None
    pair=usage.get("prompt_tokens"),usage.get("completion_tokens")
    return pair if all(isinstance(n,int) and n>=0 for n in pair) else None


def metrics(source,version,expected):
    names={q+"__rep1" for q in IDS}
    evidence=defaultdict(list)
    tier_answer={}
    for tid in sorted(names):
        a,b=([json.loads(line) for line in (source/"STATE"/tid/f"{v}.jsonl").read_bytes().splitlines()]
             for v in ("a","b"))
        assert a and len(a)==len(b)
        pairs=list(zip(a,b,strict=True))
        assert [x["step"] for x in a]==[x["step"] for x in b]==list(range(1,len(a)+1))
        tier_answer[tid]={"tier":sum(x["derived"]["tier"]==y["derived"]["tier"] for x,y in pairs),
                          "chain":sum(x["derived"]["chain"]==y["derived"]["chain"] for x,y in pairs),
                          "steps":len(a)}
        for row in a+b:
            calls = row["calls"].items() if version=="v11.2" else calls_of(row)
            for key, call in calls:
                evidence[key].append(call)
    stats={}
    usage=[]
    total_attempts=0
    for phase,calls in evidence.items():
        attempts=[a["receipt"] for c in calls for a in c["attempts"]]
        measured=[t for r in attempts if (t:=usage_of(r)) is not None]
        usage.extend(measured)
        total_attempts+=len(attempts)
        stats[phase]={"passed":sum(c["passed"] for c in calls),"calls":len(calls),
                      "retries":len(attempts)-len(calls),"unjudged":sum(not c["passed"] for c in calls),
                      "truncated":sum(r.get("finish_reason")=="length" for r in attempts),
                      "usage_count":len(measured),"input_sum":sum(t[0] for t in measured),
                      "output_sum":sum(t[1] for t in measured)}
    totals={k:sum(v[k] for v in tier_answer.values()) for k in ("tier","chain","steps")}
    assert total_attempts==expected and totals["steps"]==85
    assert len(usage)>0
    return {"stats":stats,"agreement":tier_answer,"aggregate":totals,
            "attempts":total_attempts,"usage_count":len(usage),"input_sum":sum(t[0] for t in usage),
            "output_sum":sum(t[1] for t in usage)}


def mean(sum_, n):
    return f"{sum_/n:.1f}" if n else "—"


def main(root,v112):
    destination=root/"comparison"
    entries=[("v11.2","results_v112",v112),("v12","results_v12",root)]
    result={}
    for version,directory,source in entries:
        folder=destination/directory
        compare_inputs(source/"results",source/"VERIFIED.json",folder)
        result[version]=metrics(folder,version,read(source/"RUN_RECEIPT.json")["model_requests"])
    report=["# v11.2 与 v12 小批量运行记录","",
            "| 版本 | 调用 | 通过 | 重试 | 未判 | 截断 | 平均输入 token | 平均输出 token | 计量请求 |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for version,_,_ in entries:
        m=result[version]
        for phase,row in sorted(m["stats"].items()):
            n=row["usage_count"]
            report.append(f"| {version} | {phase} | {row['passed']}/{row['calls']} | {row['retries']} | {row['unjudged']} | {row['truncated']} | {mean(row['input_sum'],n)} | {mean(row['output_sum'],n)} | {n} |")
        n=m["usage_count"]
        report.append(f"| {version} | 全部 | | | | | {mean(m['input_sum'],n)} | {mean(m['output_sum'],n)} | {n}/{m['attempts']} |")
    report.extend(["","token 均值使用服务回执中的 prompt_tokens 和 completion_tokens，计入有用量回执的重试请求。","",
                   "| 轨迹 | v11.2 档位一致 | v12 档位一致 | v11.2 答案链一致 | v12 答案链一致 | v11.2 文件 | v12 文件 |",
                   "|---|---:|---:|---:|---:|---|---|"])
    for q in IDS:
        tid=q+"__rep1"
        a,b=(result[v]["agreement"][tid] for v,_,_ in entries)
        def links(folder):
            return " · ".join(f"[{kind} {v}]({folder}/{kind}/{tid}/{v}.{ext})"
                              for kind,ext in (("CHAIN","md"),("STATE","jsonl")) for v in ("a","b"))
        report.append(f"| {tid} | {a['tier']}/{a['steps']} | {b['tier']}/{b['steps']} | {a['chain']}/{a['steps']} | {b['chain']}/{b['steps']} | {links('results_v112')} | {links('results_v12')} |")
    a,b=(result[v]["aggregate"] for v,_,_ in entries)
    report.extend([f"| 合计 | {a['tier']}/85 | {b['tier']}/85 | {a['chain']}/85 | {b['chain']}/85 | | |",
                   "","答案链按完整对象逐步比较。",""])
    atomic(destination/"REPORT.md","\n".join(report))
    assert len([p for p in destination.rglob("*") if p.is_file()])==49
    atomic(root/"COMPARISON_RECEIPT.json",dump(result)+"\n")
    print(dump(result))


if __name__=="__main__":
    main(Path.cwd(),Path(r"C:/Users/24413/.codex/chain-v112-20261124"))
