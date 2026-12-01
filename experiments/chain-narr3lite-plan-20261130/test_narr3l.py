# -*- coding: utf-8 -*-
"""Offline tests for narr3l.py (no model calls).
usage: python test_narr3l.py <nogold_inputs_dir> <v3_needs_dir>
Uses the hand-written expected chain for new20c_05 (format / provenance / ledger only)."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'TRIAL_OFFLINE'))
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr3l
import make_expected_05 as ex

INPUTS, NEEDS_DIR = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V3L.json'), encoding='utf-8'))
T05 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
T13 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_13.md'), encoding='utf-8').read())
N05 = json.load(open(os.path.join(NEEDS_DIR, 'new20c_05.json'), encoding='utf-8'))['parsed']
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


# input and messages
txt = narr3l.render_input(T05)
eq('reading-range line per call', txt.count('理由看上面的 T'), 4)
eq('call 3 line', '（第 3 行：理由看上面的 T2；得到看本次返回；理解看下面的 T3）' in txt, True)
m = narr3l.narr_messages(P, T05, N05)
eq('user call count', '共 4 次调用' in m[1]['content'], True)
eq('no gold line', any(l.startswith('标准答案') for l in m[1]['content'].splitlines()), False)
eq('13 has 19 range lines', narr3l.render_input(T13).count('理由看上面的 T'), 19)

# clean expected chain
c = narr3l.check(T05, N05, ex.R05)
eq('expected chain clean', c['problems'], [])
eq('coverage', c['coverage_ok'], True)

# rendering
eq('got row 2', narr3l.render_got(T05, T05['stages'][1], narr3l.row_of(ex.R05, 2)).endswith('；其余 9 篇无关'), True)
eq('got row 3 opened page is new', narr3l.render_got(T05, T05['stages'][2], narr3l.row_of(ex.R05, 3)).startswith('文档 wiki25:8177115@0'), True)
eq('got row 4 old doc', narr3l.render_got(T05, T05['stages'][3], narr3l.row_of(ex.R05, 4)).startswith('第 2 次调用的旧文档'), True)
eq('got row 1 no return', narr3l.render_got(T05, T05['stages'][0], narr3l.row_of(ex.R05, 1)), '无返回')

# injected faults
R = copy.deepcopy(ex.R05)
R['steps'][0]['why'] = '「So the city is Paris, the year is 1948, and the reactor is "Zoé".」'           # from T2, not T0
R['steps'][1]['targets'].append({'need': 'C', 'target': '核反应堆 Zoé 的测试地点'})                       # Zoé first appears in return 2
R['steps'][1]['evidence'].append({'doc': 'wiki25:8177115', 'note': 'x', 'quote': 'Zoé was tested in 1950 in Lyon.', 'needs': ['C'], 'discussed': True})
R['steps'][2]['understanding'].append({'text': 'y', 'quote': 'This sentence is not in T3 at all.', 'needs': ['Q']})
R['steps'][3]['targets'].append({'need': 'Z', 'target': 'z'})
c = narr3l.check(T05, N05, R)
eq('why wrong segment', (c['why_quotes'], c['why_quotes_ok']), (4, 3))
eq('target late info', c['target_late_info'], 1)
eq('evidence missing', c['ev_missing'], 1)
eq('understanding quote missing', (c['und_quotes'], c['und_quotes_ok']), (5, 4))
eq('understanding bad need', c['und_need_bad'], 1)
eq('target bad need', c['target_need_bad'], 1)
R2 = copy.deepcopy(ex.R05); R2['steps'] = R2['steps'][:3]
eq('coverage fails', narr3l.check(T05, N05, R2)['coverage_ok'], False)

# ledger: cross-need content reaches A/B; failed entries go to diagnostics only
led, diag = narr3l.build_ledger(T05, N05, ex.R05)
eq('A searched only at call 1', [s['call'] for s in led['A']['searches']], [1])
eq('A understanding at calls 1-3', [u['call'] for u in led['A']['understanding']], [1, 2, 3])
eq('A evidence from calls 2 and 3', sorted(c for e in led['A']['evidence'] for c in e['cited_in_calls']), [2, 3])
eq('no diagnostics on clean chain', diag, [])
led2, diag2 = narr3l.build_ledger(T05, N05, R)
eq('bad evidence kept out of ledger', all('Lyon' not in e['quote'] for e in led2['C']['evidence']), True)
eq('diagnostics collect failures', sorted(d['kind'] for d in diag2), ['evidence', 'understanding'])

# CLI
with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'RAW')
    os.makedirs(os.path.join(raw, 'needs')); os.makedirs(os.path.join(raw, 'narr', 'pass1'))
    json.dump({'parsed': N05}, open(os.path.join(raw, 'needs', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'parsed': ex.R05}, open(os.path.join(raw, 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr3l.py'), INPUTS, raw, out, 'new20c_05'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in
                          ('NARR3L_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_05.md', 'LEDGERS/pass1/new20c_05.json')), True)
    if r.returncode:
        print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
