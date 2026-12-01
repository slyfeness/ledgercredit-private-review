# -*- coding: utf-8 -*-
"""Offline tests for mech43b.py (no model calls). A v4.2 output stands in for a v4.3 output (same field layout).
usage: python test_mech43b.py <nogold_inputs_dir> <v4x_raw_narr_dir> <v2_raw_narr_dir> <needs_dir>"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import mech43
import mech43b

INPUTS, V4X, V2, NEEDS = sys.argv[1:5]
P = mech43b.load_prompts()
T = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_18.md'), encoding='utf-8').read())
N = json.load(open(os.path.join(NEEDS, 'new20c_18.json'), encoding='utf-8'))['parsed']
px = json.load(open(os.path.join(V4X, 'pass1', 'new20c_18.json'), encoding='utf-8'))['parsed']
p2 = json.load(open(os.path.join(V2, 'pass1', 'new20c_18.json'), encoding='utf-8'))['parsed']
n = len(T['stages'])
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


R = {k: mech43b.render_neutral(k, T, p, N) for k, p in (('skeleton', None), ('struct', px), ('v4x', px), ('v2', p2))}
for k, t in R.items():
    eq(f'{k} skeleton lines', (t.count('- 实际查询（程序）：'), t.count('- 本次返回（程序）：'), t.count('- 原始思考长度（程序）：')), (n, n, n))
    eq(f'{k} no version name', re.search(r'v4|v2|narr|版本', t) is None, True)
    eq(f'{k} log ending', '结局（程序，日志）：' in t, True)
eq('skeleton has no model text', '整理者' in R['skeleton'], False)
eq('skeleton lists document titles', 'St Peter Claver' in R['skeleton'] or 'Notre Dame' in R['skeleton'], True)
why1 = px['steps'][0]['why']
read2 = px['steps'][1]['read']
eq('struct drops why prose', why1[:20] in R['struct'], False)
eq('struct drops read prose', read2[:20] in R['struct'], False)
eq('struct keeps plan quote', '计划原话' in R['struct'], True)
eq('struct keeps evidence', '本次返回的证据（整理者）' in R['struct'], True)
eq('full chain keeps why prose', why1[:20] in R['v4x'], True)
eq('same skeleton across kinds', [l for l in R['skeleton'].splitlines() if '（程序' in l] == [l for l in R['v4x'].splitlines() if '（程序' in l], True)
eq('prompt allows 16 lookups', '不超过 16 项' in P['step1'] and mech43.MAX_LOOKUPS == 16, True)

S1 = {"instances": [{"id": f"c{i}", "type": "N3", "row": 3, "need": "D", "basis": "x", "status": "待回查", "lookups": [f"T{i}"]} for i in range(20)]}
msgs, looks = mech43.step2_messages(P, R['skeleton'], json.dumps(S1), S1, T)
eq('lookup cap 16', len(looks), 16)

with tempfile.TemporaryDirectory() as tmp:
    man = [{"chain_id": "c01", "kind": "skeleton", "tid": "new20c_18", "parsed": None, "needs": os.path.join(NEEDS, 'new20c_18.json')},
           {"chain_id": "c02", "kind": "struct", "tid": "new20c_18", "parsed": os.path.join(V4X, 'pass1', 'new20c_18.json'), "needs": os.path.join(NEEDS, 'new20c_18.json')}]
    mp = os.path.join(tmp, 'manifest.json')
    json.dump(man, open(mp, 'w', encoding='utf-8'))
    r1 = subprocess.run([sys.executable, os.path.join(HERE, 'mech43b.py'), 'render', INPUTS, mp, os.path.join(tmp, 'J1')], capture_output=True, text=True, encoding='utf-8')
    eq('render rc', r1.returncode, 0)
    os.makedirs(os.path.join(tmp, 'S1')); os.makedirs(os.path.join(tmp, 'S2'))
    s1 = {"instances": [{"id": "c1", "type": "N3", "row": 5, "need": "D", "basis": "x", "status": "待回查", "lookups": ["T5"]}]}
    s2 = {"final": [{"id": "c1", "verdict": "成立", "changed": True}], "added": []}
    for cid in ('c01', 'c02'):
        json.dump({'content': json.dumps(s1, ensure_ascii=False), 'parsed': s1}, open(os.path.join(tmp, 'S1', cid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump({'content': json.dumps(s2, ensure_ascii=False), 'parsed': s2}, open(os.path.join(tmp, 'S2', cid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    r2 = subprocess.run([sys.executable, os.path.join(HERE, 'mech43b.py'), 'step2', INPUTS, mp, os.path.join(tmp, 'S1'), os.path.join(tmp, 'J2')], capture_output=True, text=True, encoding='utf-8')
    eq('step2 rc', r2.returncode, 0)
    r3 = subprocess.run([sys.executable, os.path.join(HERE, 'mech43b.py'), 'collect', mp, os.path.join(tmp, 'S1'), os.path.join(tmp, 'S2'), os.path.join(tmp, 'pred.json')],
                        capture_output=True, text=True, encoding='utf-8')
    eq('collect rc', r3.returncode, 0)
    if not r3.returncode:
        pr = json.load(open(os.path.join(tmp, 'pred.json'), encoding='utf-8'))
        eq('collect result', (sorted(pr), pr['c01']['predictions'][0]['verdict']), (['c01', 'c02'], '成立'))
    for r in (r1, r2, r3):
        if r.returncode:
            print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
