import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_v21 import run_one, DATA, grp, gold
import credit_v21 as C
import ledger_v134 as L
P = dict(C.PARAMS, infeasible='drop')
D = "C:/Users/24413/.codex/chain-v113-holdout-20261124/"
def rank(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i]); rk = [0]*len(xs); i = 0
    while i < len(o):
        j = i
        while j+1 < len(o) and xs[o[j+1]] == xs[o[i]]: j += 1
        for k in range(i, j+1): rk[o[k]] = (i+j)/2
        i = j+1
    return rk
def sp(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma, mb = sum(ra)/n, sum(rb)/n
    cov = sum((x-ma)*(y-mb) for x, y in zip(ra, rb)); va = sum((x-ma)**2 for x in ra); vb = sum((y-mb)**2 for y in rb)
    return cov/((va*vb)**0.5) if va and vb else float('nan')
tot = collections.Counter(); AA = []; BB = []
for q in ['205', '18', '853', '270', '301', '183']:
    R_ = json.load(open(D + f'REF_{q}.json', encoding='utf-8'))
    recs, der, conds, tokens = DATA[q]
    import test_credit_v2 as TT
    rows = [json.loads(l) for l in open(f"{TT.STATE}/{q}__rep1/a.jsonl", encoding='utf-8')]
    qtext = TT.req(rows[0]['calls']['Q1'])['题目原文']
    rt = {int(k): v for k, v in R_['returns_text'].items()}
    rder = L.run(R_['record'], rt, gold=R_['gold'], t_belief=R_['t_belief'], question_text=qtext)['steps']
    rrecs = sorted(R_['record']['steps'], key=lambda s: s['step'])
    g = grp[q]; outcome = {"Y": g == "C", "submitted": g in ("C", "W")}
    has_final = outcome["submitted"] or tokens.get("F", 0) > 0
    def alloc(rs, ds, cs):
        units, Pv, Rv, Dg = C.extract_events(rs, ds, cs, outcome, has_final, None, gold.get(q), P)
        nu = C.token_shares(units, tokens)
        role, e = C.assign_roles(units, Pv, Rv, outcome["Y"], None, P)
        A, log = C.allocate(units, nu, 1.0 if g == "C" else -1.0, role, e, P)
        return units, role, A
    ua, ra, Aa = alloc(rrecs, rder, R_['record']['conditions'])
    ub, rb, Ab = alloc(recs, der, conds)
    us = [u for u in ua if u in ub]
    A0 = 1 if g == 'C' else -1
    tot['units'] += len(us); tot['role'] += sum(ra[u] == rb[u] for u in us)
    tot['dir'] += sum((Aa[u] > A0+1e-9) == (Ab[u] > A0+1e-9) and (Aa[u] < A0-1e-9) == (Ab[u] < A0-1e-9) for u in us)
    xa = [Aa[u] for u in us]; xb = [Ab[u] for u in us]; AA += xa; BB += xb
    ext = (lambda A: max([u for u in us if u != 'F'], key=lambda u: A[u])) if A0 > 0 else (lambda A: min([u for u in us if u != 'F'], key=lambda u: A[u]))
    tot['top'] += ext(Aa) == ext(Ab)
    print(f"{q} ({g}) 角色一致 {sum(ra[u]==rb[u] for u in us)}/{len(us)} 秩相关 {sp(xa, xb):+.2f} 最大{'功劳' if A0>0 else '责任'}: 参考={ext(Aa)} Judge链={ext(Ab)}")
print(f"合计 角色一致 {tot['role']}/{tot['units']} 调整方向一致 {tot['dir']}/{tot['units']} 最大单元相同 {tot['top']}/6 总体秩相关 {sp(AA, BB):+.2f}")
