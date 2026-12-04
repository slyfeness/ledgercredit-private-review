"""Narr v4.7 (new M2): v4.6 with minimal fixes -- evidence selection / retrieval clues / needs binding / quotes
(prompt only) and a stricter historical-evidence candidate search plus a separate quote report (program).

v4.7 program changes against narr46.py (everything else is byte-for-byte the v4.6 logic):
  * associate(): each uses entry is matched on its own `info` only (not the whole understanding); evidence is
    matched on its verified verbatim quotes and the document title, never on the model-written note; plain years
    and generic words (University, School, Company ...) never create a candidate; time order kept.
  * located_source = document located only (semantics not verified); candidates = look-up candidates only;
    not_found does not mean "not adopted". None of them is a supervision event or a reward basis.
  * check(): every quote problem carries a look-up entry (segment + unit, or document + stage);
    a separate quote report (understanding without quote, plan / evidence / understanding quotes not found).

----- v4.6 docstring -----
Narr v4.6 (new M2): faithful, compact extraction with fixed reading ranges.

Kept from v4.5 (engineering): trajectory parsing, fixed reading ranges, independent multi-row windows,
query / return indexing, program-side quote location and checks, row -> generation-unit mapping,
ending / final / repeated-return records.

Changed in v4.6 (task):
  * no act field, no "one judgment per item", no "one proposition per evidence";
  * evidence = groups (doc, needs, object, note, quotes[]); understanding = natural process
    (needs, object, text, quotes[], uses[{info, source_hint}]);
  * E / J ids are assigned by the program (row order, then item order);
  * historical evidence association is built by the program after all windows are merged, with
    deterministic matching only (doc id / S<call> / title in source_hint; names and quote snippets).
    Three kinds are kept apart: located source reference, possible candidates, not found.
    Candidates are NOT verified adoption; M3 verifies.

Generation units (time alignment, as narr44): T0 -> S1; Tk (k<n) -> S(k+1); Tn -> F if submitted,
else tail S(n+1) if Tn is non-empty, else none. Evidence arrives at the tool stage S(k).

CLI:
  python narr47.py plan  <input_dir> <needs_dir> <tids> <out.json> [config ...]
  python narr47.py jobs  <input_dir> <needs_dir> <tids> <passes> <out_jobs.jsonl> <config>
  python narr47.py merge <input_dir> <manifest.json> <needs_dir> <jobs.jsonl> <raw47_dir> <out_dir>
        config = row | window:<budget_chars>:<max_rows>
        raw47_dir holds <pass>/<job_id>.json, each with a 'parsed' field (dict, or null when the call failed).
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr44 as N          # helpers only (segments, unit_of, ending, doc_status, fix_doc, locate, names, present ...)

DEFAULT_CONFIGS = ('row', 'window:24000:4', 'window:30000:5', 'window:40000:6')
SALT = 'ledger-n47-20261204-{pass_}-{job}'
DOCID = re.compile(r'(?<![0-9A-Za-z_:])((?:[A-Za-z0-9_]+:)?\d{3,}(?:@\d+)?)(?![0-9])')
STAGEREF = re.compile(r'\bS\s*(\d+)\b')
MAX_CANDIDATES = 5


def load_prompt():
    with open(os.path.join(HERE, 'PROMPT_NARR_V47.json'), encoding='utf-8') as f:
        return json.load(f)


def load_traj(input_dir, tid):
    with open(os.path.join(input_dir, f'{tid}.md'), encoding='utf-8') as f:
        return sc.parse_traj(f.read())


def strs(x):
    return [str(v).strip() for v in N.as_list(x) if str(v).strip()]


# ------------------------------------------------------------------ window rendering (as v4.5, labels adapted)

def history_text(traj, first):
    status = N.doc_status(traj)
    L = []
    for st in traj['stages'][:first - 1]:
        for d in st['docs']:
            s, _ = status[(st['n'], d['id'])]
            if s == 'new':
                L.append(f"S{st['n']} {d['id']} {d['title']}")
            elif s == 'opened_old':
                L.append(f"S{st['n']} {d['id']} {d['title']}（打开旧文档后显示的片段）")
    return '\n'.join(L) if L else '（无）'


def end_note(traj):
    n = len(traj['stages'])
    if traj['final']['submitted']:
        return '这是最后一段思考，之后正式交卷，提交内容：' + (traj['final']['text'] or '（空）')
    if N.unit_of(traj, n):
        return '这是最后一段思考，之后既没有调用工具也没有交卷（末尾未完成）'
    return '最后一次返回之后没有新的生成'


def render_window(traj, first, last):
    n = len(traj['stages'])
    status = N.doc_status(traj)
    seg = N.segments(traj)
    if first == 1:
        head = '#### T0：第 1 次调用前的思考 —— 第 1 行 why 的读取范围'
    else:
        head = (f'#### T{first - 1}：第 {first} 次调用前的思考 —— 第 {first} 行 why 的读取范围'
                f'（其中对第 {first - 1} 次返回的理解不在本次输出范围，不写）')
    L = [head, seg[f'T{first - 1}'].strip() or '（空）', '']
    for k in range(first, last + 1):
        st = traj['stages'][k - 1]
        L += [f'#### 第 {k} 行', f'##### Q{k}：实际查询 —— 第 {k} 行 targets 的读取范围']
        qs = st['queries']
        for i, q in enumerate(qs, 1):
            L.append(f"实际查询{'' if len(qs) == 1 else ' ' + str(i)}：{q}")
        if len(qs) > 1:
            L.append('（几个查询并行发出，返回合在一起列出，不要判断某篇文档来自哪个查询）')
        L.append(f'##### O{k}：本次返回 —— 第 {k} 行 evidence 的读取范围')
        if not st['docs']:
            L.append('（无返回）')
        for d in st['docs']:
            s, f = status[(k, d['id'])]
            if s == 'new':
                L += [f"文档 {d['id']} {d['title']}（新文档）", d['text']]
            elif s == 'opened_old':
                L += [f"文档 {d['id']} {d['title']}（打开第{f}次调用返回过的文档，本次显示的片段）", d['text']]
            else:
                L.append(f"文档 {d['id']} {d['title']}（第{d['first_step']}次调用已返回，内容略）")
        if k < last:
            tail = f'；其中的后续搜索计划主要用于第 {k + 1} 行 why'
        elif k < n:
            tail = f'；其中的后续搜索计划属于第 {k + 1} 行 why，不在本次输出范围'
        else:
            tail = '；后面没有调用，其中未执行的计划保留实际状态'
        L.append(f'##### T{k}：第 {k} 次返回后的思考 —— 第 {k} 行 understanding 的读取范围{tail}')
        L.append(seg[f'T{k}'].strip() or '（空）')
        if k == n:
            L.append(f'（{end_note(traj)}）')
        L.append('')
    return '\n'.join(L).rstrip() + '\n'


def window_messages(prompt, traj, needs, first, last):
    user = prompt['user'].format(n_calls=len(traj['stages']), first=first, last=last, m=last - first + 1,
                                 question=traj['question'], needs_text=N.needs_text(needs),
                                 history=history_text(traj, first), window_text=render_window(traj, first, last))
    return [{'role': 'system', 'content': prompt['system']}, {'role': 'user', 'content': user}]


# ------------------------------------------------------------------ batching (as v4.5)

def parse_config(cfg):
    if cfg == 'row':
        return {'mode': 'row', 'budget': None, 'max_rows': 1, 'name': 'row'}
    m = re.match(r'^window:(\d+):(\d+)$', cfg)
    if not m:
        raise ValueError(f'bad config {cfg!r}; use row or window:<budget_chars>:<max_rows>')
    return {'mode': 'window', 'budget': int(m.group(1)), 'max_rows': int(m.group(2)), 'name': cfg}


def user_chars(prompt, traj, needs, first, last):
    return len(window_messages(prompt, traj, needs, first, last)[1]['content'])


def windows(prompt, traj, needs, cfg):
    n = len(traj['stages'])
    out, k = [], 1
    while k <= n:
        last = k
        if cfg['mode'] == 'window':
            while last + 1 <= n and last + 2 - k <= cfg['max_rows'] \
                    and user_chars(prompt, traj, needs, k, last + 1) <= cfg['budget']:
                last += 1
        out.append((k, last))
        k = last + 1
    return out


def plan(input_dir, needs_dir, tids, configs=DEFAULT_CONFIGS):
    prompt = load_prompt()
    res = {'system_chars': len(prompt['system']), 'configs': {}}
    for c in configs:
        cfg = parse_config(c)
        per, allc = {}, []
        for tid in tids:
            traj = load_traj(input_dir, tid)
            needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
            ws = windows(prompt, traj, needs, cfg)
            chars = [user_chars(prompt, traj, needs, a, b) for a, b in ws]
            allc += chars
            per[tid] = {'rows': len(traj['stages']), 'calls': len(ws), 'windows': [f'{a}-{b}' for a, b in ws],
                        'user_chars_max': max(chars), 'user_chars_total': sum(chars)}
        res['configs'][c] = {'calls_per_pass': len(allc), 'user_chars_total': sum(allc), 'user_chars_max': max(allc),
                             'user_chars_mean': round(sum(allc) / len(allc)), 'per_trajectory': per}
    return res


def make_jobs(input_dir, needs_dir, tids, passes, cfg_name):
    prompt = load_prompt()
    cfg = parse_config(cfg_name)
    jobs = []
    for ps in passes:
        for tid in tids:
            traj = load_traj(input_dir, tid)
            needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
            for i, (a, b) in enumerate(windows(prompt, traj, needs, cfg), 1):
                jid = f'{tid}_w{i:02d}'
                msgs = window_messages(prompt, traj, needs, a, b)
                jobs.append({'pass': ps, 'tid': tid, 'job_id': jid, 'first': a, 'last': b, 'rows': list(range(a, b + 1)),
                             'config': cfg['name'], 'salt': SALT.format(pass_=ps, job=jid),
                             'user_chars': len(msgs[1]['content']), 'messages': msgs})
    return jobs


# ------------------------------------------------------------------ merge windows -> one parsed trajectory

def merge_trajectory(traj, jobs, outputs):
    """Returns ({'steps': [...]}, diag). E ids / J ids assigned here (row order, then item order)."""
    diag = {'windows': [], 'problems': []}

    def P(call, kind, msg):
        diag['problems'].append({'call': call, 'kind': kind, 'msg': msg})

    rows = {}
    for j in sorted(jobs, key=lambda x: x['first']):
        out = outputs.get(j['job_id'])
        got = N.items(out, 'rows') if isinstance(out, dict) else []
        diag['windows'].append({'job_id': j['job_id'], 'rows': f"{j['first']}-{j['last']}", 'ok': isinstance(out, dict),
                                'rows_returned': len(got)})
        if not isinstance(out, dict):
            P(j['first'], 'window_failed', f"{j['job_id']}（第 {j['first']}–{j['last']} 行）没有可用输出")
            continue
        for r in got:
            c = r.get('call')
            if isinstance(c, str) and c.strip().isdigit():
                c = int(c.strip())
            if not (isinstance(c, int) and j['first'] <= c <= j['last']):
                P(c, 'window_extra_row', f"{j['job_id']} 输出了不在本窗口的行 call={r.get('call')!r}，已丢弃")
                continue
            if c in rows:
                P(c, 'window_dup_row', f"{j['job_id']} 第 {c} 行重复，只保留第一项")
                continue
            rows[c] = (j['job_id'], r)

    steps, eno, jno = [], 0, 0
    for c in sorted(rows):
        jid, r = rows[c]
        tg = [{'needs': strs(t.get('needs', t.get('need'))), 'object': t.get('object', ''), 'limits': t.get('limits', '')}
              for t in N.items(r, 'targets')]
        evs = []
        for e in N.items(r, 'evidence'):
            eno += 1
            raw = e.get('doc', '')
            doc, how = N.fix_doc(traj, c, raw)
            if how != 'same':
                P(c, f'doc_{how}', f'E{eno:02d} 文档号 {raw!r} → {doc!r}')
            evs.append({'id': f'E{eno:02d}', 'doc': doc, 'needs': strs(e.get('needs')), 'object': e.get('object', ''),
                        'note': e.get('note', ''), 'quotes': strs(e.get('quotes', e.get('quote')))})
        us = []
        for u in N.items(r, 'understanding'):
            jno += 1
            uses = []
            for x in N.as_list(u.get('uses')):
                if isinstance(x, dict):
                    item = {'info': str(x.get('info', '') or '').strip(), 'source_hint': str(x.get('source_hint', '') or '').strip()}
                else:
                    item = {'info': str(x).strip(), 'source_hint': ''}
                if item['info'] or item['source_hint']:
                    uses.append(item)
            us.append({'id': f'J{jno:02d}', 'needs': strs(u.get('needs')), 'object': u.get('object', ''),
                       'text': u.get('text', ''), 'quotes': strs(u.get('quotes', u.get('quote'))), 'uses': uses})
        steps.append({'call': c, 'job_id': jid, 'why': r.get('why', ''), 'plan_needs': strs(r.get('plan_needs')),
                      'plan_quote': strs(r.get('plan_quote')), 'targets': tg, 'evidence': evs, 'understanding': us})
    return {'steps': steps}, diag


# ------------------------------------------------------------------ locations

def find_loc(quote, text):
    q = str(quote or '').strip()
    if not q or not text:
        return {'start': None, 'match': None}
    i = text.find(q)
    if i >= 0:
        return {'start': i, 'match': 'exact'}
    m = re.search(r'\s+'.join(map(re.escape, q.split())), text, re.I)
    if m:
        return {'start': m.start(), 'match': 'exact_ws'}
    return {'start': None, 'match': N.locate(q, text)}


def stage_doc(traj, k, did):
    st = traj['stages'][k - 1]
    return next((x for x in st['docs'] if x['id'] == did), None) or \
        next((x for x in st['docs'] if sc.doc_key(x['id']) == sc.doc_key(str(did))), None)


# ------------------------------------------------------------------ checks (report only)

KEYS = ('rows_expected', 'rows_present', 'rows_missing', 'rows_extra', 'targets', 'evidence', 'understanding',
        'bad_need', 'plan_quotes', 'plan_quote_missing', 'why_borrows_query',
        'evidence_doc_not_returned_here', 'evidence_on_old_doc', 'evidence_no_quote',
        'evidence_quotes', 'evidence_quote_exact', 'evidence_quote_near', 'evidence_quote_missing', 'evidence_name_not_in_doc',
        'u_on_empty_segment', 'u_no_quote', 'u_quotes', 'u_quote_exact', 'u_quote_near', 'u_quote_missing',
        'u_name_not_in_thinking', 'uses')


def check(traj, needs, parsed):
    n = len(traj['stages'])
    seg = N.segments(traj)
    legal = set(N.need_ids(needs)) | set(N.SPECIAL_NEEDS)
    status = N.doc_status(traj)
    qn = traj['question'] + '\n' + N.needs_text(needs)
    tot = {k: 0 for k in KEYS}
    probs = []

    def P(call, kind, msg, lookup=None):
        probs.append({'call': call, 'kind': kind, 'msg': msg, **({'lookup': lookup} if lookup else {})})
        tot[kind] = tot.get(kind, 0) + 1

    def seg_at(j):
        return {'segment': f'T{j}', 'unit': N.unit_of(traj, j)}

    def need_ok(k, where, xs):
        for x in xs:
            if x not in legal:
                P(k, 'bad_need', f'{where} 需求编号不合法：{x!r}')

    def qhow(q, text):
        h = find_loc(q, text)['match']
        return 'exact' if h in ('exact', 'exact_ws') else h

    calls = [r.get('call') for r in N.items(parsed, 'steps')]
    tot['rows_expected'] = n
    tot['rows_present'] = sum(1 for c in set(calls) if isinstance(c, int) and 1 <= c <= n)
    for k in range(1, n + 1):
        if k not in calls:
            P(k, 'rows_missing', f'缺第 {k} 行')
    for c in calls:
        if not (isinstance(c, int) and 1 <= c <= n) or calls.count(c) > 1:
            P(c, 'rows_extra', f'多余或重复的行 call={c!r}')
    for r in N.items(parsed, 'steps'):
        k = r.get('call')
        if not (isinstance(k, int) and 1 <= k <= n):
            continue
        st = traj['stages'][k - 1]
        pre, tk = seg[f'T{k - 1}'], seg[f'T{k}']
        need_ok(k, 'plan_needs', r.get('plan_needs') or [])
        for q in r.get('plan_quote') or []:
            tot['plan_quotes'] += 1
            if not qhow(q, pre):
                P(k, 'plan_quote_missing', f'plan_quote 在 T{k - 1} 中找不到：{q[:80]}', seg_at(k - 1))
        query = ' '.join(st['queries'])
        for w in N.names(r.get('why', '')):
            if not N.present(w, pre + '\n' + qn) and N.present(w, query):
                P(k, 'why_borrows_query', f'why 里的「{w}」只出现在实际查询里，T{k - 1} 中没有')
        for t in r.get('targets') or []:
            tot['targets'] += 1
            need_ok(k, 'targets', t.get('needs') or [])
        for e in r.get('evidence') or []:
            tot['evidence'] += 1
            need_ok(k, e['id'], e.get('needs') or [])
            d = stage_doc(traj, k, e['doc'])
            if d is None:
                P(k, 'evidence_doc_not_returned_here', f"{e['id']} 的文档 {e['doc']} 不在第 {k} 次返回中")
                texts = [x['text'] for x in st['docs'] if x['text']]
            else:
                if status.get((k, d['id']), ('new',))[0] == 'old':
                    P(k, 'evidence_on_old_doc', f"{e['id']} 的文档 {e['doc']} 本次是旧文档（内容略）")
                texts = [d['text']]
            if not e.get('quotes'):
                P(k, 'evidence_no_quote', f"{e['id']} 没有原文片段", {'doc': e['doc'], 'stage': f'S{k}'})
            for q in e.get('quotes') or []:
                tot['evidence_quotes'] += 1
                how = None
                for t in texts:
                    how = qhow(q, t) or how
                    if how == 'exact':
                        break
                if how == 'exact':
                    tot['evidence_quote_exact'] += 1
                elif how == 'near':
                    tot['evidence_quote_near'] += 1
                else:
                    P(k, 'evidence_quote_missing', f"{e['id']} 的原文片段在对应文档中找不到：{q[:80]}", {'doc': e['doc'], 'stage': f'S{k}'})
            for w in N.names(e.get('note', '')):
                if not any(N.present(w, t) for t in texts) and not N.present(w, d['title'] if d else ''):
                    P(k, 'evidence_name_not_in_doc', f"{e['id']} 的概括写到「{w}」，对应文档里没有")
        us = r.get('understanding') or []
        if us and not tk.strip():
            P(k, 'u_on_empty_segment', f'T{k} 为空，understanding 却有 {len(us)} 项')
        upto = '\n'.join(seg.get(f'T{j}', '') for j in range(0, k + 1))
        for u in us:
            tot['understanding'] += 1
            tot['uses'] += len(u.get('uses') or [])
            need_ok(k, u['id'], u.get('needs') or [])
            if not u.get('quotes'):
                P(k, 'u_no_quote', f"{u['id']} 没有思考原文片段", seg_at(k))
            for q in u.get('quotes') or []:
                tot['u_quotes'] += 1
                how = qhow(q, tk)
                if how == 'exact':
                    tot['u_quote_exact'] += 1
                elif how == 'near':
                    tot['u_quote_near'] += 1
                else:
                    P(k, 'u_quote_missing', f"{u['id']} 的原文片段在 T{k} 中找不到：{q[:80]}", seg_at(k))
            for w in N.names(u.get('text', '')):
                if not N.present(w, upto + '\n' + qn):
                    P(k, 'u_name_not_in_thinking', f"{u['id']} 写到「{w}」，截至 T{k} 的思考、题目和需求里都没有")
    return {'totals': tot, 'problems': probs}


# ------------------------------------------------------------------ historical evidence association (deterministic)

def _docs_upto(traj, k):
    """Docs visible up to and including return k: {doc_key: (first_call, id, title)} (first visibility)."""
    out = {}
    for st in traj['stages'][:k]:
        for d in st['docs']:
            out.setdefault(sc.doc_key(d['id']), (st['n'], d['id'], d['title']))
    return out


def resolve_source(traj, k, hint):
    """Docs named by a source hint: doc ids, 'S<m> ...' stage refs, or a returned document title."""
    h = (hint or '').strip()
    if not h:
        return []
    vis = _docs_upto(traj, k)
    found = []
    stages = [int(m) for m in STAGEREF.findall(h) if 1 <= int(m) <= k]
    for m in DOCID.finditer(h):
        key = sc.doc_key(m.group(1))
        if key in vis and key not in found:
            found.append(key)
    hf = h.casefold()
    for key, (f, did, title) in vis.items():
        t = (title or '').strip().casefold()
        if key not in found and len(t) >= 4 and (t in hf or (len(hf) >= 6 and hf in t)):
            found.append(key)
    if stages:
        in_stage = {sc.doc_key(d['id']) for s in stages for d in traj['stages'][s - 1]['docs']}
        narrowed = [x for x in found if x in in_stage]
        found = narrowed if narrowed else found
    return found


GENERIC = {w.casefold() for w in (
    'University', 'College', 'School', 'Academy', 'Institute', 'Company', 'Corporation', 'Group', 'Society',
    'Association', 'Foundation', 'Museum', 'Library', 'Hospital', 'Church', 'Chapel', 'Cathedral', 'Department',
    'Records', 'Press', 'House', 'Hall', 'Center', 'Centre', 'Award', 'Prize', 'National', 'International',
    'American', 'British', 'English', 'French', 'German', 'Royal', 'Saint', 'Street', 'City', 'County', 'State',
    'River', 'Lake', 'Mount', 'North', 'South', 'East', 'West', 'New', 'Old', 'Catholic', 'Wikipedia',
    'The', 'Sister', 'Sisters', 'Brother', 'Brothers', 'Mother', 'Father', 'Rev', 'Reverend', 'Order', 'Convent',
    'Mission', 'Parish', 'Family', 'Club', 'Team', 'Party', 'Film', 'Album', 'Book', 'Novel', 'Series',
    'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
    'December')}
YEAR = re.compile(r'^\d{4}s?$')
ASSOC_SEMANTICS = {
    'located_source': '来源提示定位到了一篇已返回的文档；只代表文档定位成功，不代表该文档支持全部采用信息，未核验语义',
    'candidates': '按名称或原文片段找到的回查候选；不是已核验的采用关系',
    'not_found': '暂未找到对应证据；不代表 Agent 没有采用证据',
    'use': '以上状态都不是 M4 的监督事件或奖励依据',
}


def _names(text):
    return [w for w in N.names(text) if len(w) >= 3]


def match_terms(info):
    """Distinctive terms of one uses entry: (term, weight). Years and generic words are dropped;
    a multi-word name counts as a phrase (if it has a non-generic word) and by its surname-like last word."""
    out = []
    for w in _names(info):
        if YEAR.match(w):
            continue
        words = w.split()
        while len(words) > 1 and words[0].casefold() in ('the', 'a', 'an'):
            words = words[1:]
        w = ' '.join(words)
        distinct = [x for x in words if x.casefold() not in GENERIC and len(x) >= 3]
        if not distinct:
            continue
        if len(words) == 1:
            out.append((w, 2 if len(w) >= 5 else 1))
        else:
            out.append((w, 3))
            last = words[-1]
            if last.casefold() not in GENERIC and len(last) >= 4:
                out.append((last, 2))
    seen, res = set(), []
    for t, wt in out:
        if t.casefold() not in seen:
            seen.add(t.casefold())
            res.append((t, wt))
    return res


def evidence_basis(traj, c, e):
    """Text a candidate may be matched on: verified verbatim quotes + document title; the object only when no quote
    verifies. The model-written note is never used."""
    d = stage_doc(traj, c, e['doc'])
    txt = d['text'] if d else ''
    good = [q for q in e.get('quotes') or [] if find_loc(q, txt)['match'] in ('exact', 'exact_ws')]
    title = d['title'] if d else ''
    if good:
        return ' '.join(good + [title]), good, 'quotes'
    return ' '.join([str(e.get('object', '')), title]), [], 'object_fallback'


def associate(traj, parsed):
    """For every uses entry, status in {'located_source', 'candidates', 'not_found'} (see ASSOC_SEMANTICS).
    Each uses entry is matched on its own info; only evidence that arrived at or before this row is considered."""
    ev = [(r['call'], e) for r in N.items(parsed, 'steps') for e in r.get('evidence') or []]
    basis = {e['id']: evidence_basis(traj, c, e) for c, e in ev}
    stats = {'uses': 0, 'located_source': 0, 'candidates': 0, 'not_found': 0}
    for r in N.items(parsed, 'steps'):
        k = r['call']
        for u in r.get('understanding') or []:
            for x in u.get('uses') or []:
                stats['uses'] += 1
                keys = resolve_source(traj, k, x['source_hint'])
                vis = _docs_upto(traj, k)
                located = [{'doc': vis[key][1], 'first_stage': f'S{vis[key][0]}', 'verified': False,
                            'evidence': [e['id'] for c, e in ev if c <= k and sc.doc_key(str(e['doc'])) == key]}
                           for key in keys]
                in_located = {i for l in located for i in l['evidence']}
                terms = match_terms(x['info'])
                info_l = N.loose(x['info'])
                cands = []
                for c, e in ev:
                    if c > k or e['id'] in in_located:
                        continue
                    blob, good, how = basis[e['id']]
                    hits = [(t, wt) for t, wt in terms if N.present(t, blob)]
                    snip = any(len(N.loose(q)) >= 25 and N.loose(q) in info_l for q in good)
                    score = sum(wt for _, wt in hits) + (3 if snip else 0)
                    if score >= 2:
                        cands.append({'evidence': e['id'], 'arrival': f'S{c}', 'basis': how,
                                      'matched': [t for t, _ in hits] + (['原文片段'] if snip else []), 'score': score})
                cands.sort(key=lambda z: (-z['score'], int(z['arrival'][1:])))
                x['located'] = located
                x['candidates'] = cands[:MAX_CANDIDATES]
                x['status'] = 'located_source' if located else ('candidates' if x['candidates'] else 'not_found')
                stats[x['status']] += 1
    return stats


# ------------------------------------------------------------------ ledger

def build_ledger(traj, needs, parsed, stop=None):
    n = len(traj['stages'])
    seg = N.segments(traj)
    status = N.doc_status(traj)
    ev, cog, searches = [], [], []
    for r in N.items(parsed, 'steps'):
        k = r['call']
        if not (isinstance(k, int) and 1 <= k <= n):
            continue
        st = traj['stages'][k - 1]
        searches.append({'stage': f'S{k}', 'queries': st['queries'], 'targets': r.get('targets') or [],
                         'why': r.get('why', ''), 'plan_needs': r.get('plan_needs') or [],
                         'plan_from': f'T{k - 1}', 'plan_from_unit': N.unit_of(traj, k - 1),
                         'plan_quote': r.get('plan_quote') or [],
                         'plan_quote_loc': [dict(find_loc(q, seg[f'T{k - 1}']), segment=f'T{k - 1}') for q in r.get('plan_quote') or []]})
        for e in r.get('evidence') or []:
            d = stage_doc(traj, k, e['doc'])
            ev.append({'id': e['id'], 'needs': e['needs'], 'object': e['object'], 'note': e['note'],
                       'arrival': f'S{k}', 'arrival_call': k, 'doc': e['doc'], 'title': d['title'] if d else '',
                       'quotes': e['quotes'],
                       'quote_loc': [dict(find_loc(q, d['text'] if d else ''), doc=d['id'] if d else e['doc']) for q in e['quotes']],
                       'related_cognition': {'located': [], 'candidate': []}})
        unit = N.unit_of(traj, k)
        for u in r.get('understanding') or []:
            cog.append({'id': u['id'], 'needs': u['needs'], 'object': u['object'], 'text': u['text'],
                        'unit': unit, 'segment': f'T{k}', 'after_return_of': f'S{k}', 'quotes': u['quotes'],
                        'quote_loc': [dict(find_loc(q, seg[f'T{k}']), segment=f'T{k}') for q in u['quotes']],
                        'uses': u.get('uses') or []})
    byid = {e['id']: e for e in ev}
    for j in cog:
        for x in j['uses']:
            for l in x.get('located') or []:
                for i in l['evidence']:
                    if i in byid and f"{j['id']}@{j['unit']}" not in byid[i]['related_cognition']['located']:
                        byid[i]['related_cognition']['located'].append(f"{j['id']}@{j['unit']}")
            for c in x.get('candidates') or []:
                if c['evidence'] in byid and f"{j['id']}@{j['unit']}" not in byid[c['evidence']]['related_cognition']['candidate']:
                    byid[c['evidence']]['related_cognition']['candidate'].append(f"{j['id']}@{j['unit']}")
    index = [{'need': nd['id'], 'text': nd['text'],
              'evidence': [f"{e['id']}@{e['arrival']}" for e in ev if nd['id'] in e['needs']],
              'judgments': [f"{j['id']}@{j['unit']}" for j in cog if nd['id'] in j['needs']]}
             for nd in needs.get('needs') or []]
    index.append({'need': '（未对应需求）', 'text': '需求留空或为需求外／暂无法对应',
                  'evidence': [f"{e['id']}@{e['arrival']}" for e in ev if not set(e['needs']) & set(N.need_ids(needs))],
                  'judgments': [f"{j['id']}@{j['unit']}" for j in cog if not set(j['needs']) & set(N.need_ids(needs))]})
    repeats = []
    for st in traj['stages']:
        for d in st['docs']:
            s_, f = status[(st['n'], d['id'])]
            if s_ == 'old':
                repeats.append({'stage': f"S{st['n']}", 'doc': d['id'], 'title': d['title'], 'first': f'S{f}',
                                'evidence': [e['id'] for e in ev if e['arrival_call'] == f and sc.doc_key(str(e['doc'])) == sc.doc_key(d['id'])]})
    rowmap = [{'row': k, 'why': {'segment': f'T{k - 1}', 'unit': N.unit_of(traj, k - 1)},
               'targets': {'source': f'Q{k}', 'queries': traj['stages'][k - 1]['queries'], 'stage': f'S{k}'},
               'evidence': {'source': f'O{k}', 'stage': f'S{k}',
                            'docs': [{'id': d['id'], 'status': status[(k, d['id'])][0]} for d in traj['stages'][k - 1]['docs']]},
               'understanding': {'segment': f'T{k}', 'unit': N.unit_of(traj, k)}} for k in range(1, n + 1)]
    return {'trajectory': traj['id'], 'question': traj['question'], 'needs': needs.get('needs') or [],
            'weight_each': needs.get('weight_each', ''), 'evidence': ev, 'cognition': cog, 'searches': searches,
            'index': index, 'repeats': repeats, 'rowmap': rowmap, 'ending': N.ending(traj, stop),
            'association_semantics': ASSOC_SEMANTICS,
            'arrival': {e['id']: e['arrival'] for e in ev}}


# ------------------------------------------------------------------ rendering

def _uses_cell(j):
    out = []
    for x in j['uses']:
        s = N.cell(x['info']) + (f"〔来源线索：{N.cell(x['source_hint'])}〕" if x['source_hint'] else '')
        if x.get('status') == 'located_source':
            s += '→已定位来源文档（未核验语义）' + '；'.join(f"{l['doc']}（{l['first_stage']}，{'/'.join(l['evidence']) or '该文档未提取证据'}）" for l in x['located'])
        if x.get('candidates'):
            s += '→回查候选（未核验）' + '/'.join(f"{c['evidence']}@{c['arrival']}" for c in x['candidates'])
        if x.get('status') == 'not_found':
            s += '→尚未找到对应证据（不等于没有采用）'
        out.append(s)
    return '；'.join(out) or '未填写（不等于没有采用）'


def render_chain_md(traj, needs, parsed, led, chk, merge_problems, label=''):
    n = len(traj['stages'])
    status = N.doc_status(traj)
    rows = {r['call']: r for r in N.items(parsed, 'steps')}
    L = [f"# {traj['id']}{('（' + label + '）') if label else ''}", '', '## 原题', traj['question'], '',
         '## 原题信息需求', '', '| 编号 | 需求 | 完整预算 |', '| --- | --- | --- |']
    L += [f"| {nd['id']} | {N.cell(nd['text'])} | {N.cell(nd.get('budget', ''))} |" for nd in needs.get('needs') or []]
    L += ['', '## 四列思维链', '', '第四列是本次返回之后的思考，括号里是它实际所属的生成单元。', '',
          '| 次 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |', '| --- | --- | --- | --- | --- |']
    for k in range(1, n + 1):
        st = traj['stages'][k - 1]
        r = rows.get(k, {})
        why = N.cell(r.get('why', '')) or '（缺）'
        tg = '；'.join(f"{'/'.join(t['needs']) or '—'} {N.cell(t['object'])}" + (f"（限定：{N.cell(t['limits'])}）" if str(t.get('limits', '')).strip() else '')
                      for t in r.get('targets') or []) or '（缺）'
        q = '；'.join(N.cell(x) for x in st['queries'])
        newc = sum(1 for d in st['docs'] if status[(k, d['id'])][0] != 'old')
        reps = [x for x in led['repeats'] if x['stage'] == f'S{k}']
        evs = '；'.join(f"{e['id']} {N.cell(e['note'])}" for e in r.get('evidence') or []) or '无相关内容'
        old = ('：' + '、'.join(f"{x['doc']} 见 {x['first']}" + (f"（{'/'.join(x['evidence'])}）" if x['evidence'] else '') for x in reps)) if reps else ''
        got = f"{evs}（新 {newc} 篇，旧 {len(reps)} 篇{N.cell(old)}）"
        unit = N.unit_of(traj, k)
        us = r.get('understanding') or []
        if unit is None:
            und = '无后续处理机会（返回之后没有新的生成）'
        elif not us:
            und = f'（返回后没有思考或未记录）（{unit}）'
        else:
            und = ' '.join(f"{u['id']}【{'/'.join(u['needs'])}】{N.cell(u['text'])}" if u['needs'] else f"{u['id']} {N.cell(u['text'])}"
                           for u in us) + f'（{unit}）'
        L.append(f"| S{k} | {why} | {q} → {tg} | {got} | {und} |")
    e = led['ending']
    L += ['', '## 终局', ('已提交：' + N.cell(e['answer'])) if e['submitted'] else '未有效交卷', f"日志终止原因：{e['stop']}。{e['note']}。", '',
          '## 证据与认知账本', '', '### 证据历史', '',
          '| 证据 ID | 需求 | 候选／对象 | 首次到达 | 返回文档 | 材料实际表达 | 原文片段 | 相关认知（来源已定位／候选未核验） |',
          '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for x in led['evidence']:
        rc = x['related_cognition']
        rel = '；'.join(s for s in (('已定位 ' + ', '.join(rc['located'])) if rc['located'] else '',
                                    ('候选 ' + ', '.join(rc['candidate'])) if rc['candidate'] else '') if s) or '无'
        L.append(f"| {x['id']} | {', '.join(x['needs']) or '—'} | {N.cell(x['object'])} | {x['arrival']} | {N.cell(x['doc'])} {N.cell(x['title'])} | "
                 f"{N.cell(x['note'])} | {' ／ '.join(N.cell(q) for q in x['quotes']) or '（无）'} | {rel} |")
    L += ['', '### 实际认知与采用历史', '',
          '关联状态说明：' + '；'.join(f"{k}＝{v}" for k, v in ASSOC_SEMANTICS.items()) + '。', '',
          '| 判断 ID | 需求 | 候选／对象 | 真实生成位置 | 模型实际认知过程 | 采用信息与证据关联 | 生成段原文片段 |', '| --- | --- | --- | --- | --- | --- | --- |']
    for j in led['cognition']:
        L.append(f"| {j['id']} | {', '.join(j['needs']) or '—'} | {N.cell(j['object'])} | {j['unit']} | {N.cell(j['text'])} | {_uses_cell(j)} | "
                 f"{' ／ '.join(N.cell(q) for q in j['quotes']) or '（无）'} |")
    L += ['', '### 搜索历史', '', '| 次 | 实际查询 | 搜索目标需求 | 计划相关需求 | 计划原话（所在单元） |', '| --- | --- | --- | --- | --- |']
    for s in led['searches']:
        L.append(f"| {s['stage']} | {'；'.join(N.cell(q) for q in s['queries'])} | {', '.join(sorted({x for t in s['targets'] for x in t['needs']})) or '—'} | "
                 f"{', '.join(s['plan_needs']) or '未说明'} | {'；'.join('「' + N.cell(q) + '」' for q in s['plan_quote']) or '思考中没有说明'}（{s['plan_from_unit']}） |")
    L += ['', '### 按需求组织的索引', '', '| 需求 | 相关证据 | 实际认知 |', '| --- | --- | --- |']
    L += [f"| {i['need']} {N.cell(i['text'])} | {', '.join(i['evidence']) or '未记录'} | {', '.join(i['judgments']) or '未记录'} |" for i in led['index']]
    L += ['', '### 重复返回（引用历史记录）', '']
    L += [f"- {x['stage']}：{x['doc']} {N.cell(x['title'])}，首次 {x['first']}，当时证据 {'/'.join(x['evidence']) or '无'}" for x in led['repeats']] or ['- 无']
    L += ['', '## 程序核对疑点（只是疑点，不等于错误）', '']
    def _lk(p):
        lk = p.get('lookup') or {}
        if 'segment' in lk:
            return f"｜回查：{lk['segment']}（{lk.get('unit') or '无生成单元'}）"
        if 'doc' in lk:
            return f"｜回查：文档 {lk['doc']}（{lk['stage']}）"
        return ''
    L += [f"- 第 {p['call']} 行｜{p['kind']}｜{p['msg']}{_lk(p)}" for p in merge_problems + chk['problems']] or ['- 无']
    return '\n'.join(L) + '\n'


# ------------------------------------------------------------------ merge CLI

def quote_report(tot):
    return {'understanding_records': tot['understanding'], 'understanding_without_quote': tot['u_no_quote'],
            'plan_quotes': tot['plan_quotes'], 'plan_quotes_not_found': tot['plan_quote_missing'],
            'evidence_quotes': tot['evidence_quotes'], 'evidence_quotes_not_found': tot['evidence_quote_missing'],
            'evidence_quotes_near_only': tot['evidence_quote_near'],
            'understanding_quotes': tot['u_quotes'], 'understanding_quotes_not_found': tot['u_quote_missing'],
            'understanding_quotes_near_only': tot['u_quote_near'],
            'note': 'near = 近似匹配，不是逐字原文；不自动生成替代引用，不因引用问题重新调用模型'}


def merge(input_dir, manifest, needs_dir, jobs_path, raw_dir, out_dir):
    with open(jobs_path, encoding='utf-8') as f:
        jobs = [json.loads(x) for x in f if x.strip()]
    report = {'config': sorted({j['config'] for j in jobs}), 'per_pass_totals': {}, 'per_pass_merge': {}, 'per_trajectory': {}}
    for ps in sorted({j['pass'] for j in jobs}):
        tot = {k: 0 for k in KEYS}
        mt = {'calls': 0, 'calls_ok': 0, 'evidence': 0, 'cognition': 0, 'association': {'uses': 0, 'located_source': 0, 'candidates': 0, 'not_found': 0},
              'merge_problems': {}}
        for tid in sorted({j['tid'] for j in jobs if j['pass'] == ps}):
            tj = [j for j in jobs if j['pass'] == ps and j['tid'] == tid]
            outs = {}
            for j in tj:
                p = os.path.join(raw_dir, ps, f"{j['job_id']}.json")
                rec = None
                if os.path.exists(p):
                    with open(p, encoding='utf-8') as f:
                        rec = json.load(f)
                outs[j['job_id']] = rec.get('parsed') if isinstance(rec, dict) else None
            traj = load_traj(input_dir, tid)
            needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
            parsed, diag = merge_trajectory(traj, tj, outs)
            astats = associate(traj, parsed)
            chk = check(traj, needs, parsed)
            led = build_ledger(traj, needs, parsed, N.load_stop(manifest, tid))
            for k, v in chk['totals'].items():
                tot[k] = tot.get(k, 0) + v
            mt['calls'] += len(tj)
            mt['calls_ok'] += sum(1 for w in diag['windows'] if w['ok'])
            mt['evidence'] += len(led['evidence'])
            mt['cognition'] += len(led['cognition'])
            for k, v in astats.items():
                mt['association'][k] += v
            for p in diag['problems']:
                mt['merge_problems'][p['kind']] = mt['merge_problems'].get(p['kind'], 0) + 1
            report['per_trajectory'].setdefault(tid, {})[ps] = {
                'calls': len(tj), 'windows': diag['windows'], 'merge_problems': diag['problems'], 'association': astats,
                'problems': chk['problems'], 'totals': chk['totals'],
                'n_evidence': len(led['evidence']), 'n_cognition': len(led['cognition'])}
            for sub, obj in (('LEDGERS', led), ('NORMALISED', parsed)):
                os.makedirs(os.path.join(out_dir, sub, ps), exist_ok=True)
                with open(os.path.join(out_dir, sub, ps, f'{tid}.json'), 'w', encoding='utf-8') as f:
                    json.dump(obj, f, ensure_ascii=False, indent=1)
            os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', ps), exist_ok=True)
            with open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', ps, f'{tid}.md'), 'w', encoding='utf-8') as f:
                f.write(render_chain_md(traj, needs, parsed, led, chk, diag['problems'], ps))
        report['per_pass_totals'][ps] = tot
        report['per_pass_merge'][ps] = mt
        report.setdefault('per_pass_quote_report', {})[ps] = quote_report(tot)
    with open(os.path.join(out_dir, 'NARR47_CHECKS.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return report


def _tids(s):
    return [t for t in s.split(',') if t]


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'plan' and len(a) >= 5:
        r = plan(a[1], a[2], _tids(a[3]), a[5:] or DEFAULT_CONFIGS)
        with open(a[4], 'w', encoding='utf-8') as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
        print(f"system prompt chars {r['system_chars']}")
        for c, v in r['configs'].items():
            print(f"{c:<18} calls/pass {v['calls_per_pass']:>4}  user chars total {v['user_chars_total']:>8}  max {v['user_chars_max']:>6}")
            for tid in _tids(a[3]):
                p = v['per_trajectory'][tid]
                print(f"   {tid} calls {p['calls']} windows {' '.join(p['windows'])}")
    elif a[0] == 'jobs' and len(a) == 7:
        jobs = make_jobs(a[1], a[2], _tids(a[3]), _tids(a[4]), a[6])
        with open(a[5], 'w', encoding='utf-8') as f:
            for j in jobs:
                f.write(json.dumps(j, ensure_ascii=False) + '\n')
        print(f'{len(jobs)} jobs written to {a[5]}')
    elif a[0] == 'merge' and len(a) == 7:
        os.makedirs(a[6], exist_ok=True)
        r = merge(*a[1:7])
        print(json.dumps({'totals': r['per_pass_totals'], 'merge': r['per_pass_merge']}, ensure_ascii=False, indent=1))
    else:
        sys.exit(__doc__)
