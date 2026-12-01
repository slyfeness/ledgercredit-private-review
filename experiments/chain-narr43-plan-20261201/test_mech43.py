# -*- coding: utf-8 -*-
"""Offline tests for mech43.py (no model calls).
usage: python test_mech43.py <nogold_inputs_dir> <v42_raw_narr_dir> <v2_raw_narr_dir> <needs_dir>"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import mech43

INPUTS, V42, V2, NEEDS = sys.argv[1:5]
P = mech43.load_prompts()
T10 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_10.md'), encoding='utf-8').read())
N10 = json.load(open(os.path.join(NEEDS, 'new20c_10.json'), encoding='utf-8'))['parsed']
p42 = json.load(open(os.path.join(V42, 'pass1', 'new20c_10.json'), encoding='utf-8'))['parsed']
p2 = json.load(open(os.path.join(V2, 'pass1', 'new20c_10.json'), encoding='utf-8'))['parsed']
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


a = mech43.render_neutral('v4x', T10, p42, N10)
b = mech43.render_neutral('v2', T10, p2, N10)
for name, t in (('v4x', a), ('v2', b)):
    eq(f'{name} has every row', all(f'第 {k} 行' in t for k in range(1, len(T10['stages']) + 1)), True)
    eq(f'{name} has no version name', re.search(r'v4|v2|narr|版本', t) is None, True)
    eq(f'{name} program query line', t.count('- 实际查询（程序）：'), len(T10['stages']))
    eq(f'{name} no gold', '标准答案' in t, False)
eq('v2 plan moved to next row', '（上一段思考的打算：' in b.split('第 2 行')[1].split('第 3 行')[0], True)

S1 = {"instances": [
    {"id": "c1", "type": "O", "row": 12, "need": "E", "basis": "x", "status": "待回查", "lookups": ["T12", "第12次返回:1932"]},
    {"id": "c2", "type": "N3", "row": 6, "need": "A", "basis": "x", "status": "成立", "lookups": []},
    {"id": "c3", "type": "D1", "row": 3, "need": "A", "basis": "x", "status": "待回查", "lookups": ["T99", "第3次返回:nope", "乱写"]}]}
msgs, looks = mech43.step2_messages(P, a, json.dumps(S1, ensure_ascii=False), S1, T10)
eq('lookups parsed', looks, ['T12', '第12次返回:1932', 'T99', '第3次返回:nope', '乱写'])
w = msgs[-1]['content']
eq('segment window cut from raw', 'I found it!' in w, True)
eq('doc window present', '【第12次返回 · 文档 1932' in w, True)
eq('bad lookups explained', ('不存在这一段思考' in w, '没有这篇文档' in w, '格式不对' in w), (True, True, True))
eq('conversation shape', [m['role'] for m in msgs], ['system', 'user', 'assistant', 'user'])

S2 = {"final": [{"id": "c1", "verdict": "不成立", "changed": True, "note": "T15 用上了"}, {"id": "c2", "verdict": "成立", "changed": False}],
      "added": [{"type": "N2", "row": 7, "need": "A", "basis": "T7 重复 T6", "verdict": "成立"}]}
col = mech43.collect_one(S1, S2)
eq('predictions', [(p['type'], p['row'], p['verdict'], p['source']) for p in col['predictions']],
   [('O', 12, '不成立', 'step1'), ('N3', 6, '成立', 'step1'), ('D1', 3, '未给结论', 'step1'), ('N2', 7, '成立', 'added')])
eq('chain only', [(p['type'], p['row']) for p in col['chain_only']], [('N3', 6)])

with tempfile.TemporaryDirectory() as tmp:
    man = [{"chain_id": "c01", "kind": "v4x", "tid": "new20c_10", "parsed": os.path.join(V42, 'pass1', 'new20c_10.json'), "needs": os.path.join(NEEDS, 'new20c_10.json')},
           {"chain_id": "c02", "kind": "v2", "tid": "new20c_10", "parsed": os.path.join(V2, 'pass1', 'new20c_10.json'), "needs": os.path.join(NEEDS, 'new20c_10.json')}]
    mp = os.path.join(tmp, 'manifest.json')
    json.dump(man, open(mp, 'w', encoding='utf-8'))
    r1 = subprocess.run([sys.executable, os.path.join(HERE, 'mech43.py'), 'render', INPUTS, mp, os.path.join(tmp, 'J1')], capture_output=True, text=True, encoding='utf-8')
    eq('render rc', r1.returncode, 0)
    os.makedirs(os.path.join(tmp, 'S1')); os.makedirs(os.path.join(tmp, 'S2'))
    for cid in ('c01', 'c02'):
        json.dump({'content': json.dumps(S1, ensure_ascii=False), 'parsed': S1}, open(os.path.join(tmp, 'S1', cid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump({'content': json.dumps(S2, ensure_ascii=False), 'parsed': S2}, open(os.path.join(tmp, 'S2', cid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    r2 = subprocess.run([sys.executable, os.path.join(HERE, 'mech43.py'), 'step2', INPUTS, mp, os.path.join(tmp, 'S1'), os.path.join(tmp, 'J2')], capture_output=True, text=True, encoding='utf-8')
    eq('step2 rc', r2.returncode, 0)
    r3 = subprocess.run([sys.executable, os.path.join(HERE, 'mech43.py'), 'collect', mp, os.path.join(tmp, 'S1'), os.path.join(tmp, 'S2'), os.path.join(tmp, 'pred.json')],
                        capture_output=True, text=True, encoding='utf-8')
    eq('collect rc', r3.returncode, 0)
    if not r3.returncode:
        pr = json.load(open(os.path.join(tmp, 'pred.json'), encoding='utf-8'))
        eq('collect chains', sorted(pr), ['c01', 'c02'])
    for r in (r1, r2, r3):
        if r.returncode:
            print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
