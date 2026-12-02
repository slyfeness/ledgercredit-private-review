# -*- coding: utf-8 -*-
"""Offline tests for ref20c.py (no model calls).  usage: python test_ref20c.py <nogold_inputs_dir>"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import ref20, ref20c, ledger5

INPUTS = sys.argv[1]
NEEDS = os.path.join(HERE, 'NEEDS_FROZEN')
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


traj, _ = ref20.ctx(INPUTS, NEEDS, 'new20c_09')
idx = ledger5.index(traj)
ri = lambda r, f='raw': ref20c.ref_info(r, f, traj, idx)
eq('raw ids', [ri('Q5'), ri('[T3.2]'), ri('R5.2.3'), ri('T0.4'), ri('题目'), ri('Q99'), ri('T3.999')],
   [('Q', 5), ('T', 3), ('R', 5), ('T', 1), ('QUESTION', None), None, None])
eq('chain ids', [ri('第5行·查询', 'chain'), ri('第6行·计划', 'chain'), ri('第1行·计划', 'chain'), ri('第 4 行 理解', 'chain'), ri('第3行·返回', 'chain'), ri('第9行·查询', 'chain'), ri('结局', 'chain')],
   [('Q', 5), ('T', 5), ('T', 1), ('T', 4), ('R', 3), None, ('END', 8)])
C = lambda *xs: {f'c{i}': {'answer': a, 'refs': r, 'note': 'x'} for i, (a, r) in enumerate(xs, 1)}
a, v, anc, lg = ref20c.check('N3', C(('满足', []), ('满足', ['Q7', 'Q4']), ('满足', []), ('满足', [])), 'raw', traj, idx)
eq('N3 all met, anchor from first query', (v, anc), ('成立', 7))
a, v, anc, lg = ref20c.check('N3', C(('满足', []), ('满足', ['Q7']), ('满足', []), ('满足', [])), 'raw', traj, idx)
eq('N3 needs two queries -> 证据不足', (v, a['c2'], len(lg)), ('证据不足', '证据不足', 1))
a, v, anc, lg = ref20c.check('D1', C(('满足', ['R1.1.3']), ('满足', ['T1.2']), ('不满足', [])), 'raw', traj, idx)
eq('any not met -> 不成立, anchor still computed', (v, anc), ('不成立', 1))
a, v, anc, lg = ref20c.check('D3', C(('满足', ['第7行·计划']), ('满足', ['第7行·查询']), ('满足', [])), 'chain', traj, idx)
eq('chain D3 anchored on the plan segment row', (v, anc), ('成立', 6))
a, v, anc, lg = ref20c.check('D4', C(('满足', ['题目']), ('满足', ['T1.2']), ('满足', ['Q2']), ('证据不足', [])), 'raw', traj, idx)
eq('unknown condition -> 证据不足 verdict', (v, anc), ('证据不足', 2))
a, v, anc, lg = ref20c.check('O', {'c1': {'answer': '满足', 'refs': ['T5.1']}}, 'raw', traj, idx)
eq('wrong id kind for O c1 -> downgraded; missing conditions -> 证据不足', (a['c1'], v, anc), ('证据不足', '证据不足', None))
cands, log = ref20c.s1_clean({'candidates': [{'type': 'N3', 'refs': ['Q4', 'Q3'], 'location': [3]}, {'type': 'O', 'refs': ['X'], 'location': [5]},
                                             {'type': 'D3', 'refs': ['T0.12'], 'location': [2]}, {'type': 'Z1', 'refs': ['Q1']}]}, 'raw', traj, idx)
eq('s1 rows come from the first id', [(c['type'], c['row'], c['row_from']) for c in cands], [('N3', 4, 'ref'), ('O', 5, 'location'), ('D3', 1, 'ref')])

with tempfile.TemporaryDirectory() as tmp:
    run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, 'ref20c.py')] + list(a), capture_output=True, text=True, encoding='utf-8')
    RAW, CH = os.path.join(tmp, 'RAW'), os.path.join(tmp, 'CH')
    eq('render raw ids', run('render-raw-ids', INPUTS, NEEDS, ','.join(TIDS), RAW).returncode, 0)
    eq('render chain', subprocess.run([sys.executable, os.path.join(HERE, 'ref20.py'), 'render', os.path.join(HERE, 'REF20_CHAINS.md'), INPUTS, NEEDS, CH],
                                      capture_output=True, text=True, encoding='utf-8').returncode, 0)
    for t in TIDS:
        tr, _ = ref20.ctx(INPUTS, NEEDS, t)
        ix = ledger5.index(tr)
        md = open(os.path.join(RAW, t + '.md'), encoding='utf-8').read()
        eq(f'{t} raw rows', ref20c.n_rows_of(md), len(tr['stages']))
        missing = [s for s in ix['ids'] if f'[{s}]' not in md]
        eq(f'{t} every sentence id shown', missing[:3], [])
        eq(f'{t} every query id shown', all(re.search(rf'^\[Q{st["n"]}(\.1)?\]', md, re.M) for st in tr['stages']), True)
        eq(f'{t} no chain or label text', [s for s in ('整理者', '回查区', 'github.com', '标准答案', 'MECH_REF') if s in md], [])
    J1 = os.path.join(tmp, 'J1')
    eq('s1 jobs', run('s1-jobs', RAW, CH, ','.join(TIDS), J1).returncode, 0)
    eq('40 s1 jobs', len(os.listdir(J1)), 40)
    R1 = os.path.join(tmp, 'R1')
    os.makedirs(R1)
    json.dump({'parsed': {'segments': [], 'candidates': [{'type': 'N3', 'refs': ['Q4', 'Q3'], 'why': 'raw says'}, {'type': 'O', 'refs': ['R5.1.7'], 'why': 'o'},
                                                         {'type': 'T', 'refs': ['Q8'], 'why': 't'}]}}, open(os.path.join(R1, 'new20c_09__s1-raw.json'), 'w', encoding='utf-8'))
    json.dump({'parsed': {'segments': [], 'candidates': [{'type': 'N3', 'refs': ['第4行·查询'], 'why': 'chain says'}, {'type': 'D3', 'refs': ['第7行·计划'], 'why': 'd'}]}},
              open(os.path.join(R1, 'new20c_09__s1-chain.json'), 'w', encoding='utf-8'))
    S1 = os.path.join(tmp, 'S1.json')
    eq('s1 collect', run('s1-collect', J1, R1, INPUTS, NEEDS, S1).returncode, 0)
    U = os.path.join(tmp, 'U.json')
    eq('union', run('union', S1, U).returncode, 0)
    u = json.load(open(U, encoding='utf-8'))['new20c_09']
    eq('union merges by type+row, keeps provenance, drops T', [(c['type'], c['row'], sorted(c['provenance'])) for c in u],
       [('N3', 4, ['chain', 'raw']), ('O', 5, ['raw']), ('D3', 6, ['chain'])])
    J2 = os.path.join(tmp, 'J2')
    eq('s2 jobs', run('s2-jobs', U, RAW, CH, J2).returncode, 0)
    j = json.load(open(os.path.join(J2, 'new20c_09__s2-raw__p1.json'), encoding='utf-8'))
    eq('s2 job lists candidates without provenance', ('待核对的候选' in j['messages'][1]['content'], 'provenance' in j['messages'][1]['content'], 'raw says' in j['messages'][1]['content']), (True, False, True))
    eq('s2 prompts', (j['messages'][0]['content'] == ref20c.prompt('s2-raw'),
                      json.load(open(os.path.join(J2, 'new20c_09__s2-chain__p1.json'), encoding='utf-8'))['messages'][0]['content'] == ref20c.prompt('s2-chain')), (True, True))
    R2 = os.path.join(tmp, 'R2')
    os.makedirs(R2)
    res_raw = {'results': [{'cid': 'c1', 'conditions': C(('满足', []), ('满足', ['Q4', 'Q3']), ('满足', []), ('满足', []))},
                           {'cid': 'c2', 'conditions': C(('满足', ['R5.1.7']), ('满足', []), ('满足', ['T8.29']), ('不满足', []))},
                           {'cid': 'c3', 'conditions': C(('满足', ['T6.13']), ('满足', ['Q7']), ('满足', [])), 'alt': {'type': 'D4', 'conditions': C(('满足', ['题目']), ('满足', ['T6.1']), ('满足', ['Q7']), ('满足', []))}}]}
    json.dump({'parsed': res_raw}, open(os.path.join(R2, 'new20c_09__s2-raw__p1.json'), 'w', encoding='utf-8'))
    S2 = os.path.join(tmp, 'S2.json')
    eq('s2 collect', run('s2-collect', J2, R2, INPUTS, NEEDS, U, S2).returncode, 0)
    ev = json.load(open(S2, encoding='utf-8'))['new20c_09__s2-raw']['events']
    eq('s2 verdicts and rows', [(e['cid'], e['which'], e['type'], e['verdict'], e['row']) for e in ev],
       [('c1', 'main', 'N3', '成立', 4), ('c2', 'main', 'O', '不成立', 5), ('c3', 'main', 'D3', '成立', 6), ('c3', 'alt', 'D4', '成立', 7)])
    scorer = os.path.join(HERE, '..', 'chain-ref20c-review-20261202', 'score_ref20c.py')
    if os.path.exists(scorer):
        r = subprocess.run([sys.executable, scorer, S2, os.path.join(HERE, '..', 'chain-ref20c-review-20261202', 'MECH_REF_20.json'), os.path.join(tmp, 'SC')],
                           capture_output=True, text=True, encoding='utf-8')
        eq('scorer runs', r.returncode, 0)
        sc = json.load(open(os.path.join(tmp, 'SC.json'), encoding='utf-8'))['views']
        eq('pipe-raw keeps only raw-found candidates', (sc['verify-raw']['N3']['tp'], sc['pipe-raw']['N3']['tp']), (1, 1))
        eq('N3 09:4 is a firm hit', sc['verify-raw']['N3']['tp'], 1)

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
