# -*- coding: utf-8 -*-
"""REF20C: step 1 (discovery, v2) + step 2 (verification), reading the raw trajectory vs reading the reference chain.

Step 1 v2 (scan, thinking on), one call per trajectory per input:
  s1-raw   PROMPT_C_S1_RAW.md   on the raw trajectory with ids ([Tk.i] thinking, [Rk.d.i] new document sentences, [Qk] queries)
  s1-chain PROMPT_C_S1_CHAIN.md on the reference chain (refs like 第k行·查询)
  Changes vs REF20B: a one-line digest of every thinking segment with same_as (for N2), and every candidate cites ids;
  the program places the candidate on the row of its first id (instead of trusting the row the model wrote).
Union: per trajectory, the candidates of both inputs merged by (type, row); T candidates are not verified.
Step 2 (verification, thinking on): every union candidate is checked twice, once on the raw trajectory (s2-raw,
  PROMPT_C_S2_RAW.md) and once on the reference chain (s2-chain, PROMPT_C_S2_CHAIN.md), in chunks of <= CHUNK candidates.
  The model answers each condition 满足/不满足/证据不足 with ids; the program downgrades a 满足 whose required ids are missing
  or of the wrong kind to 证据不足, computes the verdict (all 满足 -> 成立; any 不满足 -> 不成立; else 证据不足), and places the
  event on the row of the first valid id of the anchor condition. An optional alt type is scored the same way.

CLI:
  python ref20c.py render-raw-ids <inputs> <needs_dir> <tids> <out_dir>
  python ref20c.py s1-jobs    <raw_dir> <chain_dir> <tids> <out_jobs>
  python ref20c.py s1-collect <jobs> <results> <inputs> <needs_dir> <out_json>        (score_ref20.py format, runs s1-raw / s1-chain)
  python ref20c.py union      <s1_pred_json> <out_json>
  python ref20c.py s2-jobs    <union_json> <raw_dir> <chain_dir> <out_jobs>
  python ref20c.py s2-collect <jobs> <results> <inputs> <needs_dir> <union_json> <out_json>
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ref20, ledger5
import narr3 as n3

CHUNK = 10
ANSWERS = ('满足', '不满足', '证据不足')
# type -> [(cid, required kinds or None, min count, anchor)]
CHECKS = {
    'N1': [('c1', {'T', 'R'}, 1, False), ('c2', {'Q'}, 1, True), ('c3', None, 0, False)],
    'N2': [('c1', {'T'}, 2, True), ('c2', None, 0, False)],
    'N3': [('c1', None, 0, False), ('c2', {'Q'}, 2, True), ('c3', None, 0, False), ('c4', None, 0, False)],
    'D1': [('c1', {'R'}, 1, False), ('c2', {'T'}, 1, True), ('c3', None, 0, False)],
    'D2': [('c1', {'T'}, 1, False), ('c2', {'R'}, 1, True), ('c3', {'T', 'Q'}, 1, False)],
    'D3': [('c1', {'T'}, 1, True), ('c2', {'Q'}, 1, False), ('c3', None, 0, False)],
    'D4': [('c1', {'QUESTION'}, 1, False), ('c2', {'T'}, 1, False), ('c3', {'Q', 'T'}, 1, True), ('c4', None, 0, False)],
    'O': [('c1', {'R'}, 1, True), ('c2', None, 0, False), ('c3', {'T', 'Q'}, 1, False), ('c4', None, 0, False)],
}
VERIFY_TYPES = tuple(CHECKS)
PROMPTS = {'s1-raw': 'PROMPT_C_S1_RAW.md', 's1-chain': 'PROMPT_C_S1_CHAIN.md', 's2-raw': 'PROMPT_C_S2_RAW.md', 's2-chain': 'PROMPT_C_S2_CHAIN.md'}
CHAIN_REF = re.compile(r'第\s*(\d+)\s*行\s*[·・.\-]?\s*(计划|查询|返回|理解)')


def prompt(name):
    return open(os.path.join(HERE, PROMPTS[name]), encoding='utf-8').read().strip()


# ------------------------------------------------------------------ ids

def ref_info(ref, form, traj, idx):
    """-> (kind, row) or None. form: 'raw' or 'chain'."""
    r = str(ref).strip().strip('[]【】').strip()
    n = len(traj['stages'])
    if r in ('题目', '题目原话'):
        return ('QUESTION', None)
    if form == 'raw':
        m = re.fullmatch(r'Q(\d+)(?:\.(\d+))?', r)
        if m:
            k = int(m.group(1))
            if 1 <= k <= n:
                qs = traj['stages'][k - 1].get('queries') or [traj['stages'][k - 1]['query']]
                if m.group(2) is None or 1 <= int(m.group(2)) <= len(qs):
                    return ('Q', k)
            return None
        if r in idx['ids']:
            kind, meta = idx['ids'][r][1], idx['ids'][r][2]
            return ('T', max(meta['seg'], 1)) if kind == 'T' else ('R', meta['call'])
        return None
    if r == '结局':
        return ('END', n)
    m = CHAIN_REF.search(r)
    if not m:
        return None
    k, col = int(m.group(1)), m.group(2)
    if not 1 <= k <= n:
        return None
    return {'计划': ('T', max(k - 1, 1)), '理解': ('T', k), '查询': ('Q', k), '返回': ('R', k)}[col]


def as_list(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


# ------------------------------------------------------------------ raw render with ids

def render_raw_ids(tid, traj, needs):
    idx = ledger5.index(traj)
    seen = ref20.first_seen(traj)
    L = [f'# {tid}（原始记录，带编号）', '', f"题目（程序）：{traj['question']}", '', '信息需求（冻结，程序）：', n3.needs_text(needs), '',
         '## T0（第 1 次调用前的思考，原文）'] + ([f'[T0.{i}] {s}' for i, s in enumerate(idx['T'].get(0, []), 1)] or ['（无）']) + ['']
    for st in traj['stages']:
        k = st['n']
        qs = st.get('queries') or [st['query']]
        L.append(f'## 第 {k} 行')
        if len(qs) == 1:
            L.append(f'[Q{k}] 实际查询（程序）：{qs[0]}')
        else:
            L += [f'[Q{k}.{j}] 实际查询（程序）：{q}' for j, q in enumerate(qs, 1)]
        L += [f'返回（程序）：{ref20.narr42.feedback(traj, st)}', '']
        indexed = {d['doc']: (di, d) for di, d in enumerate(idx['R'].get(k, []), 1)}
        shown = set()
        for d in st['docs']:
            i = d['id']
            if i in shown:
                continue
            shown.add(i)
            title = (d.get('title') or '').strip()
            if i in indexed:
                di, dd = indexed[i]
                tag = f'打开的片段，原文档首见第{seen.get(i.split("@")[0], "?")}次' if '@' in i else '新'
                L.append(f'### R{k}.{di} [{tag}] {i}《{title}》')
                L += [f'[R{k}.{di}.{j}] {s}' for j, s in enumerate(dd['sents'], 1)]
            else:
                L.append(f'- [旧] {i}《{title}》：第{seen.get(i.split("@")[0])}次已返回，内容相同，略')
        L += ['', f'### T{k}（第 {k} 次返回后的思考，原文）'] + ([f'[T{k}.{j}] {s}' for j, s in enumerate(idx['T'].get(k, []), 1)] or ['（无）']) + ['']
    L += [f'**结局（日志，程序）**：{ref20.termination(traj)}', '']
    return '\n'.join(L)


def n_rows_of(md):
    rows = [int(x) for x in re.findall(r'^\| (\d+) \|', md, re.M)] + [int(x) for x in re.findall(r'^## 第 (\d+) 行$', md, re.M)]
    return max(rows) if rows else 0


# ------------------------------------------------------------------ step 1

def s1_clean(parsed, form, traj, idx):
    log, out = [], []
    cands = (parsed or {}).get('candidates') if isinstance(parsed, dict) else None
    if not isinstance(cands, list):
        return [], ['没有 candidates 列表']
    n = len(traj['stages'])
    for i, c in enumerate(cands):
        if not isinstance(c, dict):
            continue
        t = str(c.get('type', '')).strip().upper()
        if t not in ref20.TYPES:
            log.append(f'第{i}项类型不合法：{c.get("type")}')
            continue
        refs = as_list(c.get('refs'))
        info = ref_info(refs[0], form, traj, idx) if refs else None
        loc = [int(m.group()) for x in as_list(c.get('location')) for m in [re.search(r'\d+', str(x))] if m and 1 <= int(m.group()) <= n]
        if info and info[1]:
            row, how = info[1], 'ref'
        elif loc:
            row, how = loc[0], 'location'
            log.append(f'第{i}项（{t}）第一个编号无效或缺失（{refs[:1]}），改用 location')
        else:
            log.append(f'第{i}项（{t}）没有有效编号和行号')
            continue
        cmp_ = [int(m.group()) for x in as_list(c.get('compare_rows')) for m in [re.search(r'\d+', str(x))] if m and 1 <= int(m.group()) <= n]
        out.append({'type': t, 'row': row, 'row_from': how, 'location': [row] + [x for x in loc if x != row], 'compare_rows': cmp_,
                    'needs': as_list(c.get('needs')), 'refs': refs, 'why': str(c.get('why', ''))})
    return out, log


# ------------------------------------------------------------------ step 2

def check(typ, conds, form, traj, idx):
    """-> (answers {cid: answer}, verdict, anchor_row or None, log)"""
    conds = conds if isinstance(conds, dict) else {}
    ans, log, anchor = {}, [], None
    for cid, kinds, need, is_anchor in CHECKS[typ]:
        c = conds.get(cid) if isinstance(conds.get(cid), dict) else {}
        a = c.get('answer') if c.get('answer') in ANSWERS else '证据不足'
        refs = as_list(c.get('refs'))
        infos = [ref_info(r, form, traj, idx) for r in refs]
        if kinds and a == '满足':
            ok = [x for x in infos if x and x[0] in kinds]
            if len(ok) < need:
                a = '证据不足'
                log.append(f'{typ} {cid} 需要 {need} 个 {"/".join(sorted(kinds))} 编号，有效 {len(ok)} 个，降为证据不足')
        if is_anchor:
            first = next((x for x in infos if x and x[0] in (kinds or {'T', 'Q', 'R'}) and x[1]), None)
            anchor = first[1] if first else None
        ans[cid] = a
    vals = list(ans.values())
    verdict = '成立' if all(v == '满足' for v in vals) else ('不成立' if '不满足' in vals else '证据不足')
    return ans, verdict, anchor, log


def s2_events(result, cand, form, traj, idx):
    """one candidate -> list of events (main and optional alt)"""
    ev = []
    for which, typ, conds in (('main', cand['type'], (result or {}).get('conditions')),
                              ('alt', str(((result or {}).get('alt') or {}).get('type', '')).strip().upper(), ((result or {}).get('alt') or {}).get('conditions'))):
        if which == 'alt' and typ not in CHECKS:
            continue
        ans, verdict, anchor, log = check(typ, conds, form, traj, idx)
        row = anchor or cand['row']
        if anchor is None:
            log.append(f'{typ} 定位条件没有有效编号，沿用候选行 {cand["row"]}')
        ev.append({'cid': cand['cid'], 'which': which, 'type': typ, 'verdict': verdict, 'row': row, 'answers': ans, 'log': log,
                   'provenance': cand['provenance'], 'cand_row': cand['row']})
    return ev


def cand_lines(cands):
    L = ['', '## 待核对的候选', '']
    for c in cands:
        L.append(f"- {c['cid']}｜类型 {c['type']}｜可疑位置 第{c['row']}行" + (f"｜对照 第{'、'.join(map(str, c['compare_rows']))}行" if c['compare_rows'] else '') +
                 (f"｜涉及需求 {'、'.join(map(str, c['needs']))}" if c['needs'] else '') + f"｜上一步的怀疑理由：{'；另一条理由：'.join(c['whys'])}")
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == 'render-raw-ids':
        inputs, needs_dir, tids, out = sys.argv[2], sys.argv[3], sys.argv[4].split(','), sys.argv[5]
        os.makedirs(out, exist_ok=True)
        for tid in tids:
            traj, needs = ref20.ctx(inputs, needs_dir, tid)
            open(os.path.join(out, tid + '.md'), 'w', encoding='utf-8', newline='\n').write(render_raw_ids(tid, traj, needs))
        print('raw-ids', len(tids))
    elif cmd == 's1-jobs':
        rdir, cdir, tids, out = sys.argv[2], sys.argv[3], sys.argv[4].split(','), sys.argv[5]
        os.makedirs(out, exist_ok=True)
        for arm, d in (('s1-raw', rdir), ('s1-chain', cdir)):
            P = prompt(arm)
            for tid in tids:
                md = open(os.path.join(d, tid + '.md'), encoding='utf-8').read()
                json.dump({'messages': ref20.messages(P, md), 'meta': {'tid': tid, 'arm': arm, 'enable_thinking': True, 'n_rows': n_rows_of(md)}},
                          open(os.path.join(out, f'{tid}__{arm}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('s1 jobs', len(os.listdir(out)))
    elif cmd == 's1-collect':
        jdir, rdir, inputs, needs_dir, out = sys.argv[2:7]
        res = {}
        for f in sorted(os.listdir(jdir)):
            if not f.endswith('.json'):
                continue
            meta = json.load(open(os.path.join(jdir, f), encoding='utf-8'))['meta']
            traj, _ = ref20.ctx(inputs, needs_dir, meta['tid'])
            p = os.path.join(rdir, f)
            parsed = json.load(open(p, encoding='utf-8')).get('parsed') if os.path.exists(p) else None
            cands, log = s1_clean(parsed, 'raw' if meta['arm'] == 's1-raw' else 'chain', traj, ledger5.index(traj))
            if parsed is None:
                log.append('没有结果文件或解析失败')
            res[f[:-5]] = {'tid': meta['tid'], 'arm': meta['arm'], 'run': meta['arm'], 'candidates': cands, 'log': log,
                           'segments': (parsed or {}).get('segments') if isinstance(parsed, dict) else None}
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({k: len(v['candidates']) for k, v in res.items()}, ensure_ascii=False))
    elif cmd == 'union':
        s1, out = sys.argv[2:4]
        S = json.load(open(s1, encoding='utf-8'))
        U = {}
        for k, v in sorted(S.items()):
            src = 'raw' if v['arm'] == 's1-raw' else 'chain'
            for c in v['candidates']:
                if c['type'] not in VERIFY_TYPES:
                    continue
                d = U.setdefault(v['tid'], {})
                key = f"{c['type']}@{c['row']}"
                e = d.setdefault(key, {'type': c['type'], 'row': c['row'], 'compare_rows': [], 'needs': [], 'whys': [], 'provenance': []})
                if src not in e['provenance']:
                    e['provenance'].append(src)
                    if len(e['whys']) < 2 and c['why']:
                        e['whys'].append(c['why'][:300])
                e['compare_rows'] = sorted(set(e['compare_rows']) | set(c['compare_rows']))
                e['needs'] = sorted(set(map(str, e['needs'])) | set(map(str, c['needs'])))
        out_u = {}
        for tid, d in sorted(U.items()):
            lst = sorted(d.values(), key=lambda e: (e['row'], e['type']))
            for i, e in enumerate(lst, 1):
                e['cid'] = f'c{i}'
            out_u[tid] = lst
        json.dump(out_u, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({t: len(v) for t, v in out_u.items()}, ensure_ascii=False))
    elif cmd == 's2-jobs':
        uj, rdir, cdir, out = sys.argv[2:6]
        U = json.load(open(uj, encoding='utf-8'))
        os.makedirs(out, exist_ok=True)
        for arm, d in (('s2-raw', rdir), ('s2-chain', cdir)):
            P = prompt(arm)
            for tid, cands in sorted(U.items()):
                md = open(os.path.join(d, tid + '.md'), encoding='utf-8').read()
                for part in range(0, len(cands), CHUNK):
                    chunk = cands[part:part + CHUNK]
                    view = [{k: c[k] for k in ('cid', 'type', 'row', 'compare_rows', 'needs', 'whys')} for c in chunk]
                    msgs = [{'role': 'system', 'content': P}, {'role': 'user', 'content': md + '\n' + cand_lines(view) + '\n\n请逐个核对，按要求输出 JSON。'}]
                    json.dump({'messages': msgs, 'meta': {'tid': tid, 'arm': arm, 'enable_thinking': True, 'cids': [c['cid'] for c in chunk]}},
                              open(os.path.join(out, f'{tid}__{arm}__p{part // CHUNK + 1}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('s2 jobs', len(os.listdir(out)))
    elif cmd == 's2-collect':
        jdir, rdir, inputs, needs_dir, uj, out = sys.argv[2:8]
        U = json.load(open(uj, encoding='utf-8'))
        res = {}
        for f in sorted(os.listdir(jdir)):
            if not f.endswith('.json'):
                continue
            meta = json.load(open(os.path.join(jdir, f), encoding='utf-8'))['meta']
            tid, arm = meta['tid'], meta['arm']
            traj, _ = ref20.ctx(inputs, needs_dir, tid)
            idx = ledger5.index(traj)
            p = os.path.join(rdir, f)
            parsed = json.load(open(p, encoding='utf-8')).get('parsed') if os.path.exists(p) else None
            results = {str(r.get('cid')): r for r in ((parsed or {}).get('results') or []) if isinstance(r, dict)} if isinstance(parsed, dict) else {}
            rec = res.setdefault(f'{tid}__{arm}', {'tid': tid, 'arm': arm, 'events': [], 'log': []})
            if parsed is None:
                rec['log'].append(f'{f} 没有结果文件或解析失败')
            byc = {c['cid']: c for c in U[tid]}
            for cid in meta['cids']:
                if cid not in results:
                    rec['log'].append(f'{cid} 没有核对结果，记为证据不足')
                rec['events'] += s2_events(results.get(cid), byc[cid], 'raw' if arm == 's2-raw' else 'chain', traj, idx)
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({k: sum(e['verdict'] == '成立' for e in v['events']) for k, v in res.items()}, ensure_ascii=False))
    else:
        raise SystemExit('unknown command')
