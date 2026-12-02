# -*- coding: utf-8 -*-
"""Offline tests for ref20b.py (no model calls).  usage: python test_ref20b.py <nogold_inputs_dir>"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import ref20, ref20b

INPUTS = sys.argv[1]
NEEDS = os.path.join(HERE, 'NEEDS_FROZEN')
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


eq('need letters', [ref20b.need_letters('A/B/C：x'), ref20b.need_letters('A—E：x'), ref20b.need_letters('E：Rain 与文章'), ref20b.need_letters('C：x A：y')], [['A', 'B', 'C'], ['A', 'B', 'C', 'D', 'E'], ['E'], ['C']])
traj06, _ = ref20.ctx(INPUTS, NEEDS, 'new20c_06')
eq('query repetition: call 19 equals call 7', ref20b.query_repetition(traj06)[19], ['与第7次查询完全相同'])
traj15, _ = ref20.ctx(INPUTS, NEEDS, 'new20c_15')
eq('long repeated thinking detected inside T1', ref20b.think_repetition(traj15)[1][3] > 100, True)

with tempfile.TemporaryDirectory() as tmp:
    run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, 'ref20b.py')] + list(a), capture_output=True, text=True, encoding='utf-8')
    O, A, R = [os.path.join(tmp, x) for x in ('O', 'A', 'R')]
    eq('render original', subprocess.run([sys.executable, os.path.join(HERE, 'ref20.py'), 'render', os.path.join(HERE, 'REF20_CHAINS.md'), INPUTS, NEEDS, O],
                                         capture_output=True, text=True, encoding='utf-8').returncode, 0)
    eq('render annotated', run('render-annot', os.path.join(HERE, 'REF20_CHAINS.md'), INPUTS, NEEDS, A).returncode, 0)
    eq('render raw', run('render-raw', INPUTS, NEEDS, ','.join(TIDS), R).returncode, 0)
    for t in TIDS:
        traj, _ = ref20.ctx(INPUTS, NEEDS, t)
        n = len(traj['stages'])
        o = open(os.path.join(O, t + '.md'), encoding='utf-8').read()
        a = open(os.path.join(A, t + '.md'), encoding='utf-8').read()
        r = open(os.path.join(R, t + '.md'), encoding='utf-8').read()
        eq(f'{t} annotated keeps the original chain', all(l in a for l in o.split('\n') if l and not l.startswith('|')), True)
        eq(f'{t} annotated has one note per row', len(re.findall(r'^\| \d+ \|.*\|$', a, re.M)), n)
        eq(f'{t} annotated has the need timeline', '各需求被追的行（程序' in a, True)
        eq(f'{t} raw rows', ref20b.rows_of(r), n)
        eq(f'{t} raw keeps every thinking segment verbatim', all((st.get('after') or '').strip()[:200] in r for st in traj['stages']), True)
        eq(f'{t} raw keeps T0', (traj['stages'][0].get('pre') or '').strip()[:200] in r, True)
        bad = [s for s in ('回查区', 'github.com', '标准答案', '机制标签', 'MECH_REF', '整理者') if s in r]
        eq(f'{t} raw has no chain or label text', bad, [])
        eq(f'{t} annotated leaks nothing', [s for s in ('回查区', 'github.com', '标准答案', 'MECH_REF') if s in a], [])
    raw06 = open(os.path.join(R, 'new20c_06.md'), encoding='utf-8').read()
    eq('old documents are elided', '[旧]' in raw06 and '内容相同，略' in raw06, True)
    eq('raw prompt differs from improved only in the reading section',
       len([l for l in open(os.path.join(HERE, 'PROMPT_B_RAW.md'), encoding='utf-8').read().split('\n')
            if l not in open(os.path.join(HERE, 'PROMPT_B_IMPROVED.md'), encoding='utf-8').read().split('\n')]), 4)
    J = os.path.join(tmp, 'J')
    spec = f'A2=PROMPT_REF20_SCAN.md={O};P=PROMPT_B_IMPROVED.md={O};PC=PROMPT_B_IMPROVED.md={A};R=PROMPT_B_RAW.md={R}'
    eq('jobs', run('jobs', spec, ','.join(TIDS), J).returncode, 0)
    eq('80 jobs', len(os.listdir(J)), 80)
    jp = json.load(open(os.path.join(J, 'new20c_09__P.json'), encoding='utf-8'))
    jpc = json.load(open(os.path.join(J, 'new20c_09__PC.json'), encoding='utf-8'))
    ja2 = json.load(open(os.path.join(J, 'new20c_09__A2.json'), encoding='utf-8'))
    eq('P and PC share the prompt, differ in chain', (jp['messages'][0] == jpc['messages'][0], jp['messages'][1] != jpc['messages'][1]), (True, True))
    eq('A2 and P share the chain, differ in prompt', (ja2['messages'][1] == jp['messages'][1], ja2['messages'][0] != jp['messages'][0]), (True, True))
    eq('A2 uses the REF20 scan prompt', ja2['messages'][0]['content'], open(os.path.join(HERE, 'PROMPT_REF20_SCAN.md'), encoding='utf-8').read().strip())
    eq('thinking on, n_rows', (jp['meta']['enable_thinking'], jp['meta']['n_rows'], json.load(open(os.path.join(J, 'new20c_09__R.json'), encoding='utf-8'))['meta']['n_rows']), (True, 8, 8))
    RS = os.path.join(tmp, 'RS')
    os.makedirs(RS)
    json.dump({'parsed': {'candidates': [{'type': 'N3', 'location': [4], 'compare_rows': [3], 'why': 'x'}]}}, open(os.path.join(RS, 'new20c_09__R.json'), 'w', encoding='utf-8'))
    out = os.path.join(tmp, 'P.json')
    eq('collect', run('collect', J, RS, out).returncode, 0)
    P = json.load(open(out, encoding='utf-8'))
    eq('collect labels run by arm', (P['new20c_09__R']['run'], len(P['new20c_09__R']['candidates'])), ('R', 1))
    scorer = os.path.join(HERE, '..', 'chain-ref20b-review-20261202', 'score_ref20.py')
    if os.path.exists(scorer):
        r = subprocess.run([sys.executable, scorer, out, os.path.join(HERE, '..', 'chain-ref20b-review-20261202', 'MECH_REF_20.json'), os.path.join(tmp, 'S')],
                           capture_output=True, text=True, encoding='utf-8')
        eq('sealed scorer accepts the output', r.returncode, 0)
        S = json.load(open(os.path.join(tmp, 'S.json'), encoding='utf-8'))
        eq('four arms scored', sorted(S['runs']), ['A2', 'P', 'PC', 'R'])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
