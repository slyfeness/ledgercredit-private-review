"""Offline tests for m2ind.py (no model). Usage: python -B test_m2ind.py <input_dir> <needs_dir>"""
import json, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m2ind as M
import narr44 as N

INPUT, NEEDS = sys.argv[1], sys.argv[2]
SNIP = 60


def snippet(text):
    t = (text or '').strip()
    if len(t) < SNIP + 40:
        return None
    mid = len(t) // 2
    return t[mid:mid + SNIP]


def clean_quote(text, n):
    parts = re.split(r'["“”「」『』\n]', text or '')
    return max(parts, key=len).strip()[:n]


# 1. prompt verbatim, split exactly; section 5 is not sent
sec = M.load_sections()
raw = open(M.PROMPT_FILE, encoding='utf-8').read()
assert raw.strip().splitlines()[0] == M.TITLE
assert all(s in raw for s in sec.values())
nb = lambda t: [l for l in t.splitlines() if l.strip()]
assert nb(raw) == [M.TITLE] + sum((nb(sec[c]) for c in range(6)), [])   # nothing lost or reordered
systems = M.load_systems()
for c in (1, 2, 3, 4):
    assert systems[c].startswith(sec[0]) and sec[c] in systems[c]
    assert M.HEADS[5] not in systems[c] and M.TITLE not in systems[c]
    assert all(M.HEADS[o] not in systems[c] for o in (1, 2, 3, 4) if o != c)
print('prompt sections ok', {c: len(s) for c, s in systems.items()})

# 2. the user template adds no rules
for t in [M.HEAD] + list(M.ASK.values()):
    for w in ('不得', '禁止', '必须', '不要', '应当', '应该', '注意', '账本'):
        assert w not in t, (w, t)
print('templates ok')

# 3. parser on the new field names
EV = """**文档编号**：6203
- **涉及对象**：Alpha 公司
* 可明确关联的原题需求： C1、C3
- 材料实际表达的具体事实：Alpha 成立于 1990 年，
  创始人为 B。
- 对应原文片段：“Alpha was founded in 1990 by B.”

---
1. 文档编号: wiki25:8177115@0
2. 涉及对象: Gamma
3. 可明确关联的原题需求: 无法确定
4. 材料实际表达的具体事实: Gamma 不在名单中
5. 对应原文片段: 「Gamma is not listed among the members」
"""
b, _ = M.parse_blocks(EV, 'ev')
assert len(b) == 2 and '创始人为 B' in b[0]['材料实际表达的具体事实'] and b[1]['文档编号'] == 'wiki25:8177115@0', b
assert M.need_tags(b[0]['可明确关联的原题需求'], ['C1', 'C2', 'C3']) == ['C1', 'C3']
assert M.need_tags(b[1]['可明确关联的原题需求'], ['C1']) == ['未明确']
CG = """### 认知 1
* 涉及对象：Alpha
* 可明确关联的原题需求：C2
* 实际理解与判断：猜测 Alpha 的创始人是 B
* 认知性质（提及、猜测、采用、自认为确认、怀疑、排除、修正等）：猜测
* Agent实际表达的依据（如有）：无
* 对应思考原话："Maybe the founder is B, not sure yet"
### 认知 2
**涉及对象：** Delta
**可明确关联的原题需求：** C1
**实际理解与判断：** 排除 Delta
**认知性质：** 排除
**Agent 实际表达的依据：** 年份不符
**对应思考原话：** "Delta was founded too late to match"

* 当前仍认为未知的信息：创始人的全名
  以及出生年份
"""
b, unk = M.parse_blocks(CG, 'cg')
assert len(b) == 2 and b[0]['认知性质'] == '猜测' and b[1]['Agent实际表达的依据'] == '年份不符', b
assert '认知 2' not in b[0]['对应思考原话'] and unk == '创始人的全名\n以及出生年份', (b, unk)
print('parser ok')

# 4. jobs: every request frozen, independent, unique salts
TRAJ = {tid: M.load_traj(INPUT, tid) for tid in M.CASES}
tmp = tempfile.mkdtemp()
JOBS = os.path.join(tmp, 'JOBS.jsonl')
specs = M.make_jobs(INPUT, NEEDS, ['pass1', 'pass2'], JOBS)
sent = [s for s in specs if not s['skip']]
assert len(specs) == 2 * 4 * 173 and len(sent) == 2 * 687, (len(specs), len(sent))
assert len({s['salt'] for s in specs}) == len(specs) and len({(s['pass'], s['job_id']) for s in specs}) == len(specs)
p1 = {s['job_id']: s for s in sent if s['pass'] == 'pass1'}
p2 = {s['job_id']: s for s in sent if s['pass'] == 'pass2'}
assert p1.keys() == p2.keys() and all(p1[j]['messages'] == p2[j]['messages'] for j in p1)
assert [json.loads(l) for l in open(JOBS, encoding='utf-8')] == specs
for s in sent:
    assert s['messages'][0]['content'] == systems[s['column']]
skips = sorted({s['job_id'] for s in specs if s['skip']})
assert skips == ['new20c_03/S05_c4', 'new20c_06/S20_c4', 'new20c_08/S18_c4', 'new20c_13/S19_c4', 'new20c_16/S19_c4'], skips
print('jobs ok:', len(specs), 'specs,', len(sent), 'judge calls')

# 5. each request holds only its own fragment
checked = 0
for s in sent:
    tid, k, c = s['tid'], s['stage_n'], s['column']
    traj = TRAJ[tid]
    n, seg = len(traj['stages']), N.segments(traj)
    user = s['messages'][1]['content']
    own_t = {1: f'T{k - 1}', 4: f'T{k}'}.get(c)
    own_text = seg[own_t] if own_t else ''
    qk = traj['stages'][k - 1]['queries']
    docs_k = '\n'.join(d['text'] for d in traj['stages'][k - 1]['docs'])
    visible = traj['question'] + own_text + (('\n'.join(qk)) if c == 2 else '') + (docs_k if c == 3 else '') + \
        (traj['final']['text'] if c == 4 and k == n else '')
    if own_t:
        assert own_text.strip()[:200] in user, s['job_id']
    if c == 2:
        assert all(q in user for q in qk)
    if c == 3:
        for d in traj['stages'][k - 1]['docs']:
            assert d['id'] in user
    for j in range(0, n + 1):            # no other thought
        sn = snippet(seg[f'T{j}'])
        if sn and f'T{j}' != own_t and sn not in visible:
            assert sn not in user, (s['job_id'], 'thought', j)
    for st in traj['stages']:            # no document of another call (and none at all outside col3)
        for d in st['docs']:
            sn = snippet(d['text'])
            if sn and not (c == 3 and st['n'] == k) and sn not in visible:
                assert sn not in user, (s['job_id'], 'doc', st['n'])
    for st in traj['stages']:            # no query of another call (col2 only its own)
        for q in st['queries']:
            if len(q) > 12 and not (c == 2 and st['n'] == k) and q not in visible:
                assert q not in user, (s['job_id'], 'query', st['n'])
    fa = traj['final']['text'].strip()
    if traj['final']['submitted'] and len(fa) > 30:
        assert (fa in user) == (c == 4 and k == n) or fa in visible, s['job_id']
    checked += 1
print('fragment isolation ok on', checked, 'requests')

# 6. fake RAW -> check(): chains, ledger, time attribution
BAD = {('pass1', 'new20c_13/S03_c3')}
RAW = os.path.join(tmp, 'RAW')
for s in sent:
    k, c, traj = s['stage_n'], s['column'], TRAJ[s['tid']]
    if c == 3:
        status = N.doc_status(traj)
        new = [d for d in traj['stages'][k - 1]['docs'] if status[(k, d['id'])][0] == 'new' and len(d['text']) > 80]
        content = ('没有提取到相关材料。' if not new else
                   f"* 文档编号：{new[0]['id']}\n* 涉及对象：O{k}\n* 可明确关联的原题需求：C1\n"
                   f"* 材料实际表达的具体事实：MARK_EV_{k}\n* 对应原文片段：“{clean_quote(new[0]['text'], 40)}”")
    elif c == 4:
        content = (f"* 涉及对象：X{k}\n* 可明确关联的原题需求：无法确定\n* 实际理解与判断：MARK_CG_{k}\n* 认知性质：猜测\n"
                   f"* 对应思考原话：“{clean_quote(N.segments(traj)[f'T{k}'], 30)}”\n\n* 当前仍认为未知的信息：U{k}")
    else:
        content = f'* 当前认知：MARK_C{c}_{k}'
    valid = (s['pass'], s['job_id']) not in BAD
    r = dict(valid=valid, content=content if valid else None, finish_reason='stop' if valid else 'length', retries=0,
             messages_sha256=M.messages_sha(s['messages']))
    p = os.path.join(RAW, s['pass'], s['job_id'] + '.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(r, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
os.remove(os.path.join(RAW, 'pass2', 'new20c_07', 'S02_c1.json'))
OUT = os.path.join(tmp, 'OUT')
summ = M.check(INPUT, NEEDS, JOBS, RAW, OUT)
assert summ['trajectories'] == 40 and summ['judge_calls'] == 1374 and summ['invalid'] == 1 and summ['missing'] == 1, summ
assert summ['skipped_by_program'] == 10 and summ['evidence_unparsed'] == 0 and summ['col3_no_info'] > 0
assert summ['col3_quotes']['not_found'] == 0 and summ['col4_quotes']['not_found'] == 0, summ
assert summ['col3_doc_ids']['other'] == 0 and summ['cognition_need_unclear'] == summ['cognition_records']
for ps in ('pass1', 'pass2'):
    for tid in M.CASES:
        md = open(os.path.join(OUT, 'CHAINS_FOR_CLAUDE', ps, tid + '.md'), encoding='utf-8').read()
        n = len(TRAJ[tid]['stages'])
        assert md.count('\n## 第 ') == n and md.count('### 第一列') == n and md.count('### 第四列') == n, (ps, tid)
        assert all(f'`{q}`' in md for st in TRAJ[tid]['stages'] for q in st['queries'])
        led = json.load(open(os.path.join(OUT, 'LEDGERS', ps, tid + '.json'), encoding='utf-8'))
        for e in led['cognition']:   # cognition belongs to the generation after return k
            k = e['stage']
            assert e['pos'].startswith(f'T{k}'), e['pos']
            if k < n:
                assert f'发出第 {k + 1} 次调用' in e['pos']
        assert not any('MARK_C1' in json.dumps(led, ensure_ascii=False) or 'MARK_C2' in json.dumps(led, ensure_ascii=False)
                       for _ in [0])   # col1/col2 never registered
md = open(os.path.join(OUT, 'CHAINS_FOR_CLAUDE', 'pass1', 'new20c_13.md'), encoding='utf-8').read()
assert '本列调用无有效输出：finish_reason=length' in md
assert '本列调用缺少结果' in open(os.path.join(OUT, 'CHAINS_FOR_CLAUDE', 'pass2', 'new20c_07.md'), encoding='utf-8').read()
md6 = open(os.path.join(OUT, 'CHAINS_FOR_CLAUDE', 'pass1', 'new20c_06.md'), encoding='utf-8').read()
assert '无后续处理机会（程序记录，未调用 Judge）' in md6
assert '#### 暂时无法关联到具体需求' in md6
print('check ok', json.dumps(summ, ensure_ascii=False)[:300])

# 7. a RAW whose messages differ from JOBS is refused
p = os.path.join(RAW, 'pass1', 'new20c_01', 'S01_c1.json')
r = json.load(open(p, encoding='utf-8'))
r['messages_sha256'] = '0' * 64
json.dump(r, open(p, 'w', encoding='utf-8'))
try:
    M.check(INPUT, NEEDS, JOBS, RAW, os.path.join(tmp, 'OUT2'))
    raise SystemExit('mismatch not detected')
except AssertionError:
    pass
print('ALL TESTS PASSED')
