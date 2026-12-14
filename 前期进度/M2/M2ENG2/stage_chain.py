# -*- coding: utf-8 -*-
"""Stage-chain v1: build the chain one stage at a time; the program keeps the ledger
and reads mechanisms (N1/N2/N3/D1/D2/D3/O/T) off the chain.

The driver (written by Codex) only does model calls:
    traj  = parse_traj(open(md).read())
    state = new_state(traj)
    msgs  = gaps_messages(P_GAPS, traj);            state = apply_gaps(state, parsed)
    for k in 1..n:
        msgs = step_messages(P_STEP, traj, state, k); state = apply_step(state, traj, k, parsed)
    labels = derive(state, traj)
    md     = render_md(state, traj, labels)
Everything here is deterministic and model-free.
"""
import json, re, sys, unicodedata, difflib

NL = chr(10)

# ----------------------------------------------------------------------------- parsing

STEP_RE = re.compile(r'^## 步 (\d+)\s*$', re.M)
DOC_RE = re.compile(r'^### 文档 (\S+)(?: (.*?))? （(新文档|第(\d+)步已返回，内容略)）\s*$', re.M)
QUERY_RE = re.compile(r'^查询(?:（[^）\n]*）)?:\s?(.*)$', re.M)


def parse_traj(md):
    tid = re.search(r'^# (\S+)', md, re.M).group(1)
    question = re.search(r'^题目: ?(.*)$', md, re.M).group(1).strip()
    heads = list(STEP_RE.finditer(md))
    body_end = len(md)
    # final marker: last line-start 正式交卷: / 最终状态: after the last step header
    fin = None
    for m in re.finditer(r'^(正式交卷:|最终状态:)', md, re.M):
        if m.start() > heads[-1].start():
            fin = m
    if fin:
        body_end = fin.start()
        tail = md[fin.end():]
        final = {'submitted': fin.group(1) == '正式交卷:', 'text': tail.strip()}
    else:
        final = {'submitted': False, 'text': ''}
    stages, seen = [], {}
    for i, h in enumerate(heads):
        blk = md[h.end(): heads[i + 1].start() if i + 1 < len(heads) else body_end]
        n = int(h.group(1))
        pre = ''
        if '调用前思考:' in blk:
            pre = blk.split('调用前思考:', 1)[1]
            pre = pre[:QUERY_RE.search(pre).start()].strip() if QUERY_RE.search(pre) else pre.strip()
        # all parallel calls of this step (v2 fix: v1 kept only the first one)
        queries = [q.strip() for q in QUERY_RE.findall(blk.split('返回:', 1)[0])]
        query = ' ‖ '.join(queries)
        ret = ''
        if '返回:' in blk:
            ret = blk.split('返回:', 1)[1]
            ret = re.split(r'^本步后剩余工具调用', ret, flags=re.M)[0]
        rm = re.search(r'^本步后剩余工具调用：(\d+)', blk, re.M)
        remaining = int(rm.group(1)) if rm else None
        after = blk.split('调用后思考:', 1)[1].strip() if '调用后思考:' in blk else ''
        docs = []
        dms = list(DOC_RE.finditer(ret))
        for j, dm in enumerate(dms):
            text = ret[dm.end(): dms[j + 1].start() if j + 1 < len(dms) else len(ret)].strip()
            did = dm.group(1)
            if dm.group(3) == '新文档':
                d = {'id': did, 'title': (dm.group(2) or '').strip(), 'new': True, 'first_step': n, 'text': text}
                seen.setdefault(did, d)
            else:
                first = int(dm.group(4))
                src = seen.get(did)
                d = {'id': did, 'title': (dm.group(2) or '').strip(), 'new': False, 'first_step': first,
                     'text': src['text'] if src else ''}
            docs.append(d)
        stages.append({'n': n, 'pre': pre, 'query': query, 'queries': queries, 'docs': docs,
                       'remaining': remaining, 'after': after})
    for k, s in enumerate(stages):
        if k + 1 < len(stages):
            s['action'] = '；'.join(('打开文档：' if q.startswith('open ') else '查询：') + q
                                   for q in stages[k + 1]['queries'])
        else:
            s['action'] = ('交卷：' + final['text'][:2000]) if final['submitted'] and final['text'] else \
                ('交卷（内容为空）' if final['submitted'] else '未交卷（最终状态：未有效交卷）')
    return {'id': tid, 'question': question, 'stages': stages, 'final': final, 'docs': seen}


# ----------------------------------------------------------------------------- text utils

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = re.sub(r'[*_`]', '', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip().casefold()


def fold(s):  # for name matching: drop diacritics/punctuation
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^0-9a-z一-鿿]+', ' ', s.casefold()).strip()


def found_in(quote, text):
    """'exact' | 'near' | None. near = a contiguous match covering >=90% of the quote."""
    q, t = norm(quote), norm(text)
    if len(q) < 8:  # too short to verify
        return None
    if q in t:
        return 'exact'
    if len(q) < 25:
        return None
    sm = difflib.SequenceMatcher(None, q, t, autojunk=False)
    m = sm.find_longest_match(0, len(q), 0, len(t))
    return 'near' if m.size >= 0.9 * len(q) else None


def same_value(a, b):
    a, b = fold(a), fold(b)
    return bool(a) and bool(b) and (a in b or b in a)


def doc_key(x):
    x = str(x or '').strip()
    return x.split(':')[-1].split('@')[0]


def jaccard(a, b):
    wa, wb = set(fold(a).split()), set(fold(b).split())
    return len(wa & wb) / max(1, len(wa | wb))


# ----------------------------------------------------------------------------- state

def new_state(traj):
    return {'id': traj['id'], 'gaps': [], 'evidence': [], 'belief': {}, 'conflicts': [], 'added': [], 'steps': {},
            'checks': {'quotes_total': 0, 'quotes_exact': 0, 'quotes_near': 0, 'quotes_missing': 0,
                       'bad_gap_ids': 0, 'bad_conflict_ids': 0}}


def apply_gaps(state, parsed):
    gaps = []
    for g in (parsed or {}).get('gaps', []):
        if isinstance(g, dict) and re.fullmatch(r'G\d+', str(g.get('id', ''))):
            gaps.append({'id': g['id'], 'ask': g.get('ask', ''), 'quote': g.get('quote', ''),
                         'kind': g.get('kind', ''), 'of': g.get('of')})
    state['gaps'] = gaps
    return state


def gap_ids(state):
    return {g['id'] for g in state['gaps']}


def stage_doc_texts(traj, k):
    """docs visible for checking quotes at stage k: everything returned in stages 1..k"""
    out = {}
    for s in traj['stages'][:k]:
        for d in s['docs']:
            if d['text']:
                out.setdefault(doc_key(d['id']), d['text'])
    return out


def this_stage_doc_texts(traj, k):
    return {doc_key(d['id']): d['text'] for d in traj['stages'][k - 1]['docs'] if d['text']}


# ----------------------------------------------------------------------------- rendering inputs

def render_gaps(state):
    if not state['gaps']:
        return '（缺口表为空）'
    lines = []
    for g in state['gaps']:
        extra = f"（核验 {g['of']}）" if g.get('of') else ''
        lines.append(f"{g['id']} [{g['kind']}]{extra} {g['ask']} ——题目原话「{g['quote']}」")
    return '\n'.join(lines)


def render_ledger(state):
    if not state['gaps']:
        return '（无）'
    out = []
    for g in state['gaps']:
        out.append(f"{g['id']} {g['ask']}")
        ev = [e for e in state['evidence'] if e['gap'] == g['id']]
        if ev:
            for e in ev:
                out.append(f"  - 文档证实（第{e['step']}步，文档 {e['doc']}，{e['fills']}）：{e['value'] or '—'}｜原文「{e['quote'][:240]}」")
        else:
            out.append('  - 文档证实：无')
        b = state['belief'].get(g['id'])
        out.append(f"  - agent 认定：{b['value']}（第{b['step']}步）" if b else '  - agent 认定：无')
    if state.get('added'):
        out.append('agent 用过的、和题目原话不一样的说法（added）：')
        seen = set()
        for a in state['added']:
            key = (a['gap'], fold(a['agent_words']))
            if key in seen:
                continue
            seen.add(key)
            out.append(f"  第{a['step']}步 {a['gap'] or '无缺口'}：题目「{a['question_quote'][:120]}」→ agent「{a['agent_words'][:120]}」（{a['kind']}）")
    open_c = [c for c in state['conflicts'] if c.get('resolved_step') is None]
    out.append('未决冲突：' + ('无' if not open_c else ''))
    for c in open_c:
        out.append(f"  {c['id']}（第{c['step']}步，文档 {c['doc']}）「{c['quote'][:200]}」与「{c['against']}」相反；"
                   f"agent 当时{'意识到了' if c['noticed'] else '没有意识到'}")
    return '\n'.join(out)


def render_prev_lines(state, traj, k):
    if k == 1:
        return '（这是第 1 步）'
    out = []
    for j in range(1, k):
        s = traj['stages'][j - 1]
        st = state['steps'].get(j, {})
        line = st.get('line') or {}
        out.append(f"第{j}步｜查询：{s['query']}｜想做什么：{line.get('想做什么', '')}｜拿到什么：{line.get('拿到什么', '')}"
                   f"｜转折：{line.get('转折', '')}｜押：{st.get('holding', '')}")
    return '\n'.join(out)


STOP = set('The This That These Those There Their They Then When What Which Who Whom Whose Where Why How '
           'Let Wait However Also Based From With Into Search Results Document Documents Step Maybe Perhaps '
           'Yes No Not But And For Its Our Your Okay Now First Second Third Next Final Answer Question User'.split())


def name_tokens(text, question):
    qf = fold(question)
    toks = set(re.findall(r'\b[A-Z][a-zA-ZÀ-ɏ\-]{3,}\b', text or ''))
    return {t for t in toks if t not in STOP and fold(t) not in qf}


def pick_old_docs(traj, k, max_docs=5, max_chars=4000):
    s = traj['stages'][k - 1]
    here = {doc_key(d['id']) for d in s['docs']}
    toks = name_tokens(s['after'], traj['question'])
    cands = []
    for j in range(1, k):
        for d in traj['stages'][j - 1]['docs']:
            if not d['new'] or doc_key(d['id']) in here or not d['text']:
                continue
            score = sum(1 for t in toks if t in d['text'])
            if d['title'] and d['title'] in s['after']:
                score += 3
            if score >= 2:
                cands.append((score, j, d))
    cands.sort(key=lambda x: (-x[0], x[1]))
    seen, out = set(), []
    for score, j, d in cands:
        if doc_key(d['id']) in seen:
            continue
        seen.add(doc_key(d['id']))
        out.append(f"### 文档 {d['id']} {d['title']}（第{j}步返回）\n{d['text'][:max_chars]}")
        if len(out) >= max_docs:
            break
    return '\n'.join(out) if out else '（无）'


def render_docs(stage):
    if not stage['docs']:
        return '（无返回文档）'
    out = []
    for d in stage['docs']:
        tag = '新文档' if d['new'] else f"第{d['first_step']}步返回过，再次返回"
        out.append(f"### 文档 {d['id']} {d['title']}（{tag}）\n{d['text']}")
    return '\n'.join(out)


def gaps_messages(prompt, traj):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(question=traj['question'])}]


def step_messages(prompt, traj, state, k):
    s = traj['stages'][k - 1]
    pre = f"调用前思考（第 1 步发出查询前）：\n{s['pre']}\n\n" if (k == 1 and s['pre']) else ''
    user = prompt['user'].format(
        question=traj['question'], gaps=render_gaps(state), prev_step=k - 1,
        ledger=render_ledger(state), prev_lines=render_prev_lines(state, traj, k),
        old_docs=pick_old_docs(traj, k), step=k, n_steps=len(traj['stages']), pre_thought=pre,
        query=s['query'], docs=render_docs(s),
        remaining=s['remaining'] if s['remaining'] is not None else '未知',
        after=s['after'] or '（空）', action=s['action'])
    return [{'role': 'system', 'content': prompt['system']}, {'role': 'user', 'content': user}]


# ----------------------------------------------------------------------------- applying a stage output

def _check(state, quote, text):
    r = found_in(quote, text)
    c = state['checks']
    c['quotes_total'] += 1
    c['quotes_' + (r or 'missing')] += 1
    return r


def _doc_text_for(state, traj, k, did, here_only=False):
    texts = this_stage_doc_texts(traj, k) if here_only else stage_doc_texts(traj, k)
    key = doc_key(did)
    if key in texts:
        return texts[key]
    return '\n'.join(texts.values())  # unknown id: accept a quote from any visible doc, flag below


def apply_step(state, traj, k, parsed):
    p = parsed if isinstance(parsed, dict) else {}
    s = traj['stages'][k - 1]
    after = s['after']
    gids = gap_ids(state)
    rec = {'raw_ok': bool(p), 'flags': []}

    want = p.get('want') or {}
    wg = [g for g in (want.get('gaps') or []) if g in gids]
    if len(wg) != len(want.get('gaps') or []):
        state['checks']['bad_gap_ids'] += 1
    rec['want'] = {'gaps': wg, 'about': want.get('about', '') or '', 'text': want.get('text', '')}
    sea = p.get('same_entry_as')
    if isinstance(sea, str) and sea.strip().isdigit():
        sea = int(sea.strip())
    rec['same_entry_as'] = sea if isinstance(sea, int) and not isinstance(sea, bool) and 1 <= sea < k else None

    def doc_ok(item, here_only):
        txt = _doc_text_for(state, traj, k, item.get('doc'), here_only)
        return _check(state, item.get('quote', ''), txt)

    added = []
    hyp_values = [e['value'] for e in state['evidence'] if e['value']] + [b['value'] for b in state['belief'].values()]
    for a in p.get('added') or []:
        if not isinstance(a, dict) or a.get('kind') not in ('收窄', '换了意思', '题外'):
            continue
        qq, aw = a.get('question_quote', '') or '', a.get('agent_words', '') or ''
        q_ok = _check(state, qq, traj['question']) if a.get('kind') != '题外' else 'n/a'
        a_ok = _check(state, aw, s['query'] + NL + after)
        is_hyp = any(same_value(aw, v) for v in hyp_values) or same_value(aw, p.get('holding', '') or '')
        item = {'gap': a.get('gap') if a.get('gap') in gids else None, 'question_quote': qq, 'agent_words': aw,
                'kind': a.get('kind'), 'check_question': q_ok, 'check_agent': a_ok, 'candidate_name': is_hyp, 'step': k}
        added.append(item)
        if q_ok and a_ok and not is_hyp:
            state['added'].append(item)
    rec['added'] = added

    got = []
    for g in p.get('got') or []:
        if not isinstance(g, dict):
            continue
        ok = doc_ok(g, here_only=True)
        item = dict(g, check=ok, gap=g.get('gap') if g.get('gap') in gids else None)
        got.append(item)
        if ok and item['gap'] and g.get('fills') in ('补上', '相关', '矛盾'):
            state['evidence'].append({'gap': item['gap'], 'value': g.get('value', '') or '', 'doc': g.get('doc'),
                                      'step': k, 'quote': g.get('quote', ''), 'fills': g.get('fills')})
    rec['got'] = got

    reading = []
    for r in p.get('reading') or []:
        if isinstance(r, dict):
            reading.append(dict(r, check=_check(state, r.get('agent_quote', ''), after)))
    rec['reading'] = reading

    missed = []
    for m in p.get('missed') or []:
        if isinstance(m, dict):
            ok = doc_ok(m, here_only=True)
            # program cross-check: does the agent's thinking mention the value / quote's names at all?
            missed.append(dict(m, check=ok))
    rec['missed'] = missed

    confl = []
    for c in p.get('conflicts') or []:
        if not isinstance(c, dict):
            continue
        ok = doc_ok(c, here_only=False)
        aq = c.get('agent_quote', '') or ''
        aok = _check(state, aq, after) if aq else None
        cid = f"C{len(state['conflicts']) + 1}"
        entry = {'id': cid, 'step': k, 'doc': c.get('doc'), 'quote': c.get('quote', ''),
                 'against': c.get('against', ''), 'noticed': bool(c.get('noticed')),
                 'agent_quote': aq, 'check': ok, 'agent_check': aok, 'resolved_step': None}
        if ok:
            state['conflicts'].append(entry)
        confl.append(entry)
    rec['conflicts'] = confl

    res = []
    open_ids = {c['id'] for c in state['conflicts'] if c['resolved_step'] is None and c['step'] < k}
    for cid in p.get('resolved') or []:
        if cid in open_ids:
            for c in state['conflicts']:
                if c['id'] == cid:
                    c['resolved_step'] = k
            res.append(cid)
        else:
            state['checks']['bad_conflict_ids'] += 1
    rec['resolved'] = res

    bel = []
    for b in p.get('belief') or []:
        if not isinstance(b, dict) or b.get('gap') not in gids:
            continue
        aq = b.get('agent_quote', '') or ''
        ok = _check(state, aq, after) if aq else None
        bel.append(dict(b, check=ok))
        if ok or not aq:
            if b.get('value') == '放弃':
                state['belief'].pop(b['gap'], None)
            else:
                state['belief'][b['gap']] = {'value': b.get('value', ''), 'step': k}
    rec['belief'] = bel

    rec['holding'] = p.get('holding', '') or '无候选'
    rec['new'] = p.get('new', '') or ''
    d = p.get('decision') or {}
    dq = d.get('agent_quote', '') or ''
    rec['decision'] = {'agent_quote': dq, 'matches_action': d.get('matches_action'), 'note': d.get('note', ''),
                       'check': _check(state, dq, after) if dq else None}
    rec['line'] = p.get('line') or {}
    rec['zero_new'] = not any(dd['new'] for dd in s['docs'])
    state['steps'][k] = rec
    return state


# ----------------------------------------------------------------------------- mechanisms

def _confirmed_before(state, gap, value, k):
    for e in state['evidence']:
        if e['step'] < k and e['gap'] == gap and e['fills'] == '补上':
            if not value or not e['value'] or same_value(e['value'], value):
                return e
    return None


def _open_conflict_on(state, gap, k):
    gap_l = gap.lower()
    for c in state['conflicts']:
        if c['step'] < k and (c['resolved_step'] is None or c['resolved_step'] >= k) and gap_l in (c['against'] or '').lower():
            return c
    return None


def derive(state, traj):
    """Per-stage mechanism flags. Only items whose quotes were found (exact/near) count."""
    n = len(traj['stages'])
    out = {}
    belief_at = {}  # gap -> value as of the start of stage k (replayed from step records)
    for k in range(1, n + 1):
        st = state['steps'].get(k)
        if not st:
            out[k] = {'missing': True}
            continue
        s = traj['stages'][k - 1]
        f = {}
        # N1: every targeted gap already confirmed by a document (for the value being checked), no open conflict
        tg = st['want']['gaps']
        if tg:
            ev = []
            for g in tg:
                val = st['want']['about'] or (belief_at.get(g) or '')
                e = _confirmed_before(state, g, val, k)
                if not e or _open_conflict_on(state, g, k):
                    ev = None
                    break
                ev.append(f"{g}←第{e['step']}步 {e['doc']}")
            if ev:
                f['N1'] = '；'.join(ev)
        # N3: same entry as an earlier stage and no effective change on the targeted gaps
        sea = st['same_entry_as']
        if sea:
            gained = any(x.get('check') and x.get('gap') in tg and x.get('fills') == '补上' for x in st['got'])
            if not gained:
                strict = st['zero_new'] or jaccard(s['query'], traj['stages'][sea - 1]['query']) >= 0.5
                f['N3'] = f"同第{sea}步" + ('（严格）' if strict else '（宽）')
        # N2: nothing new in the thinking
        newtxt = (st['new'] or '').strip()
        if st.get('raw_ok') and newtxt in ('无', '无。') and len(s['after']) >= 200:
            f['N2'] = '思考无新观察/比较/决定'
        # D1: misreading used for a judgement / exclusion / next decision
        d1 = [r for r in st['reading'] if r.get('check') and r.get('verdict') == '读错' and r.get('used') != '没用上']
        if d1:
            f['D1'] = [r['agent_quote'][:160] for r in d1]
        # D4: the agent pursues a narrowed / changed / off-question version of a gap (quotes verified, not a candidate name)
        d4 = [a for a in st.get('added', []) if a['check_question'] and a['check_agent'] and not a['candidate_name']]
        if d4:
            f['D4'] = [f"{a['kind']}｜{a['gap'] or '无缺口'}｜题目「{a['question_quote'][:80]}」→「{a['agent_words'][:80]}」" for a in d4]
        if not tg:
            f['OFF_GAP'] = '本步追的不是缺口表里的任何一项'
        # diagnostic: numbers in the query that appear neither in the question nor in any document so far
        seen_txt = NL.join([traj['question']] + list(stage_doc_texts(traj, k).values()) +
                           [x['after'] for x in traj['stages'][:k - 1]])
        extra = [x for x in re.findall(r'(?<![0-9])[0-9]{2,}(?![0-9])', s['query']) if x not in seen_txt]
        if extra:
            f['Q_EXTRA_NUM'] = extra
        # D2a: conflict not noticed
        d2 = [c for c in st['conflicts'] if c.get('check') and not c['noticed']]
        if d2:
            f['D2_unnoticed'] = [f"{c['id']}：{c['against'][:120]}" for c in d2]
        # D3: decision does not match the action
        dec = st['decision']
        if dec.get('matches_action') is False and dec.get('check'):
            f['D3'] = (dec['agent_quote'][:160] + ' ｜ ' + (dec.get('note') or ''))
        # O: relevant evidence never mentioned
        om = [m for m in st['missed'] if m.get('check')]
        if om:
            f['O_missed'] = [f"{m.get('gap')}：{m.get('quote', '')[:140]}" for m in om]
        out[k] = f
        for b in st['belief']:
            if b.get('check') or not b.get('agent_quote'):
                if b.get('value') == '放弃':
                    belief_at.pop(b['gap'], None)
                else:
                    belief_at[b['gap']] = b.get('value', '')
    # D2b: noticed conflicts never resolved
    known_open = [c for c in state['conflicts'] if c['noticed'] and c['resolved_step'] is None]
    for c in known_open:
        out.setdefault(c['step'], {}).setdefault('D2_known_unresolved', []).append(f"{c['id']}：{c['against'][:120]}")
    # T: terminal state
    last = traj['stages'][-1]
    final = traj['final']
    hold = state['steps'].get(n, {}).get('holding', '')
    term = {'submitted': final['submitted'], 'remaining_at_end': last['remaining'],
            'budget_exhausted': (not final['submitted']) and last['remaining'] == 0}
    if final['submitted']:
        unconf = [g['id'] for g in state['gaps'] if not any(e['gap'] == g['id'] and e['fills'] == '补上' for e in state['evidence'])]
        term['gaps_without_doc_at_submit'] = unconf
    # first stage after which every gap has a 补上 document and holding == final holding
    allconf = None
    for k in range(1, n + 1):
        ok = all(any(e['gap'] == g['id'] and e['fills'] == '补上' and e['step'] <= k for e in state['evidence'])
                 for g in state['gaps']) if state['gaps'] else False
        h = state['steps'].get(k, {}).get('holding', '')
        if ok and h and h != '无候选' and same_value(h, hold):
            allconf = k
            break
    term['all_gaps_documented_at'] = allconf
    term['stages_after_all_documented'] = (n - allconf) if allconf else None
    return {'stages': out, 'T': term, 'checks': state['checks']}


# ----------------------------------------------------------------------------- human-readable chain

def render_md(state, traj, labels, title_suffix=''):
    L = [f"# {traj['id']}{title_suffix}", '', f"题目：{traj['question']}", '', '## 信息缺口', render_gaps(state), '']
    L += ['## 链', '', '| # | 查询 | 想做什么 | 拿到什么 | 转折 | 押 | 机制（程序） |', '|---|---|---|---|---|---|---|']
    for k in range(1, len(traj['stages']) + 1):
        st = state['steps'].get(k, {})
        line = st.get('line') or {}
        mech = labels['stages'].get(k, {})
        ms = []
        for key, v in mech.items():
            if key == 'missing':
                ms.append('（本步无输出）')
            elif isinstance(v, list):
                ms.append(f"{key}: " + ' / '.join(v))
            else:
                ms.append(f"{key}: {v}")
        cell = lambda x: str(x).replace('|', '｜').replace('\n', ' ')
        L.append(f"| {k} | {cell(traj['stages'][k-1]['query'][:90])} | {cell(line.get('想做什么',''))} | "
                 f"{cell(line.get('拿到什么',''))} | {cell(line.get('转折',''))} | {cell(st.get('holding',''))} | "
                 f"{cell('<br>'.join(ms) or '—')} |")
    L += ['', f"终止：{json.dumps(labels['T'], ensure_ascii=False)}", '', '## 账本（最终）', render_ledger(state), '',
          '## 逐步细节（模型字段 + 引文核对）']
    for k in range(1, len(traj['stages']) + 1):
        st = state['steps'].get(k, {})
        L.append(f"### 第 {k} 步")
        L.append('```json')
        L.append(json.dumps({x: st.get(x) for x in ('want', 'same_entry_as', 'added', 'got', 'reading', 'missed', 'conflicts',
                                                    'resolved', 'belief', 'holding', 'new', 'decision')},
                            ensure_ascii=False, indent=1))
        L.append('```')
    L.append(f"\n引文核对：{json.dumps(state['checks'], ensure_ascii=False)}")
    return '\n'.join(L)


# ----------------------------------------------------------------------------- self test (no model)

if __name__ == '__main__':
    import os
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) >= 3 and sys.argv[1] == 'selftest':
        d = sys.argv[2]
        ids = sys.argv[3].split(',')
        P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'PROMPT_STAGE_V1_STEP.json'), encoding='utf-8'))
        for t in ids:
            tr = parse_traj(open(os.path.join(d, t + '.md'), encoding='utf-8').read())
            st = new_state(tr)
            st = apply_gaps(st, {'gaps': [{'id': 'G1', 'ask': 'x', 'quote': 'x', 'kind': '最终答案', 'of': None}]})
            sizes = []
            for k in range(1, len(tr['stages']) + 1):
                m = step_messages(P, tr, st, k)
                sizes.append(len(m[1]['content']))
                st['steps'][k] = {'line': {}, 'holding': ''}
            nnew = sum(1 for s in tr['stages'] for x in s['docs'] if x['new'])
            nold = sum(1 for s in tr['stages'] for x in s['docs'] if not x['new'])
            emp = sum(1 for s in tr['stages'] for x in s['docs'] if not x['text'])
            print(t, 'stages', len(tr['stages']), 'docs new/old/empty', nnew, nold, emp,
                  'submitted', tr['final']['submitted'], 'user chars max', max(sizes), 'sum', sum(sizes))
