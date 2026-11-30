from pathlib import Path
p=Path.cwd().parent/"chain-v13-scale-20261125"
s=(p/"build_delivery_v13.py").read_text(encoding="utf-8")
s=s.replace("from ledger_v123 import same","from ledger_v131 import same")
s=s.replace('prior=root.parent/"chain-v123-all14-20261125"','prior=root.parent/"chain-v13-scale-20261125"')
s=s.replace("fallback_truncated","retry_truncated").replace("fallback_medium","truncation_retry").replace("fallback","length_retry")
# The verifier publishes exact counts under the logical attempt flag name.
s=s.replace('verified["length_retry"]','verified["truncation_retry"]')
s=s.replace('rows_all,rows_old,rows_medium,trajectory=[],[],[],{}',
'''rows_all,new_a,prior_a,trajectory=[],[],[],{}
prior_q0=read(prior/"CONDITIONS_v13_new.json")
assert set(prior_q0)==set(new)
''')
a=s.index("    if q in OLD_IDS:")
b=s.index("total=Counter()",a)
s=s[:a]+'''    baseline_rows=states(prior/"results",q,"a")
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
'''+s[b:]
s=s.replace('assert stats["Q0"]["requests"]==45 and stats["Q0"]["length_retry"]==1',
            'assert stats["Q0"]["requests"]==read(root/"Q0_RECEIPT.json")["requests"]')
s=s.replace("# v13 双遍运行记录","# v13.1 双遍运行记录")
s=s.replace("重试（含降级）","重试").replace("截断 | 降级 | 降级后仍截断","截断 | 同设置重试 | 重试后仍截断")
a=s.index('report += [\n    "",\n    "截断')
b=s.index('groups={}',a)
# Group calculations occur before the first report append in the original script.
