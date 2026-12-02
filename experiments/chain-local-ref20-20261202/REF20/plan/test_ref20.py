# -*- coding: utf-8 -*-
"""Offline tests for ref20.py (no model calls).
usage: python test_ref20.py <nogold_inputs_dir>"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import ref20

INPUTS = sys.argv[1]
REF_MD = os.path.join(HERE, 'REF20_CHAINS.md')
NEEDS = os.path.join(HERE, 'NEEDS_FROZEN')
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


refs = ref20.parse_ref(open(REF_MD, encoding='utf-8').read())
eq('20 trajectories parsed', sorted(refs), TIDS)
n_rows = 0
for t in TIDS:
    traj, needs = ref20.ctx(INPUTS, NEEDS, t)
    eq(f'{t} rows aligned with calls', [r['k'] for r in refs[t]['rows']], list(range(1, len(traj['stages']) + 1)))
    eq(f'{t} has ending', bool(refs[t]['ending']), True)
    n_rows += len(refs[t]['rows'])
eq('173 rows', n_rows, 173)

with tempfile.TemporaryDirectory() as tmp:
    run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, 'ref20.py')] + list(a), capture_output=True, text=True, encoding='utf-8')
    R = os.path.join(tmp, 'R')
    eq('render', run('render', REF_MD, INPUTS, NEEDS, R).returncode, 0)
    md = open(os.path.join(R, 'new20c_06.md'), encoding='utf-8').read()
    eq('program fills question/needs/queries/log', all(s in md for s in ('题目（程序）', '信息需求（冻结，程序）', '实际查询（程序）', '返回记录（程序）', '结局（日志，程序）')), True)
    for t in TIDS:
        m = open(os.path.join(R, t + '.md'), encoding='utf-8').read()
        bad = [s for s in ('回查区', 'github.com', '标准答案', '机制标签', '人工核查', '<details>', 'MECH_REF', 'firm', 'borderline') if s in m]
        eq(f'{t} render leaks nothing', bad, [])
        traj, _ = ref20.ctx(INPUTS, NEEDS, t)
        eq(f'{t} one table row per call', len([l for l in m.split('\n') if re.match(r'\| \d+ \|', l)]), len(traj['stages']))
        q = ref20.queries_of(traj['stages'][-1])
        eq(f'{t} last actual query present', q.replace('|', '／')[:40] in m, True)
    J = os.path.join(tmp, 'J')
    eq('jobs', run('jobs', R, ','.join(TIDS), 'read,scan', 'think,nothink', J).returncode, 0)
    eq('80 jobs', len(os.listdir(J)), 80)
    job = json.load(open(os.path.join(J, 'new20c_09__read__think.json'), encoding='utf-8'))
    eq('read arm uses the reading prompt', job['messages'][0]['content'], ref20.load_prompt('read'))
    js = json.load(open(os.path.join(J, 'new20c_09__scan__think.json'), encoding='utf-8'))
    eq('scan arm uses the scan prompt, same chain', (js['messages'][0]['content'] == ref20.load_prompt('scan'), js['messages'][1] == job['messages'][1]), (True, True))
    eq('n_rows meta', job['meta']['n_rows'], 8)
    eq('thinking flag in meta', (job['meta']['enable_thinking'], json.load(open(os.path.join(J, 'new20c_09__read__nothink.json'), encoding='utf-8'))['meta']['enable_thinking']), (True, False))
    eq('unknown mode rejected', run('jobs', R, 'new20c_09', 'read', 'r1', os.path.join(tmp, 'JX')).returncode != 0, True)
    RS = os.path.join(tmp, 'RS')
    os.makedirs(RS)
    fake = {'candidates': [{'type': 'N3', 'needs': ['A'], 'location': [4], 'compare_rows': [3], 'why': 'x'},
                           {'type': 'X9', 'location': [2], 'why': 'bad type'},
                           {'type': 'O', 'location': ['第99行'], 'why': 'bad row'},
                           {'type': 'd1', 'location': ['第3行'], 'compare_rows': ['第1行'], 'why': 'lower-case type, row as text'}]}
    json.dump({'parsed': fake}, open(os.path.join(RS, 'new20c_09__read__think.json'), 'w', encoding='utf-8'))
    out = os.path.join(tmp, 'P.json')
    eq('collect', run('collect', J, RS, out).returncode, 0)
    P = json.load(open(out, encoding='utf-8'))
    c = P['new20c_09__read__think']
    eq('run label carries arm and mode', c['run'], 'read-think')
    eq('collect keeps valid candidates', [(x['type'], x['row'], x['compare_rows']) for x in c['candidates']], [('N3', 4, [3]), ('D1', 3, [1])])
    eq('collect logs bad ones', len(c['log']), 2)
    eq('missing result logged', P['new20c_01__read__think']['log'], ['没有 candidates 列表', '没有结果文件或解析失败'])
    scorer = os.path.join(HERE, '..', 'chain-ref20-review-20261202', 'score_ref20.py')
    refj = os.path.join(HERE, '..', 'chain-ref20-review-20261202', 'MECH_REF_20.json')
    if os.path.exists(scorer):
        ref = json.load(open(refj, encoding='utf-8'))
        perfect = {f'{t}__read__think': {'tid': t, 'run': 'read-think', 'candidates': []} for t in TIDS}
        perfect.update({f'{t}__read__nothink': {'tid': t, 'run': 'read-nothink', 'candidates': []} for t in TIDS})
        for typ in ('N1', 'N2', 'N3', 'D1', 'D3', 'O'):
            for x in ref['labels'][typ]['firm']:
                t, r = x.split(':')
                perfect[f'{t}__read__think']['candidates'].append({'type': typ, 'row': int(r), 'location': [int(r)], 'compare_rows': [], 'why': 'x'})
        pp = os.path.join(tmp, 'PERFECT.json')
        json.dump(perfect, open(pp, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, scorer, pp, refj, os.path.join(tmp, 'S')], capture_output=True, text=True, encoding='utf-8')
        eq('scorer runs', r.returncode, 0)
        S = json.load(open(os.path.join(tmp, 'S.json'), encoding='utf-8'))
        eq('perfect r1 recall 1', [S['runs']['read-think'][t]['recall_strict'] for t in ('N1', 'N2', 'N3', 'D1', 'D3', 'O')], [1.0] * 6)
        eq('perfect r1 no false alarms', S['runs']['read-think']['ALL_SCORED']['false_alarms'], 0)
        eq('empty r2 recall 0', S['runs']['read-nothink']['N3']['recall_loose'], 0.0)
        eq('pairwise computed', S['pairwise']['read-nothink vs read-think']['firm_found_both'], 0)
        eq('missed by every run is empty when one run is perfect', S['missed_by_every_run'], [])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
