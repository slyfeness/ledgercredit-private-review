# -*- coding: utf-8 -*-
import json, collections, os, sys
sys.path.insert(0, '.')
from audit_transfer import *

IDS = sorted([d.split('__')[0] for d in os.listdir(V134 + '/results_v134/STATE')], key=int)
DATA = {q: load_judge(q, 'a') for q in IDS}
VARIANTS = {
    'V1 严格角色': {},
    'V2 净角色': {'net_roles': True, 'strict_gold': True},
    'V3 +事后免浪费': {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True},
    'V4 +组内按量重排': {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True, 'xi': 0.5},
}
def kind(whys):
    ks = set()
    for w in whys:
        ks.add('E' if any(s in w for s in ('排除', '断言', '错误答案')) else ('O' if any(s in w for s in ('没用', '冲突', '不交卷')) else 'W'))
    return ks
def summarize(res):
    c = collections.Counter(); blameE = []; blameW = []; topb = collections.Counter(); topc = collections.Counter()
    for q, r in res.items():
        roles = collections.Counter(r['role'].values())
        for k in ('C', 'R', 'K'): c[k] += roles.get(k, 0)
        c['units'] += len(r['units']); c['noC'] += roles.get('C', 0) == 0; c['capped'] += r['capped']
        if r['group'] == 'C':
            for u in r['units']:
                if r['role'][u] == 'R': c['succR'] += 1; c['succR_pos'] += r['A'][u] > 1e-9
            best = max(r['units'], key=lambda u: r['A'][u]); ws = [w for _, w in r['P'].get(best, [])]
            topc['交卷' if any('交卷' in w for w in ws) else '采纳' if any(w.startswith('采纳') for w in ws) else '取到' if any(w.startswith(('取到', '返回')) for w in ws) else '有效排除/其他'] += 1
        else:
            for u in r['units']:
                if r['role'][u] == 'C': c['failC'] += 1; c['failC_neg'] += r['A'][u] < -1e-9
                if r['role'][u] == 'R':
                    ks = kind([w for _, w in r['R'].get(u, [])])
                    (blameE if ks & {'E', 'O'} else blameW).append(-r['A'][u])
            worst = min(r['units'], key=lambda u: r['A'][u]); ws = [w for _, w in r['R'].get(worst, [])]
            topb['排除正确答案' if any('排除正确答案' in w for w in ws) else '交错答案' if any('错误答案' in w for w in ws) else
                 '没用正确答案' if any('正确答案' in w for w in ws) else '没用线索' if any(w.startswith('没用') for w in ws) else
                 '有证据不交卷' if any('不交卷' in w for w in ws) else '冲突不改' if any('冲突' in w for w in ws) else
                 '无效排除/断言' if any(s in ''.join(ws) for s in ('无效排除', '断言')) else '浪费' if ws else '无责任单元'] += 1
    n = c['units']
    out = dict(C=f"{c['C']/n:.0%}", R=f"{c['R']/n:.0%}", K=f"{c['K']/n:.0%}", 无贡献轨迹=c['noC'], 上限触发=c['capped'],
               成功轨迹责任单元仍为正=f"{c['succR_pos']}/{c['succR']}", 失败轨迹贡献单元仍为负=f"{c['failC_neg']}/{c['failC']}",
               失败轨迹_错误遗漏单元平均责任=round(sum(blameE)/max(1,len(blameE)),2), 失败轨迹_纯浪费单元平均责任=round(sum(blameW)/max(1,len(blameW)),2))
    return out, dict(topb), dict(topc)
for name, opts in VARIANTS.items():
    res = {q: audit_traj(q, *DATA[q][:6], use_conf=False, opts=opts) for q in IDS}
    for q, r in res.items(): assert abs(r['mean'] - (1 if r['group']=='C' else -1)) < 1e-6
    s, tb, tc = summarize(res)
    print('==', name); print('  ', s); print('   失败轨迹里最大责任单元:', tb); print('   成功轨迹里最大功劳单元:', tc)
# confidence-gated on top of V4
res = {q: audit_traj(q, *DATA[q][:6], use_conf=True, opts=VARIANTS['V4 +组内按量重排']) for q in IDS}
s, tb, tc = summarize(res); print('== V4 + 低置信不动'); print('  ', s, '\n   ', tb, '\n   ', tc)
V5 = {'net_roles': True, 'strict_gold': True, 'hindsight_waste': True, 'xi': 0.5, 'xi_pos': 0.0, 'drop_excess': True, 'completion_small': True}
res = {q: audit_traj(q, *DATA[q][:6], use_conf=False, opts=V5) for q in IDS}
s, tb, tc = summarize(res); print('== V5 = V4 + 超出上限丢弃 + 交卷功劳 0.25'); print('  ', s, '\n   ', tb, '\n   ', tc)
import statistics
dev = [abs(r['mean'] - (1 if r['group']=='C' else -1)) for r in res.values()]
print('   与原始轨迹优势的平均偏离（丢弃造成）:', round(statistics.mean(dev),3), '最大', round(max(dev),3))
