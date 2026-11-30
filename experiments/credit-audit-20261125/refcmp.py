# -*- coding: utf-8 -*-
import sys, json, collections
sys.path.insert(0,'.')
from audit_transfer import *
V5 = {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True, 'xi': 0.5, 'xi_pos': 0.0, 'drop_excess': True, 'completion_small': True, 'exposure': True}
D = f"{CODEX}/chain-v113-holdout-20261124/"
def rank(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i]); rk = [0]*len(xs)
    i = 0
    while i < len(o):
        j = i
        while j+1 < len(o) and xs[o[j+1]] == xs[o[i]]: j += 1
        for k in range(i, j+1): rk[o[k]] = (i+j)/2
        i = j+1
    return rk
def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a)
    ma, mb = sum(ra)/n, sum(rb)/n
    cov = sum((x-ma)*(y-mb) for x, y in zip(ra, rb)); va = sum((x-ma)**2 for x in ra); vb = sum((y-mb)**2 for y in rb)
    return cov/((va*vb)**0.5) if va and vb else float('nan')
tot = collections.Counter(); allA = []; allB = []
for q in ['205','18','853','270','301','183']:
    R_ = json.load(open(D+f'REF_{q}.json', encoding='utf-8'))
    recs, der, conds, lens, flen, conf, qtext = load_judge(q, 'a')
    rt = {int(k): v for k, v in R_['returns_text'].items()}
    ref_der = L.run(R_['record'], rt, gold=R_['gold'], t_belief=R_['t_belief'], question_text=qtext)['steps']
    ref_recs = sorted(R_['record']['steps'], key=lambda s: s['step'])
    rconds = R_['record']['conditions']
    a = audit_traj(q, ref_recs, ref_der, rconds, lens, flen, None, False, opts=V5)
    b = audit_traj(q, recs, der, conds, lens, flen, conf, False, opts=V5)
    us = [u for u in a['units'] if u in b['units']]
    A0 = 1 if a['group'] == 'C' else -1
    role_ok = sum(a['role'][u] == b['role'][u] for u in us)
    dir_ok = sum((a['A'][u] > A0 + 1e-9) == (b['A'][u] > A0 + 1e-9) and (a['A'][u] < A0 - 1e-9) == (b['A'][u] < A0 - 1e-9) for u in us)
    xa = [a['A'][u] for u in us]; xb = [b['A'][u] for u in us]
    allA += xa; allB += xb
    ext = (lambda r: max(us, key=lambda u: r['A'][u])) if A0 > 0 else (lambda r: min(us, key=lambda u: r['A'][u]))
    top_same = ext(a) == ext(b)
    tot['units'] += len(us); tot['role_ok'] += role_ok; tot['dir_ok'] += dir_ok; tot['top_same'] += top_same
    print(f"{q} ({a['group']}) units={len(us)} 角色一致={role_ok}/{len(us)} 调整方向一致={dir_ok}/{len(us)} 秩相关={spearman(xa, xb):+.2f} "
          f"最{'大功劳' if A0>0 else '大责任'}单元: 参考={ext(a)} Judge链={ext(b)}")
    print('   参考链 A:', ' '.join(f"{u}:{a['A'][u]:+.2f}" for u in us))
    print('   Judge链A:', ' '.join(f"{u}:{b['A'][u]:+.2f}" for u in us))
print(f"合计 角色一致={tot['role_ok']}/{tot['units']} 调整方向一致={tot['dir_ok']}/{tot['units']} 最大功劳/责任单元相同={tot['top_same']}/6 总体秩相关={spearman(allA, allB):+.2f}")
