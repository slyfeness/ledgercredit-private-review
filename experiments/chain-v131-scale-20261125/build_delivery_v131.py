"""Build the allowlisted private v13 delivery from independently verified artifacts."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

from ledger_v131 import same
from v122_inputs import OLD,HOLD,IDS as OLD_IDS

root=Path.cwd()
prior=root.parent/"chain-v13-scale-20261125"
phases=tuple(f"Q{i}" for i in range(6))


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def checked_tree(path, expected):
    assert {p.relative_to(path).as_posix():digest(p) for p in path.rglob("*") if p.is_file()}==expected


def states(src,qid,variant):
    return jsonl(src/"STATE"/f"{qid}__rep1"/f"{variant}.jsonl")


def calls(rows):
    for row in rows:
        for phase,item in row["calls"].items():
            for call in item if phase in ("Q2","Q5") else [item]:
                yield phase,call


def measure(rows):
    data={p:Counter() for p in phases}
    for phase,call in rows:
        t=data[phase]
        t["logical"]+=1
        t["passed"]+=bool(call["passed"])
        t["unjudged"]+=not call["passed"]
        t["stray"]+=len(call.get("q3_stray_keys",[]))
        attempts=call["attempts"]
        t["retries"]+=len(attempts)-1
        for a in attempts:
            r=a["receipt"]
            truncated=r["finish_reason"]=="length"
            length_retry=a.get("truncation_retry",False)
            t["requests"]+=1
            t["truncated"]+=truncated
            t["length_retry"]+=length_retry
            t["retry_truncated"]+=length_retry and truncated
            try:
                usage=json.loads(r["raw_response"])["usage"]
                inputs,outputs=usage["prompt_tokens"],usage["completion_tokens"]
            except (TypeError,ValueError,KeyError):
                continue
            if type(inputs) is int and type(outputs) is int and inputs>=0 and outputs>=0:
                t["usage"]+=1
                t["input"]+=inputs
                t["output"]+=outputs
    return data


def avg(row,key):
    return f"{row[key]/row['usage']:,.1f}" if row["usage"] else "—"


def evidence(rows):
    return sum(len(row["record"]["evidence"]) for row in rows)


src=root/"results"
verified=read(root/"VERIFIED.json")
run=read(root/"RUN_RECEIPT.json")
checked_tree(src,verified["files"])
checked_tree(prior/"results",read(prior/"VERIFIED.json")["files"])
assert len(verified["files"])==220 and run["runs"]==88 and run["pairs"]==44

selection=read(root/"SELECTION_v13.json")
new=tuple(r["query_id"] for r in selection["selected"])
ids=OLD_IDS+new
assert len(set(ids))==44
q0=read(root/"Q0_CALLS.json")
assert set(q0)==set(ids)
rows_all,new_a,prior_a,trajectory=[],[],[],{}
prior_q0=read(prior/"CONDITIONS_v13_new.json")
assert set(prior_q0)==set(new)

for q in ids:
    tid=f"{q}__rep1"
    a,b=(states(src,q,v) for v in ("a","b"))
    conf=jsonl(src/"CONFIDENCE"/tid/"CONFIDENCE.jsonl")
    assert a and len(a)==len(b)==len(conf)
    agreement={"tier":sum(x["tier_a"]==x["tier_b"] for x in conf),
               "answer":sum((x["answer_a"] is None and x["answer_b"] is None) or same(x["answer_a"],x["answer_b"]) for x in conf),
               "low":sum(not x["agree"] for x in conf),"steps":len(conf),"evidence_a":evidence(a),
               "missed_gold":[{"step":t["step"],"sources":sorted({
                   "排除" if key.startswith("排除:") else "返回原文" if key.startswith("返回:") else "证据"
                   for key in t["missed_gold"]})} for rr in a if (t:=rr["derived"])["missed_gold"]]}
    baseline_rows=states(prior/"results",q,"a")
    agreement["baseline_evidence_a"]=evidence(baseline_rows)
    if q in new:
        new_a.extend(a)
        prior_a.extend(baseline_rows)
    trajectory[q]=agreement
    rows_all.extend(a+b)
assert len(rows_all)==run["stages"] and len(new_a)==len(prior_a)==365
stats=measure([*(("Q0",q0[q]) for q in ids),*calls(rows_all)])

def new_metrics(rows):
    facts=evidence(rows)
    ignored=sum(v["verdict"]=="没理会" for row in rows for v in row["record"]["verdicts"].values())
    missed=sum("放过线索" in r["derived"]["labels"] for r in rows)
    return {"steps":len(rows),"facts":facts,"ignored":ignored,"missed":missed,
            "facts_per_step":facts/len(rows),"ignored_share":ignored/facts if facts else None}

v131_summary=new_metrics(new_a)
v13_summary=new_metrics(prior_a)
assert (v13_summary["facts"],v13_summary["ignored"],v13_summary["missed"])==(811,676,154)
total=Counter()
for p in phases:
    total.update(stats[p])
assert total["requests"]==run["model_requests"]==verified["requests"]
assert total["stray"]==verified["stray_keys"] and total["length_retry"]==verified["truncation_retry"]
assert stats["Q2"]["logical"]==verified["q2_calls"]
assert stats["Q0"]["requests"]==read(root/"Q0_RECEIPT.json")["requests"]
groups={}
for name,group in (("旧 6 条",OLD),("留出 8 条",HOLD),("新 30 条",new)):
    groups[name]={k:sum(trajectory[q][k] for q in group) for k in ("tier","answer","low","steps")}

report=[
    "# v13.1 双遍运行记录","",
    "| 调用 | 通过 | 重试 | 未判 | 截断 | 同设置重试 | 重试后仍截断 | Q3 多余键 | 平均输入 token | 平均输出 token | 用量回执 |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for phase,t in [*stats.items(),("合计",total)]:
    cells=[phase,f"{t['passed']}/{t['logical']}",t["retries"],t["unjudged"],t["truncated"],t["length_retry"],
           t["retry_truncated"],t["stray"],avg(t,"input"),avg(t,"output"),f"{t['usage']}/{t['requests']}"]
    report.append("| "+" | ".join(map(str,cells))+" |")
cache=run["prefix_cache"]
def pct(value):
    return "—" if value is None else f"{value:.2%}"

report += [
    "",
    "截断按实际请求计数。Q2 按单篇新文档统计。token 均值包含有用量回执的重试。旧 14 条沿用手写条件建链。",
    "",
    f"前缀缓存 token 命中率 **{cache['hit_rate']:.2%}**（{cache['hits']:,}/{cache['queries']:,}）。",
    "",
    "| 新 30 条 a 遍（365 步） | v13.1 | v13 |",
    "|---|---:|---:|",
    f"| 平均每步事实数 | {v131_summary['facts_per_step']:.2f}（{v131_summary['facts']} 条） | {v13_summary['facts_per_step']:.2f}（{v13_summary['facts']} 条） |",
    f"| 没理会的事实占比 | {pct(v131_summary['ignored_share'])}（{v131_summary['ignored']}/{v131_summary['facts']}） | {pct(v13_summary['ignored_share'])}（{v13_summary['ignored']}/{v13_summary['facts']}） |",
    f"| 放过线索的步数 | {v131_summary['missed']} | {v13_summary['missed']} |",
    "",
    "| 分组 | 档位一致 | 答案一致 | 低置信步数及占比 |",
    "|---|---:|---:|---:|",
]
for name,g in groups.items():
    n=g["steps"]
    report.append(f"| {name} | {g['tier']}/{n} | {g['answer']}/{n} | {g['low']}/{n}（{g['low']/n:.2%}） |")
report += ["","| 轨迹 | v13.1 a 遍证据 | v13 a 遍证据 | 放过正确线索（a 遍） | CHAIN | STATE | CONFIDENCE |",
           "|---|---:|---:|---|---|---|---|"]
for q,r in trajectory.items():
    tid=q+"__rep1"
    misses="、".join(f"第 {m['step']} 步（{' / '.join(m['sources'])}）" for m in r["missed_gold"]) or "—"
    a,b=(f"[{v}](results_v131/CHAIN/{tid}/{v}.md)" for v in ("a","b"))
    sa,sb=(f"[{v}](results_v131/STATE/{tid}/{v}.jsonl)" for v in ("a","b"))
    c=f"[逐步比较](results_v131/CONFIDENCE/{tid}/CONFIDENCE.jsonl)"
    report.append(f"| {tid} | {r['evidence_a']} | {r.get('baseline_evidence_a','—')} | {misses} | {a} · {b} | {sa} · {sb} | {c} |")
report += ["","| 新轨迹 | v13.1 条件数（不含 A） | v13 条件数（不含 A） |",
           "|---|---:|---:|"]
for q in new:
    new_count=len(q0[q]["parsed"]["conditions"])-1 if q0[q]["passed"] else "未判"
    old_count=len(prior_q0[q]["parsed"]["conditions"])-1
    report.append(f"| {q}__rep1 | {new_count} | {old_count} |")
report += ["",
    "[STATE](results_v131/STATE/) · [CONFIDENCE](results_v131/CONFIDENCE/) · [选题清单](SELECTION_v13.json) · "
    "[新题条件与所问类型](CONDITIONS_v131_new.json) · [旧 14 条 Q0 对照](Q0_COMPARE_14.md)",""]
delivery=root/"delivery"
for name,h in verified["files"].items():
    p=delivery/"results_v131"/name
    p.parent.mkdir(parents=True,exist_ok=True)
    copyfile(src/name,p)
    assert digest(p)==h
for name in ("SELECTION_v13.json","CONDITIONS_v131_new.json","Q0_COMPARE_14.md"):
    copyfile(root/name,delivery/name)
    assert digest(delivery/name)==digest(root/name)
(delivery/"REPORT.md").write_bytes("\n".join(report).encode())
assert sum(p.is_file() for p in delivery.rglob("*"))==224
summary={"run":run,"stats":stats,"overall":total,"cohorts":groups,"trajectories":trajectory,"new_a_v131":v131_summary,"new_a_v13":v13_summary}
(root/"DELIVERY_RECEIPT.json").write_bytes((json.dumps(summary,ensure_ascii=False)+"\n").encode())
print(json.dumps({"run":run,"total":total,"cohorts":groups,"new_a_v131":v131_summary,"new_a_v13":v13_summary},ensure_ascii=True))
