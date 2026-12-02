# -*- coding: utf-8 -*-
"""Candidate-discovery test on 20 manual reference chains (stage 1 only: where might a mechanism be).

The reference chains (markdown, one section per trajectory, v4.3 four-column table) are aligned with the raw
trajectories by trajectory id and call number. The program fills everything that comes from the log:
question, frozen needs, actual queries, the record of returned documents (counts, new ids + titles, old ids + first
call) and the termination record. The human columns (why / target / what came back / how it was read), the human
ending note and the clue list are kept verbatim. The check-back section (raw quotes) is never shown to the Judge.

CLI:
  python ref20.py check    <ref_md> <inputs_nogold> <needs_dir> <out_dir>
        -> out_dir/ALIGN.json (parsed + aligned), out_dir/CHECKS.json/.md (program fidelity checks, for Claude only)
  python ref20.py render   <ref_md> <inputs_nogold> <needs_dir> <out_dir>
        -> out_dir/<tid>.md (the chain exactly as the Judge sees it)
  python ref20.py jobs     <rendered_dir> <tids> <arms> <modes> <out_jobs>
        arms: read (reading-style discovery, main) and/or scan (per-type scan, control)
        modes: think and/or nothink (one run each; meta.enable_thinking is true / false)
        -> out_jobs/<tid>__<arm>__<mode>.json  {"messages": [...], "meta": {...}}
  python ref20.py collect  <jobs_dir> <results_dir> <out_json>
        -> {"<tid>__<arm>__<mode>": {"tid", "arm", "run": "<arm>-<mode>", "candidates": [...], "log": [...]}}
"""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr42

TYPES = ('N1', 'N2', 'N3', 'D1', 'D2', 'D3', 'D4', 'O', 'T')


ARMS = {'read': 'PROMPT_REF20_READ.md', 'scan': 'PROMPT_REF20_SCAN.md'}
MODES = {'think': True, 'nothink': False}          # one run per mode; meta.enable_thinking tells the client which


def load_prompt(arm):
    return open(os.path.join(HERE, ARMS[arm]), encoding='utf-8').read().strip()


# ------------------------------------------------------------------ parse the reference markdown

def parse_ref(text):
    out = {}
    for sec in re.split(r'\n## (?=new20c_\d+)', '\n' + text)[1:]:
        tid = sec.split('\n', 1)[0].strip()
        body = sec.split('\n', 1)[1]
        rows = []
        for line in body.split('\n'):
            if not line.startswith('|'):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) < 5 or not re.fullmatch(r'\d+', cells[0]):
                continue
            if len(cells) > 5:                       # a stray '|' inside a cell: keep it in the last cell
                cells = cells[:4] + [' | '.join(cells[4:])]
            k, why, qt, got, read = cells
            q, _, target = qt.partition(' → ')
            m = re.match(r'〔([^〕]*)〕\s*', got)
            rows.append({'k': int(k), 'why': why, 'query_written': q.strip(), 'target': target.strip(),
                         'count_written': m.group(1) if m else '', 'got': got[m.end():] if m else got, 'read': read})
        end = re.search(r'\*\*结局\*\*[：:]\s*(.*)', body)
        leads_m = re.search(r'\*\*线索与目标\*\*\s*\n(.*?)(?=\n<details>|\n---|\Z)', body, re.S)
        leads = [l[2:].strip() for l in (leads_m.group(1).split('\n') if leads_m else []) if l.startswith('- ')]
        back = re.search(r'<details>(.*?)</details>', body, re.S)
        quotes = re.findall(r'^- (T\d+)[^：:]*[：:]\s*“(.*?)”\s*$', back.group(1), re.M) if back else []
        out[tid] = {'rows': rows, 'ending': end.group(1).strip() if end else '', 'leads': leads, 'quotes': quotes}
    return out


# ------------------------------------------------------------------ program-filled parts

def first_seen(traj):
    seen = {}
    for st in traj['stages']:
        for d in st['docs']:
            seen.setdefault(d['id'], st['n'])
    return seen


def returned_record(traj, st, seen):
    new, old, opened = [], [], []
    for d in st['docs']:
        if '@' in d['id']:
            base = d['id'].split('@')[0]
            opened.append((d['id'], seen.get(base)))
        elif seen.get(d['id']) == st['n'] and d['id'] not in [x[0] for x in new]:
            new.append((d['id'], d.get('title', '')))
        elif seen.get(d['id']) != st['n']:
            old.append((d['id'], seen.get(d['id'])))
    head = narr42.feedback(traj, st)
    parts = [head]
    if new:
        parts.append('新文档：' + '；'.join(f'{i}《{(t or "").strip()[:80]}》' for i, t in new))
    if old:
        parts.append('旧文档：' + '；'.join(f'{i}（首见第{c}次）' for i, c in old))
    if opened:
        parts.append('打开的片段：' + '；'.join(f'{i}（原文档首见第{c}次）' if c else f'{i}' for i, c in opened))
    return '。'.join(parts)


def queries_of(st):
    qs = st.get('queries') or [st['query']]
    return ' ⫶ '.join(q for q in qs if q)


def termination(traj):
    fin = traj['final']
    if fin['submitted']:
        return '正式交卷：' + re.sub(r'\s+', ' ', fin['text'])[:200]
    return '未有效交卷（日志）'


def ctx(inputs, needs_dir, tid):
    traj = sc.parse_traj(open(os.path.join(inputs, tid + '.md'), encoding='utf-8').read())
    needs = json.load(open(os.path.join(needs_dir, tid + '.json'), encoding='utf-8'))['parsed']
    return traj, needs


# ------------------------------------------------------------------ program fidelity checks (for Claude, never for the Judge)

def norm(s):
    s = unicodedata.normalize('NFKC', s or '').lower()
    s = re.sub(r'[*_`"“”‘’\'\\]', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def check_one(tid, ref, traj):
    issues = []
    stages = traj['stages']
    ks = [r['k'] for r in ref['rows']]
    if ks != list(range(1, len(stages) + 1)):
        issues.append({'kind': 'rows', 'msg': f'行号 {ks}，日志调用 1..{len(stages)}'})
    seen = first_seen(traj)
    think = {st['n']: st.get('after') or '' for st in stages}
    think[0] = stages[0].get('pre') or '' if stages else ''
    for r in ref['rows']:
        if r['k'] > len(stages):
            continue
        st = stages[r['k'] - 1]
        wq = [norm(x) for x in r['query_written'].split('⫶')]
        aq = [norm(x) for x in (st.get('queries') or [st['query']])]
        if wq != aq:
            issues.append({'kind': 'query', 'row': r['k'], 'msg': f'写的查询与日志不同：{r["query_written"][:120]} || {queries_of(st)[:120]}'})
        ids_here = {d['id'].split('@')[0] for d in st['docs']}
        for m in re.finditer(r'(?:wiki25:|browsecomp_plus:)?(\d{3,8})(?:@\d+)?', r['got']):
            full = m.group(0).split('@')[0]
            cand = [i for i in seen if i == full or i.endswith(':' + m.group(1))]
            if not cand:
                continue
            i = cand[0]
            if seen[i] > r['k']:
                issues.append({'kind': 'doc_future', 'row': r['k'], 'msg': f'{i} 第 {seen[i]} 次才首次返回'})
            elif i not in ids_here and not re.search(r'旧|历史|再次|此前|之前', r['got'][max(0, m.start() - 12):m.start()]):
                issues.append({'kind': 'doc_not_here', 'row': r['k'], 'msg': f'{i} 不在本次返回（首见第 {seen[i]} 次）'})
            elif seen[i] < r['k'] and not re.search(r'旧|历史|再次|仍|又', r['got'][max(0, m.start() - 40):m.end() + 40]):
                issues.append({'kind': 'doc_old_as_new', 'row': r['k'], 'msg': f'{i} 第 {seen[i]} 次已返回，本行未标旧'})
    for seg, q in ref['quotes']:
        j = int(seg[1:])
        if q and norm(q[:60]) not in norm(think.get(j, '')):
            issues.append({'kind': 'quote', 'msg': f'{seg} 引文找不到：{q[:80]}'})
    sub_written = ref['ending'].startswith('正式交卷')
    if sub_written != bool(traj['final']['submitted']):
        issues.append({'kind': 'ending', 'msg': f'结局写法与日志不符：{ref["ending"][:60]}'})
    return issues


# ------------------------------------------------------------------ render for the Judge

def render(tid, ref, traj, needs):
    seen = first_seen(traj)
    L = [f'# {tid}', '', f"题目（程序）：{traj['question']}", '', '信息需求（冻结，程序）：', n3.needs_text(needs), '',
         '阅读口径：第 k 行 = 调用前思考 T(k−1) 的计划 + 第 k 次实际查询 + 第 k 次返回 + 返回后的思考 Tk。'
         '标「程序」的内容由程序从日志填写；其余是整理者依据原文写的记录。', '',
         '| 行 | 为什么准备这样搜（T(k−1)） | 实际查询（程序）→ 在追什么（整理者） | 返回记录（程序） | 搜索得到了什么（整理者） | 怎样理解这次返回（Tk） |',
         '|---|---|---|---|---|---|']
    byk = {r['k']: r for r in ref['rows']}
    for st in traj['stages']:
        r = byk.get(st['n'], {'why': '（缺）', 'target': '（缺）', 'got': '（缺）', 'read': '（缺）'})
        cell = lambda s: (s or '').replace('|', '／').replace('\n', ' ')
        L.append(f"| {st['n']} | {cell(r['why'])} | {cell(queries_of(st))} → {cell(r['target'])} | {cell(returned_record(traj, st, seen))} | "
                 f"{cell(r['got'])} | {cell(r['read'])} |")
    L += ['', f'**结局（日志，程序）**：{termination(traj)}', '', f"**结局（整理者）**：{ref['ending']}", '']
    if ref['leads']:
        L += ['**线索与目标（整理者）**', ''] + [f'- {x}' for x in ref['leads']] + ['']
    return '\n'.join(L)


def messages(prompt, chain_md):
    return [{'role': 'system', 'content': prompt},
            {'role': 'user', 'content': chain_md + '\n\n请通读整条记录，按要求输出 JSON。'}]


def clean(parsed, n_rows):
    log, out = [], []
    cands = (parsed or {}).get('candidates') if isinstance(parsed, dict) else None
    if not isinstance(cands, list):
        return [], ['没有 candidates 列表']
    for i, c in enumerate(cands):
        if not isinstance(c, dict):
            log.append(f'第{i}项不是对象')
            continue
        t = str(c.get('type', '')).strip().upper()
        if t not in TYPES:
            log.append(f'第{i}项类型不合法：{c.get("type")}')
            continue
        def rows(v):
            v = v if isinstance(v, list) else [v]
            got = []
            for x in v:
                m = re.search(r'\d+', str(x))
                if m and 1 <= int(m.group()) <= n_rows:
                    got.append(int(m.group()))
            return got
        loc = rows(c.get('location'))
        if not loc:
            log.append(f'第{i}项（{t}）没有有效行号：{c.get("location")}')
            continue
        out.append({'anomaly': str(c.get('anomaly', '')), 'type': t, 'row': loc[0], 'location': loc, 'compare_rows': rows(c.get('compare_rows') or []),
                    'needs': c.get('needs') if isinstance(c.get('needs'), list) else [c.get('needs')], 'why': str(c.get('why', ''))})
    return out, log


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd in ('check', 'render'):
        ref_md, inputs, needs_dir, out = sys.argv[2:6]
        os.makedirs(out, exist_ok=True)
        refs = parse_ref(open(ref_md, encoding='utf-8').read())
        allc, align = {}, {}
        for tid in sorted(refs):
            traj, needs = ctx(inputs, needs_dir, tid)
            if cmd == 'check':
                allc[tid] = check_one(tid, refs[tid], traj)
                align[tid] = refs[tid]
            else:
                open(os.path.join(out, tid + '.md'), 'w', encoding='utf-8', newline='\n').write(render(tid, refs[tid], traj, needs))
        if cmd == 'check':
            json.dump(align, open(os.path.join(out, 'ALIGN.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            json.dump(allc, open(os.path.join(out, 'CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            L = ['# 参考链程序核查（只给 Claude）', '']
            for tid, iss in allc.items():
                L.append(f'## {tid}：{len(iss)} 项')
                L += [f"- [{x['kind']}] " + (f"第{x['row']}行 " if 'row' in x else '') + x['msg'] for x in iss]
            open(os.path.join(out, 'CHECKS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
            print(json.dumps({t: len(v) for t, v in allc.items()}, ensure_ascii=False))
        else:
            print('rendered', len(refs))
    elif cmd == 'jobs':
        rdir, tids, arms, runs, out = sys.argv[2], sys.argv[3].split(','), sys.argv[4].split(','), sys.argv[5].split(','), sys.argv[6]
        bad = [r for r in runs if r not in MODES]
        if bad:
            raise SystemExit(f'unknown mode {bad}; use think and/or nothink')
        os.makedirs(out, exist_ok=True)
        for arm in arms:
            P = load_prompt(arm)
            for tid in tids:
                md = open(os.path.join(rdir, tid + '.md'), encoding='utf-8').read()
                n_rows = sum(1 for l in md.split('\n') if re.match(r'\| \d+ \|', l))
                for run in runs:
                    json.dump({'messages': messages(P, md), 'meta': {'tid': tid, 'arm': arm, 'run': run, 'enable_thinking': MODES[run], 'n_rows': n_rows}},
                              open(os.path.join(out, f'{tid}__{arm}__{run}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    elif cmd == 'collect':
        jdir, rdir, out = sys.argv[2:5]
        res = {}
        for f in sorted(os.listdir(jdir)):
            if not f.endswith('.json'):
                continue
            meta = json.load(open(os.path.join(jdir, f), encoding='utf-8'))['meta']
            p = os.path.join(rdir, f)
            parsed = json.load(open(p, encoding='utf-8')).get('parsed') if os.path.exists(p) else None
            cands, log = clean(parsed, meta['n_rows'])
            if parsed is None:
                log.append('没有结果文件或解析失败')
            res[f[:-5]] = {'tid': meta['tid'], 'arm': meta['arm'], 'run': f"{meta['arm']}-{meta['run']}", 'candidates': cands, 'log': log}
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({k: len(v['candidates']) for k, v in res.items()}, ensure_ascii=False))
    else:
        raise SystemExit('unknown command')
