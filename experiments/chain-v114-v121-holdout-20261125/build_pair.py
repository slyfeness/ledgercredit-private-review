"""Build a private side-by-side report using verified full request receipts."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import sys
sys.path.append(r"C:/Users/24413/.codex/chain-v113-holdout-20261124")

from v113_runner import IDS, atomic, dump, same_answer
from v121_runner import calls_of
from holdout_types import load_types


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def usage_of(row):
    try:
        usage=json.loads(row.get("raw_response"))["usage"]
    except (TypeError,ValueError,KeyError):
        return None
    if not isinstance(usage,dict):
        return None
    pair=usage.get("prompt_tokens"),usage.get("completion_tokens")
    return pair if all(type(n) is int and n>=0 for n in pair) else None


def metrics(source,ver,expected):
    calls=defaultdict(list)
    agreement={}
    for qid in IDS:
        tid=qid+"__rep1"
        a,b=([json.loads(l) for l in (source/"STATE"/tid/f"{v}.jsonl").read_bytes().splitlines()] for v in ("a","b"))
        assert a and len(a)==len(b) and [r["step"] for r in a]==[r["step"] for r in b]==list(range(1,len(a)+1))
        pairs=list(zip(a,b,strict=True))
        agreement[tid]={"tier":sum(x["derived"]["tier"]==y["derived"]["tier"] for x,y in pairs),
                        "answer":sum(same_answer(x["derived"]["chain"]["answer"],y["derived"]["chain"]["answer"]) for x,y in pairs),
                        "steps":len(a),"evidence_a":sum(len(r["record"]["evidence"]) for r in a)}
        for row in a+b:
            for name,c in (row["calls"].items() if ver=="v114" else calls_of(row)):
                calls[name].append(c)
    totals={k:sum(r[k] for r in agreement.values()) for k in ("tier","answer","steps","evidence_a")}
    assert totals["steps"]==69
    summary={}
    for phase,group in calls.items():
        receipts=[i["receipt"] for c in group for i in c["attempts"]]
        measurements=[m for r in receipts if (m:=usage_of(r)) is not None]
        summary[phase]={"passed":sum(c["passed"] for c in group),"total":len(group),"attempts":len(receipts),
                        "retries":len(receipts)-len(group),"unjudged":sum(not c["passed"] for c in group),
                        "truncated":sum(r.get("finish_reason")=="length" for r in receipts),
                        "usage_count":len(measurements),"tokens_in":sum(m[0] for m in measurements),
                        "tokens_out":sum(m[1] for m in measurements)}
    totals.update({k:sum(r[k] for r in summary.values()) for k in ("passed","total","attempts","retries","unjudged","truncated","usage_count","tokens_in","tokens_out")})
    assert totals["attempts"]==expected["model_requests"]
    return {"counts":summary,"by_trajectory":agreement,"aggregate":totals,"prefix_cache":expected["prefix_cache"]}


def checked_copy(src,dst,expected):
    dst.parent.mkdir(parents=True,exist_ok=True)
    copyfile(src,dst)
    assert digest(dst)==expected


def average(tokens,n):
    return f"{tokens/n:,.1f}" if n else "—"


root=Path.cwd()
delivery=root/"delivery"
v113=Path(r"C:/Users/24413/.codex/chain-v113-holdout-20261124")
verified=read(root/"VERIFIED.json")
labels={"v114":"v11.4","v121":"v12.1"}
result={}
all_names={f"{kind}/{qid}__rep1/{v}.{suffix}" for qid in IDS for v in ("a","b")
           for kind,suffix in (("CHAIN","md"),("STATE","jsonl"))}
for ver in labels:
    original=root/f"{ver}_frozen"
    hashes={p.relative_to(original).as_posix():digest(p) for p in original.rglob("*") if p.is_file()}
    assert hashes==verified[ver]["files"] and set(hashes)-{"REPORT.md"}==all_names
    out=delivery/f"results_{ver}"
    for name in sorted(all_names):
        checked_copy(original/name,out/name,hashes[name])
    run=read(root/f"{ver}_RUN_RECEIPT.json")
    result[ver]=metrics(out,ver,run)
    assert verified[ver]["requests"]==run["model_requests"]
p=root/"ANSWER_TYPES_holdout.json"
load_types(root,IDS)
checked_copy(p,delivery/p.name,digest(p))
p=v113/"CONDITIONS_holdout.json"
checked_copy(p,delivery/p.name,"9bf6ac67b43daf71a6456db1ca88aea536eb2648882aeef2aec4aea748f98c1a")

report=["# v11.4 与 v12.1 留出运行记录","",
        "| 版本 | 调用 | 通过 | 重试 | 未判 | 截断 | 平均输入 token | 平均输出 token | 用量回执 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for ver,label in labels.items():
    stats=result[ver]
    for phase,row in list(sorted(stats["counts"].items()))+[("合计",stats["aggregate"])]:
        n=row["usage_count"]
        report.append(f"| {label} | {phase} | {row['passed']}/{row['total']} | {row['retries']} | {row['unjudged']} | {row['truncated']} | {average(row['tokens_in'],n)} | {average(row['tokens_out'],n)} | {n}/{row['attempts']} |")
report+=["","输入和输出 token 均值按实际请求的用量回执计算，包含有回执的重试。","",
         "| 版本 | 前缀缓存 token 命中率 | 命中 / 查询 token |","|---|---:|---:|"]
for ver,label in labels.items():
    cache=result[ver]["prefix_cache"]
    report.append(f"| {label} | {cache['hit_rate']:.2%} | {cache['hits']:,} / {cache['queries']:,} |")
report+=["","| 轨迹 | v11.4 a 遍证据 | v12.1 a 遍证据 | v11.4 档位一致 | v12.1 档位一致 | v11.4 答案一致 | v12.1 答案一致 | v11.4 文件 | v12.1 文件 |",
         "|---|---:|---:|---:|---:|---:|---:|---|---|"]
for qid in IDS:
    tid=qid+"__rep1"
    a,b=(result[v]["by_trajectory"][tid] for v in labels)
    def links(ver):
        return " · ".join(f"[{kind} {r}](results_{ver}/{kind}/{tid}/{r}.{ext})"
                          for kind,ext in (("CHAIN","md"),("STATE","jsonl")) for r in ("a","b"))
    report.append(f"| {tid} | {a['evidence_a']} | {b['evidence_a']} | {a['tier']}/{a['steps']} | {b['tier']}/{b['steps']} | {a['answer']}/{a['steps']} | {b['answer']}/{b['steps']} | {links('v114')} | {links('v121')} |")
a,b=(result[v]["aggregate"] for v in labels)
report += [f"| 合计 | {a['evidence_a']} | {b['evidence_a']} | {a['tier']}/69 | {b['tier']}/69 | {a['answer']}/69 | {b['answer']}/69 | | |",
           "","答案一致只比较当前答案。两个答案都为空记为一致，有名字时使用 ledger 的 same() 比较。","",
           "[v11.4 STATE](results_v114/STATE/) · [v12.1 STATE](results_v121/STATE/) · [条件清单](CONDITIONS_holdout.json) · [所问对象类型](ANSWER_TYPES_holdout.json)",""]
atomic(delivery/"REPORT.md","\n".join(report))
assert sum(p.is_file() for p in delivery.rglob("*"))==67
atomic(root/"PAIR_RECEIPT.json",dump(result)+"\n")
print(dump(result))
