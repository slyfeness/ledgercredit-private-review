# -*- coding: utf-8 -*-
"""REF20D: verification with mechanism-specific evidence packets vs verification on the whole raw trajectory.

  step 1   s1-raw (PROMPT_B_RAW.md = REF20B arm R, raw trajectory without ids; rows from the candidates' location) -> union (ref20c.py union)
  arm full    one call per trajectory chunk: whole raw trajectory + candidate list, PROMPT_C_S2_RAW.md (as REF20C)
  arm packet  point  : one call per trajectory chunk, PROMPT_D_POINT.md: for each candidate, ids of the sentences the
                       mechanism needs (fields per type, no prose)
              packets: the program checks every id (exists, right kind, right position) and builds one packet per
                       candidate: question + needs, the pointed sentences in original text (or "未能定位"),
                       type-specific program material, and an index of the whole trajectory. Nothing is paraphrased.
              verify : one call per trajectory chunk, PROMPT_D_VERIFY.md, packets only
  both arms answer the same conditions; verdict and row come from ref20c.check (same rules as REF20C).

CLI:
  python ref20d.py s1-jobs     <rawid_dir> <tids> <out_jobs>
  python ref20d.py full-jobs   <union_json> <rawid_dir> <out_jobs>
  python ref20d.py point-jobs  <union_json> <rawid_dir> <out_jobs>
  python ref20d.py packets     <union_json> <point_jobs> <point_results> <inputs> <needs_dir> <out_dir>
  python ref20d.py packet-jobs <union_json> <packets_dir> <out_jobs>
  python ref20d.py collect     <jobs_dir> <results_dir> <inputs> <needs_dir> <union_json> <packets_dir_or_-> <out_json>
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ref20, ref20c, ledger5
import narr3 as n3

CHUNK = 10
SEG_CAP = 40
WORD = re.compile(r"[a-z0-9']+")


def prompt(f):
    return open(os.path.join(HERE, f), encoding='utf-8').read().strip()


def rows_in_traj(traj):
    return len(traj['stages'])


# ------------------------------------------------------------------ id helpers

def info(r, traj, idx):
    return ref20c.ref_info(r, 'raw', traj, idx)


def text_of(r, traj, idx):
    r = str(r).strip().strip('[]')
    m = re.fullmatch(r'Q(\d+)(?:\.(\d+))?', r)
    if m:
        st = traj['stages'][int(m.group(1)) - 1]
        qs = st.get('queries') or [st['query']]
        return qs[int(m.group(2)) - 1] if m.group(2) else ' ⫶ '.join(qs)
    return idx['ids'][r][0] if r in idx['ids'] else ''


def seg_of(r, traj, idx):
    r = str(r).strip().strip('[]')
    return idx['ids'][r][2]['seg'] if r in idx['ids'] and idx['ids'][r][1] == 'T' else None


def call_of(r, traj, idx):
    r = str(r).strip().strip('[]')
    if r in idx['ids'] and idx['ids'][r][1] == 'R':
        return idx['ids'][r][2]['call']
    m = re.fullmatch(r'Q(\d+)(?:\.\d+)?', r)
    return int(m.group(1)) if m else None


def lst(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


# ------------------------------------------------------------------ point validation

def at_row(seg, k):
    return seg == k or (k == 1 and seg == 0)


def validate(typ, k, fields, traj, idx):
    """-> (clean {field: [ids] or value}, problems [str])"""
    f = fields if isinstance(fields, dict) else {}
    n = rows_in_traj(traj)
    clean, bad = {}, []

    def ids(name, ok):
        good = []
        for r in lst(f.get(name)):
            r = str(r).strip().strip('[]')
            inf = info(r, traj, idx)
            if inf is None:
                bad.append(f'{name}：{r} 不存在')
            elif not ok(r, inf):
                bad.append(f'{name}：{r} 种类或位置不对')
            else:
                good.append(r)
        clean[name] = good
        return good

    T = lambda r, i: i[0] == 'T'
    R = lambda r, i: i[0] == 'R'
    Q = lambda r, i: i[0] == 'Q'
    if typ == 'N1':
        ids('confirm', lambda r, i: (T(r, i) and seg_of(r, traj, idx) < k) or (R(r, i) and i[1] < k))
        ids('new_need', lambda r, i: (T(r, i) and seg_of(r, traj, idx) < k) or (R(r, i) and i[1] < k))
    elif typ == 'N2':
        cur = ids('current', lambda r, i: T(r, i) and at_row(seg_of(r, traj, idx), k))
        lim = min([seg_of(c, traj, idx) for c in cur] or [k])
        ids('previous', lambda r, i: T(r, i) and seg_of(r, traj, idx) < lim)
        ids('added', lambda r, i: T(r, i) and at_row(seg_of(r, traj, idx), k))
    elif typ == 'N3':
        run = {}
        for row, need in (f.get('run') or {}).items() if isinstance(f.get('run'), dict) else []:
            m = re.search(r'\d+', str(row))
            if m and 1 <= int(m.group()) <= k:
                run[int(m.group())] = str(need)
            else:
                bad.append(f'run：行 {row} 不合理')
        clean['run'] = dict(sorted(run.items()))
        rows = set(run) | {k}
        ids('useful_new', lambda r, i: R(r, i) and i[1] in rows)
        ids('new_use', lambda r, i: T(r, i) and min(rows) - 1 <= seg_of(r, traj, idx) <= k)
        a = f.get('acted_row')
        clean['acted_row'] = int(a) if isinstance(a, (int, float)) or (isinstance(a, str) and a.isdigit()) else None
        if clean['acted_row'] is not None and not 1 <= clean['acted_row'] <= n:
            bad.append(f'acted_row：{a} 超出范围')
            clean['acted_row'] = None
    elif typ == 'D1':
        ids('material', lambda r, i: R(r, i) and i[1] <= k)
        ids('claim', lambda r, i: T(r, i) and at_row(seg_of(r, traj, idx), k))
        ids('judgment', lambda r, i: (T(r, i) and seg_of(r, traj, idx) >= k) or (Q(r, i) and i[1] > k))
    elif typ == 'D2':
        ctr = ids('counter', R)
        c0 = min([call_of(c, traj, idx) for c in ctr] or [k])
        ids('belief', lambda r, i: T(r, i) and seg_of(r, traj, idx) < c0)
        ids('later', lambda r, i: (T(r, i) and seg_of(r, traj, idx) >= c0) or (Q(r, i) and i[1] > c0))
    elif typ == 'D3':
        ids('final_plan', lambda r, i: T(r, i) and at_row(seg_of(r, traj, idx), k))
        ids('revision', lambda r, i: T(r, i) and at_row(seg_of(r, traj, idx), k))
    elif typ == 'D4':
        ad = ids('adopt', lambda r, i: T(r, i) and seg_of(r, traj, idx) <= k)
        s0 = min([seg_of(a, traj, idx) for a in ad] or [0])
        ids('screen', lambda r, i: T(r, i) and seg_of(r, traj, idx) >= s0)
        clean['terms'] = [str(t)[:40] for t in lst(f.get('terms')) if str(t).strip()][:3]
    elif typ == 'O':
        ids('clue', lambda r, i: R(r, i) and i[1] == k)
        clean['need'] = str(f.get('need') or '')[:3]
        ids('need_status', lambda r, i: (T(r, i) and seg_of(r, traj, idx) <= k) or (R(r, i) and i[1] <= k))
        clean['terms'] = [str(t)[:60] for t in lst(f.get('terms')) if str(t).strip()][:3]
    return clean, bad


# ------------------------------------------------------------------ packet pieces

def seg_lines(j, idx, must=(), cap=SEG_CAP, mark_last=0):
    sents = idx['T'].get(j, [])
    must = {int(m.split('.')[1]) for m in must if m.startswith(f'T{j}.')}
    if not sents:
        return ['（无）']
    keep = set(range(1, len(sents) + 1)) if len(sents) <= cap else set(range(1, cap // 2 + 1)) | set(range(len(sents) - cap // 2 + 1, len(sents) + 1)) | must
    out, gap = [], 0
    for i, s in enumerate(sents, 1):
        if i in keep:
            if gap:
                out.append(f'……（省略 {gap} 句）')
                gap = 0
            tag = '（调用前最后几句）' if mark_last and i > len(sents) - mark_last else ''
            out.append(f'[T{j}.{i}]{tag} {s}')
        else:
            gap += 1
    if gap:
        out.append(f'……（省略 {gap} 句）')
    return out


def doc_lines(call, doc_id, idx):
    for di, d in enumerate(idx['R'].get(call, []), 1):
        if d['doc'] == doc_id:
            return [f'R{call}.{di} {d["doc"]}《{d["title"]}》'] + [f'[R{call}.{di}.{i}] {s}' for i, s in enumerate(d['sents'], 1)]
    return []


def doc_of(r, idx):
    r = str(r).strip('[]')
    return idx['ids'][r][2]['doc'] if r in idx['ids'] and idx['ids'][r][1] == 'R' else None


def row_brief(traj, k):
    st = traj['stages'][k - 1]
    seen = ref20.first_seen(traj)
    new = [f"{(d.get('title') or '').strip()[:50]}" for d in st['docs'] if seen.get(d['id']) == k and '@' not in d['id']]
    return f"第{k}行 [Q{k}] {ref20.queries_of(st)}｜{ref20.narr42.feedback(traj, st)}" + (f"｜新文档：{'；'.join(new[:6])}" if new else '')


def index_lines(traj, idx):
    L = ['## 全轨迹索引（程序）']
    for st in traj['stages']:
        k = st['n']
        first = idx['T'].get(k, [''])[0] if idx['T'].get(k) else '（无思考）'
        L.append(row_brief(traj, k) + f"｜T{k} 第一句：{first[:120]}")
    return L


def terms_from(text):
    t = set(re.findall(r'"([^"]{3,60})"', text or ''))
    t |= set(re.findall(r'\b(?:[A-Z][\w\'’\-]+(?:\s+(?:of|de|la|von|van|der|di)?\s*[A-Z][\w\'’\-]+)*)\b', text or ''))
    t |= set(re.findall(r'\b\d{3,}\b', text or ''))
    stop = {'The', 'This', 'That', 'In', 'He', 'She', 'It', 'His', 'Her', 'They', 'A', 'An', 'On', 'At', 'As', 'For', 'From', 'By', 'With'}
    return [x for x in sorted(t, key=len, reverse=True) if x not in stop and len(x) >= 3][:6]


def mentions(term, traj, idx, after):
    rows = []
    low = term.lower()
    for st in traj['stages']:
        k = st['n']
        if k <= after:
            continue
        inq = low in ref20.queries_of(st).lower()
        int_ = any(low in s.lower() for s in idx['T'].get(k, []))
        if inq or int_:
            rows.append(f'第{k}行' + ('（查询）' if inq else '') + ('（思考）' if int_ else ''))
    t_after = any(low in s.lower() for s in idx['T'].get(after, []))
    return rows, t_after


def build_packet(cand, point, traj, needs, idx):
    typ, k0 = cand['type'], cand['row']
    p = point if isinstance(point, dict) else {}
    n = rows_in_traj(traj)
    k = k0
    fix = p.get('row')
    if isinstance(fix, (int, float)) or (isinstance(fix, str) and str(fix).isdigit()):
        if 1 <= int(fix) <= n:
            k = int(fix)
    fields, bad = validate(typ, k, p.get('fields'), traj, idx)
    L = [f"# 候选 {cand['cid']}｜类型 {typ}｜可疑位置 第{k}行" + (f"（上一步写的是第{k0}行，定位时改为第{k}行）" if k != k0 else ''),
         f"上一步的怀疑理由：{'；另一条理由：'.join(cand['whys'])}", '', f"题目（程序）：{traj['question']}", '信息需求（冻结，程序）：', n3.needs_text(needs), '',
         '## 定位结果（上一步指出、程序检查后贴原文）']
    for name, val in fields.items():
        if isinstance(val, list) and (not val or isinstance(val[0], str)) and name not in ('terms',):
            if val:
                L.append(f'- {name}：')
                L += [f'  [{r}] {text_of(r, traj, idx)}' for r in val]
            else:
                L.append(f'- {name}：未能定位' if any(b.startswith(name + '：') for b in bad) else f'- {name}：无')
        else:
            L.append(f'- {name}：{json.dumps(val, ensure_ascii=False)}')
    if bad:
        L.append('- 程序检查未通过：' + '；'.join(bad))
    L += ['', '## 对照内容（程序）']
    must = [r for v in fields.values() if isinstance(v, list) for r in v if isinstance(r, str)]
    if typ == 'N1':
        j = min([seg_of(r, traj, idx) if seg_of(r, traj, idx) is not None else call_of(r, traj, idx) for r in fields['confirm']] or [max(k - 3, 1)])
        L += [row_brief(traj, r) for r in range(max(j, 1), k + 1)]
        L += ['', f'### T{k - 1}（调用前的思考）'] + seg_lines(k - 1, idx, must) + ['', f'### T{k}'] + seg_lines(k, idx, must)
    elif typ == 'N2':
        L += [f'### T{k}（当前思考）'] + seg_lines(k if k > 1 or idx['T'].get(1) else 0, idx, must)
        prev = sorted({seg_of(r, traj, idx) for r in fields['previous']})
        cur = set(WORD.findall(' '.join(idx['T'].get(k, [])).lower()))
        sim = sorted(((len(cur & set(WORD.findall(' '.join(idx['T'].get(j, [])).lower()))) / (len(cur | set(WORD.findall(' '.join(idx['T'].get(j, [])).lower()))) or 1), j)
                      for j in range(0, k) if j not in prev), reverse=True)[:2]
        for j in prev:
            L += ['', f'### T{j}（定位指出的之前思考）'] + seg_lines(j, idx, must)
        for s, j in sim:
            L += ['', f'### T{j}（程序按用词找出的较相近的之前思考，仅供参考，词语重合 {s:.0%}）'] + seg_lines(j, idx, must, cap=16)
        lo = min(prev or [k - 1])
        L += ['', '### 中间的查询和新文档'] + [row_brief(traj, r) for r in range(lo + 1, k + 1)]
    elif typ == 'N3':
        rows = sorted(set(fields.get('run', {})) | {k} | set(cand.get('compare_rows') or []))
        rows = [r for r in rows if 1 <= r <= n]
        L += ['### 相关行的查询和返回'] + [row_brief(traj, r) for r in rows]
        if k < n:
            L.append(f'（下一次调用）{row_brief(traj, k + 1)}')
        for r in rows:
            L += ['', f'### T{r}'] + seg_lines(r, idx, must)
    elif typ == 'D1':
        for d in sorted({doc_of(r, idx) for r in fields['material']} - {None}):
            c = next(call_of(r, traj, idx) for r in fields['material'] if doc_of(r, idx) == d)
            L += [f'### 被引用的材料（全文）'] + doc_lines(c, d, idx) + ['']
        L += [f'### T{k}'] + seg_lines(k, idx, must)
        terms = terms_from(' '.join(text_of(r, traj, idx) for r in fields['claim']))
        hits = [f'[{sid}] {s[:200]}' for sid, (s, kind, meta) in idx['ids'].items() if kind == 'R' and meta['call'] <= k and any(t.lower() in s.lower() for t in terms)][:12]
        L += ['', f'### 当时可见的返回里含说法关键词（{"、".join(terms) or "无"}）的句子'] + (hits or ['（无）'])
    elif typ == 'D2':
        for d in sorted({doc_of(r, idx) for r in fields['counter']} - {None}):
            c = next(call_of(r, traj, idx) for r in fields['counter'] if doc_of(r, idx) == d)
            L += ['### 反证材料（全文）'] + doc_lines(c, d, idx) + ['', f'### T{c}（反证返回后的思考）'] + seg_lines(c, idx, must)
        terms = terms_from(' '.join(text_of(r, traj, idx) for r in fields['belief']))
        c0 = min([call_of(r, traj, idx) for r in fields['counter']] or [k])
        later = [f'[{sid}] {s[:200]}' for sid, (s, kind, meta) in idx['ids'].items() if kind == 'T' and meta['seg'] > c0 and any(t.lower() in s.lower() for t in terms)][:12]
        L += ['', f'### 之后的思考里含原判断关键词（{"、".join(terms) or "无"}）的句子'] + (later or ['（无）'])
    elif typ == 'D3':
        L += [f'### T{k}（作出决定的思考，标出了调用前最后几句）'] + seg_lines(k, idx, must, mark_last=3)
        if k < n:
            st = traj['stages'][k]
            qs = st.get('queries') or [st['query']]
            L += ['', '### 第 {} 次实际查询（程序）'.format(k + 1)] + ([f'[Q{k + 1}] {qs[0]}'] if len(qs) == 1 else [f'[Q{k + 1}.{j}] {q}' for j, q in enumerate(qs, 1)])
        L += ['', f'（参考）{row_brief(traj, k)}']
    elif typ == 'D4':
        terms = fields.get('terms') or []
        L += ['### 题目原话见上方题目和冻结需求']
        for t in terms:
            qrows = [row_brief(traj, st['n']) for st in traj['stages'] if t.lower() in ref20.queries_of(st).lower()]
            L += ['', f'### 实际查询里含"{t}"的行'] + (qrows or ['（无）'])
        s0 = min([seg_of(r, traj, idx) for r in fields['adopt']] or [k])
        L += ['', f'### T{s0}（采用这个理解的思考）'] + seg_lines(s0, idx, must)
        if k != s0:
            L += ['', f'### T{k}'] + seg_lines(k, idx, must)
    elif typ == 'O':
        for d in sorted({doc_of(r, idx) for r in fields['clue']} - {None}):
            L += ['### 线索所在的材料（全文）'] + doc_lines(k, d, idx) + ['']
        terms = list(dict.fromkeys((fields.get('terms') or []) + terms_from(' '.join(text_of(r, traj, idx) for r in fields['clue']))))[:6]
        L.append('### 线索关键词在之后出现在哪里（程序按字面查找）')
        for t in terms:
            rows, same = mentions(t, traj, idx, k)
            L.append(f'- "{t}"：本行思考 T{k} ' + ('提到' if same else '没有提到') + '；之后：' + ('、'.join(rows) if rows else '没有再出现'))
        L += ['', f'### T{k}'] + seg_lines(k, idx, must)
    L += [''] + index_lines(traj, idx)
    return '\n'.join(L), {'cid': cand['cid'], 'type': typ, 'row': k, 'cand_row': k0, 'fields': fields, 'problems': bad}


# ------------------------------------------------------------------ CLI

def job_chunks(cands):
    for part in range(0, len(cands), CHUNK):
        yield part // CHUNK + 1, cands[part:part + CHUNK]


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == 's1-jobs':
        rdir, tids, out = sys.argv[2], sys.argv[3].split(','), sys.argv[4]
        os.makedirs(out, exist_ok=True)
        P = prompt('PROMPT_B_RAW.md')          # REF20B arm R (best step 1 so far), on the raw trajectory rendered by ref20b.py render-raw
        for tid in tids:
            md = open(os.path.join(rdir, tid + '.md'), encoding='utf-8').read()
            json.dump({'messages': ref20.messages(P, md), 'meta': {'tid': tid, 'arm': 's1-raw', 'enable_thinking': True, 'n_rows': ref20c.n_rows_of(md)}},
                      open(os.path.join(out, f'{tid}__s1-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('s1 jobs', len(os.listdir(out)))
    elif cmd in ('full-jobs', 'point-jobs'):
        uj, rdir, out = sys.argv[2:5]
        U = json.load(open(uj, encoding='utf-8'))
        os.makedirs(out, exist_ok=True)
        arm = 'full' if cmd == 'full-jobs' else 'point'
        P = prompt('PROMPT_C_S2_RAW.md' if arm == 'full' else 'PROMPT_D_POINT.md')
        tail = '\n\n请逐个核对，按要求输出 JSON。' if arm == 'full' else '\n\n请逐个定位，按要求输出 JSON。'
        for tid, cands in sorted(U.items()):
            md = open(os.path.join(rdir, tid + '.md'), encoding='utf-8').read()
            for part, chunk in job_chunks(cands):
                view = [{k: c[k] for k in ('cid', 'type', 'row', 'compare_rows', 'needs', 'whys')} for c in chunk]
                json.dump({'messages': [{'role': 'system', 'content': P}, {'role': 'user', 'content': md + '\n' + ref20c.cand_lines(view) + tail}],
                           'meta': {'tid': tid, 'arm': arm, 'enable_thinking': True, 'cids': [c['cid'] for c in chunk]}},
                          open(os.path.join(out, f'{tid}__{arm}__p{part}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(arm, 'jobs', len(os.listdir(out)))
    elif cmd == 'packets':
        uj, pjobs, pres, inputs, needs_dir, out = sys.argv[2:8]
        U = json.load(open(uj, encoding='utf-8'))
        os.makedirs(out, exist_ok=True)
        points = {}
        for f in os.listdir(pjobs):
            if not f.endswith('.json'):
                continue
            meta = json.load(open(os.path.join(pjobs, f), encoding='utf-8'))['meta']
            p = os.path.join(pres, f)
            parsed = json.load(open(p, encoding='utf-8')).get('parsed') if os.path.exists(p) else None
            got = {str(x.get('cid')): x for x in ((parsed or {}).get('points') or []) if isinstance(x, dict)} if isinstance(parsed, dict) else {}
            for cid in meta['cids']:
                points[(meta['tid'], cid)] = got.get(cid)
        summary = {}
        for tid, cands in sorted(U.items()):
            traj, needs = ref20.ctx(inputs, needs_dir, tid)
            idx = ledger5.index(traj)
            for c in cands:
                md, meta = build_packet(c, points.get((tid, c['cid'])), traj, needs, idx)
                meta['point_missing'] = points.get((tid, c['cid'])) is None
                open(os.path.join(out, f"{tid}__{c['cid']}.md"), 'w', encoding='utf-8', newline='\n').write(md)
                json.dump(meta, open(os.path.join(out, f"{tid}__{c['cid']}.json"), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                summary[f"{tid}__{c['cid']}"] = {'problems': len(meta['problems']), 'point_missing': meta['point_missing'], 'row_changed': meta['row'] != meta['cand_row']}
        json.dump(summary, open(os.path.join(out, 'PACKETS_SUMMARY.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('packets', len(summary), 'with problems', sum(v['problems'] > 0 for v in summary.values()), 'point missing', sum(v['point_missing'] for v in summary.values()))
    elif cmd == 'packet-jobs':
        uj, pdir, out = sys.argv[2:5]
        U = json.load(open(uj, encoding='utf-8'))
        os.makedirs(out, exist_ok=True)
        P = prompt('PROMPT_D_VERIFY.md')
        for tid, cands in sorted(U.items()):
            for part, chunk in job_chunks(cands):
                body = '\n\n---\n\n'.join(open(os.path.join(pdir, f"{tid}__{c['cid']}.md"), encoding='utf-8').read() for c in chunk)
                json.dump({'messages': [{'role': 'system', 'content': P}, {'role': 'user', 'content': body + '\n\n请逐个核对，按要求输出 JSON。'}],
                           'meta': {'tid': tid, 'arm': 'packet', 'enable_thinking': True, 'cids': [c['cid'] for c in chunk]}},
                          open(os.path.join(out, f'{tid}__packet__p{part}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('packet jobs', len(os.listdir(out)))
    elif cmd == 'collect':
        jdir, rdir, inputs, needs_dir, uj, pdir, out = sys.argv[2:9]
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
            byc = {c['cid']: dict(c) for c in U[tid]}
            for cid in meta['cids']:
                c = byc[cid]
                if arm == 'packet' and pdir != '-':
                    pm = json.load(open(os.path.join(pdir, f'{tid}__{cid}.json'), encoding='utf-8'))
                    c['row'] = pm['row']
                if cid not in results:
                    rec['log'].append(f'{cid} 没有核对结果，记为证据不足')
                rec['events'] += ref20c.s2_events(results.get(cid), c, 'raw', traj, idx)
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({k: sum(e['verdict'] == '成立' for e in v['events']) for k, v in res.items()}, ensure_ascii=False))
    else:
        raise SystemExit('unknown command')
