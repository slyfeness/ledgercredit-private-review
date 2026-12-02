# -*- coding: utf-8 -*-
"""narr v3-lite: the model does four jobs per row (why / targets / evidence / understanding);
the program fills the actual query, renders got and 'how understood' from the merged records,
checks provenance and structure, flags late information in targets, and builds the ledger.
Shared helpers (input rendering, segments, quote location, fact check) come from narr3.py.

CLI:
  python narr3l.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
     <raw_root>/needs/<tid>.json (reused from narr v3) and <raw_root>/narr/<pass>/<tid>.json
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3

SPECIAL = n3.GAP_SPECIAL
QUOTE_RE = n3.QUOTE_RE
NOT_DISCUSSED = '〔思考未讨论〕'


def render_input(traj):
    """v3 input plus one line per call naming where each part of row k is read from."""
    txt = n3.render_input(traj)
    return re.sub(r'^### 调用 (\d+)$',
                  lambda m: f"### 调用 {m.group(1)}\n（第 {m.group(1)} 行：理由看上面的 T{int(m.group(1)) - 1}；"
                            f"得到看本次返回；理解看下面的 T{m.group(1)}）", txt, flags=re.M)


def narr_messages(prompt, traj, needs_parsed):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(
                n_calls=len(traj['stages']), question=traj['question'],
                needs_text=n3.needs_text(needs_parsed), trajectory_text=render_input(traj))}]


row_of = n3.row_of
cell = n3.cell


def items(r, key):
    return [x for x in (r.get(key) or []) if isinstance(x, dict)]


# ------------------------------------------------------------------ rendering got / understanding

def render_got(traj, st, r):
    returned = {d['id']: d for d in st['docs']}
    ev = items(r, 'evidence')
    parts, cited = [], set()
    for e in ev:
        did = re.sub(r'^文档\s*', '', str(e.get('doc', '')).strip())
        key = sc.doc_key(did)
        cited.add(key)
        d = returned.get(did) or next((x for x in st['docs'] if sc.doc_key(x['id']) == key), None)
        head = f"第 {d['first_step']} 次调用的旧文档 {did}" if d is not None and not d['new'] else f'文档 {did}'
        parts.append(f"{head}：{e.get('note', '')}" + ('' if e.get('discussed', True) else NOT_DISCUSSED))
    if not st['docs']:
        return '无返回' if not parts else '；'.join(parts)
    rest = sum(1 for d in st['docs'] if sc.doc_key(d['id']) not in cited)
    if not parts:
        return '无关'
    return '；'.join(parts) + (f'；其余 {rest} 篇无关' if rest else '')


def render_understanding(traj, st, r):
    if not (n3.segments(traj).get(f"T{st['n']}") or '').strip():
        return '返回后没有思考'
    us = items(r, 'understanding')
    if not us:
        return '（未记录）'
    return '；'.join(str(u.get('text', '')) + (f"「{u['quote']}」" if str(u.get('quote', '')).strip() else '') for u in us)


# ------------------------------------------------------------------ checks (provenance and structure only)

def late_tokens(traj, k, text):
    """Names / numbers in a target that first appear after call k was issued (in return k or Tk)."""
    seg = n3.segments(traj)
    st = traj['stages'][k - 1]
    before = sc.fold(' '.join([traj['question'], st['query']] + [seg.get(f'T{j}') or '' for j in range(k)]))
    after = sc.fold(' '.join(d['text'] for d in st['docs']) + ' ' + (seg.get(f'T{k}') or ''))
    toks = {w for w in re.findall(r"[A-Za-zÀ-ÿ'-]{3,}|\d{3,4}", text or '') if w[0].isupper() or w[0].isdigit()}
    return sorted(x for x in toks if sc.fold(x) not in before and sc.fold(x) in after)


def check(traj, needs_parsed, parsed):
    n = len(traj['stages'])
    seg = n3.segments(traj)
    ids = [x['id'] for x in n3.needs_list(needs_parsed)]
    legal = set(ids) | set(SPECIAL)
    first = n3.doc_first_call(traj)
    steps = [s for s in (parsed or {}).get('steps') or [] if isinstance(s, dict)]
    calls = sorted(s.get('call') for s in steps if isinstance(s.get('call'), int))
    keys = ('rows', 'why_quotes', 'why_quotes_ok', 'und_items', 'und_quotes', 'und_quotes_ok', 'und_need_bad',
            'targets', 'target_need_bad', 'target_empty', 'rows_without_targets', 'target_late_info',
            'evidence', 'ev_ok', 'ev_near', 'ev_leak', 'ev_missing', 'ev_unknown_doc', 'ev_bad', 'ev_bad_needs',
            'ev_not_discussed', 'doc_refs_leak', 'program_phrase_quoted', 'empty_thought_rows', 'empty_thought_violations',
            'empty_placeholders')
    c = {k: 0 for k in keys}
    problems = []
    res = {'n_calls': n, 'coverage_ok': calls == list(range(1, n + 1)), 'duplicate_calls': len(calls) - len(set(calls))}
    for s in steps:
        k = s.get('call')
        if not isinstance(k, int) or not 1 <= k <= n:
            problems.append(f'行号不合法：{k}')
            continue
        c['rows'] += 1
        prev, cur = f'T{k - 1}', f'T{k}'
        why = str(s.get('why', '') or '')
        for q in QUOTE_RE.findall(why):
            if any(p in q for p in n3.PROGRAM_PHRASES):
                c['program_phrase_quoted'] += 1
                problems.append(f'第{k}行 程序性说明被放进了「」')
                continue
            c['why_quotes'] += 1
            if n3.locate(q, seg.get(prev, ''))[0]:
                c['why_quotes_ok'] += 1
            else:
                problems.append(f'第{k}行 why 原话不在 {prev}：「{q[:80]}」')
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
            late = late_tokens(traj, k, t.get('target', ''))
            if late:
                c['target_late_info'] += 1
                problems.append(f"第{k}行 target 用了本次调用之后才出现的信息：{late}")
        for e in items(s, 'evidence'):
            c['evidence'] += 1
            if not str(e.get('note', '')).strip():
                c['empty_placeholders'] += 1
            if e.get('discussed') is False:
                c['ev_not_discussed'] += 1
            r = n3.check_fact(traj, k, e, legal)
            c['ev_' + r['status']] += 1
            if r.get('bad_needs'):
                c['ev_bad_needs'] += 1
            if r['status'] not in ('ok', 'near') or r.get('bad_needs'):
                problems.append(f"第{k}行 证据 {r['status']}：{r.get('why', '')}")
        empty_thought = not (seg.get(cur) or '').strip()
        us = items(s, 'understanding')
        if empty_thought:
            c['empty_thought_rows'] += 1
            if us:
                c['empty_thought_violations'] += 1
                problems.append(f'第{k}行 {cur} 为空却写了理解')
        for u in us:
            c['und_items'] += 1
            if not str(u.get('text', '')).strip():
                c['empty_placeholders'] += 1
            q = str(u.get('quote', '') or '').strip()
            if q:
                c['und_quotes'] += 1
                if n3.locate(q, seg.get(cur, ''))[0]:
                    c['und_quotes_ok'] += 1
                else:
                    problems.append(f'第{k}行 理解原话不在 {cur}：「{q[:80]}」')
            bad = [x for x in (u.get('needs') or []) if x not in legal]
            if bad:
                c['und_need_bad'] += 1
                problems.append(f'第{k}行 理解的需求编号不合法：{bad}')
        text = ' '.join([why] + [str(e.get('note', '')) for e in items(s, 'evidence')] + [str(u.get('text', '')) for u in us])
        for did in n3.DOC_RE.findall(text):
            dk = sc.doc_key(did)
            if dk in first and first[dk] > k:
                c['doc_refs_leak'] += 1
                problems.append(f'第{k}行 提到文档 {did}，它第{first[dk]}次调用才返回（倒灌）')
    res.update(c)
    res['problems'] = problems
    return res


# ------------------------------------------------------------------ ledger (reliable entries only; failed ones go to diagnostics)

def build_ledger(traj, needs_parsed, parsed):
    ids = [x['id'] for x in n3.needs_list(needs_parsed)]
    keys = ids + list(SPECIAL)
    seg = n3.segments(traj)
    led = {k: {'question': None, 'evidence': [], 'understanding': [], 'searches': []} for k in keys}
    diag = []
    for x in n3.needs_list(needs_parsed):
        led[x['id']]['question'] = {'text': x.get('text', ''), 'question_words': x.get('question_words', '')}
    legal = set(keys)
    seen = {}
    for st in traj['stages']:
        k = st['n']
        r = row_of(parsed, k)
        for e in items(r, 'evidence'):
            chk = n3.check_fact(traj, k, e, legal)
            if chk['status'] not in ('ok', 'near'):
                diag.append({'call': k, 'kind': 'evidence', 'status': chk['status'], 'doc': e.get('doc'), 'quote': str(e.get('quote', ''))[:160]})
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
        for u in items(r, 'understanding'):
            q = str(u.get('quote', '') or '').strip()
            if q and not n3.locate(q, seg.get(f'T{k}', ''))[0]:
                diag.append({'call': k, 'kind': 'understanding', 'status': 'quote_not_in_Tk', 'quote': q[:160]})
                continue
            for nd in u.get('needs') or []:
                if nd in led:
                    led[nd]['understanding'].append({'call': k, 'seg': f'T{k}', 'text': u.get('text', ''), 'quote': q})
        for t in items(r, 'targets'):
            if t.get('need') in led:
                led[t['need']]['searches'].append({'call': k, 'query': st['query'], 'target': t.get('target', ''),
                                                   'got': render_got(traj, st, r),
                                                   'new_docs': sum(1 for d in st['docs'] if d['new']),
                                                   'old_docs': sum(1 for d in st['docs'] if not d['new'])})
    led = {k: v for k, v in led.items() if k in ids or v['evidence'] or v['understanding'] or v['searches']}
    return led, diag


def fold(us):
    groups = []
    for u in us:
        if groups and n3.loose(groups[-1][-1]['text']) == n3.loose(u['text']):
            groups[-1].append(u)
        else:
            groups.append([u])
    return groups


def render_ledger_md(traj, needs_parsed, led, diag):
    L = [f"# {traj['id']} 辅助账本", '', f"最终要回答：{(needs_parsed or {}).get('final', '')}", '']
    for k, v in led.items():
        L.append(f'## 需求 {k}' + (f"：{v['question']['text']}" if v['question'] else ''))
        if v['question']:
            L.append(f"题目原话：{v['question']['question_words']}")
        L += ['', '**证据历史**（原文首次出现位置由程序按实际返回定位）']
        for e in sorted(v['evidence'], key=lambda e: e['text_first_call'] or 99):
            nd = '' if all(e['discussed']) else '（有一次或多次思考未讨论）'
            L.append(f"- 首次出现：第{e['text_first_call']}次返回（文档 {e['text_first_doc']}）· {cell(e['note'])}{nd}"
                     f"｜“{cell(e['quote'])[:200]}”（第{'、'.join(map(str, e['cited_in_calls']))}行）")
        if not v['evidence']:
            L.append('- 无')
        L += ['', '**理解与判断历史**（agent 实际表达的理解；完全相同的连续记录折叠显示）']
        for grp in fold(v['understanding']):
            calls = '、'.join(str(u['call']) for u in grp)
            L.append(f"- 第{calls}次调用后：{cell(grp[0]['text'])}")
            for u in grp:
                if u['quote']:
                    L.append(f"  - {u['seg']}：「{cell(u['quote'])[:200]}」")
        if not v['understanding']:
            L.append('- 无')
        L += ['', '**搜索历史**', '', '| 调用 | 实际在追什么 | 实际查询 | 新/旧文档 | 得到了什么 |', '|---|---|---|---|---|']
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
                     f"{cell(render_understanding(traj, st, r))} | {cell(gaps)} |")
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
              open(os.path.join(out_dir, 'NARR3L_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tot, ensure_ascii=False, indent=1))
