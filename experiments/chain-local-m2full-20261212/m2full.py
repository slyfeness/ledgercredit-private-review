"""M2 full-trajectory four-column chain (user prompt 2026-12-12).

One call per trajectory: system = PROMPT_M2FULL_SYSTEM.md verbatim; user = question + frozen needs + the
whole trajectory in true order (T0, then Qk / Ok / Tk for every call, then the ending).

Subcommands
  plan   <input_dir> <needs_dir> <out.json>                         rendered sizes, no model call
  jobs   <input_dir> <needs_dir> <passes> <JOBS.jsonl>              frozen requests
  check  <input_dir> <needs_dir> <JOBS.jsonl> <raw_dir> <out_dir>   structural checks + chains for review
The checks only count structure (rows, stage order, document references by arrival time, evaluative words);
they say nothing about quality.
"""
import hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr44 as N

CASES = tuple(f'new20c_{i:02d}' for i in range(1, 21))
SALT = 'ledger-m2full-20261212-{pass_}-{tid}'
USER_TEMPLATE = """## 原始问题

{question}

## 冻结的信息需求清单

{needs_text}

## 完整解题轨迹

共 {n_calls} 次搜索调用，按真实发生顺序排列。T0 是第 1 次调用前的思考；之后每次调用依次列出：第 k 次实际查询 Qk、第 k 次实际送达的返回 Ok、第 k 次返回后的思考 Tk。

{trajectory_text}

按照系统提示词完成任务。
"""
EVAL_WORDS = ('正确', '错误', '误读', '误把', '误以为', '无必要', '不必要', '明知', '忽略', '遗漏', '漏掉', '漏看',
              '有效', '无效', '浪费', '重复劳动', '徒劳', '合理', '不合理')


def load_system():
    with open(os.path.join(HERE, 'PROMPT_M2FULL_SYSTEM.md'), encoding='utf-8') as f:
        return f.read().strip() + '\n'


def load_traj(input_dir, tid):
    with open(os.path.join(input_dir, f'{tid}.md'), encoding='utf-8') as f:
        return sc.parse_traj(f.read())


def load_needs(needs_dir, tid):
    with open(os.path.join(needs_dir, f'{tid}.json'), encoding='utf-8') as f:
        return json.load(f)


def end_note(traj):
    n = len(traj['stages'])
    if traj['final']['submitted']:
        return '第 %d 次返回后的思考之后正式作答，作答内容：\n%s' % (n, traj['final']['text'] or '（空）')
    if N.unit_of(traj, n):
        return '第 %d 次返回后的思考之后，既没有再调用工具，也没有正式作答（末尾生成未完成）' % n
    return '第 %d 次返回之后没有新的模型生成，也没有正式作答' % n


def render_trajectory(traj):
    n = len(traj['stages'])
    status = N.doc_status(traj)
    seg = N.segments(traj)
    L = ['### T0：第 1 次调用前的思考', seg['T0'].strip() or '（空）', '']
    for k in range(1, n + 1):
        st = traj['stages'][k - 1]
        L.append(f'### 第 {k} 次调用')
        L.append(f'#### Q{k}：第 {k} 次实际查询')
        qs = st['queries']
        for i, q in enumerate(qs, 1):
            L.append(f"实际查询{'' if len(qs) == 1 else ' ' + str(i)}：{q}")
        if len(qs) > 1:
            L.append('（这几个查询并行发出，原始日志把它们的返回合在一起，没有标明每篇文档来自哪个查询）')
        L.append(f'#### O{k}：第 {k} 次实际送达的返回')
        if not st['docs']:
            L.append('（无返回）')
        for d in st['docs']:
            s, f = status[(k, d['id'])]
            if s == 'new':
                L += [f"文档 {d['id']} {d['title']}（新文档）", d['text']]
            elif s == 'opened_old':
                L += [f"文档 {d['id']} {d['title']}（第{f}次调用返回过的文档，本次显示的片段）", d['text']]
            else:
                L.append(f"文档 {d['id']} {d['title']}（第{d['first_step']}次调用已返回，内容略）")
        L.append(f'#### T{k}：第 {k} 次返回后的思考')
        L.append(seg[f'T{k}'].strip() or '（空）')
        L.append('')
    L.append('### 结束')
    L.append(end_note(traj))
    return '\n'.join(L).rstrip() + '\n'


def messages(system, traj, needs):
    user = USER_TEMPLATE.format(question=traj['question'], needs_text=N.needs_text(needs),
                                n_calls=len(traj['stages']), trajectory_text=render_trajectory(traj))
    return [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]


def plan(input_dir, needs_dir, out):
    system = load_system()
    rows = []
    for tid in CASES:
        traj, needs = load_traj(input_dir, tid), load_needs(needs_dir, tid)
        m = messages(system, traj, needs)
        rows.append(dict(tid=tid, calls=len(traj['stages']), submitted=traj['final']['submitted'],
                         system_chars=len(m[0]['content']), user_chars=len(m[1]['content'])))
    res = dict(system_chars=len(system), system_sha256=hashlib.sha256(system.encode()).hexdigest(),
               trajectories=rows, total_calls=sum(r['calls'] for r in rows))
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


def make_jobs(input_dir, needs_dir, passes, out):
    system = load_system()
    specs = []
    for ps in passes:
        for tid in CASES:
            traj, needs = load_traj(input_dir, tid), load_needs(needs_dir, tid)
            m = messages(system, traj, needs)
            specs.append(dict(config='M2FULL', **{'pass': ps}, tid=tid, job_id=tid,
                              rows=list(range(1, len(traj['stages']) + 1)),
                              salt=SALT.format(pass_=ps, tid=tid), user_chars=len(m[1]['content']), messages=m))
    with open(out, 'w', encoding='utf-8') as f:
        for s in specs:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')
    return specs


# ------------------------------------------------------------------ structural checks

ROW_RE = re.compile(r'^\s*\|(.*)\|\s*$')
STAGE_CELL = re.compile(r'^\s*(?:\*\*)?\s*(?:Stage|S|第)?\s*(\d+)\s*(?:次|行)?\s*(?:\*\*)?\s*$', re.I)
STAGE_REF = re.compile(r'(?<![A-Za-z0-9])(?:S|Stage\s*)(\d+)(?![0-9])|第\s*(\d+)\s*(?:次调用|次搜索|步|行)')


def split_cells(line):
    m = ROW_RE.match(line)
    if not m:
        return None
    return [c.strip() for c in re.split(r'(?<!\\)\|', m.group(1))]


def parse_table(content):
    rows, header_seen, after_table = [], False, []
    lines = content.splitlines()
    last_row_line = -1
    for i, line in enumerate(lines):
        cells = split_cells(line)
        if cells is None:
            continue
        if not header_seen and cells and 'Stage' in cells[0]:
            header_seen = True
            last_row_line = i
            continue
        if all(re.fullmatch(r':?-{2,}:?', c or '-') for c in cells):
            last_row_line = i
            continue
        if header_seen:
            m = STAGE_CELL.match(cells[0])
            rows.append(dict(stage=int(m.group(1)) if m else None, first_cell=cells[0][:40],
                             n_cells=len(cells), cells=cells[1:]))
            last_row_line = i
    tail = '\n'.join(lines[last_row_line + 1:]) if last_row_line >= 0 else ''
    return header_seen, rows, tail


def doc_core(did):
    """numeric core of a document id: 'wiki25:8177115@0' -> '8177115', 'browsecomp_plus:6203' -> '6203'."""
    return re.sub(r'@\d+$', '', did).split(':')[-1]


def doc_arrivals(traj):
    """first arrival per numeric core; cores shared by two different ids in one trajectory are dropped (ambiguous)."""
    first, owners = {}, {}
    for st in traj['stages']:
        for d in st['docs']:
            c = doc_core(d['id'])
            owners.setdefault(c, set()).add(re.sub(r'@\d+$', '', d['id']))
            first.setdefault(c, st['n'])
    for c, o in owners.items():
        if len(o) > 1:
            first.pop(c, None)
    per_stage = {st['n']: {doc_core(d['id']) for d in st['docs']} for st in traj['stages']}
    return first, per_stage


def check_one(traj, content):
    n = len(traj['stages'])
    header, rows, tail = parse_table(content or '')
    first, per_stage = doc_arrivals(traj)
    ids = sorted(first, key=len, reverse=True)
    stages = [r['stage'] for r in rows]
    res = dict(calls=n, header_found=header, table_rows=len(rows),
               rows_bad_cell_count=sum(1 for r in rows if r['n_cells'] != 5),
               rows_unnumbered=sum(1 for r in stages if r is None),
               missing_stages=[k for k in range(1, n + 1) if k not in stages],
               duplicate_stages=sorted({k for k in stages if k is not None and stages.count(k) > 1}),
               extra_stages=sorted({k for k in stages if k is not None and not 1 <= k <= n}),
               in_order=[k for k in stages if k is not None] == sorted(k for k in stages if k is not None),
               output_chars=len(content or ''), tail_chars=len(tail))
    col_chars = [0, 0, 0, 0]
    future_doc, col3_doc_here, col3_doc_earlier, unknown_ids = [], 0, 0, 0
    later_stage_refs = []
    eval_hits = {w: 0 for w in EVAL_WORDS}
    for r in rows:
        k = r['stage']
        for c in range(4):
            cell = r['cells'][c] if c < len(r['cells']) else ''
            col_chars[c] += len(cell)
            for w in EVAL_WORDS:
                eval_hits[w] += cell.count(w)
            if k is None:
                continue
            for did in re.findall(r'(?<![0-9])(\d{3,9})(?![0-9])', cell):
                if did not in first:
                    if c == 2:
                        unknown_ids += 1
                    continue
                if first[did] > k:
                    future_doc.append(dict(stage=k, column=c + 1, doc=did, first_arrival=first[did]))
                elif c == 2:
                    if did in per_stage.get(k, ()):
                        col3_doc_here += 1
                    else:
                        col3_doc_earlier += 1
            for m in STAGE_REF.finditer(cell):
                ref = int(m.group(1) or m.group(2))
                if ref > k and ref <= n + 1:
                    later_stage_refs.append(dict(stage=k, column=c + 1, ref=ref))
    res.update(column_chars=col_chars, future_doc_refs=future_doc, later_stage_refs=later_stage_refs,
               col3_doc_refs_this_call=col3_doc_here, col3_doc_refs_earlier_call=col3_doc_earlier,
               col3_unknown_numbers=unknown_ids,
               eval_word_hits={w: v for w, v in eval_hits.items() if v},
               docs_new_in_trajectory=len(first),
               docs_cited_anywhere=len({d for d in first if re.search(r'(?<![0-9])%s(?![0-9])' % d, content or '')}),
               tail_mentions_final=bool(re.search(r'正式作答|Final|终止|未完成', tail)))
    res['structure_ok'] = (header and not res['missing_stages'] and not res['duplicate_stages']
                           and not res['extra_stages'] and res['in_order'] and res['rows_bad_cell_count'] == 0)
    return res


def check(input_dir, needs_dir, jobs_path, raw_dir, out_dir):
    specs = [json.loads(l) for l in open(jobs_path, encoding='utf-8')]
    report = {}
    for s in specs:
        traj = load_traj(input_dir, s['tid'])
        path = os.path.join(raw_dir, s['pass'], s['tid'] + '.json')
        if not os.path.exists(path):
            report[f"{s['pass']}/{s['tid']}"] = dict(missing_raw=True)
            continue
        with open(path, encoding='utf-8') as f:
            raw = json.load(f)
        content = raw.get('content') if raw.get('valid') else None
        r = check_one(traj, content)
        r.update(valid=raw.get('valid'), finish_reason=raw.get('finish_reason'), retries=raw.get('retries'),
                 input_tokens=raw.get('input_tokens'), usage=raw.get('usage'))
        report[f"{s['pass']}/{s['tid']}"] = r
        d = os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', s['pass'])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, s['tid'] + '.md'), 'w', encoding='utf-8') as f:
            f.write(f"<!-- {s['pass']} {s['tid']} valid={raw.get('valid')} finish={raw.get('finish_reason')} -->\n")
            f.write(content if content is not None else '（本次调用无有效输出）\n')
    vals = [v for v in report.values() if not v.get('missing_raw')]
    summary = dict(calls=len(report), valid=sum(1 for v in vals if v['valid']),
                   structure_ok=sum(1 for v in vals if v.get('structure_ok')),
                   with_future_doc_refs=sum(1 for v in vals if v.get('future_doc_refs')),
                   future_doc_refs_total=sum(len(v.get('future_doc_refs', [])) for v in vals),
                   later_stage_refs_total=sum(len(v.get('later_stage_refs', [])) for v in vals),
                   eval_word_hits_total=sum(sum(v.get('eval_word_hits', {}).values()) for v in vals),
                   missing_raw=sum(1 for v in report.values() if v.get('missing_raw')))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'M2FULL_CHECKS.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(summary=summary, per_call=report,
                       semantics='仅结构计数：行数/顺序/文档编号按到达时间/结论词出现次数；不代表质量。'
                                 'future_doc_refs＝第 k 行引用了第 k 次调用之后才首次送达的文档编号（时间越界候选，需人工看）；'
                                 'later_stage_refs＝第 k 行提到更晚的 Stage（候选，可能合法）；'
                                 'eval_word_hits＝结论词出现次数（可能来自原文引用）。'), f, ensure_ascii=False, indent=1)
    return summary


def main(argv):
    cmd = argv[1]
    if cmd == 'plan':
        print(json.dumps(plan(argv[2], argv[3], argv[4]), ensure_ascii=False)[:2000])
    elif cmd == 'jobs':
        specs = make_jobs(argv[2], argv[3], argv[4].split(','), argv[5])
        print(len(specs), 'jobs')
    elif cmd == 'check':
        print(json.dumps(check(*argv[2:7]), ensure_ascii=False))
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
