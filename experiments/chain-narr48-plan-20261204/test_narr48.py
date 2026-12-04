"""Offline tests for narr48.py (no model calls).

python test_narr48.py <input_dir> <needs_dir> <manifest.json> <v47_run_dir>

v47_run_dir = chain-local-narr47-20261204 (read only): JOBS.jsonl, RAW47/, OUT/LEDGERS/, FROZEN_NARR47.json.
"""
import copy, json, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narr48 as M
import narr47 as M47
import narr44 as N
import stage_chain as sc
import make_prompt_v48 as MP

IN, NEEDS, MAN, V47 = sys.argv[1:5]
fails = []


def ok(cond, msg):
    if not cond:
        fails.append(msg)


def nd(tid):
    return N.load_needs(os.path.join(NEEDS, f'{tid}.json'))


T = {}


def traj(tid):
    if tid not in T:
        T[tid] = M.load_traj(IN, tid)
    return T[tid]


# ---------------------------------------------------------------- 0. prompts (frozen, verbatim, B / C differ only in the addendum)
PB, PC = M.load_prompt('B'), M.load_prompt('C')
ok(PB['system'] == MP.COMMON + MP.B_ADD and PC['system'] == MP.COMMON + MP.C_ADD, 'system = common + addendum')
ok(PB['user'] == PC['user'] == MP.USER, 'B and C share the user template')
for cfg, P in (('B', PB), ('C', PC)):
    with open(os.path.join(HERE, f'PROMPT_V48{cfg}_SYSTEM.md'), encoding='utf-8') as f:
        ok(f.read() == P['system'], f'{cfg} json system != md')
with open(os.path.join(HERE, 'PROMPT_V48_COMMON.md'), encoding='utf-8') as f:
    ok(f.read() == MP.COMMON, 'common md')
for s in ('你只会收到原始问题、信息需求表和实际工具返回。', '其他条件尚未得到验证，不是删除已有相关信息的理由。',
          '对于具有具体语义联系但暂时无法确定最终价值的信息，适当偏向保留。', 'needs 表示这组信息涉及的需求编号，而不是已经满足的需求。',
          '原文引用必须逐字来自该文档实际提供的内容。', '只输出合法 JSON，覆盖本次提供的所有行。'):
    ok(s in MP.COMMON, f'common prompt missing: {s}')
ok('某位工程师的出生地、合伙人姓名、合伙人创办的事务所及事务所成立时间' in MP.COMMON, 'neutral section-3 example')
ok('先自然概括材料实际提供的内容，再选择' in PB['system'] and '先选取值得保留的原文片段，再根据这些原文片段组织信息概括' in PC['system'], 'addenda')
ok('先选取值得保留的原文片段' not in PB['system'] and '先自然概括材料实际提供的内容' not in PC['system'], 'addenda not mixed')
kb = re.findall(r'"(doc|needs|object|note|quotes)"', PB['system'])
kc = re.findall(r'"(doc|needs|object|note|quotes)"', PC['system'])
ok(kb == M.EV_ORDER['B'] and kc == M.EV_ORDER['C'], f'output field order B {kb} C {kc}')
for s in ('{question}', '{needs_text}', '{first}', '{last}', '{m}', '{observation_window_text}'):
    ok(s in MP.USER, f'user template missing {s}')
for w in ('Montale', 'Mancera', 'Reppelin', 'Fournier', 'Comptoir', 'Sisley', 'Reggiani', 'Fellini', 'Baldi', 'Patricia',
          'Kroonstad', 'Claver', 'Towneley', 'Sacrofan', 'IMA', '1979-058', 'Notre Dame', '修女', '矿物', '香水',
          '真实姓名', '亲属创办'):
    ok(w not in PB['system'] + PC['system'] + MP.USER, f'sample detail in prompt: {w}')

# ---------------------------------------------------------------- 1. windows = v4.7 exactly; 11 per pass; salts
with open(os.path.join(V47, 'FROZEN_NARR47.json'), encoding='utf-8') as f:
    fz = json.load(f)
ok({t: [f'{a}-{b}' for a, b in w] for t, w in M.WINDOWS.items()} == fz['windows'], 'windows differ from FROZEN_NARR47.json')
j47 = M.load_jsonl(os.path.join(V47, 'JOBS.jsonl'))
ok(sorted((j['tid'], j['job_id'], j['first'], j['last']) for j in j47 if j['pass'] == 'pass1') ==
   sorted((t, f'{t}_w{i:02d}', a, b) for t, w in M.WINDOWS.items() for i, (a, b) in enumerate(w, 1)), 'windows differ from v4.7 JOBS.jsonl')
JOBS = M.make_jobs(IN, NEEDS, ['pass1', 'pass2'])
ok(len(JOBS) == 44 and all(sum(1 for j in JOBS if j['config'] == c and j['pass'] == p) == 11 for c in 'BC' for p in ('pass1', 'pass2')),
   'job counts')
ok(len({j['salt'] for j in JOBS}) == 44 and all(j['salt'].startswith(f"ledger-n48{j['config'].lower()}-20261204-{j['pass']}-") for j in JOBS), 'salts')
for t in M.TIDS:
    n = len(traj(t)['stages'])
    ok([k for a, b in M.WINDOWS[t] for k in range(a, b + 1)] == list(range(1, n + 1)), f'{t} windows cover every row once')

# ---------------------------------------------------------------- 2. input isolation: no queries, thinking or final answer
SENT = 'ZZQSENTINEL'
for t in M.TIDS:
    tr = traj(t)
    fake = copy.deepcopy(tr)
    for st in fake['stages']:
        st['pre'], st['after'], st['action'] = SENT + 'PRE', SENT + 'AFTER', SENT + 'ACT'
        st['queries'] = [SENT + 'Q' + str(i) for i, _ in enumerate(st['queries'])]
        st['query'] = SENT + 'Q'
    fake['final'] = {'submitted': tr['final']['submitted'], 'text': SENT + 'FINAL'}
    for a, b in M.WINDOWS[t]:
        for P in (PB, PC):
            real = M.evidence_messages(P, tr, nd(t), a, b)
            fk = M.evidence_messages(P, fake, nd(t), a, b)
            ok(real == fk, f'{t} {a}-{b}: request depends on queries / thinking / final answer')
            ok(SENT not in json.dumps(fk, ensure_ascii=False), f'{t} {a}-{b}: sentinel leaked')
        u = M.evidence_messages(PB, tr, nd(t), a, b)[1]['content']
        docs_all = '\n'.join(d['text'] for st in tr['stages'] for d in st['docs']) + '\n' + tr['question'] + '\n' + N.needs_text(nd(t))
        seg = N.segments(tr)
        for k in range(max(0, a - 1), b + 1):                   # real-data probe: thinking text never in the request
            s = seg.get(f'T{k}', '')
            for i in range(0, max(0, len(s) - 200), 400):
                probe = s[i + 100:i + 160]
                if len(probe) == 60 and probe not in docs_all:
                    ok(probe not in u, f'{t} {a}-{b}: thinking T{k} text in request')
        for k in range(a, b + 1):
            for q in tr['stages'][k - 1]['queries']:
                if len(q) >= 25 and q not in docs_all:
                    ok(q not in u, f'{t} {a}-{b}: query of row {k} in request')
        fa = tr['final']['text']
        if len(fa) >= 30 and fa[:30] not in docs_all:
            ok(fa[:30] not in u, f'{t}: final answer in request')
        for lab in ('实际查询', '调用前思考', '调用后思考', '交卷', '#### T'):
            ok(lab not in u, f'{t} {a}-{b}: label {lab} in request')
        ok(f'第 {a} 至第 {b} 行，共 {b - a + 1} 行。' in u and tr['question'] in u and N.needs_text(nd(t)) in u, f'{t} {a}-{b}: header')

# ---------------------------------------------------------------- 3. repeated documents and newly opened fragments in the request
t13 = traj('new20c_13')
s13 = N.doc_status(t13)
hit = False
for a, b in M.WINDOWS['new20c_13']:
    u = M.render_observations(t13, a, b)
    for k in range(a, b + 1):
        for d in t13['stages'][k - 1]['docs']:
            s, f = s13[(k, d['id'])]
            if s == 'old' and f < a and len(d['text']) > 120:
                hit = True
                ok(f"文档 {d['id']} {d['title']}（第{f}次调用已返回，本次内容省略，不重新提取）" in u, 'old doc marker')
                ok(d['text'][20:120] not in u, f"old doc {d['id']} content re-sent in window {a}-{b}")
ok(hit, 'test setup: an old document whose first delivery lies before the window')
t03 = traj('new20c_03')
s03 = N.doc_status(t03)
ko, od = next((st['n'], d) for st in t03['stages'] for d in st['docs'] if s03[(st['n'], d['id'])][0] == 'opened_old')
u03 = M.render_observations(t03, ko, ko)
ok('本次实际送达的新片段' in u03 and od['text'][:80] in u03, 'opened fragment shown as newly delivered material')

# ---------------------------------------------------------------- 4. raw-material index
ix13 = M.raw_index(t13)
ok(all(f['status'] in ('new', 'opened_old') for f in ix13['fragments']), 'index holds delivered fragments only')
ok(len(ix13['fragments']) + len(ix13['repeats']) == sum(len(st['docs']) for st in t13['stages']), 'every returned document indexed once')
fids = {f['fid']: f for f in ix13['fragments']}
ok(all(r['repeats_fragment'] in fids and 'text' not in r for r in ix13['repeats']), 'repeats point to a delivered fragment, carry no text')
r0 = ix13['repeats'][0]
ok(fids[r0['repeats_fragment']]['call'] == r0['doc_first_call'] < r0['call'], 'repeat refers to its first delivery')
ix03 = M.raw_index(t03)
fo = next(f for f in ix03['fragments'] if f['status'] == 'opened_old')
ok(fo['call'] > fo['doc_first_call'] and fo['text'] == od['text'], 'opened fragment indexed at its own call')


# ---------------------------------------------------------------- helpers for synthetic parses
def row(call, evidence=(), understanding=()):
    return {'call': call, 'why': '', 'plan_needs': [], 'plan_quote': [], 'targets': [],
            'evidence': list(evidence), 'understanding': list(understanding)}


def und(info, hint='', quotes=('x',)):
    return {'needs': [], 'object': '', 'text': 't', 'quotes': list(quotes), 'uses': [{'info': info, 'source_hint': hint}]}


def parse(tr, rows):
    n = len(tr['stages'])
    jobs = [{'job_id': f'w{i}', 'first': i, 'last': i} for i in range(1, n + 1)]
    p, _ = M47.merge_trajectory(tr, jobs, {f"w{r['call']}": {'rows': [r]} for r in rows})
    return p


def look(tr, p):
    M47.associate(tr, p)
    return M.raw_lookup(tr, p, M.raw_index(tr))


def distinctive(text, avoid_texts):
    """A name in `text` with raw weight >= 2 that appears in none of `avoid_texts`."""
    for w in M._raw_names(text):
        tw = dict(M.raw_terms(w))
        if tw and max(tw.values()) >= 2 and not any(N.present(w, a) for a in avoid_texts):
            return w
    return None


t8 = traj('new20c_08')
nd8 = nd('new20c_08')
ix8 = M.raw_index(t8)
F = ix8['fragments']

# ---------------------------------------------------------------- 5. time boundary: only material delivered at or before the row
fl = next(f for f in F if f['call'] >= 3 and distinctive(f['text'], [g['text'] for g in F if g['fid'] != f['fid']]))
nm = distinctive(fl['text'], [g['text'] for g in F if g['fid'] != fl['fid']])
p5 = parse(t8, [row(fl['call'] - 1, [], [und(f'{nm} 的信息')]), row(fl['call'], [], [und(f'{nm} 的信息')])])
look(t8, p5)
before = p5['steps'][0]['understanding'][0]['uses'][0]['raw_lookup']
at = p5['steps'][1]['understanding'][0]['uses'][0]['raw_lookup']
ok(before['status'] == 'raw_not_found' and not before['hits'], f'time boundary: later material found {before}')
ok(at['hits'] and at['hits'][0]['doc'] == fl['doc'] and at['hits'][0]['arrival'] == fl['stage'], f'material at the same row not found {at}')

# ---------------------------------------------------------------- 6. missing evidence: found in raw material although not in the ledger
p6 = parse(t8, [row(fl['call'] + 1, [], [und(f'{nm} 的信息')])])
st6 = look(t8, p6)
x6 = p6['steps'][0]['understanding'][0]['uses'][0]
ok(x6['status'] == 'not_found' and x6['raw_lookup']['hits'] and x6['raw_lookup']['hits'][0]['ledger_evidence'] == [],
   f'raw look-up must not depend on the ledger {x6}')
ok(st6['ledger_not_found_but_raw_found'] == 1 and st6['raw_hits_without_ledger_evidence'] >= 1, f'stats {st6}')
ok(x6['raw_lookup']['verified'] is False, 'raw look-up must be marked unverified')

# ---------------------------------------------------------------- 7. wrong source hint does not restrict the search
other = next(f for f in F if f['call'] <= fl['call'] and f['doc_key'] != fl['doc_key'] and not N.present(nm, f['text']))
p7 = parse(t8, [row(other['call'], [{'doc': other['doc'], 'needs': [], 'object': 'o', 'note': 'n', 'quotes': [other['text'][:40]]}]),
                row(fl['call'], [], [und(f'{nm} 的信息', hint=f"{other['stage']} {other['doc']}")])])
st7 = look(t8, p7)
x7 = p7['steps'][-1]['understanding'][0]['uses'][0]
ok(x7['status'] == 'located_source' and x7['located'][0]['doc'] == other['doc'], f'hint located {x7.get("located")}')
ok(x7['raw_lookup']['hits'] and x7['raw_lookup']['hits'][0]['doc'] == fl['doc'] and x7['raw_lookup']['top_hit_in_located_doc'] is False,
   f'raw search limited to the hinted document {x7["raw_lookup"]}')
ok(st7['located_source_but_raw_top_elsewhere'] == 1, f'stats {st7}')

# ---------------------------------------------------------------- 8. opened fragment: a fact arrives with the fragment that holds it
# (real opened fragments are short and carry no unique name, so a synthetic name is planted in one of them)
fake03 = copy.deepcopy(t03)
PLANT = 'Quorvane Halbrecht'
for st in fake03['stages']:
    for d in st['docs']:
        if st['n'] == fo['call'] and d['id'] == fo['doc']:
            d['text'] = d['text'] + ' ' + PLANT + ' is mentioned here.'
ok(not any(PLANT in d['text'] for st in t03['stages'] for d in st['docs']), 'test setup: planted name is new')
p8 = parse(fake03, [row(fo['call'] - 1, [], [und(f'{PLANT} 的信息')]), row(fo['call'], [], [und(f'{PLANT} 的信息')])])
look(fake03, p8)
b8 = p8['steps'][0]['understanding'][0]['uses'][0]['raw_lookup']
a8 = p8['steps'][1]['understanding'][0]['uses'][0]['raw_lookup']
ok(fo['call'] - 1 >= fo['doc_first_call'] and not b8['hits'], f'fact counted from the first delivery of the document {b8}')
ok(a8['hits'] and a8['hits'][0]['arrival'] == fo['stage'] and a8['hits'][0]['fragment_status'] == 'opened_old'
   and a8['hits'][0]['fragment'] == fo['fid'], f'opened fragment hit {a8}')

# ---------------------------------------------------------------- 9. years / generic words only -> no terms; codes / quoted titles kept
ok(M.raw_terms('1916 年 University School Company, 1975-2002 年') == [], 'years / generic words produce no terms')
ok(('A12-345', 3) in M.raw_terms('编号 A12-345 的记录') and ('Example Title Words', 3) in M.raw_terms('书名《Example Title Words》'), 'codes / titles')
ok(dict(M.raw_terms('Josée Marchand 的资料')).get('Josée Marchand') == 3, 'accented names kept whole')
ok(dict(M.raw_terms('Italy')).get('Italy') == 1, 'common place name alone is weak')
ok(M.raw_terms('All Books by Many Schools') == [], 'plural generic words produce no terms')
p9 = parse(t8, [row(5, [], [und('1907 年 University School Church')])])
look(t8, p9)
ok(p9['steps'][0]['understanding'][0]['uses'][0]['raw_lookup']['status'] == 'raw_no_terms', 'no-term status')

# ---------------------------------------------------------------- 10. B / C evidence merge: quotes, repeats, ids, columns 1/2/4
jobs13 = [j for j in JOBS if j['config'] == 'C' and j['pass'] == 'pass1' and j['tid'] == 'new20c_13']
base, _ = M.v47_parsed(t13, V47, 'pass1', 'new20c_13', j47)
d1 = next(d for d in t13['stages'][0]['docs'] if d['text'])
d2 = next(d for d in t13['stages'][1]['docs'] if s13[(2, d['id'])][0] == 'new' and d['text'])
rk, odoc = next((st['n'], d) for st in t13['stages'] for d in st['docs'] if s13[(st['n'], d['id'])][0] == 'old' and st['n'] <= 5)
good = {'doc': d1['id'], 'quotes': [d1['text'][:60]], 'needs': ['C1'], 'object': 'o', 'note': 'n'}
wrong_row = {'doc': d2['id'], 'quotes': [d2['text'][:60]], 'needs': [], 'object': 'o', 'note': 'n'}        # doc of row 2 cited at row 1
foreign = {'doc': d1['id'], 'quotes': [d2['text'][:60]], 'needs': [], 'object': 'o', 'note': 'n'}         # quote from another doc
on_old = {'doc': odoc['id'], 'quotes': [odoc['text'][:60]], 'needs': [], 'object': 'o', 'note': 'n'}
outs = {jobs13[0]['job_id']: {'rows': [{'call': 1, 'evidence': [good, wrong_row, foreign]},
                                       {'call': rk, 'evidence': [on_old], 'why': 'extra'}, {'call': 99, 'evidence': []}]},
        jobs13[1]['job_id']: None}
evr, dg = M.merge_evidence(t13, jobs13, outs, 'C')
kinds = [p['kind'] for p in dg['problems']]
ok('window_failed' in kinds and 'window_extra_row' in kinds and 'extra_field' in kinds, f'merge problems {kinds}')
ok(dg['evidence_items'] == 4 and dg['field_order_as_spec'] == 4, f"C field order count {dg['field_order_as_spec']}")
newp, cp = M.combine(t13, base, evr)
evs = [e for r in newp['steps'] for e in r['evidence']]
ok([e['id'] for e in evs] == ['E01', 'E02', 'E03', 'E04'], f"fresh evidence ids {[e['id'] for e in evs]}")
ok(M.cols124_identical(base, newp), 'columns 1/2/4 must equal the v4.7 baseline')
ok(all(set(x) == {'info', 'source_hint'} for r in newp['steps'] for u in r['understanding'] for x in u['uses']), 'stale association removed')
ok(all(not r['evidence'] for r in newp['steps'] if 6 <= r['call'] <= 11), 'failed window rows carry no evidence')
ck = M47.check(t13, nd('new20c_13'), newp)
kk = [(p['call'], p['kind']) for p in ck['problems']]
ok((1, 'evidence_doc_not_returned_here') in kk, 'evidence citing another row flagged')
ok(kk.count((1, 'evidence_quote_missing')) >= 1, 'quote from another document flagged')
ok((rk, 'evidence_on_old_doc') in kk, 'evidence on an omitted repeat flagged')
ok(ck['totals']['evidence_quote_exact'] >= 2, 'verbatim quotes verified')
# association is rebuilt against the new ids only (v4.7 base had stale fields after its own association)
stale = copy.deepcopy(base)
M47.associate(t13, stale)
newp2, _ = M.combine(t13, stale, evr)
M47.associate(t13, newp2)
ids = {e['id'] for r in newp2['steps'] for e in r['evidence']}
ok(all(c['evidence'] in ids for r in newp2['steps'] for u in r['understanding'] for x in u['uses'] for c in x['candidates']) and
   all(i in ids for r in newp2['steps'] for u in r['understanding'] for x in u['uses'] for l in x['located'] for i in l['evidence']),
   'association points only to the new evidence ids')

# ---------------------------------------------------------------- 11. end to end: four variants, nothing overwritten
with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, 'raw48')
    for j in JOBS:
        os.makedirs(os.path.join(raw, j['config'], j['pass']), exist_ok=True)
        if j['config'] == 'C' and j['job_id'].endswith('w02'):
            parsed = None                                           # a failed call
        else:
            tr = traj(j['tid'])
            parsed = {'rows': [{'call': k, 'evidence': [
                {'doc': d['id'], 'needs': [], 'object': 'o', 'note': 'n', 'quotes': [d['text'][:50]]}
                for d in tr['stages'][k - 1]['docs'][:1] if d['new'] and d['text']]} for k in j['rows']]}
        with open(os.path.join(raw, j['config'], j['pass'], f"{j['job_id']}.json"), 'w', encoding='utf-8') as fh:
            json.dump({'parsed': parsed}, fh, ensure_ascii=False)
    jp = os.path.join(tmp, 'jobs.jsonl')
    with open(jp, 'w', encoding='utf-8') as fh:
        for j in JOBS:
            fh.write(json.dumps(j, ensure_ascii=False) + '\n')
    out = os.path.join(tmp, 'out')
    rep = M.run(IN, MAN, NEEDS, V47, out, M.load_jsonl(jp), raw)
    for v in ('A_V47', 'A_V47_RAW', 'B', 'C'):
        for t in M.TIDS:
            for ps in ('pass1', 'pass2'):
                for sub, ext in (('LEDGERS', 'json'), ('NORMALISED', 'json'), ('CHAINS_FOR_CLAUDE', 'md')):
                    ok(os.path.exists(os.path.join(out, v, sub, ps, f'{t}.{ext}')), f'missing {v}/{sub}/{ps}/{t}')
                rec = rep['per_variant'][v][t][ps]
                ok(rec['columns_124_identical_to_v47'], f'{v} {t} {ps} columns 1/2/4 changed')
    for t in M.TIDS:
        ok(os.path.exists(os.path.join(out, 'RAW_INDEX', f'{t}.json')), f'raw index {t}')
        for ps in ('pass1', 'pass2'):
            ok(rep['per_variant']['A_V47'][t][ps]['identical_to_v47_out_ledger'] is True, f'A_V47 {t} {ps} differs from the v4.7 ledger')
            ok('raw_lookup' not in rep['per_variant']['A_V47'][t][ps] and 'raw_lookup' in rep['per_variant']['A_V47_RAW'][t][ps], 'raw only in RAW variants')
            ok('window_failed' in rep['per_variant']['C'][t][ps]['problems_by_kind'], f'C failed window reported {t}')
    with open(os.path.join(out, 'B', 'LEDGERS', 'pass1', 'new20c_18.json'), encoding='utf-8') as fh:
        lb = json.load(fh)
    ok('raw_lookup' in lb['association_semantics'] and lb['raw_index'] == 'RAW_INDEX/new20c_18.json', 'ledger semantics / raw index ref')
    with open(os.path.join(out, 'B', 'CHAINS_FOR_CLAUDE', 'pass1', 'new20c_18.md'), encoding='utf-8') as fh:
        mdb = fh.read()
    ok('### 原始材料回查（程序字符串匹配，只是回查候选，未核验语义）' in mdb and 'raw_lookup＝' in mdb, 'raw section rendered')
    with open(os.path.join(out, 'A_V47', 'CHAINS_FOR_CLAUDE', 'pass1', 'new20c_18.md'), encoding='utf-8') as fh:
        ok('原始材料回查' not in fh.read(), 'A_V47 rendering unchanged (no raw section)')
    ok(os.path.exists(os.path.join(out, 'NARR48_CHECKS.json')), 'checks file')

if fails:
    print('FAILED:')
    for x in fails:
        print(' -', x)
    sys.exit(1)
print('ALL TESTS PASSED')
