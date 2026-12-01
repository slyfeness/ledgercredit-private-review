# -*- coding: utf-8 -*-
"""narr v4: model writes why / targets / evidence / read (one paragraph with optional 【need】 tags) + ending.
The program fills the actual query, renders 'got' from evidence (non-extracted docs = 未提取, never 无关),
checks provenance and structure, flags late information in targets, and builds the ledger
(understanding history split by the 【】 tags). Helpers come from narr3.py / narr3l.py.

CLI:
  python narr4.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
     <raw_root>/needs/<tid>.json (reused from narr v3) and <raw_root>/narr/<pass>/<tid>.json
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr3l as n3l

SPECIAL = n3.GAP_SPECIAL
QUOTE_RE = n3.QUOTE_RE
TAG_RE = re.compile(r'【([^】]{1,20})】')
NOT_DISCUSSED = '〔思考未讨论〕'
render_input = n3l.render_input
narr_messages = n3l.narr_messages
items = n3l.items
row_of = n3.row_of
cell = n3.cell


# ------------------------------------------------------------------ rendering

def render_got(traj, st, r):
    returned = {d['id']: d for d in st['docs']}
    parts, cited = [], set()
    for e in items(r, 'evidence'):
        did = re.sub(r'^文档\s*', '', str(e.get('doc', '')).strip())
        key = sc.doc_key(did)
        cited.add(key)
        d = returned.get(did) or next((x for x in st['docs'] if sc.doc_key(x['id']) == key), None)
        note = str(e.get('note', ''))
        head = f'文档 {did}'
        if d is not None and not d['new'] and '旧文档' not in note:
            head = f"第 {d['first_step']} 次调用的旧文档 {did}"
        parts.append(f'{head}：{note}' + ('' if e.get('discussed', True) else NOT_DISCUSSED))
    if not st['docs']:
        return '无返回' if not parts else '；'.join(parts)
    rest = sum(1 for d in st['docs'] if sc.doc_key(d['id']) not in cited)
    if not parts:
        return f'未提取（共 {len(st["docs"])} 篇）'
    return '；'.join(parts) + (f'；其余 {rest} 篇未提取' if rest else '')


def split_read(read):
    """[(needs_list, clause)] by 【A】 / 【A/B】 tags; text before the first tag gets []."""
    out, pos, cur = [], 0, []
    for m in TAG_RE.finditer(read or ''):
        if m.start() > pos and (read[pos:m.start()].strip()):
            out.append((cur, read[pos:m.start()].strip()))
        cur = [x.strip() for x in re.split(r'[/／、,，]', m.group(1)) if x.strip()]
        pos = m.end()
    if (read or '')[pos:].strip():
        out.append((cur, read[pos:].strip()))
    return out


# ------------------------------------------------------------------ checks (provenance and structure only)

def where(quote, seg, k, kind):
    """'here' (the required segment), 'earlier', 'future', or 'missing'."""
    want = f'T{k - 1}' if kind == 'why' else f'T{k}'
    if n3.locate(quote, seg.get(want, ''))[0]:
        return 'here'
    hi = k - 1 if kind == 'why' else k
    for j in range(0, hi):
        if f'T{j}' != want and n3.locate(quote, seg.get(f'T{j}', ''))[0]:
            return 'earlier'
    for j in range(hi + 1, len(seg)):
        if n3.locate(quote, seg.get(f'T{j}', ''))[0]:
            return 'future'
    return 'missing'


def check(traj, needs_parsed, parsed):
    n = len(traj['stages'])
    seg = n3.segments(traj)
    ids = [x['id'] for x in n3.needs_list(needs_parsed)]
    legal = set(ids) | set(SPECIAL)
    first = n3.doc_first_call(traj)
    steps = [s for s in (parsed or {}).get('steps') or [] if isinstance(s, dict)]
    calls = sorted(s.get('call') for s in steps if isinstance(s.get('call'), int))
    keys = ('rows', 'why_quotes', 'why_here', 'why_earlier', 'why_future', 'why_missing',
            'read_quotes', 'read_here', 'read_earlier', 'read_future', 'read_missing',
            'read_tags', 'read_tag_bad', 'read_untagged_rows',
            'targets', 'target_need_bad', 'target_empty', 'rows_without_targets', 'target_late_info',
            'evidence', 'ev_ok', 'ev_near', 'ev_leak', 'ev_missing', 'ev_unknown_doc', 'ev_bad', 'ev_bad_needs', 'ev_not_discussed',
            'doc_refs_leak', 'program_phrase_quoted', 'empty_thought_rows', 'empty_thought_violations', 'empty_placeholders')
    c = {k: 0 for k in keys}
    problems = []
    res = {'n_calls': n, 'coverage_ok': calls == list(range(1, n + 1)), 'duplicate_calls': len(calls) - len(set(calls))}
    for s in steps:
        k = s.get('call')
        if not isinstance(k, int) or not 1 <= k <= n:
            problems.append(f'行号不合法：{k}')
            continue
        c['rows'] += 1
        why, read = str(s.get('why', '') or ''), str(s.get('read', '') or '')
        for kind, text in (('why', why), ('read', read)):
            for q in QUOTE_RE.findall(text):
                if any(p in q for p in n3.PROGRAM_PHRASES + ('返回后没有思考',)):
                    c['program_phrase_quoted'] += 1
                    problems.append(f'第{k}行 程序性说明被放进了「」')
                    continue
                c[f'{kind}_quotes'] += 1
                w = where(q, seg, k, kind)
                c[f'{kind}_{w}'] += 1
                if w in ('future', 'missing'):
                    problems.append(f'第{k}行 {kind} 原话{"出自后面的思考（时序错位）" if w == "future" else "找不到"}：「{q[:80]}」')
        tags = split_read(read)
        if not TAG_RE.search(read):
            c['read_untagged_rows'] += 1
        for nds, _ in tags:
            for x in nds:
                c['read_tags'] += 1
                if x not in legal:
                    c['read_tag_bad'] += 1
                    problems.append(f'第{k}行 read 标签不合法：{x}')
        if not (seg.get(f'T{k}') or '').strip():
            c['empty_thought_rows'] += 1
            if '返回后没有思考' not in read:
                c['empty_thought_violations'] += 1
                problems.append(f'第{k}行 T{k} 为空，read 没写"返回后没有思考"')
        ts = items(s, 'targets')
        if not ts:
            c['rows_without_targets'] += 1
            problems.append(f'第{k}行 没有 targets')
        for t in ts:
            c['targets'] += 1
            if t.get('need') not in legal:
                c['target_need_bad'] += 1
                problems.append(f"第{k}行 target 需求编号不合法：{t.get('need')}")
            if not str(t.get('target', '')).strip():
                c['target_empty'] += 1
            late = n3l.late_tokens(traj, k, t.get('target', ''))
            if late:
                c['target_late_info'] += 1
                problems.append(f'第{k}行 target 用了本次调用之后才出现的信息：{late}')
        for e in items(s, 'evidence'):
            c['evidence'] += 1
            if not str(e.get('note', '')).strip():
                c['empty_placeholders'] += 1
            if e.get('discussed') is False:
                c['ev_not_discussed'] += 1
            r = n3.check_fact(traj, k, dict(e, needs=e.get('needs') or ['暂无法对应']), legal)
            c['ev_' + r['status']] += 1
            if r.get('bad_needs'):
                c['ev_bad_needs'] += 1
            if r['status'] not in ('ok', 'near') or r.get('bad_needs'):
                problems.append(f"第{k}行 证据 {r['status']}：{r.get('why', '')}")
        text = ' '.join([why, read] + [str(e.get('note', '')) for e in items(s, 'evidence')])
        for did in n3.DOC_RE.findall(text):
            dk = sc.doc_key(did)
            if dk in first and first[dk] > k:
                c['doc_refs_leak'] += 1
                problems.append(f'第{k}行 提到文档 {did}，它第{first[dk]}次调用才返回（倒灌）')
    res.update(c)
    res['problems'] = problems
    return res


# ------------------------------------------------------------------ ledger

def build_ledger(traj, needs_parsed, parsed):
    ids = [x['id'] for x in n3.needs_list(needs_parsed)]
    keys = ids + list(SPECIAL) + ['未标需求']
    seg = n3.segments(traj)
    led = {k: {'question': None, 'evidence': [], 'understanding': [], 'searches': []} for k in keys}
    diag = []
    for x in n3.needs_list(needs_parsed):
        led[x['id']]['question'] = {'text': x.get('text', ''), 'question_words': x.get('question_words', '')}
    legal = set(ids) | set(SPECIAL)
    seen = {}
    for st in traj['stages']:
        k = st['n']
        r = row_of(parsed, k)
        for e in items(r, 'evidence'):
            e2 = dict(e, needs=e.get('needs') or ['暂无法对应'])
            chk = n3.check_fact(traj, k, e2, legal)
            if chk['status'] not in ('ok', 'near'):
                diag.append({'call': k, 'kind': 'evidence', 'status': chk['status'], 'quote': str(e.get('quote', ''))[:160]})
                continue
            ek = (sc.doc_key(chk['doc']), n3.loose(chk['quote']))
            if ek not in seen:
                seen[ek] = {'doc': chk['doc'], 'note': e.get('note', ''), 'quote': chk['quote'], 'text_first_call': chk['text_first_call'],
                            'text_first_doc': chk['text_first_doc'], 'cited_in_calls': [], 'discussed': [], 'needs': []}
            rec = seen[ek]
            rec['cited_in_calls'].append(k)
            rec['discussed'].append(bool(e.get('discussed', True)))
            for nd in chk['needs']:
                if nd in led and nd not in rec['needs']:
                    rec['needs'].append(nd)
                    led[nd]['evidence'].append(rec)
        read = str(r.get('read', '') or '')
        for nds, clause in split_read(read):
            bad = [q for q in QUOTE_RE.findall(clause) if where(q, seg, k, 'read') in ('future', 'missing')]
            if bad:
                diag.append({'call': k, 'kind': 'read', 'status': 'quote_not_found_or_future', 'quote': bad[0][:160]})
                continue
            targets = [x for x in nds if x in led] or ['未标需求']
            for nd in targets:
                led[nd]['understanding'].append({'call': k, 'seg': f'T{k}', 'text': clause})
        for t in items(r, 'targets'):
            if t.get('need') in led:
                led[t['need']]['searches'].append({'call': k, 'query': st['query'], 'target': t.get('target', ''),
                                                   'got': render_got(traj, st, r),
                                                   'new_docs': sum(1 for d in st['docs'] if d['new']),
                                                   'old_docs': sum(1 for d in st['docs'] if not d['new'])})
    led = {k: v for k, v in led.items() if k in ids or v['evidence'] or v['understanding'] or v['searches']}
    return led, diag


def render_ledger_md(traj, needs_parsed, led, diag):
    L = [f"# {traj['id']} 辅助账本", '', f"最终要回答：{(needs_parsed or {}).get('final', '')}", '']
    for k, v in led.items():
        L.append(f'## 需求 {k}' + (f"：{v['question']['text']}" if v['question'] else ''))
        if v['question']:
            L.append(f"题目原话：{v['question']['question_words']}")
        L += ['', '**证据历史**（原文首次出现位置由程序按实际返回定位）']
        for e in sorted(v['evidence'], key=lambda e: e['text_first_call'] or 99):
            nd = '' if all(e['discussed']) else '（有思考未讨论）'
            L.append(f"- 首次出现：第{e['text_first_call']}次返回（文档 {e['text_first_doc']}）· {cell(e['note'])}{nd}"
                     f"｜“{cell(e['quote'])[:200]}”（第{'、'.join(map(str, e['cited_in_calls']))}行）")
        if not v['evidence']:
            L.append('- 无')
        L += ['', '**理解与判断历史**（取自各行 read 中标了这个需求的句子）']
        for u in v['understanding']:
            L.append(f"- 第{u['call']}次调用后（{u['seg']}）：{cell(u['text'])}")
        if not v['understanding']:
            L.append('- 无')
        L += ['', '**搜索历史**（题目原话见上，可与实际搜索对象对照）', '', '| 调用 | 实际在追什么 | 实际查询 | 新/旧文档 | 得到了什么 |', '|---|---|---|---|---|']
        for s in v['searches']:
            L.append(f"| {s['call']} | {cell(s['target'])} | {cell(s['query'])[:160]} | {s['new_docs']}/{s['old_docs']} | {cell(s['got'])[:200]} |")
        if not v['searches']:
            L.append('| — | 未被主动搜索 | | | |')
        L.append('')
    if diag:
        L += ['## 诊断（核对未通过，未进入上面的账本）', ''] + [f"- 第{d['call']}行 {d['kind']} {d['status']}：{cell(d.get('quote'))}" for d in diag]
    return '\n'.join(L)


def render_chain_md(traj, needs_parsed, runs):
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '', '信息需求：', n3.needs_text(needs_parsed), '']
    for name, p in runs.items():
        L += [f'## {name}', '', '| 次 | 为什么准备这样搜 | 实际搜了什么 | 搜索得到了什么 | 怎样理解这次返回 | 追的缺口 |',
              '|---|---|---|---|---|---|']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            gaps = '；'.join(f"{t.get('need')}：{t.get('target')}" for t in items(r, 'targets'))
            L.append(f"| {st['n']} | {cell(r.get('why'))} | {cell(st['query'])} | {cell(render_got(traj, st, r))} | "
                     f"{cell(r.get('read'))} | {cell(gaps)} |")
        L += ['', f"**结局**：{cell((p or {}).get('ending'))}", f"（日志：{n3.action_text(traj['stages'][-1])}）", '']
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    nroot = os.path.join(raw_root, 'narr')
    passes = sorted(d for d in os.listdir(nroot) if os.path.isdir(os.path.join(nroot, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)

    def load(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if os.path.exists(path) else {}

    report, needs_rep = {}, {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        needs = load(os.path.join(raw_root, 'needs', t + '.json'))
        needs_rep[t] = n3.check_needs(traj['question'], needs)
        runs = {}
        for p in passes:
            runs[p] = load(os.path.join(nroot, p, t + '.json'))
            report.setdefault(p, {})[t] = check(traj, needs, runs[p])
            led, diag = build_ledger(traj, needs, runs[p])
            os.makedirs(os.path.join(out_dir, 'LEDGERS', p), exist_ok=True)
            json.dump({'ledger': led, 'diagnostics': diag}, open(os.path.join(out_dir, 'LEDGERS', p, t + '.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
            open(os.path.join(out_dir, 'LEDGERS', p, t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_ledger_md(traj, needs, led, diag))
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_chain_md(traj, needs, runs))
    tot = {}
    for p, rs in report.items():
        first = next(iter(rs.values()))
        tot[p] = {k: sum(r[k] for r in rs.values()) for k in first if isinstance(first[k], int) and not isinstance(first[k], bool)}
        tot[p]['coverage_ok_trajs'] = sum(1 for r in rs.values() if r['coverage_ok'])
    tot['needs'] = {'valid': sum(1 for r in needs_rep.values() if r['valid']), 'trajectories': len(needs_rep)}
    json.dump({'per_pass_totals': tot, 'per_trajectory': report, 'needs': needs_rep},
              open(os.path.join(out_dir, 'NARR4_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tot, ensure_ascii=False, indent=1))
