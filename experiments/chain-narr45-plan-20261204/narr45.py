"""Narr v4.5 (new M2): fixed-reading-range extraction.

The program pre-splits each trajectory into T0 -> Q1 -> O1 -> T1 -> Q2 -> ... and labels every
segment with the row and column it serves:
    why(k)            <- T(k-1)
    targets(k)        <- Q(k)
    evidence(k)       <- O(k)
    understanding(k)  <- T(k)
One LLM call extracts all four columns for one row ("row" mode) or for a small window of
consecutive rows ("window" mode, bounded by a character budget and a row cap). Windows are
independent of each other (no call needs another call's output), so every call can run in parallel.

The program then
  * assigns global evidence ids E01.. (row order, then key order) to the local keys e1..,
  * maps explicit adoption refs (local key "e3", earlier material "S2 wiki25:123") to E ids;
    anything it cannot map to exactly one evidence item stays unresolved for M3,
  * merges all windows into the v4.4 parsed schema and reuses narr44 for checks, time alignment,
    the evidence-and-cognition ledger and rendering.

CLI:
  python narr45.py plan  <input_dir> <needs_dir> <tids> <out.json> [config ...]
        config = row | window:<budget_chars>:<max_rows>     (default: row window:24000:4 window:30000:5 window:40000:6)
  python narr45.py jobs  <input_dir> <needs_dir> <tids> <passes> <out_jobs.jsonl> <config>
  python narr45.py merge <input_dir> <manifest.json> <needs_dir> <jobs.jsonl> <raw45_dir> <out_dir>
        raw45_dir holds <pass>/<job_id>.json, each with a 'parsed' field (dict, or null when the call failed).
"""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr44 as N

PLAN_ACT = '打算'
N.ACTS = N.ACTS + (PLAN_ACT,)          # 打算 is legal for narr44.check; narr45 adds its own last-row check
DEFAULT_CONFIGS = ('row', 'window:24000:4', 'window:30000:5', 'window:40000:6')
LOCAL = re.compile(r'^[eE](\d+)$')
OLDREF = re.compile(r'^\s*S\s*(\d+)\s*[:：,，]?\s*(?:文档\s*)?(\S+)\s*$')
SALT = 'ledger-n45-20261204-{pass_}-{job}'


def load_prompt():
    with open(os.path.join(HERE, 'PROMPT_NARR_V45.json'), encoding='utf-8') as f:
        return json.load(f)


def load_traj(input_dir, tid):
    with open(os.path.join(input_dir, f'{tid}.md'), encoding='utf-8') as f:
        return sc.parse_traj(f.read())


# ------------------------------------------------------------------ window rendering

def history_text(traj, first):
    """Documents first returned (or opened) in rows before `first`: 'S<call> <id> <title>'."""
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
        head = '### T0：第 1 次调用前的思考 —— 第 1 行 why 的读取范围'
    else:
        head = (f'### T{first - 1}：第 {first} 次调用前的思考 —— 第 {first} 行 why 的读取范围'
                f'（其中对第 {first - 1} 次返回的理解不在本次输出范围，不写）')
    L = [head, seg[f'T{first - 1}'].strip() or '（空）', '']
    for k in range(first, last + 1):
        st = traj['stages'][k - 1]
        L += [f'### 第 {k} 行', f'#### Q{k}：实际查询 —— 第 {k} 行 targets 的读取范围']
        qs = st['queries']
        for i, q in enumerate(qs, 1):
            L.append(f"实际查询{'' if len(qs) == 1 else ' ' + str(i)}：{q}")
        if len(qs) > 1:
            L.append('（几个查询并行发出，返回合在一起列出，不要判断某篇文档来自哪个查询）')
        L.append(f'#### O{k}：本次返回 —— 第 {k} 行 evidence 的读取范围')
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
            tail = f'；其中的搜索理由和计划写进第 {k + 1} 行 why'
        elif k < n:
            tail = f'；其中的搜索理由和计划属于第 {k + 1} 行，不在本次输出范围，不写'
        else:
            tail = '；后面没有调用，仍然有效但没有执行的搜索打算写成 act「打算」'
        L.append(f'#### T{k}：第 {k} 次返回后的思考 —— 第 {k} 行 understanding 的读取范围{tail}')
        L.append(seg[f'T{k}'].strip() or '（空）')
        if k == n:
            L.append(f'（{end_note(traj)}）')
        L.append('')
    return '\n'.join(L).rstrip() + '\n'


def window_messages(prompt, traj, needs, first, last):
    m = last - first + 1
    rows = '、'.join(f'第 {k} 行' for k in range(first, last + 1))
    user = prompt['user'].format(n_calls=len(traj['stages']), first=first, last=last, m=m, row_list=rows,
                                 question=traj['question'], needs_text=N.needs_text(needs),
                                 history=history_text(traj, first), window_text=render_window(traj, first, last))
    return [{'role': 'system', 'content': prompt['system']}, {'role': 'user', 'content': user}]


# ------------------------------------------------------------------ batching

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
    """Consecutive-row windows. Greedy: extend while user chars <= budget and rows <= max_rows.
    A single row larger than the budget becomes its own window."""
    n = len(traj['stages'])
    out, k = [], 1
    while k <= n:
        last = k
        if cfg['mode'] == 'window':
            while last + 1 <= n and last + 1 - k + 1 <= cfg['max_rows'] \
                    and user_chars(prompt, traj, needs, k, last + 1) <= cfg['budget']:
                last += 1
        out.append((k, last))
        k = last + 1
    return out


def plan(input_dir, needs_dir, tids, configs=DEFAULT_CONFIGS):
    prompt = load_prompt()
    sys_chars = len(prompt['system'])
    res = {'system_chars': sys_chars, 'configs': {}}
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
        res['configs'][c] = {'calls_per_pass': len(allc), 'user_chars_total': sum(allc),
                             'user_chars_max': max(allc), 'user_chars_mean': round(sum(allc) / len(allc)),
                             'system_chars_total': sys_chars * len(allc), 'per_trajectory': per}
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
                jobs.append({'pass': ps, 'tid': tid, 'job_id': jid, 'first': a, 'last': b,
                             'rows': list(range(a, b + 1)), 'config': cfg['name'],
                             'salt': SALT.format(pass_=ps, job=jid),
                             'user_chars': len(msgs[1]['content']), 'messages': msgs})
    return jobs


# ------------------------------------------------------------------ merge

def merge_trajectory(traj, jobs, outputs):
    """jobs: this trajectory's jobs (one pass); outputs: {job_id: parsed or None}.
    Returns (parsed in v4.4 schema, diagnostics)."""
    n = len(traj['stages'])
    diag = {'windows': [], 'problems': [], 'links': {'local': 0, 'old': 0, 'bare_doc': 0}, 'unresolved': {}}

    def P(call, kind, msg):
        diag['problems'].append({'call': call, 'kind': kind, 'msg': msg})

    rows = {}                  # call -> (job_id, row dict)
    for j in sorted(jobs, key=lambda x: x['first']):
        out = outputs.get(j['job_id'])
        got = [r for r in N.items(out, 'rows')] if isinstance(out, dict) else []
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

    # global evidence ids: row order, then order inside the row
    keymap, ev_by_row, steps = {}, {}, []
    eno = 0
    for c in sorted(rows):
        jid, r = rows[c]
        evs = []
        for e in N.items(r, 'evidence'):
            eno += 1
            gid = f'E{eno:02d}'
            key = str(e.get('key', '')).strip().lower()
            if not LOCAL.match(key):
                P(c, 'key_bad', f'证据 key 格式不对：{e.get("key")!r}（已编为 {gid}）')
            elif (jid, key) in keymap:
                P(c, 'key_dup', f'{jid} 内 key {key} 重复（已编为 {gid}，uses 指向第一项）')
            else:
                keymap[(jid, key)] = gid
            item = {'id': gid, 'key': e.get('key', ''), 'doc': e.get('doc', ''), 'needs': N.as_list(e.get('needs')),
                    'object': e.get('object', ''), 'note': e.get('note', ''), 'quote': e.get('quote', '')}
            evs.append(item)
        ev_by_row[c] = evs
        steps.append((c, jid, r, evs))

    def norm_doc(c, raw):
        return sc.doc_key(N.fix_doc(traj, c, raw)[0])

    def resolve(c, jid, x):
        s = str(x).strip()
        m = LOCAL.match(s)
        if m:
            g = keymap.get((jid, s.lower()))
            return (g, 'local') if g else (None, 'local_key_unknown')
        m = OLDREF.match(s)
        if m:
            mm, doc = int(m.group(1)), m.group(2)
            cands = [e['id'] for e in ev_by_row.get(mm, []) if norm_doc(mm, e['doc']) == sc.doc_key(doc)]
            if len(cands) == 1:
                return cands[0], 'old'
            return (None, 'old_ambiguous', cands) if cands else (None, 'old_no_evidence')
        if N.IDRE.match(s):
            cands = [e['id'] for k in range(1, c + 1) for e in ev_by_row.get(k, [])
                     if norm_doc(k, e['doc']) == sc.doc_key(N.IDRE.match(s).group(1))]
            if len(cands) == 1:
                return cands[0], 'bare_doc'
            return (None, 'bare_doc_ambiguous', cands) if cands else (None, 'bare_doc_no_evidence')
        return None, 'bad_form'

    out_steps = []
    for c, jid, r, evs in steps:
        us = []
        for u in N.items(r, 'understanding'):
            uses, unres = [], []
            for x in N.as_list(u.get('uses')):
                if not str(x).strip():
                    continue
                res = resolve(c, jid, x)
                if res[0]:
                    if res[0] not in uses:
                        uses.append(res[0])
                    diag['links'][res[1]] += 1
                else:
                    item = {'raw': str(x).strip(), 'reason': res[1]}
                    if len(res) > 2:
                        item['candidates'] = res[2]
                    unres.append(item)
                    diag['unresolved'][res[1]] = diag['unresolved'].get(res[1], 0) + 1
            act = str(u.get('act', '')).strip()
            if act == PLAN_ACT and c != n:
                P(c, 'plan_act_not_last_row', f'act「打算」只用于最后一行（第 {n} 行），这里是第 {c} 行')
            us.append({'act': u.get('act', ''), 'needs': N.as_list(u.get('needs')), 'object': u.get('object', ''),
                       'text': u.get('text', ''), 'quote': u.get('quote', ''), 'uses': uses,
                       'uses_raw': [str(x).strip() for x in N.as_list(u.get('uses')) if str(x).strip()],
                       'uses_unresolved': unres})
        out_steps.append({'call': c, 'job_id': jid, 'why': r.get('why', ''), 'plan_from': f'T{c - 1}',
                          'plan_quote': N.as_list(r.get('plan_quote')),
                          'plan_needs': [str(x).strip() for x in N.as_list(r.get('plan_needs')) if str(x).strip()],
                          'targets': N.items(r, 'targets'),
                          'evidence': evs, 'understanding': us})
    return {'steps': out_steps}, diag


def find_loc(quote, text):
    """Program-side source location of a verbatim quote: {'start': char offset or None, 'match': ...}."""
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


def doc_text(traj, k, did):
    st = traj['stages'][k - 1]
    d = next((x for x in st['docs'] if x['id'] == did), None) or \
        next((x for x in st['docs'] if sc.doc_key(x['id']) == sc.doc_key(did)), None)
    return (d['id'], d['text']) if d else (did, '')


def extra_checks(traj, needs, parsed):
    legal = set(N.need_ids(needs)) | set(N.SPECIAL_NEEDS)
    out = []
    for r in N.items(parsed, 'steps'):
        for x in N.as_list(r.get('plan_needs')):
            if str(x).strip() not in legal:
                out.append({'call': r.get('call'), 'kind': 'plan_bad_need', 'msg': f'plan_needs 需求编号不合法：{x!r}'})
    return out


def extend_ledger(traj, parsed, led):
    """Program-owned additions required by v4.5: plan needs, source locations, repeat references, row map."""
    n = len(traj['stages'])
    seg = N.segments(traj)
    status = N.doc_status(traj)
    steps = {r.get('call'): r for r in N.items(parsed, 'steps')}
    for s in led['searches']:
        k = int(s['stage'][1:])
        r = steps.get(k, {})
        s['plan_needs'] = N.as_list(r.get('plan_needs'))
        s['plan_quote_loc'] = [dict(find_loc(q, seg[f'T{k - 1}']), segment=f'T{k - 1}', unit=N.unit_of(traj, k - 1))
                               for q in s['plan_quote']]
    for e in led['evidence']:
        did, txt = doc_text(traj, e['arrival_call'], str(e['doc']))
        e['loc'] = dict(find_loc(e['quote'], txt), doc=did, stage=e['arrival'])
    flat = [u for r in sorted(N.items(parsed, 'steps'), key=lambda x: x.get('call'))
            for u in N.items(r, 'understanding')]
    for j, u in zip(led['cognition'], flat):
        j['uses_unresolved'] = u.get('uses_unresolved') or []
        j['loc'] = dict(find_loc(j['quote'], seg.get(j['segment'], '')), segment=j['segment'], unit=j['unit'])
    repeats = []
    for st in traj['stages']:
        k = st['n']
        for d in st['docs']:
            s_, f = status[(k, d['id'])]
            if s_ == 'old':
                ids = [e['id'] for e in led['evidence'] if e['arrival_call'] == f and sc.doc_key(str(e['doc'])) == sc.doc_key(d['id'])]
                repeats.append({'stage': f'S{k}', 'doc': d['id'], 'title': d['title'], 'first': f'S{f}', 'evidence': ids})
    led['repeats'] = repeats
    led['rowmap'] = [{'row': k,
                      'why': {'segment': f'T{k - 1}', 'unit': N.unit_of(traj, k - 1)},
                      'targets': {'source': f'Q{k}', 'queries': traj['stages'][k - 1]['queries'], 'stage': f'S{k}'},
                      'evidence': {'source': f'O{k}', 'stage': f'S{k}',
                                   'docs': [{'id': d['id'], 'status': status[(k, d['id'])][0]} for d in traj['stages'][k - 1]['docs']]},
                      'understanding': {'segment': f'T{k}', 'unit': N.unit_of(traj, k)}}
                     for k in range(1, n + 1)]
    return led


def render45(traj, needs, parsed, led, chk, merge_problems, label=''):
    md = N.render_chain_md(traj, needs, parsed, led, chk, label)
    lines = md.split('\n')
    status = N.doc_status(traj)
    done = set()
    for i, ln in enumerate(lines):
        m = re.match(r'^\| S(\d+) \| ', ln)
        if not m or int(m.group(1)) in done:
            continue
        k = int(m.group(1))
        done.add(k)
        st = traj['stages'][k - 1]
        oldc = sum(1 for d in st['docs'] if status[(k, d['id'])][0] == 'old')
        if oldc:
            refs = '、'.join(f"{x['doc']} 见 {x['first']}" + (f"（{'/'.join(x['evidence'])}）" if x['evidence'] else '')
                            for x in led['repeats'] if x['stage'] == f'S{k}')
            lines[i] = ln.replace(f'，旧 {oldc} 篇）', f'，旧 {oldc} 篇：{N.cell(refs)}）', 1)
    md = '\n'.join(lines)
    md += ''.join(f"- 第 {p['call']} 行｜{p['kind']}｜{p['msg']}\n" for p in merge_problems)
    md += '\n## 搜索计划的相关需求与位置\n\n| 次 | 计划相关需求 | 计划所在（单元） |\n| --- | --- | --- |\n'
    md += ''.join(f"| {s['stage']} | {', '.join(map(str, s['plan_needs'])) or '未说明'} | {s['plan_from']}（{s['plan_from_unit']}） |\n"
                  for s in led['searches'])
    return md + unresolved_md(traj, parsed, led)


def unresolved_md(traj, parsed, led):
    L = ['', '## 待 M3 核验的采用关系（程序无法唯一对应到证据）', '']
    i = 0
    for r in N.items(parsed, 'steps'):
        for u in N.items(r, 'understanding'):
            i += 1
            for x in u.get('uses_unresolved') or []:
                cand = ('，候选 ' + '、'.join(x['candidates'])) if x.get('candidates') else ''
                L.append(f"- J{i:02d}（第 {r['call']} 行）：{x['raw']}｜{x['reason']}{cand}")
    return '\n'.join(L if len(L) > 3 else L + ['- 无']) + '\n'


def merge(input_dir, manifest, needs_dir, jobs_path, raw45_dir, out_dir):
    with open(jobs_path, encoding='utf-8') as f:
        jobs = [json.loads(x) for x in f if x.strip()]
    report = {'config': sorted({j['config'] for j in jobs}), 'per_pass_totals': {}, 'per_pass_merge': {},
              'per_trajectory': {}, 'doc_mapping': {}}
    for ps in sorted({j['pass'] for j in jobs}):
        tot = {k: 0 for k in N.KEYS}
        mtot = {'calls': 0, 'calls_ok': 0, 'links': {'local': 0, 'old': 0, 'bare_doc': 0}, 'unresolved': {}, 'problems': {}}
        for tid in sorted({j['tid'] for j in jobs if j['pass'] == ps}):
            tj = [j for j in jobs if j['pass'] == ps and j['tid'] == tid]
            outs = {}
            for j in tj:
                p = os.path.join(raw45_dir, ps, f"{j['job_id']}.json")
                rec = None
                if os.path.exists(p):
                    with open(p, encoding='utf-8') as f:
                        rec = json.load(f)
                outs[j['job_id']] = rec.get('parsed') if isinstance(rec, dict) else None
            traj = load_traj(input_dir, tid)
            needs = N.load_needs(os.path.join(needs_dir, f'{tid}.json'))
            merged, diag = merge_trajectory(traj, tj, outs)
            parsed, mapping = N.normalize(traj, merged)
            stop = N.load_stop(manifest, tid)
            chk = N.check(traj, needs, parsed)
            diag['problems'] += extra_checks(traj, needs, parsed)
            led = extend_ledger(traj, parsed, N.build_ledger(traj, needs, parsed, stop))
            for k, v in chk['totals'].items():
                tot[k] = tot.get(k, 0) + v
            mtot['calls'] += len(tj)
            mtot['calls_ok'] += sum(1 for w in diag['windows'] if w['ok'])
            for k, v in diag['links'].items():
                mtot['links'][k] += v
            for k, v in diag['unresolved'].items():
                mtot['unresolved'][k] = mtot['unresolved'].get(k, 0) + v
            for p in diag['problems']:
                mtot['problems'][p['kind']] = mtot['problems'].get(p['kind'], 0) + 1
            report['per_trajectory'].setdefault(tid, {})[ps] = {
                'calls': len(tj), 'windows': diag['windows'], 'merge_problems': diag['problems'],
                'links': diag['links'], 'unresolved': diag['unresolved'], 'problems': chk['problems'],
                'totals': chk['totals'], 'n_evidence': len(led['evidence']), 'n_cognition': len(led['cognition'])}
            report['doc_mapping'].setdefault(tid, {})[ps] = mapping
            for sub, obj in (('LEDGERS', led), ('NORMALISED', parsed)):
                os.makedirs(os.path.join(out_dir, sub, ps), exist_ok=True)
                with open(os.path.join(out_dir, sub, ps, f'{tid}.json'), 'w', encoding='utf-8') as f:
                    json.dump(obj, f, ensure_ascii=False, indent=1)
            md = render45(traj, needs, parsed, led, chk, diag['problems'], ps)
            os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', ps), exist_ok=True)
            with open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', ps, f'{tid}.md'), 'w', encoding='utf-8') as f:
                f.write(md)
        report['per_pass_totals'][ps] = tot
        report['per_pass_merge'][ps] = mtot
    with open(os.path.join(out_dir, 'NARR45_CHECKS.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return report


# ------------------------------------------------------------------ CLI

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
        print(f"system prompt chars {r['system_chars']} (sent with every call; prefix-cached)")
        print(f"{'config':<18}{'calls/pass':>11}{'user chars total':>18}{'mean':>8}{'max':>8}")
        for c, v in r['configs'].items():
            print(f"{c:<18}{v['calls_per_pass']:>11}{v['user_chars_total']:>18}{v['user_chars_mean']:>8}{v['user_chars_max']:>8}")
        print('calls per trajectory:')
        for tid in _tids(a[3]):
            print(' ', tid, ' '.join(f"{c}={r['configs'][c]['per_trajectory'][tid]['calls']}" for c in r['configs']))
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
