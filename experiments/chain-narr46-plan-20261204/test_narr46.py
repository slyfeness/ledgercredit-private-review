"""Offline tests for narr46.py (no model calls).

python test_narr46.py <input_dir> <needs_dir> <manifest.json>
"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narr46 as M
import narr44 as N

IN, NEEDS, MAN = sys.argv[1], sys.argv[2], sys.argv[3]
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
SIX = ['new20c_04', 'new20c_08', 'new20c_13', 'new20c_15', 'new20c_18', 'new20c_19']
EXPECT = dict(zip(TIDS, [2, 1, 5, 1, 4, 20, 6, 18, 8, 16, 3, 1, 19, 4, 1, 19, 3, 18, 18, 6]))
V45_WINDOWS = {'new20c_04': ['1-1'], 'new20c_08': ['1-2', '3-5', '6-9', '10-14', '15-18'],
               'new20c_13': ['1-5', '6-11', '12-17', '18-19'], 'new20c_15': ['1-1'],
               'new20c_18': ['1-6', '7-12', '13-18'], 'new20c_19': ['1-3', '4-8', '9-14', '15-18']}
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
    ok(PROMPT['system'] == f.read(), 'PROMPT_NARR_V46.json system != PROMPT_V46_SYSTEM.md')
for s in ('你正在从一条搜索 Agent 轨迹中提取信息', '"source_hint": ""', '不要猜测历史证据编号', '必须覆盖本次提供的全部搜索行'):
    ok(s in PROMPT['system'], f'system prompt missing: {s}')
ok('act' not in PROMPT['system'], 'system prompt must not contain act')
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
name = next(w for w in N.names(src['title'] + ' ' + src['text']) if len(w) >= 4 and not w.isdigit())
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
ok('候选（未核验）' in md8 and '已定位来源' in md8 and '尚未找到对应证据' in md8, 'association rendered')
ok(f"{od['id']} 见 S{f}（E01）" in md8 and '重复返回（引用历史记录）' in md8, 'repeat rendered')
ok('无后续处理机会' in md8 or N.unit_of(t08, 18), 'no-follow-up render consistent')

# 6. end-to-end CLI
with tempfile.TemporaryDirectory() as tmp:
    jobs = M.make_jobs(IN, NEEDS, ['new20c_02', 'new20c_01'], ['pass1'], 'window:40000:6')
    ok(all(j['salt'].startswith('ledger-n46-20261204-pass1-') for j in jobs), 'salts')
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
    ok(os.path.exists(os.path.join(tmp, 'out', 'NARR46_CHECKS.json')), 'checks file')

if fails:
    print('FAILED:')
    for x in fails:
        print(' -', x)
    sys.exit(1)
print('ALL TESTS PASSED')
