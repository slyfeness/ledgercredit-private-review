# -*- coding: utf-8 -*-
"""narr v4.2: frozen needs are supplied. Each thinking segment is written once: Tk's understanding goes to row k
(read), Tk's plan goes to row k+1 (why). Prose fields carry no quotes; verbatim quotes sit in their own fields
(plan_quote, read_quotes, evidence.quote, claim_quote) and are verified and shown in a look-up section.
Evidence has two kinds: 本次新内容 (first visible in this return) and 旧证据 (visible earlier, newly used in this row).
claim_checks cover key claims only, with five types.

The program (deterministic only):
  - input: a document opened again (id with @) is labelled as an opened old document, not as a new one;
  - search feedback per row: new / old / opened-old counts, source calls, and "document id set same as previous call"
    (ids only; the input does not carry re-returned contents, so content identity is not claimed);
  - provenance checks for every quote field, evidence kinds, claim checks (documents must be visible by that call),
    year-order contradictions in prose, prose hygiene (quotes / English sentences in prose), plan text left in read;
  - concise chain view plus a look-up section; ledger as in narr4 (old-evidence rows included).
CLI:
  python narr42.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
     <raw_root>/needs/<tid>.json (frozen needs, 'parsed') and <raw_root>/narr/<pass>/<tid>.json
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr3l as n3l
import narr4
import narr41
from narr4s import normalize

KINDS = ('本次新内容', '旧证据')
TYPES = ('直接支持', '可推得', '部分支持', '与材料相反', '没找到支持')
NOT_DISCUSSED = '〔思考未讨论〕'
PLAN_WORDS = re.compile(r'准备|打算|计划|决定(?:去)?(?:查|搜)|接下来(?:要)?(?:查|搜)')
ENGLISH_RUN = re.compile(r"(?:[A-Za-z][A-Za-z'’\-]*[\s,;:]+){7,}[A-Za-z][A-Za-z'’\-]*")
YEAR = r'(1[5-9]\d{2}|20\d{2})'
YEAR_ORDER = re.compile(YEAR + r'[^。；;\n]{0,50}?(早于|晚于|之前|之后|基于)[^。；;\n]{0,40}?' + YEAR)
SEG_RE = re.compile(r'^T(\d+)$')
items = n3l.items
row_of = n3.row_of
cell = n3.cell


# ------------------------------------------------------------------ document status and input

def doc_status(traj):
    """{(call, doc_id): ('new' | 'old' | 'opened_old', first_call_of_key)}"""
    first, out = {}, {}
    for st in traj['stages']:
        for d in st['docs']:
            key = sc.doc_key(d['id'])
            if key not in first:
                first[key] = st['n']
                out[(st['n'], d['id'])] = ('new', st['n'])
            elif '@' in d['id'] and d['new']:
                out[(st['n'], d['id'])] = ('opened_old', first[key])
            else:
                out[(st['n'], d['id'])] = ('old', first[key])
    return out


def render_input(traj):
    txt = n3l.render_input(traj)
    for (k, did), (s, f) in doc_status(traj).items():
        if s == 'opened_old':
            d = next(x for x in traj['stages'][k - 1]['docs'] if x['id'] == did)
            old = f"#### 文档 {did} {d['title']}（新文档）"
            txt = txt.replace(old, f"#### 文档 {did} {d['title']}（打开第{f}次调用返回过的文档，本次显示的片段）", 1)
    return txt


def narr_messages(prompt, traj, needs_parsed):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(
                n_calls=len(traj['stages']), question=traj['question'],
                needs_text=n3.needs_text(needs_parsed), trajectory_text=render_input(traj))}]


# ------------------------------------------------------------------ feedback and got

def feedback(traj, st, status=None):
    status = status or doc_status(traj)
    docs = st['docs']
    if not docs:
        return '本次无返回'
    k = st['n']
    kinds = [status[(k, d['id'])] for d in docs]
    new = sum(1 for s, _ in kinds if s == 'new')
    old = [f for s, f in kinds if s == 'old']
    opened = [f for s, f in kinds if s == 'opened_old']
    parts = [f'本次返回 {len(docs)} 篇：新 {new} 篇']
    if old:
        parts.append(f"旧 {len(old)} 篇（来自第 {'、'.join(map(str, sorted(set(old))))} 次调用）")
    if opened:
        parts.append(f"打开旧文档 {len(opened)} 篇（第 {'、'.join(map(str, sorted(set(opened))))} 次调用返回过，本次是打开后的片段）")
    if k > 1:
        prev = {d['id'] for d in traj['stages'][k - 2]['docs']}
        if prev and {d['id'] for d in docs} == prev:
            parts.append('文档编号集合与上一次相同')
    return '，'.join(parts)


def render_got(traj, st, r, status=None):
    parts, cited = [], set()
    for e in items(r, 'evidence'):
        did = re.sub(r'^文档\s*', '', str(e.get('doc', '')).strip())
        if e.get('kind') == '旧证据':
            parts.append(f"旧证据（第 {e.get('from_call', '?')} 次返回的文档 {did}）：{e.get('note', '')}——{e.get('use', '')}")
        else:
            cited.add(sc.doc_key(did))
            parts.append(f"文档 {did}：{e.get('note', '')}" + ('' if e.get('discussed', True) else NOT_DISCUSSED))
    rest = sum(1 for d in st['docs'] if sc.doc_key(d['id']) not in cited)
    body = '；'.join(parts)
    if st['docs']:
        body += (('；' if body else '') + (f'其余 {rest} 篇未提取' if parts else f'未提取（共 {len(st["docs"])} 篇）')) if rest else ''
    return f"〔{feedback(traj, st, status)}〕{body}"


narr4.render_got = lambda traj, st, r: render_got(traj, st, r)   # ledger search history uses the same text


# ------------------------------------------------------------------ helpers

def seg_index(x):
    m = SEG_RE.match(str(x or '').strip())
    return int(m.group(1)) if m else None


def quote_where(quote, seg, lo, hi):
    """'here' if found in T(lo..hi), 'earlier' if in an earlier segment, 'future' if only later, else 'missing'."""
    for j in range(lo, hi + 1):
        if n3.locate(quote, seg.get(f'T{j}', ''))[0]:
            return 'here'
    for j in range(0, lo):
        if n3.locate(quote, seg.get(f'T{j}', ''))[0]:
            return 'earlier'
    for j in range(hi + 1, len(seg)):
        if n3.locate(quote, seg.get(f'T{j}', ''))[0]:
            return 'future'
    return 'missing'


def late_tokens(traj, k, text):
    late = narr41.late_tokens(traj, k, text)
    if not late:
        return late
    seg = n3.segments(traj)
    before = ' '.join([traj['question'], traj['stages'][k - 1]['query']] + [seg.get(f'T{j}') or '' for j in range(k)])
    acr = narr41.initials(before)
    return [t for t in late if not (t.endswith('s') and t[:-1].isupper() and t[:-1] in acr)]


def year_order_flags(text):
    out = []
    for m in YEAR_ORDER.finditer(text or ''):
        a, rel, b = int(m.group(1)), m.group(2), int(m.group(3))
        if (rel in ('早于', '之前') and a > b) or (rel in ('晚于', '之后', '基于') and a < b):
            out.append(m.group(0)[:100])
    return out


def as_list(x):
    if isinstance(x, list):
        return [str(v) for v in x if str(v).strip()]
    return [str(x)] if isinstance(x, str) and x.strip() else []


# ------------------------------------------------------------------ checks

KEYS = ('rows', 'plan_quotes', 'plan_here', 'plan_earlier', 'plan_future', 'plan_missing', 'plan_from_bad', 'rows_without_plan_quote',
        'read_quotes', 'read_here', 'read_earlier', 'read_future', 'read_missing',
        'prose_bracket_quotes', 'prose_english_runs', 'read_plan_rows', 'read_tag_bad', 'read_untagged_rows',
        'empty_thought_rows', 'empty_thought_violations',
        'targets', 'target_need_bad', 'target_empty', 'rows_without_targets', 'target_late_info',
        'evidence', 'ev_new', 'ev_old', 'ev_kind_bad', 'ev_ok', 'ev_near', 'ev_leak', 'ev_missing', 'ev_unknown_doc', 'ev_bad', 'ev_bad_needs',
        'ev_new_not_returned_here', 'ev_old_not_earlier', 'ev_old_from_call_bad', 'ev_old_no_use', 'ev_discussed_missing', 'ev_not_discussed',
        'rows_returned_no_evidence', 'doc_refs_leak', 'year_order',
        'repeats', 'repeat_seg_bad',
        'claims', 'claim_call_bad', 'claim_type_bad', 'claim_quote_missing', 'claim_quote_future', 'claim_doc_unknown', 'claim_later_material',
        'claims_direct', 'claims_derived', 'claims_partial', 'claims_contrary', 'claims_unsupported', 'identical_id_sets')


def check(traj, needs_parsed, parsed):
    n = len(traj['stages'])
    seg = n3.segments(traj)
    status = doc_status(traj)
    legal = {x['id'] for x in n3.needs_list(needs_parsed)} | set(n3.GAP_SPECIAL)
    first = n3.doc_first_call(traj)
    steps = [s for s in (parsed or {}).get('steps') or [] if isinstance(s, dict)]
    calls = sorted(s.get('call') for s in steps if isinstance(s.get('call'), int))
    c = {k: 0 for k in KEYS}
    P = []
    res = {'n_calls': n, 'coverage_ok': calls == list(range(1, n + 1)), 'duplicate_calls': len(calls) - len(set(calls))}
    prose_all = [str((parsed or {}).get('ending', '') or '')]
    for s in steps:
        k = s.get('call')
        if not isinstance(k, int) or not 1 <= k <= n:
            P.append(f'行号不合法：{k}')
            continue
        st = traj['stages'][k - 1]
        c['rows'] += 1
        why, read = str(s.get('why', '') or ''), str(s.get('read', '') or '')
        notes = [str(e.get('note', '') or '') + ' ' + str(e.get('use', '') or '') for e in items(s, 'evidence')]
        prose = [why, read] + notes
        prose_all += prose
        # plan quotes
        pf = seg_index(s.get('plan_from')) if s.get('plan_from') else k - 1
        if pf is None or pf > k - 1:
            c['plan_from_bad'] += 1
            P.append(f"第{k}行 plan_from 不合法：{s.get('plan_from')}")
            pf = k - 1
        pq = as_list(s.get('plan_quote'))
        if not pq:
            c['rows_without_plan_quote'] += 1
        for q in pq:
            c['plan_quotes'] += 1
            w = quote_where(q, seg, min(pf, k - 1), k - 1)
            c['plan_' + w] += 1
            if w in ('future', 'missing'):
                P.append(f'第{k}行 plan_quote {"出自后面的思考" if w == "future" else "找不到"}：{q[:80]}')
        # read quotes
        for q in as_list(s.get('read_quotes')):
            c['read_quotes'] += 1
            w = quote_where(q, seg, k, k)
            c['read_' + w] += 1
            if w in ('future', 'missing'):
                P.append(f'第{k}行 read_quotes {"出自后面的思考" if w == "future" else "找不到"}：{q[:80]}')
        # prose hygiene
        for t in prose:
            if '「' in t:
                c['prose_bracket_quotes'] += 1
            if ENGLISH_RUN.search(t):
                c['prose_english_runs'] += 1
        if PLAN_WORDS.search(read) and k < n:
            c['read_plan_rows'] += 1
        tags = narr4.split_read(read)
        if not narr4.TAG_RE.search(read):
            c['read_untagged_rows'] += 1
        for nds, _ in tags:
            for x in nds:
                if x not in legal:
                    c['read_tag_bad'] += 1
                    P.append(f'第{k}行 read 标签不合法：{x}')
        if not (seg.get(f'T{k}') or '').strip():
            c['empty_thought_rows'] += 1
            if '返回后没有思考' not in read:
                c['empty_thought_violations'] += 1
                P.append(f'第{k}行 T{k} 为空，read 没写"返回后没有思考"')
        # targets
        ts = items(s, 'targets')
        if not ts:
            c['rows_without_targets'] += 1
            P.append(f'第{k}行 没有 targets')
        for t in ts:
            c['targets'] += 1
            if t.get('need') not in legal:
                c['target_need_bad'] += 1
                P.append(f"第{k}行 target 需求编号不合法：{t.get('need')}")
            if not str(t.get('target', '')).strip():
                c['target_empty'] += 1
            late = late_tokens(traj, k, t.get('target', ''))
            if late:
                c['target_late_info'] += 1
                P.append(f'第{k}行 target 用了本次调用之后才出现的信息：{late}')
        # evidence
        here_keys = {sc.doc_key(d['id']) for d in st['docs']}
        evs = items(s, 'evidence')
        if st['docs'] and not evs:
            c['rows_returned_no_evidence'] += 1
        for e in evs:
            c['evidence'] += 1
            kind = e.get('kind')
            if kind not in KINDS:
                c['ev_kind_bad'] += 1
                P.append(f'第{k}行 证据 kind 不合法：{kind}')
            r = n3.check_fact(traj, k, dict(e, needs=e.get('needs') or ['暂无法对应']), legal)
            c['ev_' + r['status']] += 1
            if r.get('bad_needs'):
                c['ev_bad_needs'] += 1
            if r['status'] not in ('ok', 'near') or r.get('bad_needs'):
                P.append(f"第{k}行 证据 {r['status']}：{r.get('why', '')}")
            dk = sc.doc_key(str(e.get('doc', '')).replace('文档', '').strip())
            if kind == '本次新内容':
                c['ev_new'] += 1
                if dk not in here_keys:
                    c['ev_new_not_returned_here'] += 1
                    P.append(f"第{k}行 标为本次新内容，但文档 {e.get('doc')} 不在本次返回里")
                if not isinstance(e.get('discussed'), bool):
                    c['ev_discussed_missing'] += 1
                elif e['discussed'] is False:
                    c['ev_not_discussed'] += 1
            elif kind == '旧证据':
                c['ev_old'] += 1
                tf = r.get('text_first_call')
                if r['status'] in ('ok', 'near') and tf is not None and tf >= k:
                    c['ev_old_not_earlier'] += 1
                    P.append(f"第{k}行 标为旧证据，但这段原文第{tf}次调用才第一次出现")
                fc = e.get('from_call')
                if tf is not None and fc != tf and fc != first.get(dk):
                    c['ev_old_from_call_bad'] += 1
                    P.append(f"第{k}行 旧证据 from_call={fc}，原文第一次出现在第{tf}次调用")
                if not str(e.get('use', '')).strip():
                    c['ev_old_no_use'] += 1
                    P.append(f'第{k}行 旧证据没写 use')
        # documents mentioned in prose
        for did in n3.DOC_RE.findall(' '.join(prose)):
            dk = sc.doc_key(did)
            if dk in first and first[dk] > k:
                c['doc_refs_leak'] += 1
                P.append(f'第{k}行 提到文档 {did}，它第{first[dk]}次调用才返回（倒灌）')
        # repeat
        rp = s.get('repeat')
        if isinstance(rp, dict) and rp:
            c['repeats'] += 1
            segs = [seg_index(x) for x in as_list(rp.get('segs'))]
            if not segs or any(x is None or x > k for x in segs):
                c['repeat_seg_bad'] += 1
                P.append(f"第{k}行 repeat.segs 不合法：{rp.get('segs')}")
    # year order over all prose (and claim text)
    for cc in (parsed or {}).get('claim_checks') or []:
        if isinstance(cc, dict):
            prose_all.append(str(cc.get('claim', '')) + ' ' + str(cc.get('basis', '')))
    for t in prose_all:
        for f in year_order_flags(t):
            c['year_order'] += 1
            P.append(f'年份先后矛盾，需核对：{f}')
    # claims
    claims = check_claims(traj, parsed, seg, first)
    for cl in claims:
        c['claims'] += 1
        for f in cl['flags']:
            key = {'行号': 'claim_call_bad', '类型': 'claim_type_bad', '原话找不到': 'claim_quote_missing',
                   '原话出自后面': 'claim_quote_future', '不在本轨迹': 'claim_doc_unknown', '晚于': 'claim_later_material'}
            for kk, vv in key.items():
                if kk in f:
                    c[vv] += 1
            P.append(f"依据核查 第{cl['call']}行：{f}")
        t = cl['type']
        if t in TYPES:
            c[{'直接支持': 'claims_direct', '可推得': 'claims_derived', '部分支持': 'claims_partial',
               '与材料相反': 'claims_contrary', '没找到支持': 'claims_unsupported'}[t]] += 1
    c['identical_id_sets'] = sum(1 for st in traj['stages'] if '文档编号集合与上一次相同' in feedback(traj, st, status))
    res.update(c)
    res['problems'] = P
    return res


def check_claims(traj, parsed, seg=None, first=None):
    n = len(traj['stages'])
    seg = seg or n3.segments(traj)
    first = first or n3.doc_first_call(traj)
    out = []
    for cc in (parsed or {}).get('claim_checks') or []:
        if not isinstance(cc, dict):
            continue
        k = cc.get('call')
        rec = {'call': k, 'claim': str(cc.get('claim', '')), 'claim_quote': str(cc.get('claim_quote', '')),
               'type': str(cc.get('type', '')), 'docs': as_list(cc.get('docs')), 'basis': str(cc.get('basis', '')),
               'later': str(cc.get('later', '') or ''), 'flags': []}
        ok_call = isinstance(k, int) and 1 <= k <= n
        if not ok_call:
            rec['flags'].append('行号不合法')
        if rec['type'] not in TYPES:
            rec['flags'].append(f"类型不合法：{rec['type']}")
        if rec['claim_quote'].strip() and ok_call:
            w = quote_where(rec['claim_quote'], seg, k - 1, k)
            if w == 'missing':
                rec['flags'].append('原话找不到')
            elif w == 'future':
                rec['flags'].append('原话出自后面的思考')
        for did in rec['docs']:
            dk = sc.doc_key(re.sub(r'^文档\s*', '', did))
            if dk not in first:
                rec['flags'].append(f'文档 {did} 不在本轨迹')
            elif ok_call and first[dk] > k:
                rec['flags'].append(f'依据文档 {did} 第 {first[dk]} 次调用才返回，晚于该说法所在的第 {k} 行')
        out.append(rec)
    return out


# ------------------------------------------------------------------ rendering

def render_chain_md(traj, needs, runs):
    status = doc_status(traj)
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '', '信息需求（冻结）：', n3.needs_text(needs), '']
    for name, p in runs.items():
        claims = check_claims(traj, p)
        by_call = {}
        for cl in claims:
            by_call.setdefault(cl['call'], []).append(cl)
        L += [f'## {name}', '', '| 次 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |', '|---|---|---|---|---|']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            gaps = '；'.join(f"{t.get('need')}：{t.get('target')}" for t in items(r, 'targets'))
            why = cell(r.get('why')) + (' ⓠ' if as_list(r.get('plan_quote')) else '')
            read = cell(r.get('read')) + (' ⓠ' if as_list(r.get('read_quotes')) else '')
            rp = r.get('repeat')
            if isinstance(rp, dict) and rp:
                read += f"〔重复：{cell(rp.get('what'))}（{'、'.join(as_list(rp.get('segs')))}；{cell(rp.get('new'))}）〕"
            for cl in by_call.get(st['n'], []):
                if cl['type'] != '直接支持' or cl['flags']:
                    read += f"｜核查：{cell(cl['claim'])}（{cl['type']}）" + (f"⚠{'；'.join(cl['flags'])}" if cl['flags'] else '')
            L.append(f"| {st['n']} | {why} | {cell(st['query'])} → {cell(gaps)} | {cell(render_got(traj, st, r, status))} | {read} |")
        L += ['', f"**结局**：{cell((p or {}).get('ending'))}", f"（日志：{n3.action_text(traj['stages'][-1])}）", '',
              f'<details><summary>{name} 回查区：原话与依据核查</summary>', '']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            k = st['n']
            pf = r.get('plan_from') or f'T{k - 1}'
            for q in as_list(r.get('plan_quote')):
                L.append(f"- 第{k}行 计划（{pf}）：“{cell(q)}”")
            for q in as_list(r.get('read_quotes')):
                L.append(f"- 第{k}行 理解（T{k}）：“{cell(q)}”")
            for e in items(r, 'evidence'):
                L.append(f"- 第{k}行 文档 {e.get('doc')}：“{cell(e.get('quote'))[:300]}”")
        L += ['', '依据核查：', '']
        for cl in claims:
            L.append(f"- 第{cl['call']}行 · {cell(cl['claim'])} · {cl['type']} · 原话“{cell(cl['claim_quote'])}” · 依据 {'、'.join(cl['docs']) or '—'}：{cell(cl['basis'])}"
                     + (f" · 之后：{cell(cl['later'])}" if cl['later'] else '') + (f" ⚠{'；'.join(cl['flags'])}" if cl['flags'] else ''))
        L += ['', '</details>', '']
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    nroot = os.path.join(raw_root, 'narr')
    passes = sorted(d for d in os.listdir(nroot) if os.path.isdir(os.path.join(nroot, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)

    def load(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if os.path.exists(path) else {}

    rep, norm_rep, fixes = {}, {}, {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        needs = load(os.path.join(raw_root, 'needs', t + '.json'))
        runs = {}
        for p in passes:
            runs[p] = load(os.path.join(nroot, p, t + '.json'))
            rep.setdefault(p, {})[t] = check(traj, needs, runs[p])
            norm, fx = normalize(runs[p])
            fixes.setdefault(p, {})[t] = fx
            norm_rep.setdefault(p, {})[t] = check(traj, needs, norm)
            led, diag = narr4.build_ledger(traj, needs, norm)
            claims = check_claims(traj, runs[p])
            os.makedirs(os.path.join(out_dir, 'LEDGERS', p), exist_ok=True)
            json.dump({'ledger': led, 'claim_checks': claims, 'diagnostics': diag},
                      open(os.path.join(out_dir, 'LEDGERS', p, t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            md = narr4.render_ledger_md(traj, needs, led, diag)
            md += '\n\n## 依据核查（按行）\n\n' + '\n'.join(
                f"- 第{c['call']}行 · {c['claim']} · {c['type']} · {c['basis']}" + (f" ⚠{'；'.join(c['flags'])}" if c['flags'] else '') for c in claims)
            open(os.path.join(out_dir, 'LEDGERS', p, t + '.md'), 'w', encoding='utf-8', newline='\n').write(md)
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_chain_md(traj, needs, runs))

    def totals(r):
        out = {}
        for p, rs in r.items():
            first = next(iter(rs.values()))
            out[p] = {k: sum(x[k] for x in rs.values()) for k in first if isinstance(first[k], int) and not isinstance(first[k], bool)}
            out[p]['coverage_ok_trajs'] = sum(1 for x in rs.values() if x['coverage_ok'])
        return out

    json.dump({'per_pass_totals': totals(rep), 'normalized_totals': totals(norm_rep), 'fixes': fixes,
               'per_trajectory': rep, 'per_trajectory_normalized': norm_rep},
              open(os.path.join(out_dir, 'NARR42_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'raw': totals(rep)}, ensure_ascii=False, indent=1))
