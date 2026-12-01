# -*- coding: utf-8 -*-
"""Offline tests for narr4s.py. usage: python test_narr4s.py <nogold_inputs_dir>"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr4, narr4s

INPUTS = sys.argv[1]
P = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V4_SELF_NEEDS.json'), encoding='utf-8'))
T = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


NEEDS = {"final": "同年在宣言通过城市测试的第一座核反应堆的名称",
         "needs": [{"id": "A", "text": "宣言通过的城市", "question_words": "the city where the Universal Declaration of Human Rights was adopted"},
                   {"id": "B", "text": "宣言通过的年份", "question_words": "in the same year"},
                   {"id": "C", "text": "该城市同年测试的第一座核反应堆", "question_words": "the first nuclear reactor tested in the city"}]}
K1 = "I know the Universal Declaration of Human Rights was adopted in Paris, France, in 1948."
PARSED = {"question_needs": NEEDS, "steps": [
    {"call": 1, "why": "先查宣言。「Let me start by searching for information about the Universal Declaration of Human Rights adoption.」",
     "targets": [{"need": "A/B", "target": "宣言通过的城市和年份"}], "evidence": [],
     "read": f"搜索没有返回，agent 自述已知：「{K1}」"},
    {"call": 2, "why": "x", "targets": [{"need": "C", "target": "1948 年巴黎测试的反应堆"}], "evidence": [], "read": "【C】y"},
    {"call": 3, "why": "x", "targets": [{"need": "C", "target": "z"}], "evidence": [], "read": "【C】y"},
    {"call": 4, "why": "x", "targets": [{"need": "C", "target": "z"}], "evidence": [], "read": "【C】y"}], "ending": "e"}

m = narr4s.messages(P, T)
eq('no needs text block in user', '信息需求：' in m[1]['content'], False)
eq('system asks for question_needs', 'question_needs' in m[0]['content'], True)
eq('needs_of', narr4s.needs_of(PARSED)['needs'][0]['id'], 'A')
raw = narr4.check(T, NEEDS, PARSED)
eq('raw: packed id flagged', raw['target_need_bad'], 1)
norm, fx = narr4s.normalize(PARSED)
eq('fixes', fx, {'split_targets': 1, 'tagged_reads': 1})
eq('split into two targets', [t['need'] for t in norm['steps'][0]['targets']], ['A', 'B'])
eq('untagged read gets row tags', norm['steps'][0]['read'].startswith('【A/B】'), True)
eq('normalized: no bad ids', narr4.check(T, NEEDS, norm)['target_need_bad'], 0)
eq('raw input untouched', PARSED['steps'][0]['targets'][0]['need'], 'A/B')
led, _ = narr4.build_ledger(T, NEEDS, norm)
eq('ledger A gets the untagged clause', [u['call'] for u in led['A']['understanding']], [1])

# v2 arm: frozen v2 prompt and message builder
import narr2
P2 = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V2.json'), encoding='utf-8'))
m2 = narr2.narr_messages(P2, open(os.path.join(INPUTS, 'new20c_05.md'), encoding='utf-8').read())
eq('v2 user has step count', '共 4 步' in m2[1]['content'], True)
eq('v2 input has no gold line', any(l.startswith('标准答案') for l in m2[1]['content'].splitlines()), False)

with tempfile.TemporaryDirectory() as tmp:
    raw_dir = os.path.join(tmp, 'RAW')
    os.makedirs(os.path.join(raw_dir, 'narr', 'pass1'))
    json.dump({'parsed': PARSED}, open(os.path.join(raw_dir, 'narr', 'pass1', 'new20c_05.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    out = os.path.join(tmp, 'OUT')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr4s.py'), INPUTS, raw_dir, out, 'new20c_05'], capture_output=True, text=True, encoding='utf-8')
    eq('cli rc', r.returncode, 0)
    eq('cli outputs', all(os.path.exists(os.path.join(out, p)) for p in ('NARR4S_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_05.md', 'LEDGERS/pass1/new20c_05.md')), True)
    if r.returncode:
        print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
