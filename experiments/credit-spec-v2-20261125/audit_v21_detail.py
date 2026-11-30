import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_v21 import run_one, ids, grp
import credit_v21 as C
def detail(params, label):
    cls = collections.Counter(); top = collections.Counter(); capped = 0
    for q in ids:
        x = run_one(q, params)
        amax = params['kappa'] * abs(x['A0'])
        capped += sum(1 for u in x['units'] if abs(abs(x['A'][u]) - amax) < 1e-9)
        if x['g'] == 'C': continue
        for u in x['units']:
            if x['A'][u] >= 0: continue
            tags = [t for _, t in x['R'].get(u, [])]
            m = x['nu'][u] * (-x['A'][u])
            if u == 'F': cls['交卷单元(保持原值)'] += m
            elif x['role'][u] == 'K': cls['混合/未知(保持原值)'] += m
            elif any(not t.startswith('浪费') for t in tags): cls['错误/遗漏单元'] += m
            else: cls['纯浪费单元'] += m
    tot = sum(cls.values())
    print(label, {k: round(v / tot, 2) for k, v in cls.items()}, '封顶单元数', capped)
for k in (3.0, 5.0):
    detail(dict(C.PARAMS, kappa=k, infeasible='drop'), f'kappa={k}')
