import sys
sys.path.insert(0,'.')
from audit_transfer import *
V5 = {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True, 'xi': 0.5, 'xi_pos': 0.0, 'drop_excess': True, 'completion_small': True, 'exposure': True}
def show(q):
    recs, der, conds, lens, flen, conf, qt = load_judge(q, 'a')
    r = audit_traj(q, recs, der, conds, lens, flen, conf, False, opts=V5)
    print(f'===== {q} group={r["group"]} units={len(r["units"])}  (A0={"+1" if r["group"]=="C" else "-1"})')
    for u in r['units']:
        pe = '; '.join(sorted({w.split("E")[0] if w.startswith(("取到","采纳","没用")) else w for _, w in r['P'].get(u, [])}))
        re_ = '; '.join(sorted({w.split("E")[0] if w.startswith(("取到","采纳","没用")) else w for _, w in r['R'].get(u, [])}))
        print(f'  {str(u):>2} {r["role"][u]:<2} A={r["A"][u]:+.2f} | 进展: {pe[:60]:<60} | 责任: {re_[:90]}')
for q in sys.argv[1:]: show(q)
