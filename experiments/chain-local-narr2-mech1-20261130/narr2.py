# -*- coding: utf-8 -*-
"""narr v2: objective checks, readable rendering, and the per-step text handed to the mechanism judge.

The chain model writes want / got / read / next, plus facts (verbatim document sentences),
plan_quote and reason_quote. The program:
  - fills the actual action of every step from the log (all parallel calls / submit / budget end);
  - compares the agent's stated plan with that action (a hint, not a label);
  - verifies agent quotes against this step's thinking, and fact quotes against the cited document
    and the step at which that document was first returned;
  - marks leaked document references before the mechanism judge sees the chain;
  - lists numbers that appear in a query but not in the question (a hint, not a label).

CLI:
  python narr2.py <inputs_dir> <raw_narr_root> <out_dir> <tid,tid,...>
     <raw_narr_root>/<pass>/<tid>.json must hold the call record with a 'parsed' field.
  writes <out_dir>/NARR2_CHECKS.json, <out_dir>/CHAINS_FOR_CLAUDE/<tid>.md, <out_dir>/MECH_INPUTS/<pass>/<tid>.txt
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc

FIELDS = ('want', 'got', 'read', 'next')
COLNAME = {'want': '想查什么', 'got': '查到什么', 'read': '怎么理解', 'next': '接着打算'}
CITABLE = ('本步查询', '想查什么', '查到什么', '查到的原文', '怎么理解', '接着打算', '实际动作', '打算原话', '理由原话')
QUOTE_RE = re.compile(r'「([^」]{4,})」')
DOC_RE = re.compile(r'文档\s*([A-Za-z0-9_]+:[0-9]+(?:@[0-9]+)?|[0-9]{2,})')
DOCID_RE = re.compile(r'[A-Za-z0-9_]+:([0-9]+)')
NUM_RE = re.compile(r'(?<![0-9A-Za-z])[0-9]{2,}s?(?![0-9])')
NOT_DISCUSSED = '〔思考未讨论〕'
END_PUNCT = '.!?。！？:：;；)）"'
FACT_STATUS = {'ok': '通过', 'near': '近似', 'leak': '倒灌', 'missing': '对不上', 'unknown_doc': '文档号不存在', 'bad': '格式不对'}
STOP = set('''a an the of to in on for and or with by from about at as is are was were be been this that these those
it its i me my we our you let lets let's will would should could can need needs more specific specifically
search searching find finding look looking up check checking try trying details detail information info query
for if then also maybe perhaps whether which what who whom when where how there any some other another next now
directly again further'''.split())


def loose(s):
    return re.sub(r'\s+', ' ', re.sub(r'["\'`“”‘’*]', '', sc.norm(s or '')))


def cell(x):
    return str(x or '').replace('|', '｜').replace('\n', ' ')


def first_seen(traj):
    out = {}
    for s in traj['stages']:
        for d in s['docs']:
            out.setdefault(sc.doc_key(d['id']), s['n'])
    return out


def narr_messages(prompt, md_text):
    traj = sc.parse_traj(md_text)
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(expected_steps=len(traj['stages']), prompt_text=md_text)}]


def row_of(parsed, k):
    for s in (parsed or {}).get('steps') or []:
        if isinstance(s, dict) and s.get('step') == k:
            return s
    return {}


# ------------------------------------------------------------------ actual action and plan comparison

def action_text(stage):
    a = stage.get('action', '')
    if a.startswith('交卷：'):
        body = re.sub(r'\s+', ' ', a[3:]).strip()
        return '交卷：' + (body[:150] + ('…' if len(body) > 150 else ''))
    return a


def split_calls(action):
    """'查询：a；打开文档：open x' -> [('查询', 'a'), ('打开文档', 'open x')]"""
    out = []
    for part in (action or '').split('；'):
        m = re.match(r'^(查询|打开文档)：(.*)$', part.strip())
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def _words(s):
    return {w for w in re.findall(r"[a-z0-9À-ɏ']+", (s or '').lower()) if w not in STOP and len(w) > 1}


def _nums(s):
    return set(NUM_RE.findall(s or ''))


def doc_title(traj, key):
    for did, d in (traj or {}).get('docs', {}).items():
        if sc.doc_key(did) == key:
            return d.get('title', '')
    return ''


def plan_vs_action(plan, stage, traj=None):
    """('一致'|'可能不同'|'无法比对'|'无打算原话', why) — a hint for the judge, not a label."""
    if not plan:
        return '无打算原话', ''
    a = stage.get('action', '')
    p = plan.lower()
    wants_submit = bool(re.search(r"submit|final answer|i will answer|i'll answer|provide the answer|give the answer|交卷", p))
    if a.startswith('交卷'):
        says_answer = wants_submit or bool(re.search(r'answer|答案', p))
        return ('一致', '') if says_answer else ('可能不同', '打算原话没有说要交卷，实际交卷')
    if a.startswith('未交卷'):
        if stage.get('remaining') == 0:
            return '无法比对', '调用次数已用完，轨迹结束'
        return '无法比对', '轨迹在这一步结束、未交卷'
    if wants_submit:
        return '可能不同', '打算原话说要交卷，实际又发出了调用'
    calls = split_calls(a)
    opens = [q for kind, q in calls if kind == '打开文档']
    if opens and len(opens) == len(calls):
        targets = []
        for q in opens:
            m = re.match(r'open\s+(\S+)', q)
            if m:
                targets.append(sc.doc_key(m.group(1)))
        plan_ids = {sc.doc_key(x.group(0)) for x in DOCID_RE.finditer(plan)} | (_nums(plan) & set(targets))
        if plan_ids:
            return ('一致', '') if plan_ids & set(targets) else \
                ('可能不同', f'打算打开的文档号 {sorted(plan_ids)} 和实际打开的 {targets} 不一样')
        titles = [doc_title(traj, t) for t in targets]
        if any(t and _words(t) & _words(plan) for t in titles):
            return '一致', ''
        return '可能不同', '打算原话没有提到实际打开的文档（' + '、'.join(t or k for t, k in zip(titles, targets)) + '）'
    q = ' '.join(x for _, x in calls)
    pw, qw = _words(plan), _words(q)
    if not pw or not qw:
        return '一致', ''
    jac = len(pw & qw) / len(pw | qw)
    cover = len(pw & qw) / len(qw)
    pn, qn = _nums(plan), _nums(q)
    if pn and qn and not (pn & qn):
        return '可能不同', f'打算里的数字 {sorted(pn)} 和实际查询里的 {sorted(qn)} 不一样'
    if pn - qn and not qn:
        return '可能不同', f'打算里的数字 {sorted(pn)} 没有出现在实际查询里'
    if cover < 0.34 and jac < 0.25:
        return '可能不同', '打算原话和实际查询的关键词大多不重合'
    return '一致', ''


def query_extra_numbers(traj, stage):
    """Numbers (incl. decades like 1980s) in this step's search queries that the question does not contain."""
    out = []
    for q in stage.get('queries') or [stage.get('query', '')]:
        if q.startswith('open '):
            continue
        for n in NUM_RE.findall(q):
            base = n[:-1] if n.endswith('s') else n
            if base not in traj['question'] and n not in out:
                out.append(n)
    return out


# ------------------------------------------------------------------ facts and leaks

def doc_texts_upto(traj, key, k):
    return [d['text'] for st in traj['stages'][:k] for d in st['docs'] if sc.doc_key(d['id']) == key and d['text']]


def check_fact(traj, k, fact, seen):
    """('ok'|'near'|'leak'|'missing'|'unknown_doc'|'bad', first_seen_step)"""
    if not isinstance(fact, dict):
        return 'bad', None
    doc = re.sub(r'^文档\s*', '', str(fact.get('doc', '') or '').strip())
    quote = str(fact.get('quote', '') or '').strip()
    if not doc or not quote:
        return 'bad', None
    key = sc.doc_key(doc)
    fs = seen.get(key)
    if fs is None:
        return 'unknown_doc', None
    if fs > k:
        return 'leak', fs
    best = 'missing'
    for t in doc_texts_upto(traj, key, k):
        r = sc.found_in(quote, t)
        if r == 'exact':
            return 'ok', fs
        if r == 'near':
            best = 'near'
    return best, fs


def mark_leaks(text, k, seen):
    def rep(m):
        dk = sc.doc_key(m.group(1))
        if dk in seen and seen[dk] > k:
            return f'{m.group(0)}〔程序：此文档第{seen[dk]}步才返回〕'
        return m.group(0)
    return DOC_RE.sub(rep, text)


# ------------------------------------------------------------------ checks

def cut_off(lq, la):
    """True when a located quote stops mid-sentence: it does not end with sentence punctuation
    and the source continues right after it (approximate, report-only readability signal)."""
    if not lq or lq[-1] in END_PUNCT:
        return False
    i = la.find(lq)
    nxt = la[i + len(lq): i + len(lq) + 2]
    return bool(nxt) and not (nxt[0] in END_PUNCT or nxt.startswith(' -') or nxt[0] == '\n')


def check(traj, parsed):
    n = len(traj['stages'])
    steps = (parsed or {}).get('steps') or []
    nums = [s.get('step') for s in steps if isinstance(s, dict)]
    res = {'n_steps': n,
           'coverage_ok': sorted(x for x in nums if isinstance(x, int)) == list(range(1, n + 1)),
           'quotes_total': 0, 'quotes_here': 0, 'quotes_cut': 0, 'quotes_short': 0,
           'quotes_other_step': 0, 'quotes_missing': 0,
           'plan_quotes': 0, 'plan_quotes_ok': 0, 'plan_quotes_near': 0,
           'reason_quotes': 0, 'reason_quotes_ok': 0, 'reason_quotes_near': 0,
           'facts_total': 0, 'facts_ok': 0, 'facts_near': 0, 'facts_leak': 0, 'facts_missing': 0,
           'facts_unknown_doc': 0, 'facts_bad': 0,
           'doc_refs': 0, 'doc_refs_leak': 0, 'doc_refs_unknown': 0, 'leak_places': 0,
           'rows': 0, 'chars_want': 0, 'chars_got': 0, 'chars_read': 0, 'chars_next': 0, 'chars_quotes': 0,
           'not_discussed_tags': 0, 'next_mentions_actual': 0, 'plan_maybe_differs': 0, 'problems': []}
    seen = first_seen(traj)
    afters = [loose(s['after']) for s in traj['stages']]
    places = set()
    for s in steps:
        if not isinstance(s, dict) or not isinstance(s.get('step'), int) or not 1 <= s['step'] <= n:
            continue
        k = s['step']
        res['rows'] += 1
        for f in FIELDS:
            res['chars_' + f] += len(str(s.get(f, '')))
        text = ' '.join(str(s.get(f, '')) for f in FIELDS)
        res['chars_quotes'] += sum(len(q) + 2 for q in QUOTE_RE.findall(text))
        res['not_discussed_tags'] += text.count(NOT_DISCUSSED)
        if re.search(r'实际(发出|查询|打开|交卷|执行|动作)', str(s.get('next', ''))):
            res['next_mentions_actual'] += 1
        for q in QUOTE_RE.findall(text):
            res['quotes_total'] += 1
            lq = loose(q)
            if len(lq) < 20:
                res['quotes_short'] += 1
            if lq and lq in afters[k - 1]:
                res['quotes_here'] += 1
                if cut_off(lq, afters[k - 1]):
                    res['quotes_cut'] += 1
            elif lq and any(lq in a for a in afters):
                res['quotes_other_step'] += 1
                res['problems'].append(f'第{k}步 引文出自别的步：「{q[:80]}」')
            else:
                res['quotes_missing'] += 1
                res['problems'].append(f'第{k}步 引文在思考里找不到：「{q[:80]}」')
        for key in ('plan_quote', 'reason_quote'):
            v = (s.get(key) or '').strip()
            if v:
                res[key + 's'] += 1
                if loose(v) in afters[k - 1]:
                    res[key + 's_ok'] += 1
                elif sc.found_in(v, traj['stages'][k - 1]['after']) == 'near':
                    res[key + 's_near'] += 1
                    res['problems'].append(f'第{k}步 {key} 近似但不逐字：「{v[:80]}」')
                else:
                    res['problems'].append(f'第{k}步 {key} 不在本步思考里：「{v[:80]}」')
        for did in DOC_RE.findall(text):
            res['doc_refs'] += 1
            dk = sc.doc_key(did)
            if dk not in seen:
                res['doc_refs_unknown'] += 1
                res['problems'].append(f'第{k}步 文档 {did} 不在本轨迹里')
            elif seen[dk] > k:
                res['doc_refs_leak'] += 1
                places.add((k, dk))
                res['problems'].append(f'第{k}步 提到文档 {did}，它第{seen[dk]}步才返回（倒灌）')
        for fct in s.get('facts') if isinstance(s.get('facts'), list) else []:
            res['facts_total'] += 1
            st, fs = check_fact(traj, k, fct, seen)
            res['facts_' + st] += 1
            if st == 'leak':
                places.add((k, sc.doc_key(re.sub(r'^文档\s*', '', str(fct.get('doc', ''))))))
            if st not in ('ok', 'near'):
                q = str(fct.get('quote', '')) if isinstance(fct, dict) else str(fct)
                res['problems'].append(f'第{k}步 原文依据{FACT_STATUS[st]}：{q[:80]}')
        st, _ = plan_vs_action((s.get('plan_quote') or '').strip(), traj['stages'][k - 1], traj)
        if st == '可能不同':
            res['plan_maybe_differs'] += 1
    res['leak_places'] = len(places)
    return res


# ------------------------------------------------------------------ text handed to the mechanism judge

def facts_text(traj, k, facts, seen):
    parts = []
    for f in facts if isinstance(facts, list) else []:
        st, fs = check_fact(traj, k, f, seen)
        if st == 'bad':
            continue
        mark = '' if st in ('ok', 'near') else (f'〔程序：此文档第{fs}步才返回〕' if st == 'leak' else '〔程序：原文核对不上〕')
        parts.append(f"文档 {cell(f.get('doc'))}：“{cell(f.get('quote'))}”{mark}")
    return '；'.join(parts) or '（无）'


def chain_fields(traj, parsed):
    """{(step, 栏目名): text} — every citable cell, exactly as shown to the mechanism judge."""
    seen = first_seen(traj)
    out = {}
    for st in traj['stages']:
        k = st['n']
        r = row_of(parsed, k)
        out[(k, '本步查询')] = st['query']
        for f in FIELDS:
            out[(k, COLNAME[f])] = mark_leaks(cell(r.get(f, '')), k, seen)
        out[(k, '查到的原文')] = facts_text(traj, k, r.get('facts'), seen)
        out[(k, '实际动作')] = action_text(st)
        out[(k, '打算原话')] = cell((r.get('plan_quote') or '').strip()) or '（无）'
        out[(k, '理由原话')] = cell((r.get('reason_quote') or '').strip()) or '（无）'
    return out


def docs_line(st):
    if not st['docs']:
        return '无返回'
    new = sum(1 for d in st['docs'] if d['new'])
    return f"新文档 {new} 篇，旧文档 {len(st['docs']) - new} 篇"


def chain_text(traj, parsed):
    F = chain_fields(traj, parsed)
    L = [f"概述：{cell((parsed or {}).get('overview', ''))}", '']
    for st in traj['stages']:
        k = st['n']
        status, why = plan_vs_action((row_of(parsed, k).get('plan_quote') or '').strip(), st, traj)
        extra = query_extra_numbers(traj, st)
        L += [f'【第{k}步】', f"本步查询：{F[(k, '本步查询')]}"]
        if extra:
            L.append(f"查询里有、题目里没有的数字（程序）：{'、'.join(extra)}")
        L += [f"返回（程序统计）：{docs_line(st)}",
              f"想查什么：{F[(k, '想查什么')]}",
              f"查到什么：{F[(k, '查到什么')]}",
              f"查到的原文：{F[(k, '查到的原文')]}",
              f"怎么理解：{F[(k, '怎么理解')]}",
              f"接着打算：{F[(k, '接着打算')]}",
              f"实际动作：{F[(k, '实际动作')]}",
              f"打算原话：{F[(k, '打算原话')]}",
              f"打算与实际（程序比对）：{status}{('：' + why) if why else ''}",
              f"理由原话：{F[(k, '理由原话')]}",
              '']
    L.append(f"结局：{cell((parsed or {}).get('ending', ''))}")
    return '\n'.join(L)


# ------------------------------------------------------------------ readable rendering (for Claude's review)

def render_md(traj, runs):
    seen = first_seen(traj)
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '']
    for name, p in runs.items():
        L.append(f"**{name} 概述**：{cell((p or {}).get('overview'))}")
    L.append('')
    for st in traj['stages']:
        k = st['n']
        extra = query_extra_numbers(traj, st)
        L += [f"### 第 {k} 步　查询：{cell(st['query'][:300])}　｜　实际动作：{cell(action_text(st))}"
              + (f"　｜　查询里有、题目里没有的数字：{'、'.join(extra)}" if extra else ''), '',
              '| 遍 | 想查什么 | 查到什么 | 怎么理解 | 接着打算 | 打算原话 / 与实际 | 理由原话 |', '|---|---|---|---|---|---|---|']
        for name, p in runs.items():
            r = row_of(p, k)
            plan = (r.get('plan_quote') or '').strip()
            status, why = plan_vs_action(plan, st, traj)
            L.append(f"| {name} | {cell(r.get('want'))} | {mark_leaks(cell(r.get('got')), k, seen)} | "
                     f"{mark_leaks(cell(r.get('read')), k, seen)} | {mark_leaks(cell(r.get('next')), k, seen)} | "
                     f"{cell(plan) or '—'}（{status}{('：' + why) if why else ''}） | {cell(r.get('reason_quote')) or '—'} |")
        L.append('')
        for name, p in runs.items():
            fs = row_of(p, k).get('facts')
            if isinstance(fs, list) and fs:
                items = []
                for f in fs:
                    s_, _ = check_fact(traj, k, f, seen)
                    if isinstance(f, dict):
                        items.append(f"文档 {cell(f.get('doc'))}：“{cell(f.get('quote'))}”（{FACT_STATUS[s_]}）")
                L.append(f"- {name} 原文依据：" + '；'.join(items))
        L.append('')
    for name, p in runs.items():
        L.append(f"**{name} 结局**：{cell((p or {}).get('ending'))}")
    L.append(f"\n实际结局：{'交卷 ' + re.sub(r'\s+', ' ', traj['final']['text'])[:200] if traj['final']['submitted'] else '未交卷'}")
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    passes = sorted(d for d in os.listdir(raw_root) if os.path.isdir(os.path.join(raw_root, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)
    report = {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        runs = {}
        for p in passes:
            f = os.path.join(raw_root, p, t + '.json')
            rec = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
            runs[p] = rec.get('parsed') or {}
            report.setdefault(p, {})[t] = check(traj, runs[p])
            os.makedirs(os.path.join(out_dir, 'MECH_INPUTS', p), exist_ok=True)
            open(os.path.join(out_dir, 'MECH_INPUTS', p, t + '.txt'), 'w', encoding='utf-8', newline='\n').write(chain_text(traj, runs[p]))
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_md(traj, runs))
    tot = {}
    for p, rs in report.items():
        first = next(iter(rs.values()))
        tot[p] = {k: sum(r[k] for r in rs.values()) for k in first if isinstance(first[k], (int, bool)) and k != 'coverage_ok'}
        tot[p]['coverage_ok_trajs'] = sum(1 for r in rs.values() if r['coverage_ok'])
        rows = max(1, tot[p]['rows'])
        allc = sum(tot[p]['chars_' + f] for f in FIELDS)
        tot[p]['avg_chars_per_row'] = round(allc / rows, 1)
        tot[p]['avg_chars_per_row_without_quotes'] = round((allc - tot[p]['chars_quotes']) / rows, 1)
        for f in FIELDS:
            tot[p]['avg_' + f] = round(tot[p]['chars_' + f] / rows, 1)
    json.dump({'per_pass_totals': tot, 'per_trajectory': report},
              open(os.path.join(out_dir, 'NARR2_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tot, ensure_ascii=False, indent=1))
