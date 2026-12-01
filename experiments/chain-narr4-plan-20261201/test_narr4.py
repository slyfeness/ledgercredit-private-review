# -*- coding: utf-8 -*-
"""Offline tests for narr4.py (no model calls).
usage: python test_narr4.py <nogold_inputs_dir> <v3_needs_dir>"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'TRIAL_OFFLINE'))
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr4
import make_expected_05 as ex

INPUTS, NEEDS_DIR = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V4.json'), encoding='utf-8'))
T05 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
N05 = json.load(open(os.path.join(NEEDS_DIR, 'new20c_05.json'), encoding='utf-8'))['parsed']
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


m = narr4.narr_messages(P, T05, N05)
eq('system is the frozen prompt', m[0]['content'] == P['system'], True)
eq('user has call count', '完整轨迹（共 4 次调用）' in m[1]['content'], True)
eq('user has reading-range lines', m[1]['content'].count('理由看上面的 T'), 4)
eq('no gold line', any(l.startswith('标准答案') for l in m[1]['content'].splitlines()), False)

c = narr4.check(T05, N05, ex.R05)
eq('expected chain clean', c['problems'], [])
eq('why quotes all from T(k-1)', (c['why_quotes'], c['why_here']), (4, 4))

eq('got: unextracted docs are 未提取', narr4.render_got(T05, T05['stages'][1], narr4.row_of(ex.R05, 2)).endswith('；其余 9 篇未提取'), True)
eq('got: no 无关 wording anywhere', any('无关' in narr4.render_got(T05, st, narr4.row_of(ex.R05, st['n'])) for st in T05['stages']), False)
eq('got: old doc not double-labelled', narr4.render_got(T05, T05['stages'][3], narr4.row_of(ex.R05, 4)).count('旧文档'), 1)
eq('split_read tags', [n for n, _ in narr4.split_read('【A/B】x。【C】y')], [['A', 'B'], ['C']])

R = copy.deepcopy(ex.R05)
R['steps'][2]['why'] += '承接 T0 的分步计划：「Let me start by searching for information about the Universal Declaration of Human Rights adoption.」'  # earlier segment: allowed
R['steps'][0]['why'] = '「Based on the information, the reactor\'s name is "Zoé".」'          # from T4: future
R['steps'][1]['targets'].append({'need': 'C', 'target': '核反应堆 Zoé 的测试地点'})             # late info
R['steps'][2]['read'] += '【Q】z'                                                               # bad tag
R['steps'][3]['read'] += '「This sentence is not in T4.」'
c = narr4.check(T05, N05, R)
eq('why from earlier segment counted, not an error', c['why_earlier'], 1)
eq('why from a later segment is flagged', c['why_future'], 1)
eq('target late info', c['target_late_info'], 1)
eq('bad read tag', c['read_tag_bad'], 1)
eq('read quote missing', c['read_missing'], 1)

led, diag = narr4.build_ledger(T05, N05, ex.R05)
eq('A searched only at call 1', [s['call'] for s in led['A']['searches']], [1])
eq('A understanding from tagged clauses at calls 1-3', [u['call'] for u in led['A']['understanding']], [1, 2, 3])
eq('no diagnostics on clean chain', diag, [])
led2, diag2 = narr4.build_ledger(T05, N05, R)
eq('clause with missing quote goes to diagnostics', [d['kind'] for d in diag2], ['read'])

with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'RAW')
    os.makedirs(os.path.join(raw, 'needs')); os.makedirs(os.path.join(raw, 'narr', 'pass1'))
    json.dump({'parsed': N05}, open(os.path.join(raw, 'needs', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'parsed': ex.R05}, open(os.path.join(raw, 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr4.py'), INPUTS, raw, out, 'new20c_05'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in
                          ('NARR4_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_05.md')), True)
    if r.returncode:
        print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
