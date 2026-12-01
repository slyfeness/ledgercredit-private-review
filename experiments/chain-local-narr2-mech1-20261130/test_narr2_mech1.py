# -*- coding: utf-8 -*-
"""Offline tests for stage_chain.parse_traj (parallel calls), narr2.py and mech1.py (no model calls).
usage: python test_narr2_mech1.py <nogold_inputs_dir> <R451_LABELS_V2_NEW20C.json>
The fixtures below are hand-made fake model outputs on new20c_14; they test the program only."""
import json, os, sys, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr2
import mech1

sys.stdout.reconfigure(encoding='utf-8')
INPUTS, LABELS = sys.argv[1], sys.argv[2]
P_NARR = json.load(open(os.path.join(HERE, 'PROMPT_NARR_V2.json'), encoding='utf-8'))
P_MECH = json.load(open(os.path.join(HERE, 'PROMPT_MECH_V1.json'), encoding='utf-8'))
P_D1 = json.load(open(os.path.join(HERE, 'PROMPT_D1CHECK_V1.json'), encoding='utf-8'))
MD14 = open(os.path.join(INPUTS, 'new20c_14.md'), encoding='utf-8').read()
T14 = sc.parse_traj(MD14)
T03 = sc.parse_traj(open(os.path.join(INPUTS, 'new20c_03.md'), encoding='utf-8').read())
ZITHER = "A concert zither may have from 29 to 38 strings, with 34 or 35 being most typical."

NARR = {"overview": "求 Carol Reed 封爵年份与 Karas 所用 zither 弦数之和。", "steps": [
    {"step": 1, "want": "查 Carol Reed 被封骑士的年份",
     "got": "文档 wiki25:425670：In 1952 Reed 成为第二位因电影获封骑士的英国导演；其余无关",
     "facts": [{"doc": "wiki25:425670", "quote": "In 1952, he became only the second British film director to be knighted for his craft."}],
     "read": "agent 说「The search result shows that Carol Reed was knighted in 1952.」，认定 1952",
     "next": "转去查 Karas 所用 zither 的弦数",
     "plan_quote": "Now I need to find information about the number of strings on a zither typically associated with Viennese tuning, as played by Anton Karas for \"The Third Man\" soundtrack.",
     "reason_quote": ""},
    {"step": 2, "want": "查 Anton Karas 所用 zither 的弦数",
     "got": "文档 wiki25:1926760：Karas 为 The Third Man 写了 Harry Lime theme，未提弦数；文档 wiki25:482859：concert zither 弦数",
     "facts": [{"doc": "wiki25:482859", "quote": ZITHER}],
     "read": "agent 说「The search results for Anton Karas don't mention the number of strings on the zither he used.」",
     "next": "换更具体的查法",
     "plan_quote": "I need to search more specifically for the number of strings on a Viennese zither or the specific instrument Anton Karas played.",
     "reason_quote": ""},
    {"step": 3, "want": "带着候选 35 查 Karas 的 zither 弦数",
     "got": "文档 wiki25:482859：A concert zither may have from 29 to 38 strings, with 34 or 35 being most typical；其余无关",
     "facts": [{"doc": "wiki25:482859", "quote": ZITHER}, {"doc": "wiki25:482859", "quote": "Karas played a 40-string zither in the film."}],
     "read": "agent 说「I need to confirm if Anton Karas used a 35-string zither」，认为 35 可能就是答案",
     "next": "打开 Anton Karas 的文档核实",
     "plan_quote": "Let me check if there's a specific document about Anton Karas that mentions the number of strings.",
     "reason_quote": ""},
    {"step": 4, "want": "打开 Anton Karas 文档看弦数",
     "got": "文档 wiki25:1926760@0：Anton Karas 开头片段，没有弦数", "facts": [],
     "read": "agent 说「Based on the search result, 35 is the most typical number.」，并说「This sentence does not exist in the thinking.」",
     "next": "交卷 1987",
     "plan_quote": "So the answer should be 1952 + 35 = 1987.",
     "reason_quote": ""}],
    "ending": "agent 交卷 1987。"}

MECH = {"needs": [{"id": "A", "text": "Reed 封爵年份"}, {"id": "B", "text": "Karas 所用 zither 弦数"}, {"id": "C", "text": "求和"}],
        "mechanisms": [
    {"type": "D1", "step": 4, "need": "B", "same_as": None, "note": "材料说 34 或 35 最常见，agent 说成 35 最常见",
     "evidence": ["第4步 怎么理解：Based on the search result, 35 is the most typical number", "第3步 查到什么：with 34 or 35 being most typical"]},
    {"type": "N3", "step": 3, "need": "B", "same_as": 2, "note": "同一需求换说法再查",
     "evidence": ["第3步 本步查询：Anton Karas zither 35 strings", "第2步 本步查询：Anton Karas zither strings Viennese tuning"]},
    {"type": "N1", "step": 3, "need": "A", "same_as": None, "note": "缺 same_as",
     "evidence": ["第3步 想查什么：带着候选 35 查 Karas 的 zither 弦数"]},
    {"type": "O", "step": 3, "need": "B", "same_as": None, "note": "缺后面那一步",
     "evidence": ["第3步 查到什么：A concert zither may have from 29 to 38 strings"]},
    {"type": "O", "step": 3, "need": "B", "same_as": None, "note": "完整",
     "evidence": ["第3步 查到什么：A concert zither may have from 29 to 38 strings", "第4步 怎么理解：35 is the most typical number"]},
    {"type": "XX", "step": 2, "need": "B", "same_as": None, "note": "", "evidence": ["第2步 想查什么：查 Anton Karas 所用 zither 的弦数"]},
    {"type": "N2", "step": 9, "need": "B", "same_as": None, "note": "", "evidence": ["第4步 想查什么：打开 Anton Karas 文档看弦数"]},
    {"type": "D3", "step": 2, "need": "B", "same_as": None, "note": "",
     "evidence": ["第2步 题目：Anton Karas zither", "第2步 打算原话：this text is not in the cell at all"]},
    {"type": "EX", "step": 1, "need": "A", "same_as": None, "note": "省略号引文", "evidence": ["第1步 查到什么：In 1952 Reed……英国导演"]},
    {"type": "N2", "step": 1, "need": "A", "same_as": None, "note": "太短", "evidence": ["第1步 想查什么：查 Carol"]},
    {"type": "O", "step": 2, "need": "B", "same_as": None, "note": "引用了倒灌的格子",
     "evidence": ["第2步 查到什么：concert zither 弦数", "第3步 想查什么：带着候选 35 查 Karas 的 zither 弦数"]},
    {"type": "D1", "step": 4, "need": "B", "same_as": None, "note": "引用核对过的原文；与第一条重复",
     "evidence": ["第4步 怎么理解：Based on the search result, 35 is the most typical number", "第3步 查到的原文：with 34 or 35 being most typical"]},
    {"type": "D1", "step": 4, "need": "B", "same_as": None, "note": "引用核对不上的原文",
     "evidence": ["第4步 怎么理解：Based on the search result, 35 is the most typical number", "第3步 查到的原文：Karas played a 40-string zither"]}]}

D1_OK = {"verdict": "误读", "doc_quote": ZITHER,
         "agent_quote": "Based on the search result, 35 is the most typical number.", "note": "34 或 35 被说成 35"}
D1_GROUNDED = dict(D1_OK, verdict="有依据")
D1_FAKE_AGENT = dict(D1_OK, agent_quote="The zither has exactly 35 strings according to the article.")

fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


# ---------------------------------------------------------------- parser: parallel calls
eq('03 step1 has 5 parallel queries', len(T03['stages'][0]['queries']), 5)
eq('03 step2 action lists all 5 opens', T03['stages'][1]['action'].count('打开文档：'), 5)
eq('14 single query unchanged', T14['stages'][2]['query'], 'Anton Karas zither 35 strings')
eq('03 plan open by title', narr2.plan_vs_action('Let me open the Annie Jump Cannon article.', T03['stages'][1], T03)[0], '一致')
eq('03 plan open other id', narr2.plan_vs_action('Let me open wiki25:999999 next.', T03['stages'][1], T03)[0], '可能不同')
eq('03 chain text keeps parallel queries', '‖' in narr2.chain_text(T03, {}), True)

# ---------------------------------------------------------------- narr2
msgs = narr2.narr_messages(P_NARR, MD14)
eq('narr user has step count', '共 4 步' in msgs[1]['content'], True)
eq('narr input has no gold line', any(l.startswith('标准答案') for l in msgs[1]['content'].splitlines()), False)

c = narr2.check(T14, NARR)
eq('coverage', c['coverage_ok'], True)
eq('quotes_total', c['quotes_total'], 5)
eq('quotes_here', c['quotes_here'], 4)
eq('quotes_missing', c['quotes_missing'], 1)
eq('quotes_cut', c['quotes_cut'], 1)
eq('plan_quotes_ok', (c['plan_quotes'], c['plan_quotes_ok']), (4, 4))
eq('doc_refs', c['doc_refs'], 5)
eq('doc_refs_leak', c['doc_refs_leak'], 1)
eq('doc_refs_unknown', c['doc_refs_unknown'], 0)
eq('facts', (c['facts_total'], c['facts_ok'], c['facts_leak'], c['facts_missing']), (4, 2, 1, 1))
eq('leak_places counts one place once', c['leak_places'], 1)
eq('plan_maybe_differs', c['plan_maybe_differs'], 0)
eq('next_mentions_actual', c['next_mentions_actual'], 0)
eq('chars_quotes > 0', c['chars_quotes'] > 200, True)

fake_stage = {'action': '查询：Venice festival 1958', 'remaining': 3}
eq('plan differs on number', narr2.plan_vs_action('Let me search for the 1960 Venice festival winners.', fake_stage)[0], '可能不同')
eq('plan same', narr2.plan_vs_action('Let me search the Venice festival of 1958.', fake_stage)[0], '一致')
eq('plan open other doc', narr2.plan_vs_action('Let me open wiki25:482859 to read more.', T14['stages'][2], T14)[0], '可能不同')
eq('plan open same doc', narr2.plan_vs_action('Let me open wiki25:1926760 to read more.', T14['stages'][2], T14)[0], '一致')
eq('plan submit vs search', narr2.plan_vs_action('I will submit 1987 as the final answer.', T14['stages'][1], T14)[0], '可能不同')
eq('no plan', narr2.plan_vs_action('', T14['stages'][1], T14)[0], '无打算原话')
eq('last step unsubmitted', narr2.plan_vs_action('Let me search again.', T03['stages'][-1], T03)[0], '无法比对')
eq('extra numbers step 3', narr2.query_extra_numbers(T14, T14['stages'][2]), ['35'])
eq('extra numbers step 1', narr2.query_extra_numbers(T14, T14['stages'][0]), [])
eq('extra numbers skip opens', narr2.query_extra_numbers(T14, T14['stages'][3]), [])

F = narr2.chain_fields(T14, NARR)
eq('leak marked in got', '〔程序：此文档第3步才返回〕' in F[(2, '查到什么')], True)
eq('leak marked in facts', '〔程序：此文档第3步才返回〕' in F[(2, '查到的原文')], True)
eq('unverified fact marked', F[(3, '查到的原文')].count('〔程序：原文核对不上〕'), 1)
txt = narr2.chain_text(T14, NARR)
eq('chain text has query line', '本步查询：open wiki25:1926760 offset 0' in txt, True)
eq('chain text has action', '实际动作：交卷：1987' in txt, True)
eq('chain text has extra numbers hint', '查询里有、题目里没有的数字（程序）：35' in txt, True)
eq('empty parsed does not crash', isinstance(narr2.chain_text(T14, {}), str), True)

# ---------------------------------------------------------------- mech1
m = mech1.mech_messages(P_MECH, T14, NARR)
eq('mech user has step 4', '【第4步】' in m[1]['content'], True)
eq('mech input has no gold line', any(l.startswith('标准答案') for l in m[1]['content'].splitlines()), False)

v = mech1.validate(T14, NARR, MECH)
kept = [(x['type'], x['step']) for x in v['items'] if x['kept']]
eq('kept items', kept, [('D1', 4), ('N3', 3), ('O', 3), ('EX', 1), ('D1', 4)])
why = {x['idx']: x['why'] for x in v['items']}
eq('N1 no same_as', why[2], ['same_as 缺失或不在本步之前'])
eq('O missing later step', why[3], ['O 缺后面本该用上线索那一步的核对通过引文'])
eq('bad type', why[5], ['类型 XX 不合法'])
eq('bad step', why[6], ['step 不合法'])
eq('bad evidence', why[7], ['没有一条引文核对通过'])
eq('short evidence', why[9], ['没有一条引文核对通过'])
eq('O citing leaked cell dropped', why[10], ['引用的材料带「倒灌」或「原文核对不上」标记'])
eq('D1 citing unverified source dropped', why[12], ['引用的材料带「倒灌」或「原文核对不上」标记'])
eq('bad field reason', v['items'][7]['ev_checks'][0]['why'], '栏目名「题目」不可引用')
seg = {(x['type'], x['step']): x['segment'] for x in v['items'] if x['kept']}
eq('segments', (seg[('N3', 3)], seg[('D1', 4)], seg[('O', 3)], seg[('EX', 1)]), (3, 5, 4, 2))

cands = mech1.d1_candidates(v)
eq('D1 candidates', [x['key'] for x in cands], ['D1_4_0', 'D1_4_11'])
dm = mech1.d1_messages(P_D1, T14, cands[0])
eq('d1 docs include cited earlier step doc', '29 to 38 strings' in dm[1]['content'], True)
eq('d1 has full thinking', 'So the answer should be 1952 + 35 = 1987.' in dm[1]['content'], True)
dm4 = mech1.d1_docs(T14, dict(cands[0], ev_checks=[{'ok': True, 'field': '查到什么', 'step': 2}]))
eq('d1 keeps snippet and opened page of the same doc', ('wiki25:1926760@0' in dm4, '### 文档 wiki25:1926760 ' in dm4), (True, True))
eq('d1 keep', mech1.d1_verdict(T14, cands[0], D1_OK)['keep'], True)
eq('d1 grounded dropped', mech1.d1_verdict(T14, cands[0], D1_GROUNDED)['keep'], False)
eq('d1 fake agent quote dropped', mech1.d1_verdict(T14, cands[0], D1_FAKE_AGENT)['keep'], False)

f = mech1.finalize(T14, v, {'D1_4_0': D1_OK, 'D1_4_11': D1_OK})
eq('final types', sorted((x['type'], x['step']) for x in f['mechanisms']), [('D1', 4), ('EX', 1), ('N3', 3), ('O', 3)])
eq('dropped count (incl. duplicate D1)', len(f['dropped']), 9)
eq('final carries segment', sorted(x['segment'] for x in f['mechanisms']), [2, 3, 4, 5])
f2 = mech1.finalize(T14, v, {})
eq('D1 without check dropped', [x['type'] for x in f2['mechanisms']].count('D1'), 0)
json.dumps(f, ensure_ascii=False)

eq('termination 14', mech1.termination(T14)['kind'], '已交卷')
eq('termination 03', mech1.termination(T03)['kind'], '未交卷：调用次数用完')
g = mech1.gold_backstop(LABELS, 'new20c_09')
eq('gold 09', (g['outcome'], g['O_gold_steps'], g['EX_gold_steps']), ('答错', [5], [8]))
eq('gold 14', mech1.gold_backstop(LABELS, 'new20c_14')['outcome'], '答错')

# ---------------------------------------------------------------- CLIs on a temp RAW tree
with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'RAW')
    for sub in ('narr/pass1', 'mech/pass1', 'd1/pass1'):
        os.makedirs(os.path.join(raw, sub))
    json.dump({'parsed': NARR}, open(os.path.join(raw, 'narr/pass1/new20c_14.json'), 'w', encoding='utf-8'))
    json.dump({'parsed': MECH}, open(os.path.join(raw, 'mech/pass1/new20c_14.json'), 'w', encoding='utf-8'))
    for key in ('D1_4_0', 'D1_4_11'):
        json.dump({'parsed': D1_OK}, open(os.path.join(raw, f'd1/pass1/new20c_14__{key}.json'), 'w', encoding='utf-8'))
    out = os.path.join(tmp, 'OUT')
    r1 = subprocess.run([sys.executable, os.path.join(HERE, 'narr2.py'), INPUTS, os.path.join(raw, 'narr'), out, 'new20c_14'],
                        capture_output=True, text=True, encoding='utf-8')
    eq('narr2 cli rc', r1.returncode, 0)
    eq('narr2 cli outputs', all(os.path.exists(os.path.join(out, p)) for p in
                                ('NARR2_CHECKS.json', 'CHAINS_FOR_CLAUDE/new20c_14.md', 'MECH_INPUTS/pass1/new20c_14.txt')), True)
    r2 = subprocess.run([sys.executable, os.path.join(HERE, 'mech1.py'), INPUTS, raw, LABELS, out, 'new20c_14'],
                        capture_output=True, text=True, encoding='utf-8')
    eq('mech1 cli rc', r2.returncode, 0)
    if not r2.returncode:
        fin = json.load(open(os.path.join(out, 'MECH_FINAL.json'), encoding='utf-8'))
        eq('mech1 cli final count', fin['per_pass_totals']['pass1']['final'], 4)
        eq('mech1 cli md', os.path.exists(os.path.join(out, 'MECH_FOR_CLAUDE/new20c_14.md')), True)
    if r1.returncode or r2.returncode:
        print(r1.stderr[-2000:], r2.stderr[-2000:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
