# -*- coding: utf-8 -*-
"""narr v3: one row per real call. Model writes why / why_plans / got / facts / read / gaps / judgments;
the program fills the actual query, checks provenance and structure, renders the six-column chain and
builds the per-need ledger (question words, evidence history, judgment history, search history).

"Checks passed" means provenance and structure only (quotes are where they must be, ids are legal,
no later material in earlier rows). It does not mean the summaries are semantically right.

CLI:
  python narr3.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
     <raw_root>/needs/<tid>.json and <raw_root>/narr/<pass>/<tid>.json hold call records with 'parsed'.
  writes <out_dir>/NARR3_CHECKS.json, CHAINS_FOR_CLAUDE/<tid>.md, LEDGERS/<pass>/<tid>.{json,md},
         RETURNS_INDEX/<tid>.json
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc

STATUS_WORDS = ('未解决', '倾向', '存疑', '已认定', '已排除')
GAP_SPECIAL = ('需求外', '暂无法对应')
PROGRAM_PHRASES = ('思考未说明理由', '返回后没有思考', '未定位到对应依据')
QUOTE_RE = re.compile(r'「([^」]{2,})」')
DOC_RE = re.compile(r'文档\s*([A-Za-z0-9_]+:[0-9]+(?:@[0-9]+)?|[0-9]{2,})')
NOT_DISCUSSED = '〔思考未讨论〕'


def loose(s):
    return re.sub(r'\s+', ' ', re.sub(r'["\'`“”‘’*]', '', sc.norm(s or '')))


def cell(x):
    return str(x or '').replace('|', '｜').replace('\n', ' ')


# ------------------------------------------------------------------ inputs

def segments(traj):
    """T0 = thinking before call 1; Tk = thinking after the return of call k."""
    seg = {'T0': traj['stages'][0]['pre']}
    for st in traj['stages']:
        seg[f"T{st['n']}"] = st['after']
    return seg


def render_input(traj):
    L = ['### 思考段 T0', traj['stages'][0]['pre'] or '（空）', '']
    for st in traj['stages']:
        k = st['n']
        L.append(f'### 调用 {k}')
        qs = st['queries']
        for i, q in enumerate(qs, 1):
            L.append(f"实际查询{'' if len(qs) == 1 else ' ' + str(i)}：{q}")
        L.append('本次返回：')
        if not st['docs']:
            L.append('（无返回）')
        for d in st['docs']:
            if d['new']:
                L += [f"#### 文档 {d['id']} {d['title']}（新文档）", d['text']]
            else:
                L.append(f"#### 文档 {d['id']} {d['title']}（第{d['first_step']}次调用已返回，内容略）")
        L.append(f"本次后剩余调用数：{st['remaining'] if st['remaining'] is not None else '未知'}")
        L += ['', f'### 思考段 T{k}', st['after'] or '（空）', '']
    fin = traj['final']
    L += ['### 最终状态', ('正式交卷：' + fin['text']) if fin['submitted'] else '未有效交卷']
    return '\n'.join(L)


def needs_list(needs_parsed):
    return [x for x in (needs_parsed or {}).get('needs') or [] if isinstance(x, dict) and x.get('id')]


def needs_text(needs_parsed):
    L = [f"最终要回答：{(needs_parsed or {}).get('final', '')}"]
    for x in needs_list(needs_parsed):
        L.append(f"{x['id']}：{x.get('text', '')}（题目原话：{x.get('question_words', '')}）")
    return '\n'.join(L)


def check_needs(question, needs_parsed):
    """Structure of the needs output; question_words must be copied from the question."""
    p = needs_parsed if isinstance(needs_parsed, dict) else {}
    items = needs_list(p)
    ids = [x['id'] for x in items]
    qw_ok = sum(1 for x in items if loose(x.get('question_words', '')) and loose(x.get('question_words', '')) in loose(question))
    problems = []
    if not str(p.get('final', '')).strip():
        problems.append('缺 final')
    if not items:
        problems.append('没有信息需求')
    if len(ids) != len(set(ids)):
        problems.append('需求编号重复')
    for x in items:
        if not str(x.get('text', '')).strip():
            problems.append(f"{x['id']} 缺 text")
        if loose(x.get('question_words', '')) not in loose(question) or not loose(x.get('question_words', '')):
            problems.append(f"{x['id']} 的 question_words 不是题目原话")
    return {'valid': not [q for q in problems if '原话' not in q], 'n_needs': len(items),
            'question_words_ok': qw_ok, 'problems': problems}


def needs_messages(prompt, question):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(question=question)}]


def narr_messages(prompt, traj, needs_parsed):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(
                n_calls=len(traj['stages']), question=traj['question'],
                needs_text=needs_text(needs_parsed), trajectory_text=render_input(traj))}]


def returns_index(traj):
    """Every document actually returned, per call (facts are not the whole evidence the agent saw)."""
    return [{'call': st['n'], 'doc': d['id'], 'title': d['title'], 'new': d['new'],
             'first_call': d['first_step'], 'chars': len(d['text'] or '')}
            for st in traj['stages'] for d in st['docs']]


def row_of(parsed, k):
    for s in (parsed or {}).get('steps') or []:
        if isinstance(s, dict) and s.get('call') == k:
            return s
    return {}


def action_text(st):
    a = st.get('action', '')
    if a.startswith('交卷：'):
        body = re.sub(r'\s+', ' ', a[3:]).strip()
        return '交卷：' + body[:150] + ('…' if len(body) > 150 else '')
    return a


# ------------------------------------------------------------------ provenance helpers

def locate(quote, text):
    """(match, offset): match is 'exact' | 'near' | None; offset is in the loose-normalized text."""
    lq, lt = loose(quote), loose(text)
    if lq and lq in lt:
        return 'exact', lt.find(lq)
    m = sc.found_in(quote, text)
    return m, None


def doc_first_call(traj):
    out = {}
    for st in traj['stages']:
        for d in st['docs']:
            out.setdefault(sc.doc_key(d['id']), st['n'])
    return out


def texts_upto(traj, k, key=None):
    """[(call, doc_id, text)] actually returned at calls <= k (old docs carry their first-return text)."""
    return [(st['n'], d['id'], d['text']) for st in traj['stages'][:k] for d in st['docs']
            if d['text'] and (key is None or sc.doc_key(d['id']) == key)]


def text_first_call(traj, quote):
    """Earliest call whose returned text contains this passage (any document)."""
    for call, did, text in texts_upto(traj, len(traj['stages'])):
        if sc.found_in(quote, text):
            return call, did
    return None, None


def check_fact(traj, k, fact, legal_needs):
    if not isinstance(fact, dict):
        return {'status': 'bad', 'why': '不是对象'}
    doc = re.sub(r'^文档\s*', '', str(fact.get('doc', '') or '').strip())
    quote = str(fact.get('quote', '') or '').strip()
    needs = fact.get('needs') if isinstance(fact.get('needs'), list) else []
    if not doc or not quote or not needs:
        return {'status': 'bad', 'why': 'doc、quote、needs 有空项'}
    bad_needs = [x for x in needs if x not in legal_needs]
    key = sc.doc_key(doc)
    first = doc_first_call(traj).get(key)
    out = {'doc': doc, 'quote': quote, 'needs': needs, 'bad_needs': bad_needs, 'doc_first_call': first}
    tf, tdoc = text_first_call(traj, quote)
    out.update(text_first_call=tf, text_first_doc=tdoc)
    if first is None:
        return dict(out, status='unknown_doc', why='文档号不在本轨迹')
    if first > k:
        return dict(out, status='leak', why=f'文档第{first}次调用才返回')
    best = None
    for _, _, text in texts_upto(traj, k, key):
        m = sc.found_in(quote, text)
        if m == 'exact':
            best = 'ok'
            break
        if m == 'near':
            best = 'near'
    if best is None:
        return dict(out, status='missing', why='原文在该文档截至本次的返回里找不到')
    return dict(out, status=best, why='' if not bad_needs else f'需求编号不合法：{bad_needs}')


# ------------------------------------------------------------------ checks (provenance and structure only)

def check(traj, needs_parsed, parsed):
    n = len(traj['stages'])
    seg = segments(traj)
    ids = [x['id'] for x in needs_list(needs_parsed)]
    legal_fact_needs = set(ids) | set(GAP_SPECIAL)
    legal_gap_needs = set(ids) | set(GAP_SPECIAL)
    legal_judg_needs = set(ids) | set(GAP_SPECIAL)
    first = doc_first_call(traj)
    steps = [s for s in (parsed or {}).get('steps') or [] if isinstance(s, dict)]
    calls = sorted(s.get('call') for s in steps if isinstance(s.get('call'), int))
    c = {k: 0 for k in ('rows', 'why_quotes', 'why_quotes_ok', 'why_plans', 'why_plans_ok', 'read_quotes', 'read_quotes_ok',
                        'judgments', 'judgments_ok', 'judgment_status_bad', 'judgment_need_bad',
                        'gaps', 'gap_need_bad', 'gap_target_empty', 'rows_without_gaps',
                        'facts', 'facts_ok', 'facts_near', 'facts_leak', 'facts_missing', 'facts_unknown_doc', 'facts_bad',
                        'facts_bad_needs', 'doc_refs_leak', 'program_phrase_quoted', 'empty_placeholders',
                        'empty_thought_rows', 'empty_thought_violations', 'not_discussed_tags', 'shared_positions')}
    problems, positions = [], []
    res = {'n_calls': n, 'coverage_ok': calls == list(range(1, n + 1)), 'duplicate_calls': len(calls) - len(set(calls))}

    def q_check(kind, k, segname, quote):
        m, off = locate(quote, seg.get(segname, ''))
        positions.append({'call': k, 'field': kind, 'seg': segname, 'offset': off, 'match': m, 'quote': quote[:120]})
        if not m:
            problems.append(f'第{k}行 {kind} 原话不在 {segname}：「{quote[:80]}」')
        return bool(m)

    for s in steps:
        k = s.get('call')
        if not isinstance(k, int) or not 1 <= k <= n:
            problems.append(f'行号不合法：{k}')
            continue
        c['rows'] += 1
        prev, cur = f'T{k - 1}', f'T{k}'
        why, read = str(s.get('why', '') or ''), str(s.get('read', '') or '')
        for field_text in (why, read):
            for q in QUOTE_RE.findall(field_text):
                if any(p in q for p in PROGRAM_PHRASES):
                    c['program_phrase_quoted'] += 1
                    problems.append(f'第{k}行 程序性说明被放进了「」：{q[:40]}')
        for q in QUOTE_RE.findall(why):
            c['why_quotes'] += 1
            c['why_quotes_ok'] += q_check('why', k, prev, q)
        for p in s.get('why_plans') or []:
            if not str(p).strip():
                c['empty_placeholders'] += 1
                continue
            c['why_plans'] += 1
            c['why_plans_ok'] += q_check('why_plans', k, prev, str(p))
        for q in QUOTE_RE.findall(read):
            c['read_quotes'] += 1
            c['read_quotes_ok'] += q_check('read', k, cur, q)
        empty_thought = not (seg.get(cur) or '').strip()
        if empty_thought:
            c['empty_thought_rows'] += 1
            if '返回后没有思考' not in read or s.get('judgments'):
                c['empty_thought_violations'] += 1
                problems.append(f'第{k}行 {cur} 为空，但 read/judgments 没按规定写')
        for j in s.get('judgments') or []:
            if not isinstance(j, dict) or not all(str(j.get(x, '')).strip() for x in ('need', 'status', 'quote')):
                c['empty_placeholders'] += 1
                problems.append(f'第{k}行 judgments 有空项')
                continue
            c['judgments'] += 1
            if not str(j['status']).startswith(STATUS_WORDS):
                c['judgment_status_bad'] += 1
                problems.append(f"第{k}行 判断状态不以规定词开头：{j['status']}")
            if j['need'] not in legal_judg_needs:
                c['judgment_need_bad'] += 1
                problems.append(f"第{k}行 判断的需求编号不合法：{j['need']}")
            c['judgments_ok'] += q_check('judgment', k, cur, str(j['quote']))
        gaps = s.get('gaps') or []
        if not gaps:
            c['rows_without_gaps'] += 1
            problems.append(f'第{k}行 没有 gaps')
        for g in gaps:
            if not isinstance(g, dict):
                c['empty_placeholders'] += 1
                continue
            c['gaps'] += 1
            if g.get('need') not in legal_gap_needs:
                c['gap_need_bad'] += 1
                problems.append(f"第{k}行 gaps 需求编号不合法：{g.get('need')}")
            if not str(g.get('target', '')).strip():
                c['gap_target_empty'] += 1
                problems.append(f'第{k}行 gaps 缺 target')
        for f in s.get('facts') or []:
            r = check_fact(traj, k, f, legal_fact_needs)
            c['facts'] += 1
            c['facts_' + r['status']] += 1
            if r.get('bad_needs'):
                c['facts_bad_needs'] += 1
            if r['status'] not in ('ok', 'near') or r.get('bad_needs'):
                problems.append(f"第{k}行 原文依据 {r['status']}：{r.get('why', '')}")
        text = ' '.join([why, str(s.get('got', '')), read])
        c['not_discussed_tags'] += text.count(NOT_DISCUSSED)
        for did in DOC_RE.findall(text):
            dk = sc.doc_key(did)
            if dk in first and first[dk] > k:
                c['doc_refs_leak'] += 1
                problems.append(f'第{k}行 提到文档 {did}，它第{first[dk]}次调用才返回（倒灌）')
    # the same sentence quoted by read (row k) and why (row k+1) keeps one position
    pos = {(p['seg'], p['offset']) for p in positions if p['field'] == 'read' and p['offset'] is not None}
    c['shared_positions'] = sum(1 for p in positions if p['field'] == 'why' and (p['seg'], p['offset']) in pos)
    res.update(c)
    res['problems'] = problems
    res['positions'] = positions
    return res


# ------------------------------------------------------------------ ledger (program-built, every entry carries its source)

def build_ledger(traj, needs_parsed, parsed):
    ids = [x['id'] for x in needs_list(needs_parsed)]
    keys = ids + ['需求外', '暂无法对应']
    led = {k: {'question': None, 'evidence': [], 'judgments': [], 'searches': [], 'latest': None} for k in keys}
    for x in needs_list(needs_parsed):
        led[x['id']]['question'] = {'text': x.get('text', ''), 'question_words': x.get('question_words', '')}
    legal = set(ids) | set(GAP_SPECIAL)
    seen_ev = {}
    for st in traj['stages']:
        k = st['n']
        r = row_of(parsed, k)
        for f in r.get('facts') or []:
            chk = check_fact(traj, k, f, legal)
            if chk['status'] == 'bad':
                continue
            ev_key = (sc.doc_key(chk['doc']), loose(chk['quote']))
            if ev_key not in seen_ev:
                seen_ev[ev_key] = {'doc': chk['doc'], 'quote': chk['quote'], 'check': chk['status'],
                                   'text_first_call': chk['text_first_call'], 'text_first_doc': chk['text_first_doc'],
                                   'cited_in_calls': [], 'needs': []}
            rec = seen_ev[ev_key]
            rec['cited_in_calls'].append(k)
            for nd in chk['needs']:
                if nd in led and nd not in rec['needs']:
                    rec['needs'].append(nd)
                    led[nd]['evidence'].append(rec)
        for j in r.get('judgments') or []:
            if isinstance(j, dict) and j.get('need') in led and j.get('status') and j.get('quote'):
                led[j['need']]['judgments'].append({'call': k, 'seg': f'T{k}', 'status': j['status'], 'quote': j['quote']})
        for g in r.get('gaps') or []:
            if isinstance(g, dict) and g.get('need') in led:
                led[g['need']]['searches'].append({
                    'call': k, 'query': st['query'], 'target': g.get('target', ''), 'got': r.get('got', ''),
                    'new_docs': sum(1 for d in st['docs'] if d['new']), 'old_docs': sum(1 for d in st['docs'] if not d['new'])})
    for k in keys:
        if led[k]['judgments']:
            last = led[k]['judgments'][-1]
            led[k]['latest'] = {'status': last['status'], 'source': f"第{last['call']}次调用后的思考 {last['seg']}"}
    return {k: v for k, v in led.items() if k in ids or v['evidence'] or v['judgments'] or v['searches']}


def fold_judgments(js):
    """Group consecutive judgments with the same stance (display only); a change always starts a new group."""
    groups = []
    for j in js:
        if groups and loose(groups[-1][-1]['status']) == loose(j['status']):
            groups[-1].append(j)
        else:
            groups.append([j])
    return groups


def render_ledger_md(traj, needs_parsed, led):
    L = [f"# {traj['id']} 辅助账本", '', f"最终要回答：{(needs_parsed or {}).get('final', '')}", '']
    for k, v in led.items():
        L.append(f'## 需求 {k}' + (f"：{v['question']['text']}" if v['question'] else ''))
        if v['question']:
            L.append(f"题目原话：{v['question']['question_words']}")
        L.append(f"最近一次明确表达的判断：{v['latest']['status'] + '（' + v['latest']['source'] + '）' if v['latest'] else '暂无'}")
        L += ['', '**证据历史**（原文首次出现在哪次调用的返回中，由程序按原文定位）']
        for e in sorted(v['evidence'], key=lambda e: (e['text_first_call'] or 99)):
            first = f"首次出现：第{e['text_first_call']}次返回（文档 {e['text_first_doc']}）"
            L.append(f"- {first}：“{cell(e['quote'])[:220]}”"
                     f"（第{'、'.join(map(str, e['cited_in_calls']))}行引用，引自文档 {e['doc']}；核对：{e['check']}）")
        if not v['evidence']:
            L.append('- 无')
        L += ['', '**判断历史**（agent 明确表达的立场，附思考原句；连续相同的表态折叠显示，变化不合并）']
        for grp in fold_judgments(v['judgments']):
            calls = '、'.join(str(j['call']) for j in grp)
            head = f"- 第{calls}次调用后均明确：{grp[0]['status']}" if len(grp) > 1 else f"- 第{calls}次调用后（{grp[0]['seg']}）：{grp[0]['status']}"
            L.append(head)
            for j in grp:
                L.append(f"  - {j['seg']}：「{cell(j['quote'])[:200]}」")
        if not v['judgments']:
            L.append('- 无')
        L += ['', '**搜索历史**', '', '| 调用 | 实际搜索对象 | 实际查询 | 新/旧文档 | 搜索得到了什么 |', '|---|---|---|---|---|']
        for s in v['searches']:
            L.append(f"| {s['call']} | {cell(s['target'])} | {cell(s['query'])[:160]} | {s['new_docs']}/{s['old_docs']} | {cell(s['got'])[:200]} |")
        if not v['searches']:
            L.append('| — | 未被主动搜索 | | | |')
        L.append('')
    return '\n'.join(L)


# ------------------------------------------------------------------ readable chain (six columns + back-end records)

def render_chain_md(traj, needs_parsed, runs):
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '', '信息需求：', needs_text(needs_parsed), '']
    for name, p in runs.items():
        L += [f'## {name}', '', '| 次 | 为什么准备这样搜 | 实际搜了什么 | 搜索得到了什么 | 怎样理解这次返回 | 追的缺口 |',
              '|---|---|---|---|---|---|']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            gaps = '；'.join(f"{g.get('need')}：{g.get('target')}" for g in r.get('gaps') or [] if isinstance(g, dict))
            L.append(f"| {st['n']} | {cell(r.get('why'))} | {cell(st['query'])} | {cell(r.get('got'))} | {cell(r.get('read'))} | {cell(gaps)} |")
        L += ['', f"**结局**：{cell((p or {}).get('ending'))}", f"（日志：{action_text(traj['stages'][-1])}）", '',
              '### 后台记录（不在给人看的表里）', '']
        legal = {x['id'] for x in needs_list(needs_parsed)} | set(GAP_SPECIAL)
        for st in traj['stages']:
            k = st['n']
            r = row_of(p, k)
            L.append(f'**调用 {k}**')
            for pl in r.get('why_plans') or []:
                m, _ = locate(str(pl), segments(traj).get(f'T{k - 1}', ''))
                L.append(f"- 有效计划（T{k - 1}，{'找到' if m else '找不到'}）：{cell(pl)}")
            for f in r.get('facts') or []:
                chk = check_fact(traj, k, f, legal)
                L.append(f"- 原文依据 文档 {cell(chk.get('doc'))} → {chk.get('needs')}，核对 {chk['status']}，"
                         f"原文首次出现于第 {chk.get('text_first_call')} 次返回：“{cell(chk.get('quote'))[:160]}”")
            for j in r.get('judgments') or []:
                if isinstance(j, dict):
                    m, _ = locate(str(j.get('quote', '')), segments(traj).get(f'T{k}', ''))
                    L.append(f"- 判断 {j.get('need')}：{j.get('status')}（T{k}，{'找到' if m else '找不到'}）「{cell(j.get('quote'))[:140]}」")
            L.append('')
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    nroot = os.path.join(raw_root, 'narr')
    passes = sorted(d for d in os.listdir(nroot) if os.path.isdir(os.path.join(nroot, d)) and d.startswith('pass'))
    for sub in ('CHAINS_FOR_CLAUDE', 'RETURNS_INDEX'):
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)
    report = {}

    def load(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if os.path.exists(path) else {}

    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        needs = load(os.path.join(raw_root, 'needs', t + '.json'))
        report.setdefault('needs', {})[t] = check_needs(traj['question'], needs)
        json.dump(returns_index(traj), open(os.path.join(out_dir, 'RETURNS_INDEX', t + '.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        runs = {}
        for p in passes:
            runs[p] = load(os.path.join(nroot, p, t + '.json'))
            report.setdefault(p, {})[t] = check(traj, needs, runs[p])
            led = build_ledger(traj, needs, runs[p])
            os.makedirs(os.path.join(out_dir, 'LEDGERS', p), exist_ok=True)
            json.dump(led, open(os.path.join(out_dir, 'LEDGERS', p, t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            open(os.path.join(out_dir, 'LEDGERS', p, t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_ledger_md(traj, needs, led))
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_chain_md(traj, needs, runs))
    needs_report = report.pop('needs', {})
    tot = {p: {k: sum(r[k] for r in rs.values()) for k in next(iter(rs.values()))
               if isinstance(next(iter(rs.values()))[k], int) and not isinstance(next(iter(rs.values()))[k], bool)}
           for p, rs in report.items()}
    for p, rs in report.items():
        tot[p]['coverage_ok_trajs'] = sum(1 for r in rs.values() if r['coverage_ok'])
    tot['needs'] = {'valid': sum(1 for r in needs_report.values() if r['valid']), 'trajectories': len(needs_report),
                    'n_needs': sum(r['n_needs'] for r in needs_report.values()),
                    'question_words_ok': sum(r['question_words_ok'] for r in needs_report.values())}
    report['needs'] = needs_report
    json.dump({'per_pass_totals': tot, 'per_trajectory': report},
              open(os.path.join(out_dir, 'NARR3_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tot, ensure_ascii=False, indent=1))
