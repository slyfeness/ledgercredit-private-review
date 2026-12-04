"""Offline tests for narr47.py (no model calls): the v4.6 tests (adapted) plus the eight v4.7 tests.

python test_narr47.py <input_dir> <needs_dir> <manifest.json>
"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narr47 as M
import narr44 as N

IN, NEEDS, MAN = sys.argv[1], sys.argv[2], sys.argv[3]
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
SIX = ['new20c_13', 'new20c_18', 'new20c_19']
EXPECT = dict(zip(TIDS, [2, 1, 5, 1, 4, 20, 6, 18, 8, 16, 3, 1, 19, 4, 1, 19, 3, 18, 18, 6]))
V45_WINDOWS = {'new20c_13': ['1-5', '6-11', '12-17', '18-19'], 'new20c_18': ['1-6', '7-12', '13-18'],
               'new20c_19': ['1-3', '4-8', '9-14', '15-18']}          # = the v4.6 run windows (FROZEN_NARR46.json)
fails = []


def ok(cond, msg):
    if not cond:
        fails.append(msg)


def nd(tid):
    return N.load_needs(os.path.join(NEEDS, f'{tid}.json'))


def T(tid):
    return M.load_traj(IN, tid)


PROMPT = M.load_prompt()
with open(os.path.join(HERE, 'PROMPT_V46_SYSTEM.md'), encoding='utf-8') as f:
    ok(PROMPT['system'] != f.read(), 'v4.7 system must differ from v4.6')
with open(os.path.join(HERE, 'PROMPT_V47_SYSTEM.md'), encoding='utf-8') as f:
    ok(PROMPT['system'] == f.read(), 'PROMPT_NARR_V47.json system != PROMPT_V47_SYSTEM.md')
import make_prompt_v47
ok(make_prompt_v47.build() == PROMPT['system'], 'PROMPT_V47_SYSTEM.md is not v4.6 + the v4.7 patch')
with open(os.path.join(HERE, 'PROMPT_NARR_V46.json'), encoding='utf-8') as f:
    ok(json.load(f)['user'] == PROMPT['user'], 'user template must be unchanged from v4.6')
for s in ('你正在从一条搜索 Agent 轨迹中提取信息', '"source_hint": ""', '如果本次返回没有值得保留的信息，evidence 输出空列表。',
          'needs 应根据整组材料的内容填写', '不要为了让程序成功匹配而编造文档编号或来源。', '至少一个来自对应 T(k) 的原文片段',
          '不要将原文翻译、改写或拼接后放入 plan_quote。', '必须覆盖本次提供的全部搜索行'):
    ok(s in PROMPT['system'], f'system prompt missing: {s}')
ok('act' not in PROMPT['system'], 'system prompt must not contain act')
# the v4.7 additions must not carry examples mirroring the diagnostic samples (replaced by neutral ones)
import make_prompt_v47 as MP
added = MP.WHY_ADD + MP.EVIDENCE_NEW + MP.USES_NEW
for w in ('Bell', '天文学家', '渔民', '理发师', '学校', '品牌', '真实姓名', '矿物', 'IMA', '修女'):   # 书名 stays: it is in the spec's generic clue list
    ok(w not in added, f'v4.7 added text still mentions {w!r}')
for w in ('艺术总监', '摄影', '2008', '2017', '创始人'):
    ok(w not in PROMPT['system'], f'inherited section-7 example still mentions {w!r}')
for w in ('吊桥的工程师', '建筑学院', '灯塔', '船级登记编号', '运河于1868年开凿', '重新考虑1869年'):
    ok(w in PROMPT['system'], f'neutral example missing: {w}')
for s in ('原始轨迹共有 {n_calls} 次搜索。', '### 历史文档定位信息', '不进行逐句穷举标注'):
    ok(s in PROMPT['user'], f'user template missing: {s}')

# 1. windows: all rows covered once; v4.5 config gives the same windows as v4.5 on the six trajectories
for tid in TIDS:
    t = T(tid)
    n = len(t['stages'])
    ok(n == EXPECT[tid], f'{tid} stages')
    for c in M.DEFAULT_CONFIGS:
        cfg = M.parse_config(c)
        ws = M.windows(PROMPT, t, nd(tid), cfg)
        ok([k for a, b in ws for k in range(a, b + 1)] == list(range(1, n + 1)), f'{tid} {c} coverage')
        for a, b in ws:
            ok(b - a + 1 <= cfg['max_rows'] and (cfg['mode'] == 'row' or a == b or M.user_chars(PROMPT, t, nd(tid), a, b) <= cfg['budget']),
               f'{tid} {c} window {a}-{b} over limits')
for tid in SIX:
    ws = M.windows(PROMPT, T(tid), nd(tid), M.parse_config('window:40000:6'))
    ok([f'{a}-{b}' for a, b in ws] == V45_WINDOWS[tid], f'{tid} windows differ from v4.5: {ws}')

# 2. rendering
t01 = T('new20c_01')
w = M.render_window(t01, 1, 2)
ok('#### T0：' in w and '##### Q1：' in w and '##### O1：' in w and '##### T2：' in w, '01 labels')
ok('打算' not in w and 'act「' not in w and '未执行的计划保留实际状态' in w and '正式交卷' in w, '01 last-row note without act')
ok('第 2 行 why' in w, '01 why hand-off note')
ok('最后一次返回之后没有新的生成' in M.render_window(T('new20c_03'), 5, 5), '03 empty Tn')
ok('末尾未完成' in M.render_window(T('new20c_15'), 1, 1), '15 tail')
msgs = M.window_messages(PROMPT, t01, nd('new20c_01'), 1, 2)
ok('本次需要提取第 1 至第 2 行，共 2 行。' in msgs[1]['content'] and 'C1：' in msgs[1]['content'], 'messages')

# 3. merge: program ids, lenient field names, extra / failed windows
d1 = t01['stages'][0]['docs'][0]
d2 = t01['stages'][1]['docs'][0]
jobs01 = [{'job_id': 'new20c_01_w01', 'first': 1, 'last': 1}, {'job_id': 'new20c_01_w02', 'first': 2, 'last': 2}]
o1 = {'rows': [{'call': 1, 'why': 'w', 'plan_needs': ['C1'], 'plan_quote': [],
                'targets': [{'need': 'C1', 'object': 'x', 'limits': ''}],
                'evidence': [{'doc': d1['id'], 'needs': ['C1'], 'object': 'a', 'note': 'n', 'quote': 'q1'},
                             {'doc': d1['id'], 'needs': ['C1'], 'object': 'b', 'note': 'n', 'quotes': ['q2']}],
                'understanding': [{'needs': ['C1'], 'object': 'a', 'text': 't', 'quotes': [], 'uses': ['plain string use']}]},
               {'call': 9, 'why': 'extra'}]}
o2 = {'rows': [{'call': 2, 'why': 'w2', 'targets': [], 'evidence': [{'doc': d2['id'], 'needs': [], 'object': 'c', 'note': 'n', 'quotes': []}],
                'understanding': [{'needs': [], 'object': 'c', 'text': 't', 'quotes': [], 'uses': []}]}]}
p, dg = M.merge_trajectory(t01, jobs01, {'new20c_01_w01': o1, 'new20c_01_w02': o2})
ok([e['id'] for s in p['steps'] for e in s['evidence']] == ['E01', 'E02', 'E03'], 'program evidence ids')
ok([u['id'] for s in p['steps'] for u in s['understanding']] == ['J01', 'J02'], 'program judgment ids')
ok(p['steps'][0]['targets'][0]['needs'] == ['C1'] and p['steps'][0]['evidence'][0]['quotes'] == ['q1'], 'lenient need / quote')
ok(p['steps'][0]['understanding'][0]['uses'] == [{'info': 'plain string use', 'source_hint': ''}], 'string use -> info')
ok('window_extra_row' in [x['kind'] for x in dg['problems']], 'extra row flagged')
p2, dg2 = M.merge_trajectory(t01, jobs01, {'new20c_01_w01': o1, 'new20c_01_w02': None})
ok('window_failed' in [x['kind'] for x in dg2['problems']], 'failed window flagged')
ok([x['kind'] for x in M.check(t01, nd('new20c_01'), p2)['problems']].count('rows_missing') == 1, 'missing row')

# 4. checks on a clean single-row output (new20c_02) and on deliberate faults
t02 = T('new20c_02')
good = {'rows': [{'call': 1, 'why': '先查 Speechless 的发行年份。', 'plan_needs': ['C1'],
                  'plan_quote': ['Let me start by searching for information about Steven Curtis Chapman\'s album "Speechless".'],
                  'targets': [{'needs': ['C1', 'C2'], 'object': 'Speechless 与 Maria\'s Big House of Hope 的年份', 'limits': ''}],
                  'evidence': [{'doc': 'wiki25:1789465', 'needs': ['C1'], 'object': 'Speechless',
                                'note': 'Speechless 于1999年6月3日由 Sparrow Records 发行。',
                                'quotes': ['It was released on June 3, 1999, by Sparrow Records.']}],
                  'understanding': [{'needs': ['C1'], 'object': 'Speechless', 'text': '依据返回认定 Speechless 发行于1999年。',
                                     'quotes': ['Speechless album release year: 1999'],
                                     'uses': [{'info': 'Speechless 1999 年发行', 'source_hint': 'wiki25:1789465'}]}]}]}
p02, _ = M.merge_trajectory(t02, [{'job_id': 'new20c_02_w01', 'first': 1, 'last': 1}], {'new20c_02_w01': good})
st02 = M.associate(t02, p02)
c02 = M.check(t02, nd('new20c_02'), p02)
ok(c02['problems'] == [], f'clean 02 problems {c02["problems"]}')
ok(st02 == {'uses': 1, 'located_source': 1, 'candidates': 0, 'not_found': 0}, f'02 association {st02}')
led02 = M.build_ledger(t02, nd('new20c_02'), p02, 'MODEL_SUBMIT_STOP')
ok(led02['cognition'][0]['unit'] == 'F' and led02['evidence'][0]['arrival'] == 'S1', '02 units')
ok(led02['evidence'][0]['related_cognition']['located'] == ['J01@F'], '02 located link')
ok(led02['evidence'][0]['quote_loc'][0]['match'] == 'exact' and led02['cognition'][0]['quote_loc'][0]['start'] is not None, '02 locations')
ok(all('act' not in j for j in led02['cognition']), 'no act in ledger')
bad = json.loads(json.dumps(good))
bad['rows'][0]['evidence'][0]['quotes'] = ['not in the document at all, invented sentence']
bad['rows'][0]['evidence'][0]['note'] = 'Zanzibar Quuxley 发行。'
bad['rows'][0]['understanding'][0]['quotes'] = ['invented thinking sentence that is nowhere']
bad['rows'][0]['understanding'][0]['text'] = 'Agent 认定 Quuxley 是答案。'
bad['rows'][0]['plan_needs'] = ['C99']
pb, _ = M.merge_trajectory(t02, [{'job_id': 'new20c_02_w01', 'first': 1, 'last': 1}], {'new20c_02_w01': bad})
kb = [x['kind'] for x in M.check(t02, nd('new20c_02'), pb)['problems']]
for want in ('evidence_quote_missing', 'evidence_name_not_in_doc', 'u_quote_missing', 'u_name_not_in_thinking', 'bad_need'):
    ok(want in kb, f'check not raised: {want} ({kb})')
t03 = T('new20c_03')
p03 = {'steps': [{'call': 5, 'why': '', 'plan_needs': [], 'plan_quote': [], 'targets': [], 'evidence': [],
                  'understanding': [{'id': 'J01', 'needs': [], 'object': '', 'text': '虚构', 'quotes': [], 'uses': []}]}]}
k03 = [x['kind'] for x in M.check(t03, nd('new20c_03'), p03)['problems']]
ok('u_on_empty_segment' in k03 and k03.count('rows_missing') == 4, f'03 empty segment {k03}')

# 5. historical association on new20c_08: located source / candidates / not found, and old-doc evidence check
t08 = T('new20c_08')
s08 = N.doc_status(t08)
rk, od = next((s['n'], d) for s in t08['stages'] for d in s['docs'] if s08[(s['n'], d['id'])][0] == 'old')
f = s08[(rk, od['id'])][1]
src = next(d for d in t08['stages'][f - 1]['docs'] if d['id'] == od['id'])
name = next(w for w in N.names(src['text'][:60]) if sum(x for _, x in M.match_terms(w)) >= 2)
jobs08 = [{'job_id': f'w{i}', 'first': i, 'last': i} for i in range(1, 19)]
outs08 = {f'w{f}': {'rows': [{'call': f, 'why': '', 'targets': [], 'understanding': [],
                              'evidence': [{'doc': src['id'], 'needs': ['C1'], 'object': name, 'note': f'{name} 相关材料',
                                            'quotes': [src['text'][:60]]}]}]},
          f'w{rk}': {'rows': [{'call': rk, 'why': '', 'targets': [],
                               'evidence': [{'doc': od['id'], 'needs': [], 'object': 'x', 'note': 'x', 'quotes': []}],
                               'understanding': [
                                   {'needs': ['C1'], 'object': name, 'text': 't', 'quotes': [],
                                    'uses': [{'info': f'{name} 的信息', 'source_hint': f'S{f} {src["id"]}'},
                                             {'info': f'{name} 的信息', 'source_hint': ''},
                                             {'info': '标题来源', 'source_hint': f'the article "{src["title"]}"'}]},
                                   {'needs': [], 'object': '', 'text': 't2', 'quotes': [],
                                    'uses': [{'info': '完全无关的内容', 'source_hint': ''}]}]}]}}
p8, _ = M.merge_trajectory(t08, jobs08, outs08)
a8 = M.associate(t08, p8)
uses = p8['steps'][1]['understanding'][0]['uses'] + p8['steps'][1]['understanding'][1]['uses']
ok([x['status'] for x in uses] == ['located_source', 'candidates', 'located_source', 'not_found'],
   f"association statuses {[x['status'] for x in uses]} (title {src['title']!r})")
ok(uses[0]['located'][0]['evidence'][0] == 'E01' and uses[0]['located'][0]['first_stage'] == f'S{f}', f"located evidence {uses[0]['located']}")
ok(uses[1]['candidates'][0]['evidence'] == 'E01' and name in uses[1]['candidates'][0]['matched'], f"candidate {uses[1]['candidates']}")
ok(a8 == {'uses': 4, 'located_source': 2, 'candidates': 1, 'not_found': 1}, f'association stats {a8}')
ok(M.resolve_source(t08, f - 1, f'S{f} {src["id"]}') == [] if f > 1 else True, 'future document never located')
ok('evidence_on_old_doc' in [x['kind'] for x in M.check(t08, nd('new20c_08'), p8)['problems']], 'old-doc evidence flagged')
led8 = M.build_ledger(t08, nd('new20c_08'), p8, 'CONTEXT_LIMIT_STOP')
e1 = led8['evidence'][0]
ok(e1['related_cognition']['located'] and e1['related_cognition']['candidate'], f'reverse links {e1["related_cognition"]}')
rep = [x for x in led8['repeats'] if x['stage'] == f'S{rk}' and x['doc'] == od['id']]
ok(rep and rep[0]['evidence'] == ['E01'], f'repeat reference {rep}')
ok(len(led8['rowmap']) == 18 and led8['rowmap'][rk - 1]['understanding']['segment'] == f'T{rk}', 'row map')
ok(led8['index'][-1]['need'] == '（未对应需求）' and any(x.startswith('E02') for x in led8['index'][-1]['evidence']), 'unmapped index')
md8 = M.render_chain_md(t08, nd('new20c_08'), p8, led8, M.check(t08, nd('new20c_08'), p8), [])
ok('回查候选（未核验）' in md8 and '已定位来源文档（未核验语义）' in md8 and '尚未找到对应证据（不等于没有采用）' in md8, 'association rendered')
ok(f"{od['id']} 见 S{f}（E01）" in md8 and '重复返回（引用历史记录）' in md8, 'repeat rendered')
ok('无后续处理机会' in md8 or N.unit_of(t08, 18), 'no-follow-up render consistent')

# 6. end-to-end CLI
with tempfile.TemporaryDirectory() as tmp:
    jobs = M.make_jobs(IN, NEEDS, ['new20c_02', 'new20c_01'], ['pass1'], 'window:40000:6')
    ok(all(j['salt'].startswith('ledger-n47-20261204-pass1-') for j in jobs), 'salts')
    jp = os.path.join(tmp, 'jobs.jsonl')
    with open(jp, 'w', encoding='utf-8') as fh:
        for j in jobs:
            fh.write(json.dumps(j, ensure_ascii=False) + '\n')
    os.makedirs(os.path.join(tmp, 'raw', 'pass1'))
    with open(os.path.join(tmp, 'raw', 'pass1', 'new20c_02_w01.json'), 'w', encoding='utf-8') as fh:
        json.dump({'parsed': good}, fh, ensure_ascii=False)
    r = M.merge(IN, MAN, NEEDS, jp, os.path.join(tmp, 'raw'), os.path.join(tmp, 'out'))
    ok(r['per_pass_merge']['pass1']['evidence'] == 1 and r['per_pass_merge']['pass1']['association']['located_source'] == 1, 'merge totals')
    ok(r['per_trajectory']['new20c_01']['pass1']['totals']['rows_missing'] == 2, 'missing output -> rows missing')
    for sub, ext in (('LEDGERS', 'json'), ('NORMALISED', 'json'), ('CHAINS_FOR_CLAUDE', 'md')):
        ok(os.path.exists(os.path.join(tmp, 'out', sub, 'pass1', f'new20c_02.{ext}')), f'output {sub}')
    ok(os.path.exists(os.path.join(tmp, 'out', 'NARR47_CHECKS.json')), 'checks file')
    ok(r['per_pass_quote_report']['pass1']['understanding_without_quote'] == 0, 'quote report')

# ======================= v4.7 tests =======================
def pick(doc, avoid):
    """(quote, name): a verbatim sentence of `doc` carrying a distinctive name absent from every text in `avoid`."""
    for sent in doc['text'].replace('\n', ' ').split('. '):
        sent = sent.strip()
        if not (30 <= len(sent) <= 300):
            continue
        for w in N.names(sent):
            if sum(x for _, x in M.match_terms(w)) >= 2 and not any(N.present(w, a) for a in avoid):
                return sent, w
    return None, None


t8 = T('new20c_08')
nd8 = nd('new20c_08')
st1, st2 = t8['stages'][0], t8['stages'][1]
dA = next(d for d in st1['docs'] if d['new'] and d['text'])
dB = next(d for d in st2['docs'] if d['new'] and d['text'] and d['id'] != dA['id'])
qA, nA = pick(dA, [dB['text']])
qB, nB = pick(dB, [dA['text']])
ok(qA and qB, 'v4.7 test setup: distinctive names found')
jb8 = [{'job_id': f'w{i}', 'first': i, 'last': i} for i in range(1, 19)]


def run8(rows):
    outs = {f"w{r['call']}": {'rows': [r]} for r in rows}
    p, d = M.merge_trajectory(t8, jb8, outs)
    st = M.associate(t8, p)
    return p, d, st


def row(call, evidence=(), understanding=()):
    return {'call': call, 'why': '', 'plan_needs': [], 'plan_quote': [], 'targets': [],
            'evidence': list(evidence), 'understanding': list(understanding)}


def und(text, uses, quotes=None, obj=''):
    return {'needs': [], 'object': obj, 'text': text, 'quotes': quotes if quotes is not None else [], 'uses': uses}


# T1 one material with several facts -> one evidence group, all its needs kept, indexed under every need
g = {'doc': dA['id'], 'needs': ['C1', 'C2'], 'object': nA, 'note': f'{nA}：真实姓名、亲属、品牌与时间', 'quotes': [qA, dA['text'][:40]]}
p1, _, _ = run8([row(1, [g])])
led1 = M.build_ledger(t8, nd8, p1)
ok(len(led1['evidence']) == 1 and led1['evidence'][0]['needs'] == ['C1', 'C2'] and len(led1['evidence'][0]['quotes']) == 2, 'T1 group kept whole')
ix = {i['need']: i['evidence'] for i in led1['index']}
ok(ix['C1'] == ['E01@S1'] and ix['C2'] == ['E01@S1'], f'T1 indexed under every need {ix}')

# T2 a return with nothing worth keeping -> evidence may be empty; no problem raised; documents still indexed
p2, _, _ = run8([row(1, [], [und('t', [], ['x'])])])
k2 = [x['kind'] for x in M.check(t8, nd8, p2)['problems'] if x['call'] == 1]
ok(not any(k.startswith('evidence') for k in k2), f'T2 empty evidence flagged {k2}')
led2 = M.build_ledger(t8, nd8, p2)
ok(len(led2['rowmap'][0]['evidence']['docs']) == len(st1['docs']), 'T2 returned documents still indexed')
ok('无相关内容' in M.render_chain_md(t8, nd8, p2, led2, M.check(t8, nd8, p2), []), 'T2 rendered as no relevant content')

# T3 a note saying "does not mention <name>" must not create a candidate (note is never matched)
irr = {'doc': dB['id'], 'needs': [], 'object': '无关文档', 'note': f'该文档未涉及 {nA}', 'quotes': [dB['text'][:50]]}
p3, _, s3 = run8([row(2, [irr], [und('t', [{'info': f'{nA} 的身份', 'source_hint': ''}], obj=nA)])])
ok(p3['steps'][0]['understanding'][0]['uses'][0]['status'] == 'not_found', f"T3 note name matched: {p3['steps'][0]['understanding'][0]['uses'][0]}")

# T4 two independent uses from different documents are matched separately (no shared context terms)
eA = {'doc': dA['id'], 'needs': [], 'object': nA, 'note': 'a', 'quotes': [qA]}
eB = {'doc': dB['id'], 'needs': [], 'object': nB, 'note': 'b', 'quotes': [qB]}
u4 = und('同时使用两份材料', [{'info': f'{nA} 的信息', 'source_hint': ''}, {'info': f'{nB} 的信息', 'source_hint': ''}],
         obj=f'{nA} / {nB}', quotes=[qA, qB])
p4, _, _ = run8([row(1, [eA]), row(2, [eB], [u4])])
us4 = p4['steps'][1]['understanding'][0]['uses']
ok([c['evidence'] for c in us4[0]['candidates']] == ['E01'] and [c['evidence'] for c in us4[1]['candidates']] == ['E02'],
   f"T4 uses matched separately {[ [c['evidence'] for c in x['candidates']] for x in us4]}")

# T5 only a plain year or a generic word -> no candidate
yq = next((sent.strip() for d in st1['docs'] for sent in d['text'].split('. ') if __import__('re').search(r'\b1[89]\d\d\b', sent)), None)
ok(yq is not None, 'T5 setup: a sentence with a year')
yr = __import__('re').search(r'\b(1[89]\d\d)\b', yq).group(1)
yd = next(d for d in st1['docs'] if yq in d['text'])
eY = {'doc': yd['id'], 'needs': [], 'object': 'University School Company', 'note': 'n', 'quotes': [yq + ' University School Company'[:0]]}
p5, _, _ = run8([row(1, [eY]), row(2, [], [und('t', [{'info': f'{yr} 年 University School Company', 'source_hint': ''}])])])
ok(p5['steps'][1]['understanding'][0]['uses'][0]['status'] == 'not_found', f"T5 year/generic matched {p5['steps'][1]['understanding'][0]['uses'][0]}")
ok(M.match_terms(f'{yr} University School Company College') == [], 'T5 no terms from years / generic words')

# T6 a source hint naming an existing document -> located only, explicitly not verified
p6, _, s6 = run8([row(1, [eA]), row(2, [], [und('t', [{'info': '某项信息', 'source_hint': f'S1 {dA["id"]}'}], quotes=['x'])])])
x6 = p6['steps'][1]['understanding'][0]['uses'][0]
ok(x6['status'] == 'located_source' and x6['located'][0]['verified'] is False and x6['located'][0]['evidence'] == ['E01'], f'T6 {x6}')
led6 = M.build_ledger(t8, nd8, p6)
ok('未核验语义' in led6['association_semantics']['located_source'] and '不是 M4 的监督事件' in led6['association_semantics']['use'], 'T6 semantics recorded')

# T7 an understanding record without a quote -> flagged with its generation segment and unit
p7, _, _ = run8([row(3, [], [und('有实质内容的认知', [])])])
pr7 = [x for x in M.check(t8, nd8, p7)['problems'] if x['kind'] == 'u_no_quote']
ok(pr7 and pr7[0]['lookup'] == {'segment': 'T3', 'unit': N.unit_of(t8, 3)}, f'T7 lookup {pr7}')
md7 = M.render_chain_md(t8, nd8, p7, M.build_ledger(t8, nd8, p7), M.check(t8, nd8, p7), [])
ok(f"回查：T3（{N.unit_of(t8, 3)}）" in md7, 'T7 look-up rendered')
pq = M.quote_report(M.check(t8, nd8, p7)['totals'])
ok(pq['understanding_without_quote'] == 1, 'T7 quote report')

# T8 evidence arriving after the understanding is never associated (neither candidate nor located)
p8b, _, _ = run8([row(1, [], [und('t', [{'info': f'{nB} 的信息', 'source_hint': f'S2 {dB["id"]}'}], quotes=['x'])]), row(2, [eB])])
x8 = p8b['steps'][0]['understanding'][0]['uses'][0]
ok(x8['status'] == 'not_found' and not x8['located'] and not x8['candidates'], f'T8 future evidence associated {x8}')

if fails:
    print('FAILED:')
    for x in fails:
        print(' -', x)
    sys.exit(1)
print('ALL TESTS PASSED')
