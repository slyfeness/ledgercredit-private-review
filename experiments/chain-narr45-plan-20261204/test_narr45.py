"""Offline tests for narr45.py (no model calls).

python test_narr45.py <input_dir> <needs_dir> <manifest.json>
"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narr45 as M
import narr44 as N

IN, NEEDS, MAN = sys.argv[1], sys.argv[2], sys.argv[3]
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
EXPECT = dict(zip(TIDS, [2, 1, 5, 1, 4, 20, 6, 18, 8, 16, 3, 1, 19, 4, 1, 19, 3, 18, 18, 6]))
CONFIGS = [M.parse_config(c) for c in M.DEFAULT_CONFIGS]
fails = []


def ok(cond, msg):
    if not cond:
        fails.append(msg)


def nd(tid):
    return N.load_needs(os.path.join(NEEDS, f'{tid}.json'))


PROMPT = M.load_prompt()
with open(os.path.join(HERE, 'PROMPT_V45_SYSTEM.md'), encoding='utf-8') as f:
    ok(PROMPT['system'] == f.read(), 'PROMPT_NARR_V45.json system != PROMPT_V45_SYSTEM.md')
ok('打算' in N.ACTS, 'narr44.ACTS not patched with 打算')

# 1. every config covers every row exactly once with consecutive windows; budgets respected
total = 0
for tid in TIDS:
    t = M.load_traj(IN, tid)
    n = len(t['stages'])
    ok(n == EXPECT[tid], f'{tid} stages {n}')
    total += n
    ok(N.load_stop(MAN, tid) is not None, f'{tid} stop missing')
    for cfg in CONFIGS:
        ws = M.windows(PROMPT, t, nd(tid), cfg)
        rows = [k for a, b in ws for k in range(a, b + 1)]
        ok(rows == list(range(1, n + 1)), f'{tid} {cfg["name"]} rows not covered once: {ws}')
        for a, b in ws:
            ok(b - a + 1 <= cfg['max_rows'], f'{tid} {cfg["name"]} window too many rows {a}-{b}')
            if cfg['mode'] == 'window' and b > a:
                ok(M.user_chars(PROMPT, t, nd(tid), a, b) <= cfg['budget'], f'{tid} {cfg["name"]} over budget {a}-{b}')
ok(total == 173, f'total rows {total}')

# 2. rendering: reading-range labels, queries, docs, history, end notes
t01 = M.load_traj(IN, 'new20c_01')
w = M.render_window(t01, 1, 2)
ok('### T0：' in w and '#### Q1：' in w and '#### O1：' in w and '#### T1：' in w and '#### T2：' in w, '01 labels')
ok('第 2 行 why' in w and 'act「打算」' in w and '正式交卷' in w, '01 why handoff / last row / submitted note')
ok(all(q in w for st in t01['stages'] for q in st['queries']), '01 queries rendered')
w2 = M.render_window(t01, 2, 2)
ok(w2.startswith('### T1：') and '不在本次输出范围' in w2, '01 window starting at row 2 shows T1 for why only')
ok('（无）' == M.history_text(t01, 1) and t01['stages'][0]['docs'][0]['id'] in M.history_text(t01, 2), '01 history list')
t08 = M.load_traj(IN, 'new20c_08')
w8 = M.render_window(t08, 3, 4)
ok('属于第 5 行，不在本次输出范围' in w8 and '打算' not in w8, '08 mid-trajectory window tail note')
ok('之后既没有调用工具也没有交卷' not in M.render_window(t08, 18, 18) or N.unit_of(t08, 18), '08 end note consistent with unit')
ok('最后一次返回之后没有新的生成' in M.render_window(M.load_traj(IN, 'new20c_03'), 5, 5), '03 empty Tn note')
ok('末尾未完成' in M.render_window(M.load_traj(IN, 'new20c_15'), 1, 1), '15 tail note')
t02 = M.load_traj(IN, 'new20c_02')
ok('几个查询并行发出' in M.render_window(t02, 1, 1), '02 parallel queries note')
any_old = any('内容略' in M.render_window(t08, k, k) for k in range(2, 19))
ok(any_old, '08 old docs shown as 内容略')
msgs = M.window_messages(PROMPT, t01, nd('new20c_01'), 1, 2)
ok(len(msgs) == 2 and '第 1 行、第 2 行' in msgs[1]['content'] and 'C1：' in msgs[1]['content'], 'messages')

# 3. merge: local keys -> global E ids, old refs, ambiguity, extra/missing rows, failed window
d1 = t01['stages'][0]['docs'][0]['id']
d2 = t01['stages'][1]['docs'][0]['id']
jobs = [{'job_id': 'new20c_01_w01', 'first': 1, 'last': 1}, {'job_id': 'new20c_01_w02', 'first': 2, 'last': 2}]
outs = {
    'new20c_01_w01': {'rows': [
        {'call': 1, 'why': 'w', 'plan_quote': [], 'targets': [{'need': 'C1', 'object': 'x', 'limits': ''}],
         'evidence': [{'key': 'e1', 'doc': d1, 'needs': ['C1'], 'object': 'a', 'note': 'n1', 'quote': 'q1'},
                      {'key': 'e2', 'doc': d1, 'needs': ['C1'], 'object': 'b', 'note': 'n2', 'quote': 'q2'}],
         'understanding': [{'act': '认定', 'needs': ['C1'], 'object': 'a', 'text': 't', 'quote': 'q', 'uses': ['e2', 'e9']}]},
        {'call': 7, 'why': 'extra'}]},
    'new20c_01_w02': {'rows': [
        {'call': 2, 'why': 'w2', 'plan_quote': [], 'targets': [],
         'evidence': [{'key': 'e1', 'doc': d2, 'needs': ['C2'], 'object': 'c', 'note': 'n3', 'quote': 'q3'}],
         'understanding': [{'act': '认定', 'needs': ['C2'], 'object': 'c', 'text': 't', 'quote': 'q',
                            'uses': ['e1', f'S1 {d1}', f'S2 {d2}', 'E05', 'random words']},
                           {'act': '打算', 'needs': ['C2'], 'object': 'c', 'text': 't', 'quote': 'q', 'uses': []}]}]}}
merged, diag = M.merge_trajectory(t01, jobs, outs)
st = merged['steps']
ok([s['call'] for s in st] == [1, 2], f'merged rows {[s["call"] for s in st]}')
ok([e['id'] for s in st for e in s['evidence']] == ['E01', 'E02', 'E03'], 'global evidence ids')
u1 = st[0]['understanding'][0]
ok(u1['uses'] == ['E02'] and u1['uses_unresolved'][0]['reason'] == 'local_key_unknown', f'row1 uses {u1}')
u2 = st[1]['understanding'][0]
ok(u2['uses'] == ['E03'], f'row2 uses {u2["uses"]}')
reasons = {x['raw']: x['reason'] for x in u2['uses_unresolved']}
ok(reasons.get(f'S1 {d1}') == 'old_ambiguous' and reasons.get('E05') == 'local_key_unknown' and reasons.get('random words') == 'bad_form',
   f'row2 unresolved {reasons}')
ok(any(x.get('candidates') == ['E01', 'E02'] for x in u2['uses_unresolved']), 'ambiguous candidates listed')
kinds = [p['kind'] for p in diag['problems']]
ok('window_extra_row' in kinds and 'plan_act_not_last_row' not in kinds, f'merge problems {kinds}')
# unique old ref resolves
outs2 = json.loads(json.dumps(outs))
outs2['new20c_01_w01']['rows'][0]['evidence'].pop()
outs2['new20c_01_w02']['rows'][0]['understanding'][0]['uses'] = [f'S1 {d1}']
m2, dg2 = M.merge_trajectory(t01, jobs, outs2)
ok(m2['steps'][1]['understanding'][0]['uses'] == ['E01'] and dg2['links']['old'] == 1, 'unique old ref resolved')
# failed window -> row missing in narr44 check; 打算 on a non-last row flagged
outs3 = {'new20c_01_w01': outs['new20c_01_w01'], 'new20c_01_w02': None}
outs3['new20c_01_w01']['rows'][0]['understanding'][0]['act'] = '打算'
m3, dg3 = M.merge_trajectory(t01, jobs, outs3)
k3 = [p['kind'] for p in dg3['problems']]
ok('window_failed' in k3 and 'plan_act_not_last_row' in k3, f'failed window / 打算 check {k3}')
p3, _ = N.normalize(t01, m3)
ok([p['kind'] for p in N.check(t01, nd('new20c_01'), p3)['problems']].count('rows_missing') == 1, 'missing row reported by narr44.check')

# 4. a clean single-row output on new20c_02 -> no narr44 problems, ledger as in v4.4
good = {'rows': [{'call': 1, 'why': '先查 Speechless。',
                  'plan_quote': ['Let me start by searching for information about Steven Curtis Chapman\'s album "Speechless".'],
                  'targets': [{'need': 'C1', 'object': 'Speechless 的发行年份', 'limits': ''}],
                  'evidence': [{'key': 'e1', 'doc': 'wiki25:1789465', 'needs': ['C1'], 'object': 'Speechless',
                                'note': '专辑于1999年6月3日发行。', 'quote': 'It was released on June 3, 1999, by Sparrow Records.'}],
                  'understanding': [{'act': '认定', 'needs': ['C1'], 'object': 'Speechless', 'text': '认定 Speechless 发行于1999年。',
                                     'quote': 'Speechless album release year: 1999', 'uses': ['e1']}]}]}
m4, _ = M.merge_trajectory(t02, [{'job_id': 'new20c_02_w01', 'first': 1, 'last': 1}], {'new20c_02_w01': good})
p4, _ = N.normalize(t02, m4)
c4 = N.check(t02, nd('new20c_02'), p4)
ok(c4['problems'] == [], f'clean 02 problems {c4["problems"]}')
led = N.build_ledger(t02, nd('new20c_02'), p4, 'MODEL_SUBMIT_STOP')
ok(led['evidence'][0]['used_by'] == ['J01@F'] and led['cognition'][0]['unit'] == 'F', '02 ledger link / unit F')

# 4b. program-owned ledger additions: plan needs, source locations, repeat references, row map
st08 = t08['stages']
stat08 = N.doc_status(t08)
rk, od = next((s['n'], d) for s in st08 for d in s['docs'] if stat08[(s['n'], d['id'])][0] == 'old')
f = stat08[(rk, od['id'])][1]
src = next(d for d in st08[f - 1]['docs'] if d['id'] == od['id'])
qtext = src['text'].split('.')[0].strip()
seg08 = N.segments(t08)
tq = next(x.strip() for x in seg08[f'T{f}'].split('.') if len(x.strip()) > 20)
pq = next((x.strip() for x in seg08[f'T{f - 1}'].split('.') if len(x.strip()) > 20), '')
rows08 = {'rows': [{'call': f, 'why': 'w', 'plan_quote': [pq] if pq else [], 'plan_needs': ['C1', 'C99'], 'targets': [],
                    'evidence': [{'key': 'e1', 'doc': od['id'], 'needs': ['C1'], 'object': 'o', 'note': 'n', 'quote': qtext}],
                    'understanding': [{'act': '认定', 'needs': ['C1'], 'object': 'o', 'text': 't', 'quote': tq, 'uses': ['e1']}]}]}
jb = [{'job_id': f'new20c_08_w{i:02d}', 'first': i, 'last': i} for i in range(1, 19)]
m8, d8 = M.merge_trajectory(t08, jb, {f'new20c_08_w{f:02d}': rows08})
p8, _ = N.normalize(t08, m8)
nd08 = nd('new20c_08')
x8 = M.extra_checks(t08, nd08, p8)
ok([p['kind'] for p in x8] == ['plan_bad_need'], f'plan_bad_need {x8}')
led8 = M.extend_ledger(t08, p8, N.build_ledger(t08, nd08, p8, 'CONTEXT_LIMIT_STOP'))
ok(led8['searches'][0]['plan_needs'] == ['C1', 'C99'], 'plan_needs carried to ledger')
if pq:
    ok(led8['searches'][0]['plan_quote_loc'][0]['start'] is not None and led8['searches'][0]['plan_quote_loc'][0]['segment'] == f'T{f - 1}',
       f"plan quote location {led8['searches'][0]['plan_quote_loc']}")
ok(led8['evidence'][0]['loc']['start'] == src['text'].find(qtext) and led8['evidence'][0]['loc']['doc'] == od['id'], f"evidence loc {led8['evidence'][0]['loc']}")
ok(led8['cognition'][0]['loc']['start'] == seg08[f'T{f}'].find(tq) and led8['cognition'][0]['loc']['unit'] == f'S{f + 1}', f"cognition loc {led8['cognition'][0]['loc']}")
rep = [x for x in led8['repeats'] if x['stage'] == f'S{rk}' and x['doc'] == od['id']]
ok(rep and rep[0]['first'] == f'S{f}' and rep[0]['evidence'] == ['E01'], f'repeat reference {rep}')
ok(len(led8['rowmap']) == 18 and led8['rowmap'][rk - 1]['why']['segment'] == f'T{rk - 1}'
   and led8['rowmap'][rk - 1]['understanding']['segment'] == f'T{rk}', 'row map')
ok(led8['rowmap'][17]['understanding']['unit'] == N.unit_of(t08, 18), 'row map last unit')
md8 = M.render45(t08, nd08, p8, led8, N.check(t08, nd08, p8), d8['problems'] + x8)
ok(f"{od['id']} 见 S{f}（E01）" in md8, 'chain column references repeated return')
ok('搜索计划的相关需求与位置' in md8 and 'C1, C99' in md8 and 'plan_bad_need' in md8, 'plan needs section / merge problems in md')

# 5. end-to-end: jobs file -> raw dir -> merge CLI
with tempfile.TemporaryDirectory() as tmp:
    jobs = M.make_jobs(IN, NEEDS, ['new20c_02', 'new20c_01'], ['pass1'], 'window:30000:5')
    ok(all(j['salt'].startswith('ledger-n45-20261204-pass1-') for j in jobs), 'salts')
    jp = os.path.join(tmp, 'jobs.jsonl')
    with open(jp, 'w', encoding='utf-8') as f:
        for j in jobs:
            f.write(json.dumps(j, ensure_ascii=False) + '\n')
    os.makedirs(os.path.join(tmp, 'raw45', 'pass1'))
    with open(os.path.join(tmp, 'raw45', 'pass1', 'new20c_02_w01.json'), 'w', encoding='utf-8') as f:
        json.dump({'parsed': good}, f, ensure_ascii=False)
    r = M.merge(IN, MAN, NEEDS, jp, os.path.join(tmp, 'raw45'), os.path.join(tmp, 'out'))
    ok(r['per_pass_totals']['pass1']['evidence'] == 1, 'merge totals')
    ok(r['per_trajectory']['new20c_01']['pass1']['totals']['rows_missing'] == 2, 'missing raw -> rows missing')
    for sub, ext in (('LEDGERS', 'json'), ('NORMALISED', 'json'), ('CHAINS_FOR_CLAUDE', 'md')):
        ok(os.path.exists(os.path.join(tmp, 'out', sub, 'pass1', f'new20c_02.{ext}')), f'output {sub}')
    with open(os.path.join(tmp, 'out', 'CHAINS_FOR_CLAUDE', 'pass1', 'new20c_02.md'), encoding='utf-8') as f:
        md = f.read()
    ok('（F）' in md and '待 M3 核验的采用关系' in md, 'chain md render')
    ok(os.path.exists(os.path.join(tmp, 'out', 'NARR45_CHECKS.json')), 'checks file')

if fails:
    print('FAILED:')
    for x in fails:
        print(' -', x)
    sys.exit(1)
print('ALL TESTS PASSED')
