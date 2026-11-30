import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_v21 import run_one, ids, grp, DATA, gold
import credit_v21 as C
import ledger_v134 as L
P = dict(C.PARAMS, infeasible='drop')
def brief(tags):
    out = []
    for t in tags:
        t = t.split('E')[0] if t.startswith(('取到', '采纳', '没用')) else t
        if t not in out: out.append(t)
    return '；'.join(out)
for q in sys.argv[1:]:
    x = run_one(q, P)
    print(f'===== {q} ({x["g"]}) A0={x["A0"]:+.0f} 模式={x["log"]["mode"]}')
    for u in x['units']:
        print(f'  {str(u):>2} {x["role"][u]} A={x["A"][u]:+.2f} | 进展: {brief([t for _,t in x["P"].get(u,[])])[:40]:<40} | 责任: {brief([t for _,t in x["R"].get(u,[])])[:60]}')
