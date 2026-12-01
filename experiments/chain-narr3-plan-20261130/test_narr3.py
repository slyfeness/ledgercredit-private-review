# -*- coding: utf-8 -*-
"""Offline tests for narr3.py (no model calls).
usage: python test_narr3.py <nogold_inputs_dir>
Uses the hand-written trial fixtures in TRIAL_OFFLINE (format / provenance / ledger only)."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'TRIAL_OFFLINE'))
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr3
import make_trial_fixtures as fx

INPUTS = sys.argv[1]
P_NEEDS = json.load(open(os.path.join(HERE, 'PROMPT_NEEDS_V1.json'), encoding='utf-8'))
P_NARR = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V3.json'), encoding='utf-8'))
T = {t: sc.parse_traj(open(os.path.join(INPUTS, t + '.md'), encoding='utf-8').read()) for t in ('new20c_03', 'new20c_05', 'new20c_14')}
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


# input rendering and messages
txt = narr3.render_input(T['new20c_03'])
eq('03 parallel queries listed (5+4+5+4+2)', txt.count('实际查询 '), 20)
eq('segments T0..Tn', sorted(narr3.segments(T['new20c_14'])), ['T0', 'T1', 'T2', 'T3', 'T4'])
m = narr3.narr_messages(P_NARR, T['new20c_14'], fx.N14)
eq('narr user has call count', '共 4 次调用' in m[1]['content'], True)
eq('no gold line', any(l.startswith('标准答案') for l in m[1]['content'].splitlines()), False)
eq('needs text in user', 'A：Sir Carol Reed 被封爵的年份' in m[1]['content'], True)
eq('needs messages', '## 题目' in narr3.needs_messages(P_NEEDS, T['new20c_14']['question'])[1]['content'], True)

# needs check
eq('needs 14 valid', narr3.check_needs(T['new20c_14']['question'], fx.N14)['valid'], True)
bad = copy.deepcopy(fx.N14); bad['needs'][0]['question_words'] = 'not in the question at all'
eq('needs words not verbatim flagged', narr3.check_needs(T['new20c_14']['question'], bad)['question_words_ok'], 1)

# checks on clean fixtures
c5, c14 = narr3.check(T['new20c_05'], fx.N05, fx.R05), narr3.check(T['new20c_14'], fx.N14, fx.R14)
eq('05 clean', c5['problems'], [])
eq('14 clean', c14['problems'], [])
eq('05 facts all ok', (c5['facts'], c5['facts_ok']), (3, 3))
eq('14 judgments ok', (c14['judgments'], c14['judgments_ok']), (6, 6))

# injected faults are caught
R = copy.deepcopy(fx.R14)
R['steps'][0]['why'] = '「The search result shows that Carol Reed was knighted in 1952.」'  # row 1 why must come from T0; this sentence is in T1
R['steps'][2]['facts'].append({'doc': 'wiki25:482859', 'quote': 'Karas played a 40-string zither in the film.', 'needs': ['B']})
R['steps'][1]['facts'].append({'doc': 'wiki25:482859', 'quote': 'A concert zither may have from 29 to 38 strings, with 34 or 35 being most typical.', 'needs': ['B']})
R['steps'][3]['judgments'].append({'need': 'B', 'status': '确定 35', 'quote': 'Based on the search result, 35 is the most typical number.'})
R['steps'][3]['gaps'].append({'need': 'Z', 'target': 'x'})
R['steps'][0]['facts'].append({'doc': '', 'quote': '', 'needs': []})
R['steps'][3]['read'] += '；「思考未说明理由」'
c = narr3.check(T['new20c_14'], fx.N14, R)
eq('why from wrong segment', c['why_quotes_ok'], c['why_quotes'] - 1)
eq('fact missing', c['facts_missing'], 1)
eq('fact leak', c['facts_leak'], 1)
eq('bad status', c['judgment_status_bad'], 1)
eq('bad gap need', c['gap_need_bad'], 1)
eq('empty placeholder fact', c['facts_bad'], 1)
eq('program phrase quoted', c['program_phrase_quoted'], 1)
R2 = copy.deepcopy(fx.R14); R2['steps'] = R2['steps'][:3]
eq('coverage fails when a call is missing', narr3.check(T['new20c_14'], fx.N14, R2)['coverage_ok'], False)

# ledger
led = narr3.build_ledger(T['new20c_05'], fx.N05, fx.R05)
eq('05 ledger needs', sorted(led), ['A', 'B', 'C'])
eq('A judgments from calls 1-3 although only call 1 searched A', [j['call'] for j in led['A']['judgments']], [1, 2, 3])
eq('A searches only call 1', [s['call'] for s in led['A']['searches']], [1])
ev = [e for e in led['A']['evidence'] if e['doc'].endswith('@0')][0]
eq('snippet text first seen in call 2 under the full doc', (ev['text_first_call'], ev['text_first_doc']), (2, 'wiki25:8177115'))
eq('one evidence record shared by A/B/C', led['A']['evidence'][0] is led['C']['evidence'][0], True)
eq('latest judgment', led['C']['latest']['status'], '已认定 Zoé')


# r2 rules: uncertain-need values are legal everywhere; folding never merges a change
R3 = copy.deepcopy(fx.R14)
R3['steps'][0]['facts'][0]['needs'] = ['暂无法对应']
R3['steps'][0]['judgments'][0]['need'] = '暂无法对应'
R3['steps'][0]['gaps'][0]['need'] = '暂无法对应'
c3 = narr3.check(T['new20c_14'], fx.N14, R3)
eq('暂无法对应 legal in facts/judgments/gaps', (c3['facts_bad_needs'], c3['judgment_need_bad'], c3['gap_need_bad']), (0, 0, 0))
js = [{'call': 1, 'seg': 'T1', 'status': '已认定 X', 'quote': 'a'}, {'call': 2, 'seg': 'T2', 'status': '存疑 X', 'quote': 'b'},
      {'call': 3, 'seg': 'T3', 'status': '已认定 X', 'quote': 'c'}, {'call': 4, 'seg': 'T4', 'status': '已认定 X', 'quote': 'd'}]
eq('fold keeps change', [[j['call'] for j in g] for g in narr3.fold_judgments(js)], [[1], [2], [3, 4]])
eq('needs 05 full-sentence question words verbatim', narr3.check_needs(T['new20c_05']['question'], fx.N05)['question_words_ok'], 3)

# CLI
with tempfile.TemporaryDirectory() as tmp:
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr3.py'), INPUTS, os.path.join(HERE, 'TRIAL_OFFLINE', 'RAW'), out,
                        'new20c_05,new20c_14'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in (
        'NARR3_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_14.md', 'LEDGERS/pass1/new20c_14.json',
        'RETURNS_INDEX/new20c_05.json')), True)
    if r.returncode:
        print(r.stderr[-2000:])
    else:
        tot = json.load(open(os.path.join(out, 'NARR3_CHECKS.json'), encoding='utf-8'))['per_pass_totals']
        eq('cli needs valid', tot['needs']['valid'], 2)

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
