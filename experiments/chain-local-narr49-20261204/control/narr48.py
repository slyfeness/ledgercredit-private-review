"""Narr v4.8 (M2): independent evidence extraction experiment (configs B / C) + raw-material look-up.

What v4.8 adds on top of the frozen v4.7 program (narr47.py, imported unchanged):

  1. Independent evidence extraction (configs B, C).
     Each request holds ONLY: the question, the frozen needs table, and the actual tool returns of the window rows
     (call position, document id, title, delivered text). No queries, no pre/post-call thinking, no final answer,
     no candidates, no adoption information, nothing from other windows. Repeated documents keep the program's
     "content omitted" marker; a fragment delivered by opening an old document is shown as newly delivered material.
     Windows are the frozen v4.7 row ranges (not re-split). B and C differ only in the system-prompt addendum.
     Output per row: {"call", "evidence": [{doc, needs, object, note, quotes}]} (C: doc, quotes, needs, object, note).

  2. Combination. B / C evidence replaces column 3; columns 1, 2, 4 (why, plan_needs, plan_quote, targets,
     understanding) are taken from the same pass of the v4.7 run, rebuilt from its RAW47 outputs with narr47.
     Evidence ids are re-assigned (row order, then item order); association and look-up are rebuilt from scratch.

  3. Raw-material index and look-up (no model calls).
     Index = every actually delivered fragment (trajectory, call, position in the return, doc id, title, delivered
     text, new / opened-old) plus repeat records pointing to the fragment they repeat. For every uses entry the
     program searches the fragments delivered at or before that row (Tk follows return k) for distinctive terms of
     its own info (multi-word names, distinctive single names, codes such as catalogue numbers, quoted phrases);
     plain years and generic words never match on their own. It runs for every uses entry, whatever its ledger
     status (a source hint may be wrong). Hits are look-up candidates only: not verified evidence, not adoption,
     never written back as evidence, never a reward event. M3 verifies.

Four ledgers are written side by side (none overwrites another):
  A_V47      the v4.7 ledger, recomputed from RAW47 and compared with the v4.7 OUT/LEDGERS file;
  A_V47_RAW  the same ledger plus raw-material look-up;
  B, C       new evidence + v4.7 columns 1/2/4, rebuilt ledger, association and raw look-up.

CLI:
  python narr48.py plan     <input_dir> <needs_dir> <out.json>
  python narr48.py jobs     <input_dir> <needs_dir> <passes> <out_jobs.jsonl>          (configs B and C)
  python narr48.py baseline <input_dir> <manifest> <needs_dir> <v47_run_dir> <out_dir>  (A_V47, A_V47_RAW only)
  python narr48.py merge    <input_dir> <manifest> <needs_dir> <v47_run_dir> <jobs48.jsonl> <raw48_dir> <out_dir>
     v47_run_dir holds JOBS.jsonl, RAW47/<pass>/<job>.json and OUT/LEDGERS (read only).
     raw48_dir holds <config>/<pass>/<job_id>.json, each with a 'parsed' field (dict, or null when the call failed).
"""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr44 as N
import narr47 as M47

WINDOWS = {'new20c_13': [(1, 5), (6, 11), (12, 17), (18, 19)],
           'new20c_18': [(1, 6), (7, 12), (13, 18)],
           'new20c_19': [(1, 3), (4, 8), (9, 14), (15, 18)]}        # = v4.7 frozen windows (FROZEN_NARR47.json)
TIDS = list(WINDOWS)
CONFIGS = ('B', 'C')
SALT = 'ledger-n48{cfg}-20261204-{pass_}-{job}'
EV_ORDER = {'B': ['doc', 'needs', 'object', 'note', 'quotes'], 'C': ['doc', 'quotes', 'needs', 'object', 'note']}
MAX_RAW_HITS = 5
RAW_SEMANTICS = ('原始材料回查候选：程序在该认知之前已实际送达的原始片段中做字符串匹配得到；只是回查候选，'
                 '不代表材料支持 Agent 的认知，不代表 Agent 采用了该材料，不回填为证据，不是监督事件或奖励依据；'
                 '找不到也不代表没有来源')
ASSOC48 = dict(M47.ASSOC_SEMANTICS, raw_lookup=RAW_SEMANTICS)


def load_prompt(cfg):
    with open(os.path.join(HERE, f'PROMPT_NARR_V48{cfg}.json'), encoding='utf-8') as f:
        return json.load(f)


load_traj = M47.load_traj


# ------------------------------------------------------------------ independent evidence input

def render_observations(traj, first, last):
    """Actual tool returns of rows first..last. Uses only stage documents (never queries, thinking or the answer)."""
    status = N.doc_status(traj)
    L = []
    for k in range(first, last + 1):
        st = traj['stages'][k - 1]
        L.append(f'#### 第 {k} 行（第 {k} 次工具调用的实际返回）')
        if not st['docs']:
            L.append('（无返回）')
        for d in st['docs']:
            s, f = status[(k, d['id'])]
            if s == 'new':
                L += [f"文档 {d['id']} {d['title']}（新文档，本次实际送达）", d['text']]
            elif s == 'opened_old':
                L += [f"文档 {d['id']} {d['title']}（打开第{f}次调用返回过的文档，本次实际送达的新片段）", d['text']]
            else:
                L.append(f"文档 {d['id']} {d['title']}（第{f}次调用已返回，本次内容省略，不重新提取）")
        L.append('')
    return '\n'.join(L).rstrip() + '\n'


def evidence_messages(prompt, traj, needs, first, last):
    user = prompt['user'].format(question=traj['question'], needs_text=N.needs_text(needs), first=first, last=last,
                                 m=last - first + 1, observation_window_text=render_observations(traj, first, last))
    return [{'role': 'system', 'content': prompt['system']}, {'role': 'user', 'content': user}]


def make_jobs(input_dir, needs_dir, passes, configs=CONFIGS, tids=TIDS):
    jobs = []
    for cfg in configs:
        prompt = load_prompt(cfg)
        for ps in passes:
            for tid in tids:
                traj = load_traj(input_dir, tid)
                needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
                for i, (a, b) in enumerate(WINDOWS[tid], 1):
                    jid = f'{tid}_w{i:02d}'
                    msgs = evidence_messages(prompt, traj, needs, a, b)
                    jobs.append({'config': cfg, 'pass': ps, 'tid': tid, 'job_id': jid, 'first': a, 'last': b,
                                 'rows': list(range(a, b + 1)), 'salt': SALT.format(cfg=cfg.lower(), pass_=ps, job=jid),
                                 'user_chars': len(msgs[1]['content']), 'messages': msgs})
    return jobs


def plan(input_dir, needs_dir):
    res = {'windows': {t: [f'{a}-{b}' for a, b in w] for t, w in WINDOWS.items()}, 'configs': {}}
    for cfg in CONFIGS:
        prompt = load_prompt(cfg)
        per = {}
        for tid in TIDS:
            traj = load_traj(input_dir, tid)
            needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
            per[tid] = [{'window': f'{a}-{b}', 'user_chars': len(evidence_messages(prompt, traj, needs, a, b)[1]['content'])}
                        for a, b in WINDOWS[tid]]
        allc = [w['user_chars'] for v in per.values() for w in v]
        res['configs'][cfg] = {'system_chars': len(prompt['system']), 'calls_per_pass': len(allc),
                               'user_chars_total': sum(allc), 'user_chars_max': max(allc), 'per_trajectory': per}
    return res


# ------------------------------------------------------------------ B / C outputs -> evidence per row

def merge_evidence(traj, jobs, outputs, cfg):
    """({call: [raw evidence dict]}, diag). Rows outside the window, duplicates and failed windows are reported."""
    diag = {'windows': [], 'problems': [], 'extra_fields': 0, 'evidence_items': 0, 'field_order_as_spec': 0}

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
        for x in set(out) - {'rows'}:
            diag['extra_fields'] += 1
            P(j['first'], 'extra_field', f"{j['job_id']} 顶层多出字段 {x!r}")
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
            for x in set(r) - {'call', 'evidence'}:
                diag['extra_fields'] += 1
                P(c, 'extra_field', f"第 {c} 行多出字段 {x!r}")
            evs = N.items(r, 'evidence')
            for e in evs:
                diag['evidence_items'] += 1
                if list(e) == EV_ORDER[cfg]:
                    diag['field_order_as_spec'] += 1
                for x in set(e) - set(EV_ORDER[cfg]):
                    diag['extra_fields'] += 1
                    P(c, 'extra_field', f"第 {c} 行证据多出字段 {x!r}")
            rows[c] = evs
        for c in range(j['first'], j['last'] + 1):
            if isinstance(out, dict) and c not in rows:
                P(c, 'evidence_row_missing', f"{j['job_id']} 缺第 {c} 行")
    return rows, diag


def strip_assoc(parsed):
    """Copy of a parsed trajectory with every association / look-up field removed from the uses entries."""
    p = copy.deepcopy(parsed)
    for r in N.items(p, 'steps'):
        for u in r.get('understanding') or []:
            u['uses'] = [{'info': x.get('info', ''), 'source_hint': x.get('source_hint', '')} for x in u.get('uses') or []]
    return p


COLS124 = ('why', 'plan_needs', 'plan_quote', 'targets', 'understanding')


def combine(traj, base, ev_rows):
    """New parsed: columns 1/2/4 from `base` (v4.7, association stripped), column 3 = the new evidence with fresh ids."""
    p = strip_assoc(base)
    probs = []
    steps = {r['call']: r for r in N.items(p, 'steps')}
    for c in sorted(set(ev_rows) - set(steps)):
        probs.append({'call': c, 'kind': 'base_row_missing', 'msg': f'v4.7 基线缺第 {c} 行，第一、二、四列留空'})
        steps[c] = {'call': c, 'job_id': '', 'why': '', 'plan_needs': [], 'plan_quote': [], 'targets': [], 'understanding': []}
    eno = 0
    for c in sorted(steps):
        evs = []
        for e in ev_rows.get(c, []):
            eno += 1
            raw = e.get('doc', '')
            doc, how = N.fix_doc(traj, c, raw)
            if how != 'same':
                probs.append({'call': c, 'kind': f'doc_{how}', 'msg': f'E{eno:02d} 文档号 {raw!r} → {doc!r}'})
            evs.append({'id': f'E{eno:02d}', 'doc': doc, 'needs': M47.strs(e.get('needs')), 'object': e.get('object', ''),
                        'note': e.get('note', ''), 'quotes': M47.strs(e.get('quotes', e.get('quote')))})
        steps[c]['evidence'] = evs
    return {'steps': [steps[c] for c in sorted(steps)]}, probs


def cols124_identical(base, new):
    b = {r['call']: r for r in N.items(strip_assoc(base), 'steps')}
    n = {r['call']: r for r in N.items(strip_assoc(new), 'steps')}
    return all(c in n and all(b[c].get(k) == n[c].get(k) for k in COLS124) for c in b)


# ------------------------------------------------------------------ raw-material index

def raw_index(traj):
    """Every actually delivered fragment, and repeat records pointing to the fragment they repeat."""
    status = N.doc_status(traj)
    frags, repeats, by_id, by_key = [], [], {}, {}
    for st in traj['stages']:
        k = st['n']
        for i, d in enumerate(st['docs'], 1):
            s, f = status[(k, d['id'])]
            key = sc.doc_key(d['id'])
            if s in ('new', 'opened_old'):
                fid = f'S{k}#{i}'
                frags.append({'fid': fid, 'trajectory': traj['id'], 'call': k, 'stage': f'S{k}', 'position': i,
                              'doc': d['id'], 'doc_key': key, 'title': d['title'], 'status': s, 'doc_first_call': f,
                              'chars': len(d['text']), 'text': d['text']})
                by_id.setdefault(d['id'], fid)
                by_key.setdefault(key, fid)
            else:
                repeats.append({'call': k, 'stage': f'S{k}', 'position': i, 'doc': d['id'], 'title': d['title'],
                                'status': 'repeat_omitted', 'doc_first_call': f,
                                'repeats_fragment': by_id.get(d['id']) or by_key.get(key)})
    return {'trajectory': traj['id'], 'fragments': frags, 'repeats': repeats,
            'note': '只收录 Agent 实际收到的片段；重复返回且内容省略的文档不算新到达，只指向它重复的片段；不含外部网页全文'}


# ------------------------------------------------------------------ raw-material look-up

RAW_GENERIC = M47.GENERIC | {w.casefold() for w in (
    'She', 'They', 'His', 'Her', 'Its', 'Their', 'These', 'Those', 'There', 'Then', 'When', 'What', 'Which', 'Who',
    'However', 'Also', 'Both', 'Some', 'Many', 'Most', 'All', 'One', 'Two', 'First', 'Second', 'Later', 'Early',
    'African', 'Asian', 'European', 'Italian', 'Spanish', 'Chinese', 'Japanese', 'Russian', 'Australian', 'Canadian',
    'Africa', 'Asia', 'Europe', 'America', 'Australia', 'IMA', 'Number', 'Name', 'Type', 'Born', 'Died',
    'Sir', 'Dame', 'Lord', 'Lady', 'Saints', 'Mrs', 'Miss', 'Mr', 'Dr', 'Prof')}
# a single place name this common is too weak to be a look-up basis on its own (weight 1; still counts next to others)
WEAK_SINGLE = {w.casefold() for w in (
    'Italy', 'France', 'Germany', 'Spain', 'England', 'Scotland', 'Ireland', 'Wales', 'Britain', 'Sweden', 'Norway',
    'Denmark', 'Finland', 'Russia', 'China', 'Japan', 'India', 'Canada', 'Mexico', 'Brazil', 'Greece', 'Portugal',
    'Netherlands', 'Holland', 'Belgium', 'Switzerland', 'Austria', 'Poland', 'Egypt', 'Israel', 'Turkey', 'Paris',
    'London', 'Rome', 'Berlin', 'Madrid', 'York', 'Washington', 'California', 'Texas')}
CODE = re.compile(r'(?<![\w\-/])([A-Za-z]{0,8}\d[\w\-/.]*\w)')
QUOTED = re.compile(r'[“"«《「『‘]([^”"»》」』’]{6,120})[”"»》」』’]')
RAW_NAME = re.compile(r"[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’\-]{2,}(?:\s+[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’\-]{2,})*")


def _is_year_code(s):
    groups = re.findall(r'\d+', s)
    return not re.search(r'[A-Za-z]', s) and all(len(g) == 4 or (len(g) == 2 and i > 0) for i, g in enumerate(groups))


def _raw_names(text):
    out = []
    for m in RAW_NAME.finditer(text or ''):
        w = re.sub(r"(?:['’]s)?['’\-]*$", '', m.group(0).strip())
        words = w.split()
        while len(words) > 1 and words[0].casefold() in ('the', 'a', 'an'):
            words = words[1:]
        w = ' '.join(words)
        if len(w) >= 3 and w not in N.STOP and not M47.YEAR.match(w) and w not in out:
            out.append(w)
    return out


def _generic(x):
    c = x.casefold()
    return c in RAW_GENERIC or (len(c) > 3 and c.endswith('s') and c[:-1] in RAW_GENERIC)


def raw_terms(info):
    """Distinctive terms of one uses entry: [(term, weight)].
    Names (accented letters kept, possessive 's dropped): a multi-word name counts as a phrase (3) and, for names of
    up to three words, by its last word (2); a single name of >= 5 letters counts 2, shorter ones 1; words in
    RAW_GENERIC (or their plural) never count; a common country / city name alone counts 1. Codes with letters or separators
    (e.g. catalogue numbers; not plain years or year ranges) count 3; quoted Latin phrases count 3."""
    out = []
    for m in QUOTED.finditer(info or ''):
        q = m.group(1).strip()
        if len(re.findall(r'[A-Za-z]{2,}', q)) >= 2:
            out.append((q, 3))
    for m in CODE.finditer(info or ''):
        c = m.group(1).rstrip('.')
        if len(c) >= 5 and re.search(r'[A-Za-z\-/]', c) and not _is_year_code(c) and not M47.YEAR.match(c):
            out.append((c, 3))
    for w in _raw_names(info):
        words = w.split()
        if not [x for x in words if not _generic(x) and len(x) >= 3]:
            continue
        if len(words) == 1:
            out.append((w, 1 if w.casefold() in WEAK_SINGLE or len(w) < 5 else 2))
        else:
            out.append((w, 3))
            last = words[-1]
            if len(words) <= 3 and not _generic(last) and len(last) >= 4:
                out.append((last, 1 if last.casefold() in WEAK_SINGLE else 2))
    seen, res = set(), []
    for t, w in out:
        if sc.fold(t) and sc.fold(t) not in seen:
            seen.add(sc.fold(t))
            res.append((t, w))
    return res


def _snippet(text, term, width=140):
    m = re.search(re.escape(term), text, re.I)
    if not m:
        ft = sc.fold(term).split()
        m = re.search(r'\W+'.join(map(re.escape, ft)), text, re.I) if ft else None
    if not m:
        return None, text[:2 * width].replace('\n', ' ')
    a, b = max(0, m.start() - width), min(len(text), m.end() + width)
    return m.start(), ('…' if a else '') + text[a:b].replace('\n', ' ') + ('…' if b < len(text) else '')


def raw_lookup(traj, parsed, index):
    """Adds x['raw_lookup'] to every uses entry; returns stats. Fragments delivered at or before row k only."""
    frags = index['fragments']
    keys_all = {f['doc_key'] for f in frags}
    fold_text = {f['fid']: sc.fold(f['title'] + '\n' + f['text']) for f in frags}

    def has(term, fid):
        t = sc.fold(term)
        return bool(t) and re.search(r'(?<![0-9a-z])' + re.escape(t) + r'(?![0-9a-z])', fold_text[fid]) is not None

    df_cache = {}

    def weight(term, w):
        """A single-word term found in more than half of the trajectory's documents is not distinctive here."""
        if ' ' in term.strip() or w < 2:
            return w
        if term not in df_cache:
            df_cache[term] = len({f['doc_key'] for f in frags if has(term, f['fid'])})
        return 1 if df_cache[term] * 2 > max(1, len(keys_all)) else w

    ev = [(r['call'], e) for r in N.items(parsed, 'steps') for e in r.get('evidence') or []]
    stats = {'uses': 0, 'raw_candidates': 0, 'raw_not_found': 0, 'raw_no_terms': 0, 'raw_hits': 0,
             'raw_hits_without_ledger_evidence': 0, 'ledger_not_found_but_raw_found': 0,
             'located_source_but_raw_top_elsewhere': 0}
    for r in N.items(parsed, 'steps'):
        k = r['call']
        for u in r.get('understanding') or []:
            for x in u.get('uses') or []:
                stats['uses'] += 1
                terms = [(t, weight(t, w)) for t, w in raw_terms(x.get('info', ''))]
                hits = []
                for f in frags:
                    if f['call'] > k:
                        continue
                    got = [(t, w) for t, w in terms if has(t, f['fid'])]
                    score = sum(w for _, w in got)
                    if score < 2:
                        continue
                    best = max(got, key=lambda z: (z[1], len(z[0])))[0]
                    off, snip = _snippet(f['text'], best)
                    led = [e['id'] for c, e in ev if c == f['call'] and sc.doc_key(str(e['doc'])) == f['doc_key']]
                    hits.append({'doc': f['doc'], 'fragment': f['fid'], 'arrival': f['stage'], 'fragment_status': f['status'],
                                 'title': f['title'], 'matched': [t for t, _ in got], 'score': score, 'offset': off,
                                 'snippet': snip, 'ledger_evidence': led})
                hits.sort(key=lambda h: (-h['score'], int(h['arrival'][1:]), h['fragment']))
                located_keys = {sc.doc_key(l['doc']) for l in x.get('located') or []}
                status = 'raw_no_terms' if not terms else ('raw_candidates' if hits else 'raw_not_found')
                x['raw_lookup'] = {'status': status, 'verified': False, 'terms': [[t, w] for t, w in terms],
                                   'n_hits': len(hits), 'hits': hits[:MAX_RAW_HITS],
                                   'top_hit_in_located_doc': (sc.doc_key(hits[0]['doc']) in located_keys) if hits and located_keys else None}
                stats[status] += 1
                stats['raw_hits'] += len(hits[:MAX_RAW_HITS])
                stats['raw_hits_without_ledger_evidence'] += sum(1 for h in hits[:MAX_RAW_HITS] if not h['ledger_evidence'])
                if hits and x.get('status') == 'not_found':
                    stats['ledger_not_found_but_raw_found'] += 1
                if hits and located_keys and sc.doc_key(hits[0]['doc']) not in located_keys:
                    stats['located_source_but_raw_top_elsewhere'] += 1
    return stats


# ------------------------------------------------------------------ evidence summary (counts only)

def evidence_summary(traj, parsed, chk):
    evs = [(r['call'], e) for r in N.items(parsed, 'steps') for e in r.get('evidence') or []]
    t = chk['totals']
    return {'evidence': len(evs), 'evidence_needs_empty': sum(1 for _, e in evs if not e['needs']),
            'rows_with_empty_evidence': sum(1 for r in N.items(parsed, 'steps') if not r.get('evidence')),
            'evidence_docs': sorted({f"S{c}:{e['doc']}" for c, e in evs}, key=lambda s: (int(s.split(':')[0][1:]), s)),
            'evidence_doc_count': len({(c, sc.doc_key(str(e['doc']))) for c, e in evs}),
            'quotes': t['evidence_quotes'], 'quote_exact': t['evidence_quote_exact'], 'quote_near': t['evidence_quote_near'],
            'quote_missing': t['evidence_quote_missing'], 'evidence_no_quote': t['evidence_no_quote'],
            'evidence_on_old_doc': t['evidence_on_old_doc'], 'evidence_doc_not_returned_here': t['evidence_doc_not_returned_here'],
            'evidence_name_not_in_doc': t['evidence_name_not_in_doc']}


# ------------------------------------------------------------------ rendering

def _uses_cell48(j):
    out = []
    for x in j['uses']:
        s = N.cell(x['info']) + (f"〔来源线索：{N.cell(x['source_hint'])}〕" if x['source_hint'] else '')
        if x.get('status') == 'located_source':
            s += '→已定位来源文档（未核验语义）' + '；'.join(f"{l['doc']}（{l['first_stage']}，{'/'.join(l['evidence']) or '该文档未提取证据'}）" for l in x['located'])
        if x.get('candidates'):
            s += '→账本回查候选（未核验）' + '/'.join(f"{c['evidence']}@{c['arrival']}" for c in x['candidates'])
        if x.get('status') == 'not_found':
            s += '→账本中尚未找到对应证据（不等于没有采用）'
        rl = x.get('raw_lookup')
        if rl:
            s += ('→原始材料回查候选（未核验）' + '/'.join(f"{h['doc']}@{h['arrival']}" for h in rl['hits'])
                  if rl['hits'] else '→原始材料中未匹配到' if rl['status'] == 'raw_not_found' else '→无可用于原始材料回查的检索词')
        out.append(s)
    return '；'.join(out) or '未填写（不等于没有采用）'


def raw_section(led):
    L = ['', '### 原始材料回查（程序字符串匹配，只是回查候选，未核验语义）', '', RAW_SEMANTICS + '。', '',
         '| 判断 ID | 生成位置 | 采用信息 | 检索词（权重） | 账本关联状态 | 原始材料回查候选：文档@到达位置〔是否在账本〕匹配词：片段 |',
         '| --- | --- | --- | --- | --- | --- |']
    for j in led['cognition']:
        for x in j['uses']:
            rl = x.get('raw_lookup') or {}
            hs = '<br>'.join(f"{h['doc']}@{h['arrival']}{'（打开旧文档的新片段）' if h['fragment_status'] == 'opened_old' else ''}"
                             f"〔{'账本 ' + '/'.join(h['ledger_evidence']) if h['ledger_evidence'] else '未进入账本'}〕"
                             f"{'、'.join(h['matched'])}：{N.cell(h['snippet'])}" for h in rl.get('hits') or [])
            more = f"（共 {rl.get('n_hits', 0)} 处，列前 {MAX_RAW_HITS}）" if rl.get('n_hits', 0) > MAX_RAW_HITS else ''
            L.append(f"| {j['id']} | {j['unit']} | {N.cell(x['info'])} | {'、'.join(f'{t}（{w}）' for t, w in rl.get('terms') or []) or '无'} | "
                     f"{x.get('status', '')} | {(hs + more) or ('无检索词' if rl.get('status') == 'raw_no_terms' else '未匹配到')} |")
    return L


def render48(traj, needs, parsed, led, chk, problems, label, with_raw):
    if not with_raw:                                   # A_V47: exactly the v4.7 rendering
        return M47.render_chain_md(traj, needs, parsed, led, chk, problems, label)
    old = M47._uses_cell
    M47._uses_cell = _uses_cell48
    try:
        md = M47.render_chain_md(traj, needs, parsed, led, chk, problems, label)
    finally:
        M47._uses_cell = old
    md = md.replace('关联状态说明：' + '；'.join(f"{k}＝{v}" for k, v in M47.ASSOC_SEMANTICS.items()),
                    '关联状态说明：' + '；'.join(f"{k}＝{v}" for k, v in (ASSOC48 if with_raw else M47.ASSOC_SEMANTICS).items()))
    if with_raw:
        cut = md.index('\n### 搜索历史')
        md = md[:cut] + '\n'.join(raw_section(led)) + '\n' + md[cut:]
    return md


# ------------------------------------------------------------------ v4.7 baseline

def load_jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(x) for x in f if x.strip()]


def load_raw(raw_dir, ps, job_id):
    p = os.path.join(raw_dir, ps, f'{job_id}.json')
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        rec = json.load(f)
    return rec.get('parsed') if isinstance(rec, dict) else None


def v47_parsed(traj, v47_dir, ps, tid, jobs47):
    tj = [j for j in jobs47 if j['pass'] == ps and j['tid'] == tid]
    outs = {j['job_id']: load_raw(os.path.join(v47_dir, 'RAW47'), ps, j['job_id']) for j in tj}
    return M47.merge_trajectory(traj, tj, outs)


def _write(out_dir, sub, ps, tid, led, parsed, md):
    for s, obj in (('LEDGERS', led), ('NORMALISED', parsed)):
        os.makedirs(os.path.join(out_dir, sub, s, ps), exist_ok=True)
        with open(os.path.join(out_dir, sub, s, ps, f'{tid}.json'), 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(out_dir, sub, 'CHAINS_FOR_CLAUDE', ps), exist_ok=True)
    with open(os.path.join(out_dir, sub, 'CHAINS_FOR_CLAUDE', ps, f'{tid}.md'), 'w', encoding='utf-8') as f:
        f.write(md)


def build_variant(traj, needs, parsed, stop, problems, label, with_raw, index):
    astats = M47.associate(traj, parsed)
    rstats = raw_lookup(traj, parsed, index) if with_raw else None
    chk = M47.check(traj, needs, parsed)
    led = M47.build_ledger(traj, needs, parsed, stop)
    if with_raw:
        led['association_semantics'] = ASSOC48
        led['raw_index'] = f"RAW_INDEX/{traj['id']}.json"
    md = render48(traj, needs, parsed, led, chk, problems, label, with_raw)
    return led, chk, astats, rstats, md


def run(input_dir, manifest, needs_dir, v47_dir, out_dir, jobs48=None, raw48_dir=None):
    jobs47 = load_jsonl(os.path.join(v47_dir, 'JOBS.jsonl'))
    passes = sorted({j['pass'] for j in jobs47})
    variants = ['A_V47', 'A_V47_RAW'] + (list(CONFIGS) if jobs48 is not None else [])
    rep = {'variants': variants, 'windows': {t: [f'{a}-{b}' for a, b in w] for t, w in WINDOWS.items()},
           'semantics': ASSOC48, 'per_variant': {v: {} for v in variants}}
    os.makedirs(os.path.join(out_dir, 'RAW_INDEX'), exist_ok=True)
    for tid in TIDS:
        traj = load_traj(input_dir, tid)
        needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
        stop = N.load_stop(manifest, tid)
        index = raw_index(traj)
        with open(os.path.join(out_dir, 'RAW_INDEX', f'{tid}.json'), 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=1)
        for ps in passes:
            base, d47 = v47_parsed(traj, v47_dir, ps, tid, jobs47)
            todo = [('A_V47', strip_assoc(base), d47['problems'], False, None),
                    ('A_V47_RAW', strip_assoc(base), d47['problems'], True, None)]
            for cfg in (CONFIGS if jobs48 is not None else ()):
                tj = [j for j in jobs48 if j['config'] == cfg and j['pass'] == ps and j['tid'] == tid]
                outs = {j['job_id']: load_raw(os.path.join(raw48_dir, cfg), ps, j['job_id']) for j in tj}
                ev_rows, dg = merge_evidence(traj, tj, outs, cfg)
                parsed, cprobs = combine(traj, base, ev_rows)
                todo.append((cfg, parsed, dg['problems'] + cprobs, True, dg))
            for v, parsed, probs, with_raw, dg in todo:
                led, chk, astats, rstats, md = build_variant(traj, needs, parsed, stop, probs, f'{v} {ps}', with_raw, index)
                _write(out_dir, v, ps, tid, led, parsed, md)
                rec = {'evidence_summary': evidence_summary(traj, parsed, chk), 'association': astats,
                       'n_cognition': len(led['cognition']), 'problems_by_kind': {}, 'merge_problems': probs,
                       'columns_124_identical_to_v47': cols124_identical(base, parsed)}
                for p in chk['problems'] + probs:
                    rec['problems_by_kind'][p['kind']] = rec['problems_by_kind'].get(p['kind'], 0) + 1
                if rstats is not None:
                    rec['raw_lookup'] = rstats
                if dg is not None:
                    rec['windows'] = dg['windows']
                    rec['format'] = {'extra_fields': dg['extra_fields'], 'evidence_items': dg['evidence_items'],
                                     'field_order_as_spec': dg['field_order_as_spec']}
                if v == 'A_V47':
                    p47 = os.path.join(v47_dir, 'OUT', 'LEDGERS', ps, f'{tid}.json')
                    if os.path.exists(p47):
                        with open(p47, encoding='utf-8') as f:
                            rec['identical_to_v47_out_ledger'] = json.loads(json.dumps(led, ensure_ascii=False)) == json.load(f)
                    else:
                        rec['identical_to_v47_out_ledger'] = None
                rep['per_variant'][v].setdefault(tid, {})[ps] = rec
    rep['per_variant_pass_totals'] = {}
    for v in variants:
        tot = {}
        for tid, pp in rep['per_variant'][v].items():
            for ps, rec in pp.items():
                t = tot.setdefault(ps, {})
                for k, val in list(rec['evidence_summary'].items()) + [('cognition', rec['n_cognition'])] + \
                        [('assoc_' + a, b) for a, b in rec['association'].items()] + \
                        [('raw_' + a if not a.startswith('raw') else a, b) for a, b in (rec.get('raw_lookup') or {}).items()]:
                    if isinstance(val, (int, float)) and not isinstance(val, bool):
                        t[k] = t.get(k, 0) + val
        rep['per_variant_pass_totals'][v] = tot
    with open(os.path.join(out_dir, 'NARR48_CHECKS.json'), 'w', encoding='utf-8') as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    return rep


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'plan' and len(a) == 4:
        r = plan(a[1], a[2])
        with open(a[3], 'w', encoding='utf-8') as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
        for c, v in r['configs'].items():
            print(f"{c}: system chars {v['system_chars']}  calls/pass {v['calls_per_pass']}  user chars total {v['user_chars_total']}  max {v['user_chars_max']}")
    elif a[0] == 'jobs' and len(a) == 5:
        jobs = make_jobs(a[1], a[2], [x for x in a[3].split(',') if x])
        with open(a[4], 'w', encoding='utf-8') as f:
            for j in jobs:
                f.write(json.dumps(j, ensure_ascii=False) + '\n')
        print(f'{len(jobs)} jobs written to {a[4]}')
    elif a[0] == 'baseline' and len(a) == 6:
        os.makedirs(a[5], exist_ok=True)
        r = run(*a[1:6])
        print(json.dumps(r['per_variant_pass_totals'], ensure_ascii=False, indent=1))
    elif a[0] == 'merge' and len(a) == 8:
        os.makedirs(a[7], exist_ok=True)
        r = run(a[1], a[2], a[3], a[4], a[7], load_jsonl(a[5]), a[6])
        print(json.dumps(r['per_variant_pass_totals'], ensure_ascii=False, indent=1))
    else:
        sys.exit(__doc__)
