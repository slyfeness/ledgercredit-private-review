import sys, os, collections, statistics
sys.path.insert(0,'.')
from audit_transfer import *
from variants import IDS, DATA
H, BN, G, WMAX, LAMC = 20, 0.2, 0.3, 0.2, 0.05
def kappa(v):
    m = v[0] if isinstance(v, (list, tuple)) else v
    if m != '✔': return 0.0
    return 1.0 if (len(v) > 2 and v[2]) else 0.5
def trajectory_U(q, recs, der, conds, group, waste_units):
    w = {c: (0.5 if c == 'A' else 0.5 / max(1, len([x for x in conds if x != 'A']))) for c in conds}
    T = len(recs); phi = [0.0] * (H + 1)   # phi[turn], turn 1..H
    best = {c: 0.0 for c in conds}
    for t, d in enumerate(der, start=1):
        for c, v in (d.get('view') or {}).items():
            best[c] = max(best.get(c, 0.0), kappa(v))
        turn = t + 1                       # the view of record t is formed by the next unit's think
        if turn <= H: phi[turn] = 0.5 * sum(w.get(c, 0) * best[c] for c in best)
    if group == 'C' and T + 1 <= H: phi[T + 1] = 1.0
    for k in range(2, H + 1):              # pad: keep the latest value
        if group == 'C' and k > T + 1: phi[k] = 1.0
        elif phi[k] == 0.0 and k > T + 1: phi[k] = phi[k - 1]
    for k in range(2, min(T + 1, H) + 1):  # cumulative progress never decreases
        if phi[k] < phi[k - 1] and not (group == 'C' and k == T + 1): phi[k] = phi[k - 1]
    J = sum(phi[1:H + 1]) / H
    Y = 1 if group == 'C' else 0; N = 1 if group == 'N' else 0
    Wt = min(LAMC * len(waste_units), WMAX) if Y else 0.0
    return Y - BN * N + G * J - Y * Wt, J, Wt
o = {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True, 'xi': 0.5, 'xi_pos': 0.0, 'drop_excess': True, 'completion_small': True, 'exposure': True}
by = collections.defaultdict(list)
for q in IDS:
    recs, der, conds, lens, flen, conf, qt = DATA[q]
    g = GROUP[q]
    units, P, R, nu, unsure = build_units(recs, der, conds, lens, flen, g, conf, False, q=q, opts=o)
    waste_units = [u for u in units if any(wh.startswith('浪费') for _, wh in R.get(u, []))]
    U, J, Wt = trajectory_U(q, recs, der, conds, g, waste_units)
    by[g].append((U, J, Wt, q))
for g in ('C', 'W', 'N'):
    xs = by[g]
    print(g, len(xs), 'U range', round(min(x[0] for x in xs), 3), '~', round(max(x[0] for x in xs), 3),
          'J mean', round(statistics.mean(x[1] for x in xs), 3), 'waste W~ mean', round(statistics.mean(x[2] for x in xs), 3))
print('ordering holds:', min(x[0] for x in by['C']) > max(x[0] for x in by['W']) > max(x[0] for x in by['N']) if by['W'] else None)
print('max U among N:', max(by['N'])[3], round(max(by['N'])[0], 3), '| min U among W:', round(min(x[0] for x in by['W']), 3))
