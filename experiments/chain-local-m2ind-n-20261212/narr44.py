"""Narr v4.4 (new M2): one LLM call per trajectory does four extractions per call
(why / targets / evidence / understanding); this program does everything mechanical:
input rendering, query filling, doc-id normalisation, quote checks, time mapping,
the evidence-and-cognition ledger, and rendering.

Generation units (time alignment):
  T0            -> S1 (thinking before call 1)
  Tk, k < n     -> S(k+1) (understanding of return k + plan for call k+1)
  Tn            -> F if the agent formally submitted;
                   else S(n+1) as the tail unit if Tn is non-empty;
                   else no unit (nothing generated after the last return).

The program only reports problems; it never rewrites the model's semantics.

CLI:
  python narr44.py <input_dir> <manifest.json> <needs_dir> <raw_dir> <out_dir> <tid,tid,...>
  raw_dir holds narr/<pass>/<tid>.json (each with a 'parsed' field).
"""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc

ACTS = ('讨论', '提出', '倾向', '认定', '怀疑', '排除', '撤销', '纠正', '转向')
CHANGE_ACTS = ('提出', '认定', '排除', '撤销', '纠正', '转向')
SPECIAL_NEEDS = ('需求外', '暂无法对应')
EID = re.compile(r'^E\d{2,}$')
SEG = re.compile(r'^T(\d+)$')
IDRE = re.compile(r'^\s*(?:文档\s*)?((?:[A-Za-z0-9_]+:)?\d+(?:@\d+)?)(?=$|[\s（(:：,，;；])')
NAME = re.compile(r"[A-Z][A-Za-z'’\-]{2,}(?:\s+[A-Z][A-Za-z'’\-]{2,})*|\b\d{4}s?\b")
STOP = {'The', 'This', 'That', 'Agent', 'And', 'For', 'With', 'From', 'But', 'Not', 'None'}


# ------------------------------------------------------------------ small helpers

def loose(s):
    return re.sub(r'\s+', ' ', re.sub(r'["\'`“”‘’*]', '', sc.norm(s or '')))


def cell(x):
    return str(x if x is not None else '').replace('|', '｜').replace('\r', ' ').replace('\n', ' ').strip()


def as_list(x):
    if x is None or x == '':
        return []
    return x if isinstance(x, list) else [x]


def items(d, key):
    return [x for x in as_list((d or {}).get(key)) if isinstance(x, dict)]


def clean(text):
    return re.sub(r'<tool_call>.*', '', text or '', flags=re.S)


def locate(quote, text):
    """'exact' | 'near' | None"""
    lq, lt = loose(quote), loose(text)
    if lq and lq in lt:
        return 'exact'
    return sc.found_in(quote, text)


def names(text):
    out = []
    for m in NAME.finditer(text or ''):
        w = m.group(0).strip()
        if w not in STOP and w not in out:
            out.append(w)
    return out


def present(name, text):
    return sc.fold(name) and re.search(r'(?<![0-9a-z])' + re.escape(sc.fold(name)) + r'(?![0-9a-z])', sc.fold(text or '')) is not None


# ------------------------------------------------------------------ needs and input

def load_needs(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def need_ids(needs):
    return [n['id'] for n in needs.get('needs') or []]


def needs_text(needs):
    return '\n'.join(f"{n['id']}：{n['text']}" for n in needs.get('needs') or [])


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
    status = doc_status(traj)
    L = ['### 思考段 T0', traj['stages'][0]['pre'] or '（空）', '']
    for st in traj['stages']:
        k = st['n']
        L.append(f'### 调用 {k}')
        L.append(f'（第 {k} 行：why 看上面的 T{k - 1}；evidence 看本次返回；understanding 看下面的 T{k}）')
        qs = st['queries']
        for i, q in enumerate(qs, 1):
            L.append(f"实际查询{'' if len(qs) == 1 else ' ' + str(i)}：{q}")
        L.append('本次返回：')
        if not st['docs']:
            L.append('（无返回）')
        for d in st['docs']:
            s, f = status[(k, d['id'])]
            if s == 'new':
                L += [f"#### 文档 {d['id']} {d['title']}（新文档）", d['text']]
            elif s == 'opened_old':
                L += [f"#### 文档 {d['id']} {d['title']}（打开第{f}次调用返回过的文档，本次显示的片段）", d['text']]
            else:
                L.append(f"#### 文档 {d['id']} {d['title']}（第{d['first_step']}次调用已返回，内容略）")
        L += ['', f'### 思考段 T{k}', st['after'] or '（空）', '']
    fin = traj['final']
    L += ['### 最终状态', ('正式交卷：' + fin['text']) if fin['submitted'] else '未有效交卷']
    return '\n'.join(L)


def narr_messages(prompt, traj, needs):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(
                n_calls=len(traj['stages']), question=traj['question'],
                needs_text=needs_text(needs), trajectory_text=render_input(traj))}]


# ------------------------------------------------------------------ time alignment

def segments(traj):
    seg = {'T0': clean(traj['stages'][0]['pre'])}
    for st in traj['stages']:
        seg[f"T{st['n']}"] = clean(st['after'])
    return seg


def unit_of(traj, k):
    """Generation unit holding segment Tk (k = 0..n). None when nothing was generated."""
    n = len(traj['stages'])
    if k < n:
        return f'S{k + 1}'
    if traj['final']['submitted']:
        return 'F'
    return f'S{n + 1}' if segments(traj)[f'T{n}'].strip() else None


def ending(traj, stop):
    n = len(traj['stages'])
    fin = traj['final']
    u = unit_of(traj, n)
    if fin['submitted']:
        last = '最后一段思考归 Final'
    elif u:
        last = f'{u} 是最后一次返回之后的末尾未完成 Stage（未调用工具，也未提交）'
    else:
        last = f'S{n} 返回之后没有新的生成，不设末尾 Stage'
    return {'submitted': fin['submitted'], 'answer': fin['text'] if fin['submitted'] else '',
            'stop': stop or '未记录', 'last_unit': u, 'note': last}


# ------------------------------------------------------------------ document ids

def fix_doc(traj, k, raw):
    """(normalised, how), how in {'same', 'leading_id', 'title', 'ambiguous', 'unknown'} (rules as narr v4.3)."""
    s = str(raw or '').strip()
    m = IDRE.match(s)
    if m:
        return m.group(1), ('same' if m.group(1) == s else 'leading_id')
    t = re.sub(r'^文档\s*', '', s).strip().lower()
    if not t:
        return s, 'unknown'
    kk = k if isinstance(k, int) else len(traj['stages'])
    ids = sorted({d['id'] for st in traj['stages'][:kk] for d in st['docs'] if (d.get('title') or '').strip().lower() == t})
    if len(ids) == 1:
        return ids[0], 'title'
    return s, ('ambiguous' if ids else 'unknown')


def normalize(traj, parsed):
    p = copy.deepcopy(parsed if isinstance(parsed, dict) else {})
    mapping = []
    for row in items(p, 'steps'):
        for e in items(row, 'evidence'):
            new, how = fix_doc(traj, row.get('call'), e.get('doc'))
            if how != 'same':
                mapping.append({'call': row.get('call'), 'id': e.get('id'), 'raw': e.get('doc'), 'normalised': new, 'how': how})
            e['doc'] = new
    return p, mapping


def row_of(parsed, k):
    for r in items(parsed, 'steps'):
        if r.get('call') == k:
            return r
    return {}


# ------------------------------------------------------------------ checks (report only)

KEYS = ('rows_expected', 'rows_present', 'rows_missing', 'rows_extra',
        'targets', 'targets_bad_need',
        'evidence', 'evidence_bad_id', 'evidence_dup_id', 'evidence_bad_need', 'evidence_doc_not_returned_here',
        'evidence_quote_exact', 'evidence_quote_near', 'evidence_quote_missing', 'evidence_seen_earlier',
        'plan_quotes', 'plan_quote_missing', 'plan_from_bad', 'why_borrows_query',
        'understanding', 'u_bad_act', 'u_bad_need', 'u_quote_exact', 'u_quote_near', 'u_quote_missing', 'u_no_quote',
        'u_uses_unknown', 'u_uses_future', 'u_name_not_in_thinking', 'u_on_empty_segment')


def check(traj, needs, parsed):
    n = len(traj['stages'])
    seg = segments(traj)
    legal = set(need_ids(needs)) | set(SPECIAL_NEEDS)
    status = doc_status(traj)
    tot = {k: 0 for k in KEYS}
    probs = []

    def P(call, kind, msg):
        probs.append({'call': call, 'kind': kind, 'msg': msg})
        tot[kind] = tot.get(kind, 0) + 1

    calls = [r.get('call') for r in items(parsed, 'steps')]
    tot['rows_expected'] = n
    tot['rows_present'] = sum(1 for c in set(calls) if isinstance(c, int) and 1 <= c <= n)
    for k in range(1, n + 1):
        if k not in calls:
            P(k, 'rows_missing', f'缺第 {k} 行')
    for c in calls:
        if not (isinstance(c, int) and 1 <= c <= n) or calls.count(c) > 1:
            P(c, 'rows_extra', f'多余或重复的行 call={c!r}')

    # evidence registry first (ids are global)
    arrival, seen_ids = {}, set()
    for r in items(parsed, 'steps'):
        k = r.get('call')
        for e in items(r, 'evidence'):
            eid = str(e.get('id', '')).strip()
            if eid in seen_ids:
                P(k, 'evidence_dup_id', f'证据编号重复：{eid}')
            seen_ids.add(eid)
            if isinstance(k, int):
                arrival.setdefault(eid, k)

    question_needs = traj['question'] + '\n' + needs_text(needs)
    for r in items(parsed, 'steps'):
        k = r.get('call')
        if not (isinstance(k, int) and 1 <= k <= n):
            continue
        st = traj['stages'][k - 1]
        # targets
        for t in items(r, 'targets'):
            tot['targets'] += 1
            if str(t.get('need', '')).strip() not in legal:
                P(k, 'targets_bad_need', f"targets 需求编号不合法：{t.get('need')!r}")
        # why / plan
        pf = str(r.get('plan_from') or f'T{k - 1}').strip()
        m = SEG.match(pf)
        if not m or int(m.group(1)) > k - 1:
            P(k, 'plan_from_bad', f'plan_from 必须是 T{k - 1} 或更早：{pf!r}')
            pf = f'T{k - 1}'
        plan_text = seg.get(pf, '')
        for q in as_list(r.get('plan_quote')):
            if not str(q).strip():
                continue
            tot['plan_quotes'] += 1
            if not (locate(q, plan_text) or locate(q, seg.get(f'T{k - 1}', ''))):
                P(k, 'plan_quote_missing', f'plan_quote 在 {pf} 中找不到：{str(q)[:80]}')
        query = ' '.join(st['queries'])
        ctx = plan_text + '\n' + seg.get(f'T{k - 1}', '') + '\n' + question_needs
        for w in names(r.get('why', '')):
            if not present(w, ctx) and present(w, query):
                P(k, 'why_borrows_query', f'why 里的「{w}」只出现在实际查询里，计划原文中没有')
        # evidence
        visible_here = {sc.doc_key(d['id']): d for d in st['docs']}
        for e in items(r, 'evidence'):
            tot['evidence'] += 1
            eid = str(e.get('id', '')).strip()
            if not EID.match(eid):
                P(k, 'evidence_bad_id', f'证据编号格式不对：{eid!r}')
            for x in as_list(e.get('needs')):
                if str(x).strip() not in legal:
                    P(k, 'evidence_bad_need', f'{eid} 需求编号不合法：{x!r}')
            did = str(e.get('doc', '')).strip()
            exact = next((d for d in st['docs'] if d['id'] == did), None)
            d = exact or visible_here.get(sc.doc_key(did))
            q = str(e.get('quote', ''))
            if d is None:
                P(k, 'evidence_doc_not_returned_here', f'{eid} 的文档 {did} 不在第 {k} 次返回中')
                texts = [x['text'] for x in st['docs']]
            else:
                s = status.get((k, d['id']), ('new', k))[0]
                if s == 'old':
                    P(k, 'evidence_seen_earlier', f'{eid} 的文档 {did} 本次是旧文档（内容略），证据应记在首次可见的行')
                texts = [d['text']]
            how = None
            for t in texts:
                how = locate(q, t) or how
                if how == 'exact':
                    break
            if how == 'exact':
                tot['evidence_quote_exact'] += 1
            elif how == 'near':
                tot['evidence_quote_near'] += 1
            else:
                P(k, 'evidence_quote_missing', f'{eid} 的原文在对应文档中找不到：{q[:80]}')
            if how and k > 1:
                for st0 in traj['stages'][:k - 1]:
                    if any(locate(q, x['text']) == 'exact' for x in st0['docs'] if x['text']):
                        if d is None or status.get((k, d['id']), ('new', k))[0] != 'opened_old':
                            P(k, 'evidence_seen_earlier', f"{eid} 的原文第 {st0['n']} 次返回已经可见")
                        break
        # understanding (segment Tk)
        tk = seg.get(f'T{k}', '')
        upto = '\n'.join(seg.get(f'T{j}', '') for j in range(0, k + 1))
        us = items(r, 'understanding')
        if us and not tk.strip():
            P(k, 'u_on_empty_segment', f'T{k} 为空，understanding 却有 {len(us)} 项')
        for u in us:
            tot['understanding'] += 1
            act = str(u.get('act', '')).strip()
            if act not in ACTS:
                P(k, 'u_bad_act', f'act 不合法：{act!r}')
            for x in as_list(u.get('needs')):
                if str(x).strip() not in legal:
                    P(k, 'u_bad_need', f'understanding 需求编号不合法：{x!r}')
            q = str(u.get('quote', '')).strip()
            if not q:
                if act != '讨论':
                    P(k, 'u_no_quote', f'{act} 没有原话：{str(u.get("text", ""))[:60]}')
            else:
                how = locate(q, tk)
                if how == 'exact':
                    tot['u_quote_exact'] += 1
                elif how == 'near':
                    tot['u_quote_near'] += 1
                else:
                    P(k, 'u_quote_missing', f'understanding 原话在 T{k} 中找不到：{q[:80]}')
            for x in as_list(u.get('uses')):
                x = str(x).strip()
                if x not in arrival:
                    P(k, 'u_uses_unknown', f'uses 引用了不存在的证据：{x}')
                elif arrival[x] > k:
                    P(k, 'u_uses_future', f'uses 引用了第 {arrival[x]} 次才到达的 {x}')
            for w in names(u.get('text', '')):
                if not present(w, upto + '\n' + question_needs):
                    P(k, 'u_name_not_in_thinking', f'understanding 写到「{w}」，截至 T{k} 的思考、题目和需求里都没有')
    return {'totals': tot, 'problems': probs}


# ------------------------------------------------------------------ ledger

def build_ledger(traj, needs, parsed, stop=None):
    n = len(traj['stages'])
    ev, cog, searches, changes = [], [], [], []
    for r in sorted(items(parsed, 'steps'), key=lambda x: x.get('call') if isinstance(x.get('call'), int) else 10 ** 6):
        k = r.get('call')
        if not (isinstance(k, int) and 1 <= k <= n):
            continue
        st = traj['stages'][k - 1]
        searches.append({'stage': f'S{k}', 'queries': st['queries'],
                         'targets': [{'need': t.get('need', ''), 'object': t.get('object', ''), 'limits': t.get('limits', '')}
                                     for t in items(r, 'targets')],
                         'why': r.get('why', ''), 'plan_from': r.get('plan_from') or f'T{k - 1}',
                         'plan_from_unit': unit_of(traj, int(SEG.match(str(r.get('plan_from') or f'T{k - 1}')).group(1)))
                         if SEG.match(str(r.get('plan_from') or f'T{k - 1}')) else None,
                         'plan_quote': [q for q in as_list(r.get('plan_quote')) if str(q).strip()]})
        for e in items(r, 'evidence'):
            ev.append({'id': str(e.get('id', '')).strip(), 'needs': as_list(e.get('needs')), 'object': e.get('object', ''),
                       'arrival': f'S{k}', 'arrival_call': k, 'doc': e.get('doc', ''), 'note': e.get('note', ''),
                       'quote': e.get('quote', '')})
        unit = unit_of(traj, k)
        for u in items(r, 'understanding'):
            j = {'id': f'J{len(cog) + 1:02d}', 'needs': as_list(u.get('needs')), 'object': u.get('object', ''),
                 'unit': unit, 'segment': f'T{k}', 'after_return_of': f'S{k}', 'act': u.get('act', ''),
                 'text': u.get('text', ''), 'uses': [str(x).strip() for x in as_list(u.get('uses'))],
                 'quote': u.get('quote', '')}
            cog.append(j)
            if j['act'] in CHANGE_ACTS:
                changes.append({'unit': unit, 'act': j['act'], 'object': j['object'], 'needs': j['needs'], 'judgment': j['id']})
    arrival = {e['id']: e['arrival'] for e in ev}
    for j in cog:
        for x in j['uses']:
            for e in ev:
                if e['id'] == x:
                    e.setdefault('used_by', []).append(f"{j['id']}@{j['unit']}")
    index = []
    for nd in needs.get('needs') or []:
        index.append({'need': nd['id'], 'text': nd['text'],
                      'evidence': [f"{e['id']}@{e['arrival']}" for e in ev if nd['id'] in e['needs']],
                      'judgments': [f"{j['id']}@{j['unit']}" for j in cog if nd['id'] in j['needs']]})
    return {'trajectory': traj['id'], 'question': traj['question'], 'needs': needs.get('needs') or [],
            'weight_each': needs.get('weight_each', ''), 'evidence': ev, 'cognition': cog, 'searches': searches,
            'changes': changes, 'index': index, 'ending': ending(traj, stop), 'arrival': arrival}


# ------------------------------------------------------------------ rendering

def render_chain_md(traj, needs, parsed, led, chk, label=''):
    n = len(traj['stages'])
    status = doc_status(traj)
    L = [f"# {traj['id']}{('（' + label + '）') if label else ''}", '', '## 原题', traj['question'], '',
         '## 原题信息需求', '', '| 编号 | 需求 | 完整预算 |', '| --- | --- | --- |']
    L += [f"| {nd['id']} | {cell(nd['text'])} | {cell(nd.get('budget', ''))} |" for nd in needs.get('needs') or []]
    L += ['', '## 四列思维链', '', '第四列是本次返回之后的思考，括号里是它实际所属的生成单元。', '',
          '| 次 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |', '| --- | --- | --- | --- | --- |']
    for k in range(1, n + 1):
        st = traj['stages'][k - 1]
        r = row_of(parsed, k)
        why = cell(r.get('why', '')) or '（缺）'
        tg = '；'.join(f"{t.get('need', '')} {cell(t.get('object', ''))}" + (f"（限定：{cell(t.get('limits'))}）" if str(t.get('limits', '')).strip() else '')
                      for t in items(r, 'targets')) or '（缺）'
        q = '；'.join(cell(x) for x in st['queries'])
        newc = sum(1 for d in st['docs'] if status[(k, d['id'])][0] != 'old')
        oldc = len(st['docs']) - newc
        evs = '；'.join(f"{e.get('id', '')} {cell(e.get('note', ''))}" for e in items(r, 'evidence')) or '无相关内容'
        got = f"{evs}（新 {newc} 篇，旧 {oldc} 篇）"
        unit = unit_of(traj, k)
        us = items(r, 'understanding')
        if unit is None:
            und = '无后续处理机会（返回之后没有新的生成）'
        elif not us:
            und = f'（返回后没有思考或未记录）（{unit}）'
        else:
            und = ' '.join(f"【{'/'.join(map(str, as_list(u.get('needs'))))}】{cell(u.get('text', ''))}" if as_list(u.get('needs'))
                           else cell(u.get('text', '')) for u in us) + f'（{unit}）'
        L.append(f"| S{k} | {why} | {q} → {tg} | {got} | {und} |")
    e = led['ending']
    L += ['', '## 终局', ('已提交：' + cell(e['answer'])) if e['submitted'] else '未有效交卷', f"日志终止原因：{e['stop']}。{e['note']}。", '',
          '## 证据与认知账本', '', '### 证据历史', '',
          '| 证据 ID | 需求 | 候选／对象 | 首次到达 | 返回文档 ID | 材料实际表达 | 原文定位 | 被哪些判断用到 |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for x in led['evidence']:
        L.append(f"| {x['id']} | {', '.join(map(str, x['needs']))} | {cell(x['object'])} | {x['arrival']} | {cell(x['doc'])} | {cell(x['note'])} | {cell(x['quote'])} | {', '.join(x.get('used_by', [])) or '未被引用'} |")
    L += ['', '### 实际认知与采用历史', '',
          '| 判断 ID | 需求 | 候选／对象 | 真实生成位置 | 动作 | 模型实际认知／行动 | 关联证据 | 生成段原文 |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for j in led['cognition']:
        L.append(f"| {j['id']} | {', '.join(map(str, j['needs']))} | {cell(j['object'])} | {j['unit']} | {cell(j['act'])} | {cell(j['text'])} | {', '.join(j['uses']) or '无'} | {cell(j['quote'])} |")
    L += ['', '### 搜索历史', '', '| 次 | 实际查询 | 追踪需求 | 计划原话（所在单元） |', '| --- | --- | --- | --- |']
    for s in led['searches']:
        L.append(f"| {s['stage']} | {'；'.join(cell(q) for q in s['queries'])} | {', '.join(str(t['need']) for t in s['targets'])} | "
                 f"{'；'.join('「' + cell(q) + '」' for q in s['plan_quote']) or '思考中没有说明'}（{s['plan_from_unit'] or s['plan_from']}） |")
    L += ['', '### 判断变化', '', '| 位置 | 变化 | 对象 | 需求 | 判断 ID |', '| --- | --- | --- | --- | --- |']
    L += [f"| {c['unit']} | {c['act']} | {cell(c['object'])} | {', '.join(map(str, c['needs']))} | {c['judgment']} |" for c in led['changes']] or ['| — | 无 | — | — | — |']
    L += ['', '### 按需求组织的索引', '', '| 需求 | 相关证据 | 实际判断 |', '| --- | --- | --- |']
    L += [f"| {i['need']} {cell(i['text'])} | {', '.join(i['evidence']) or '未记录'} | {', '.join(i['judgments']) or '未记录'} |" for i in led['index']]
    L += ['', '## 程序核对疑点（只是疑点，不等于错误）', '']
    L += [f"- 第 {p['call']} 行｜{p['kind']}｜{p['msg']}" for p in chk['problems']] or ['- 无']
    return '\n'.join(L) + '\n'


# ------------------------------------------------------------------ CLI

def load_stop(manifest_path, tid):
    try:
        with open(manifest_path, encoding='utf-8') as f:
            return json.load(f)['roster'][tid].get('stop')
    except Exception:
        return None


def process(input_dir, manifest, needs_dir, raw_dir, out_dir, tids):
    report = {'per_pass_totals': {}, 'per_trajectory': {}, 'doc_mapping': {}}
    narr_root = os.path.join(raw_dir, 'narr')
    passes = sorted(p for p in os.listdir(narr_root) if os.path.isdir(os.path.join(narr_root, p)))
    for ps in passes:
        tot = {k: 0 for k in KEYS}
        for tid in tids:
            path = os.path.join(narr_root, ps, f'{tid}.json')
            if not os.path.exists(path):
                report['per_trajectory'].setdefault(tid, {})[ps] = {'missing_output': True}
                continue
            with open(os.path.join(input_dir, f'{tid}.md'), encoding='utf-8') as f:
                traj = sc.parse_traj(f.read())
            needs = load_needs(os.path.join(needs_dir, f'{tid}.json'))
            with open(path, encoding='utf-8') as f:
                rec = json.load(f)
            parsed, mapping = normalize(traj, rec.get('parsed'))
            stop = load_stop(manifest, tid)
            chk = check(traj, needs, parsed)
            led = build_ledger(traj, needs, parsed, stop)
            for k, v in chk['totals'].items():
                tot[k] = tot.get(k, 0) + v
            report['per_trajectory'].setdefault(tid, {})[ps] = {'problems': chk['problems'], 'totals': chk['totals'],
                                                                'n_evidence': len(led['evidence']), 'n_cognition': len(led['cognition'])}
            report['doc_mapping'].setdefault(tid, {})[ps] = mapping
            for sub, obj in (('LEDGERS', led), ('NORMALISED', parsed)):
                os.makedirs(os.path.join(out_dir, sub, ps), exist_ok=True)
                with open(os.path.join(out_dir, sub, ps, f'{tid}.json'), 'w', encoding='utf-8') as f:
                    json.dump(obj, f, ensure_ascii=False, indent=1)
            os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', ps), exist_ok=True)
            with open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', ps, f'{tid}.md'), 'w', encoding='utf-8') as f:
                f.write(render_chain_md(traj, needs, parsed, led, chk, ps))
        report['per_pass_totals'][ps] = tot
    with open(os.path.join(out_dir, 'NARR44_CHECKS.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return report


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) != 6:
        sys.exit(__doc__)
    os.makedirs(a[4], exist_ok=True)
    r = process(a[0], a[1], a[2], a[3], a[4], [t for t in a[5].split(',') if t])
    print(json.dumps(r['per_pass_totals'], ensure_ascii=False, indent=1))
