# -*- coding: utf-8 -*-
"""Fixed-sign rule audit of credit_v21 on the 44 v13.4 chains (A_hat set to +1 / -1 by outcome)."""
import os, sys, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_credit_v2 as TT
import credit_v21 as C
grp, gold = TT.groups()
ids = sorted([d.split('__')[0] for d in os.listdir(TT.STATE)], key=int)
DATA = {q: TT.load(q) for q in ids}

def run_one(q, params, A_hat=None):
    recs, der, conds, tokens = DATA[q]; g = grp[q]
    outcome = {"Y": g == "C", "submitted": g in ("C", "W")}
    has_final = outcome["submitted"] or tokens.get("F", 0) > 0
    units, P, R, D = C.extract_events(recs, der, conds, outcome, has_final, None, gold.get(q), params)
    nu = C.token_shares(units, tokens)
    role, e = C.assign_roles(units, P, R, outcome["Y"], None, params)
    a = (1.0 if g == "C" else -1.0) if A_hat is None else A_hat
    A, log = C.allocate(units, nu, a, role, e, params)
    waste = sum(params["lam"] for u in units if any(t.startswith("浪费") for _, t in R.get(u, [])))
    U, info = C.trajectory_reward(recs, der, conds, outcome, waste, params)
    return dict(units=units, P=P, R=R, D=D, nu=nu, role=role, e=e, A=A, A0=a, log=log, U=U, g=g)

def summary(params, label):
    res = {q: run_one(q, params) for q in ids}
    c = collections.Counter(); negW = negEO = 0.0; top = collections.Counter(); neff = []
    for q, x in res.items():
        mean = sum(x['nu'][u] * x['A'][u] for u in x['units'])
        dev = abs(mean - x['A0'])
        c['dev>1e-6'] += dev > 1e-6
        c[x['log']['mode']] += 1
        for u in x['units']: c['role_' + x['role'][u]] += 1
        c['units'] += len(x['units'])
        if x['g'] == 'C':
            c['succ_R'] += sum(1 for u in x['units'] if x['role'][u] == 'R')
            c['succ_R_pos'] += sum(1 for u in x['units'] if x['role'][u] == 'R' and x['A'][u] > 1e-9)
        else:
            c['fail_C'] += sum(1 for u in x['units'] if x['role'][u] == 'C')
            c['fail_C_neg'] += sum(1 for u in x['units'] if x['role'][u] == 'C' and x['A'][u] < -1e-9)
            for u in x['units']:
                if x['A'][u] < 0 and u != 'F':
                    tags = [t for _, t in x['R'].get(u, [])]
                    m = x['nu'][u] * (-x['A'][u])
                    if any(not t.startswith('浪费') for t in tags): negEO += m
                    else: negW += m
            cand = [u for u in x['units'] if u != 'F']
            worst = min(cand, key=lambda u: x['A'][u])
            tags = [t for _, t in x['R'].get(worst, [])]
            top['错误/遗漏' if any(not t.startswith('浪费') for t in tags) else ('浪费' if tags else '无事件')] += 1
        # effective size ratio
        n = {u: x['nu'][u] for u in x['units']}
        s1 = sum(n[u] * abs(x['A'][u]) for u in x['units']); s2 = sum(n[u] * x['A'][u] ** 2 for u in x['units'])
        if s2 > 0: neff.append(s1 * s1 / s2)
        c['max_ratio'] = max(c['max_ratio'], max(abs(x['A'][u]) for u in x['units']))
    n = c['units']
    print(f"== {label}")
    print(f"   角色: 贡献 {c['role_C']/n:.0%}  责任 {c['role_R']/n:.0%}  混合/未知 {c['role_K']/n:.0%}  交卷单元 {c['role_F']/n:.0%}")
    print(f"   分配: 正常转移 {c['transfer']}  容量不足 {c['partial']+c['abstain']+c['drop']}（模式 {params['infeasible']}）  无接收者 {c['no_receiver']}  无可挪 {c['nothing_to_move']}  守恒偏离>0 的轨迹 {c['dev>1e-6']}")
    print(f"   成功轨迹责任单元仍为正 {c['succ_R_pos']}/{c['succ_R']}   失败轨迹贡献单元为负 {c['fail_C_neg']}/{c['fail_C']}")
    print(f"   失败轨迹负质量在纯浪费单元 {negW/(negW+negEO) if negW+negEO else 0:.2f}   失败最大责任 {dict(top)}   最大 |A|/|Â| {c['max_ratio']:.2f}   有效规模中位 {statistics.median(neff):.2f}")
    return res

base = dict(C.PARAMS)
r1 = summary(base, 'v2.1 主方案（不用标准答案，容量不足时部分转移）')
summary(dict(base, infeasible='abstain'), 'v2.1 容量不足时弃权')
summary(dict(base, infeasible='drop'), 'v2.1 容量不足时丢弃')
r4 = summary(dict(base, privileged=True), 'v2.1 + 特权层（用标准答案）')
import json
json.dump({q: {'A': {str(u): round(v, 3) for u, v in x['A'].items()}, 'role': {str(u): v for u, v in x['role'].items()}} for q, x in r1.items()},
          open('audit_v21_main.json', 'w', encoding='utf-8'), ensure_ascii=False)
