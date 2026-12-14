"""M2 independent-fragment chain (user prompt "M2 Judge Prompt（独立片段提取版）", 2026-12-12).

Every column of every Stage is one Judge call, and the calls do not depend on each other:
  system = section 0 (shared rules) + that column's section, verbatim from PROMPT_M2IND_USER.md
  user   = question + frozen needs + the one raw fragment the column reads (no ledger, no other column, no future)
    col1  T(k-1)  (T0 for k = 1)            the thought before call k
    col2  the actual tool calls of call k    (the raw query is also kept by the program)
    col3  the returns delivered by call k
    col4  T(k); for the last Stage the final generation (thought + formal answer) or the unfinished tail
A column with nothing to read is not sent; the program records it (e.g. "无后续处理机会").
Section 5 (time attribution + ledger) is carried out by this program after all calls: col3 -> evidence
records, col4 -> cognition records, append-only, grouped by need, records without a need kept.

Subcommands
  plan   <input_dir> <needs_dir> <out.json>                            counts, no model call
  jobs   <input_dir> <needs_dir> <passes> <JOBS.jsonl>                 every request, frozen
  check  <input_dir> <needs_dir> <JOBS.jsonl> <raw_dir> <out_dir>      chains + ledgers from RAW, structural checks
"""
import hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr44 as N

CASES = tuple(f'new20c_{i:02d}' for i in range(1, 21))
PROMPT_FILE = os.path.join(HERE, 'PROMPT_M2IND_USER.md')
TITLE = 'M2 Judge Prompt（独立片段提取版）'
SALT = 'ledger-m2ind-20261212-{pass_}-{tid}-S{k:02d}-c{c}'
HEADS = {0: '0. 公共指令（四列共享）', 1: '1. 第一列：为什么准备这样搜', 2: '2. 第二列：实际搜了什么 → 在追什么',
         3: '3. 第三列：搜索得到了什么', 4: '4. 第四列：怎样理解这次返回', 5: '5. 时间归属与账本记录约定'}
COL_NAMES = {1: '第一列：为什么准备这样搜', 2: '第二列：实际搜了什么 → 在追什么',
             3: '第三列：搜索得到了什么', 4: '第四列：怎样理解这次返回'}
EVAL_WORDS = ('正确', '错误', '误读', '误把', '误以为', '无必要', '不必要', '明知', '忽略', '遗漏', '漏掉', '漏看',
              '有效', '无效', '浪费', '重复劳动', '徒劳', '合理', '不合理')

# ------------------------------------------------------------------ prompt

def load_sections(path=PROMPT_FILE):
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    assert lines[0].strip() == TITLE
    idx = {}
    for c, h in HEADS.items():
        hits = [i for i, l in enumerate(lines) if l.strip() == h]
        assert len(hits) == 1, (h, hits)
        idx[c] = hits[0]
    order = sorted(idx, key=idx.get)
    assert order == [0, 1, 2, 3, 4, 5]
    sec = {}
    for j, c in enumerate(order):
        end = idx[order[j + 1]] if j + 1 < len(order) else len(lines)
        sec[c] = '\n'.join(lines[idx[c]:end]).strip()
    return sec


def load_systems(path=PROMPT_FILE):
    sec = load_sections(path)
    return {c: sec[0] + '\n\n' + sec[c] + '\n' for c in (1, 2, 3, 4)}


def load_traj(input_dir, tid):
    with open(os.path.join(input_dir, f'{tid}.md'), encoding='utf-8') as f:
        return sc.parse_traj(f.read())


def load_needs(needs_dir, tid):
    with open(os.path.join(needs_dir, f'{tid}.json'), encoding='utf-8') as f:
        return json.load(f)

# ------------------------------------------------------------------ fragments + messages

HEAD = '## 原始问题\n\n{question}\n\n## 冻结的信息需求清单\n\n{needs}\n\n## 当前任务对应的原始片段\n\n位置：{where}\n\n{text}\n\n'
ASK = {1: '请完成第一列：为什么准备这样搜。\n', 2: '请完成第二列：实际搜了什么 → 在追什么。\n',
       3: '请完成第三列：搜索得到了什么。\n', 4: '请完成第四列：怎样理解这次返回。\n'}


def render_docs(traj, k):
    status = N.doc_status(traj)
    st = traj['stages'][k - 1]
    if not st['docs']:
        return '（无返回）', 0, 0
    L, nn = [], 0
    for d in st['docs']:
        s, f = status[(k, d['id'])]
        if s == 'new':
            nn += 1
            L += [f"### 文档 {d['id']} {d['title']}", d['text'], '']
        elif s == 'opened_old':
            L += [f"### 文档 {d['id']} {d['title']}（本次显示的片段）", d['text'], '']
        else:
            L += [f"### 文档 {d['id']} {d['title']}（旧文档引用：本次返回只有这一行，正文没有再次显示）", '']
    return '\n'.join(L).rstrip(), len(st['docs']), nn


def last_kind(traj):
    u = N.unit_of(traj, len(traj['stages']))
    return 'final' if u == 'F' else ('tail' if u else 'none')


def fragment(traj, c, k):
    """(text or None, info). info['where'] = position given to the Judge / used as the record's real position;
    text None = nothing to read, info['note'] is what the program records instead."""
    seg, n = N.segments(traj), len(traj['stages'])
    if c == 1:
        t = seg[f'T{k - 1}'].strip()
        where = ('第 1 个 Stage：第 1 次搜索调用之前的思考（T0）' if k == 1 else
                 f'第 {k} 个 Stage：第 {k} 次搜索调用之前的思考（T{k - 1}，即第 {k - 1} 次返回后的思考）')
        return (t or None), dict(where=where, note='调用前没有思考文字（程序记录，未调用 Judge）')
    if c == 2:
        qs = traj['stages'][k - 1]['queries']
        L = [f'工具调用 {i}：{q}' for i, q in enumerate(qs, 1)]
        if len(qs) > 1:
            L.append(f'（这 {len(qs)} 个工具调用在同一次生成中并行发出）')
        return ('\n'.join(L) if qs else None), dict(
            where=f'第 {k} 个 Stage：第 {k} 次搜索调用中实际发出的工具调用（共 {len(qs)} 个）',
            note='本次调用没有记录到查询（程序记录，未调用 Judge）')
    if c == 3:
        text, nd, nn = render_docs(traj, k)
        return text, dict(where=f'第 {k} 个 Stage：第 {k} 次搜索调用实际送达的工具返回（共 {nd} 篇文档）', nd=nd, nn=nn)
    t = seg[f'T{k}'].strip()
    if k < n:
        return (t or None), dict(
            where=f'第 {k} 个 Stage：第 {k} 次返回后的下一次真实思考（T{k}）。这次生成在思考之后发出了第 {k + 1} 次调用。',
            pos=f'T{k}（第 {k} 次返回后的思考，属于发出第 {k + 1} 次调用的那次生成）',
            note=f'第 {k} 次返回后的生成没有思考文字，直接发出第 {k + 1} 次调用：无后续处理机会（程序记录，未调用 Judge）')
    kind = last_kind(traj)
    if kind == 'final':
        ans = traj['final']['text'].strip() or '（空）'
        return f"### 思考\n\n{t or '（空）'}\n\n### 正式作答\n\n{ans}", dict(
            where=f'第 {k} 个 Stage：第 {k} 次返回后的下一次真实生成。这次生成在思考之后正式作答，下面分别给出思考和正式作答。',
            pos=f'T{k}＋正式作答（第 {k} 次返回后的最终生成）')
    if kind == 'tail':
        return t, dict(where=f'第 {k} 个 Stage：第 {k} 次返回后的下一次真实思考（T{k}）。这是末尾未完成的生成：'
                             '之后既没有再调用工具，也没有正式作答。',
                       pos=f'T{k}（第 {k} 次返回后的末尾未完成生成）')
    return None, dict(where='', pos=f'第 {k} 次返回之后',
                      note=f'第 {k} 次返回之后没有新的模型生成：无后续处理机会（程序记录，未调用 Judge）')


def make_spec(systems, traj, needs, pass_, c, k):
    text, x = fragment(traj, c, k)
    tid = traj['id']
    base = dict(config='M2IND', **{'pass': pass_}, tid=tid, job_id=f'{tid}/S{k:02d}_c{c}', rows=[k], column=c,
                stage_n=k, salt=SALT.format(pass_=pass_, tid=tid, k=k, c=c))
    if text is None:
        return dict(base, skip=True, note=x['note'])
    user = HEAD.format(question=traj['question'], needs=N.needs_text(needs), where=x['where'], text=text) + ASK[c]
    return dict(base, skip=False, messages=[{'role': 'system', 'content': systems[c]}, {'role': 'user', 'content': user}])


def all_specs(input_dir, needs_dir, passes):
    systems = load_systems()
    out = []
    for ps in passes:
        for tid in CASES:
            traj, needs = load_traj(input_dir, tid), load_needs(needs_dir, tid)
            for k in range(1, len(traj['stages']) + 1):
                for c in (1, 2, 3, 4):
                    out.append(make_spec(systems, traj, needs, ps, c, k))
    return out


def messages_sha(messages):
    return hashlib.sha256(json.dumps(messages, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()

# ------------------------------------------------------------------ output parsing + ledger (section 5)

EV_FIELDS = ('文档编号', '涉及对象', '可明确关联的原题需求', '材料实际表达的具体事实', '对应原文片段')
CG_FIELDS = ('涉及对象', '可明确关联的原题需求', '实际理解与判断', '认知性质', 'Agent实际表达的依据', '对应思考原话',
             '当前仍认为未知的信息')
UNKNOWN_FIELD = '当前仍认为未知的信息'
NEED_FIELD = '可明确关联的原题需求'
BREAK_LINE = re.compile(r'^\s*(#{1,6}\s.*|[-*_=]{3,}|\*\*[^*：:]{0,40}\*\*\s*[:：]?\s*)$')


def _field_re(names):
    alt = '|'.join(r'\s*'.join(map(re.escape, n.replace(' ', ''))) for n in sorted(names, key=len, reverse=True))
    return re.compile(r'^[\s>*\-•·]*(?:\d+[.、)]\s*)?(?:\*\*)?\s*(%s)\s*(?:[（(][^）)]*[）)])?\s*(?:\*\*)?\s*[:：]'
                      r'\s*(?:\*\*)?\s*(.*?)\s*$' % alt)


EV_RE, CG_RE = _field_re(EV_FIELDS), _field_re(CG_FIELDS)


def parse_blocks(content, kind):
    """kind 'ev' (col3) or 'cg' (col4). Returns (blocks, unknown_text). A block is {field: value}."""
    rx, start = (EV_RE, '文档编号') if kind == 'ev' else (CG_RE, '涉及对象')
    blocks, cur, key, unknown = [], None, None, None
    for line in (content or '').splitlines():
        m = rx.match(line)
        if m:
            name = re.sub(r'\s+', '', m.group(1))
            val = m.group(2).strip().rstrip('*').strip()
            if kind == 'cg' and name == UNKNOWN_FIELD:
                unknown, key, cur = [val] if val else [], UNKNOWN_FIELD, None
                continue
            if cur is None or name == start or name in cur:
                cur = {}
                blocks.append(cur)
            cur[name] = val
            key = name
            continue
        if BREAK_LINE.match(line):
            key = None
            continue
        if not line.strip() or key is None:
            continue
        if key == UNKNOWN_FIELD and unknown is not None:
            unknown.append(line.strip())
        elif cur is not None:
            cur[key] = (cur[key] + '\n' + line.strip()).strip()
    return blocks, ('\n'.join(unknown).strip() if unknown is not None else None)


def need_tags(text, ids):
    found = [i for i in re.findall(r'(?<![A-Za-z0-9])([A-Z]\d+)(?![0-9])', text or '') if i in ids]
    return list(dict.fromkeys(found)) or ['未明确']


class Ledger:
    def __init__(self, needs):
        self.needs = needs.get('needs') or []
        self.ids = [n['id'] for n in self.needs]
        self.evidence, self.cognition, self.unknowns, self.no_info = [], [], [], []

    def add_evidence(self, k, content):
        if content is None:
            return
        blocks, _ = parse_blocks(content, 'ev')
        if not blocks and len(content.strip()) <= 300:   # e.g. "没有提取到相关材料"
            self.no_info.append(dict(stage=k, text=content.strip()))
            return
        if not blocks:
            self.evidence.append(dict(id=f'E{k}.0', stage=k, pos=f'第 {k} 次调用送达的返回', needs=['未明确'],
                                      parsed=False, raw=content.strip()))
            return
        for i, b in enumerate(blocks, 1):
            self.evidence.append(dict(id=f'E{k}.{i}', stage=k, pos=f'第 {k} 次调用送达的返回',
                                      needs=need_tags(b.get(NEED_FIELD), self.ids), parsed=True, fields=b))

    def add_cognition(self, k, content, pos):
        if content is None:
            return
        blocks, unknown = parse_blocks(content, 'cg')
        if not blocks and not unknown:
            self.cognition.append(dict(id=f'K{k}.0', stage=k, pos=pos, needs=['未明确'], parsed=False, raw=content.strip()))
            return
        for i, b in enumerate(blocks, 1):
            self.cognition.append(dict(id=f'K{k}.{i}', stage=k, pos=pos, needs=need_tags(b.get(NEED_FIELD), self.ids),
                                       parsed=True, fields=b))
        if unknown:
            self.unknowns.append(dict(stage=k, pos=pos, text=unknown))

    @staticmethod
    def _line(e, kind):
        if not e['parsed']:
            return f"- [{e['id']}｜{e['pos']}｜未能按字段拆分，原样保存] " + e['raw'].replace('\n', ' / ')
        f = e['fields']
        if kind == 'ev':
            head = f"- [{e['id']}｜{e['pos']}｜文档 {f.get('文档编号', '未标明')}]"
            keys = ['涉及对象', '材料实际表达的具体事实', '对应原文片段']
        else:
            head = f"- [{e['id']}｜{e['pos']}]"
            keys = ['涉及对象', '实际理解与判断', '认知性质', 'Agent实际表达的依据', '对应思考原话']
        return head + ' ' + '；'.join(f"{k}：{f[k]}".replace('\n', ' / ') for k in keys if f.get(k))

    def _grouped(self, entries, kind):
        if not entries:
            return '（暂无记录）'
        groups = [(n['id'], n['text']) for n in self.needs] + [('未明确', None)]
        L, printed = [], {}
        for gid, gtext in groups:
            rows = [e for e in entries if gid in e['needs']]
            if not rows:
                continue
            L.append(f'#### {gid}：{gtext}' if gtext else '#### 暂时无法关联到具体需求')
            for e in rows:
                if e['id'] in printed:
                    L.append(f"- [{e['id']}] 同一条记录，全文见 {printed[e['id']]}")
                else:
                    printed[e['id']] = gid if gtext else '暂时无法关联到具体需求'
                    L.append(self._line(e, kind))
        return '\n'.join(L)

    def render(self):
        L = ['### 客观材料记录（第三列）', self._grouped(self.evidence, 'ev')]
        if self.no_info:
            L += ['#### 未提取到相关材料的返回'] + [f"- 第 {x['stage']} 次调用送达的返回：{x['text']}".replace('\n', ' / ')
                                              for x in self.no_info]
        L += ['', '### 实际认知记录（第四列）', self._grouped(self.cognition, 'cg')]
        if self.unknowns:
            L += ['', '#### 各次返回后自述仍未知的信息'] + [f"- {u['pos']}：{u['text']}".replace('\n', ' / ')
                                                     for u in self.unknowns]
        return '\n'.join(L)

    def to_json(self):
        return dict(evidence=self.evidence, cognition=self.cognition, unknowns=self.unknowns, no_info=self.no_info)

# ------------------------------------------------------------------ plan / jobs

def plan(input_dir, needs_dir, out):
    systems = load_systems()
    rows = []
    for tid in CASES:
        specs = [s for s in all_specs(input_dir, needs_dir, ['pass1']) if s['tid'] == tid]
        sent = [s for s in specs if not s['skip']]
        rows.append(dict(tid=tid, calls=len(specs) // 4, judge_calls=len(sent),
                         skipped=[s['job_id'] for s in specs if s['skip']],
                         user_chars_max=max(len(s['messages'][1]['content']) for s in sent)))
    res = dict(system_chars={c: len(s) for c, s in systems.items()},
               system_sha256={c: hashlib.sha256(s.encode()).hexdigest() for c, s in systems.items()},
               prompt_sha256=hashlib.sha256(open(PROMPT_FILE, 'rb').read()).hexdigest(),
               trajectories=rows, judge_calls_per_pass=sum(r['judge_calls'] for r in rows))
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


def make_jobs(input_dir, needs_dir, passes, out):
    specs = all_specs(input_dir, needs_dir, passes)
    with open(out, 'w', encoding='utf-8') as f:
        for s in specs:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')
    return specs

# ------------------------------------------------------------------ chains + checks

def _quotes(value):
    qs = re.findall(r'[“"「『]([^”"」』]{8,})[”"」』]', value or '')
    return qs or ([value] if value and len(value) >= 8 else [])


def _words(text):
    return {w.casefold() for w in re.findall(r'[A-Za-z][A-Za-z0-9\'\-]{3,}|\d{4,}', text or '')}


def load_results(specs, raw_dir):
    """{job_id: result}; skipped specs give a program note, missing RAW gives valid=False / missing=True."""
    res = {}
    for s in specs:
        if s['skip']:
            res[s['job_id']] = dict(skip=True, note=s['note'], valid=None, content=None)
            continue
        p = os.path.join(raw_dir, s['pass'], s['job_id'] + '.json')
        if not os.path.exists(p):
            res[s['job_id']] = dict(skip=False, missing=True, valid=False, content=None, finish_reason=None)
            continue
        with open(p, encoding='utf-8') as f:
            r = json.load(f)
        assert r.get('messages_sha256') == messages_sha(s['messages']), ('messages mismatch', p)
        res[s['job_id']] = dict(skip=False, missing=False, valid=bool(r.get('valid')),
                                content=r.get('content') if r.get('valid') else None,
                                finish_reason=r.get('finish_reason'), retries=r.get('retries'))
    return res


def build(traj, needs, res):
    led, n = Ledger(needs), len(traj['stages'])
    for k in range(1, n + 1):
        led.add_evidence(k, res[f"{traj['id']}/S{k:02d}_c3"]['content'])
        led.add_cognition(k, res[f"{traj['id']}/S{k:02d}_c4"]['content'], fragment(traj, 4, k)[1]['pos'])
    return led


def render_chain(traj, needs, res, led, pass_):
    n = len(traj['stages'])
    L = [f"# {traj['id']} · M2 独立片段四列思维链（{pass_}）", '', '## 原始问题', '', traj['question'], '',
         '## 冻结的信息需求清单', '', N.needs_text(needs), '']
    for k in range(1, n + 1):
        _, x3 = fragment(traj, 3, k)
        L += [f'## 第 {k} 个 Stage', '']
        for c in (1, 2, 3, 4):
            r = res[f"{traj['id']}/S{k:02d}_c{c}"]
            title = {1: f"{COL_NAMES[1]}（读 T{k - 1}）", 2: COL_NAMES[2],
                     3: f"{COL_NAMES[3]}（读第 {k} 次返回：{x3['nd']} 篇，其中首次送达 {x3['nn']} 篇）",
                     4: f"{COL_NAMES[4]}（读 {fragment(traj, 4, k)[1]['pos']}）"}[c]
            L += [f'### {title}', '']
            if c == 2:
                L += ['原始查询（程序原样保留）：'] + [f'- 工具调用 {i}：`{q}`' for i, q in
                                                   enumerate(traj['stages'][k - 1]['queries'], 1)] + ['']
            if r['skip']:
                L.append(f"（{r['note']}）")
            elif r['content'] is None:
                L.append('（本列调用缺少结果）' if r.get('missing') else
                         f"（本列调用无有效输出：finish_reason={r['finish_reason']}）")
            else:
                L.append(r['content'].strip())
            L.append('')
    end = N.ending(traj, None)
    L += ['## 结束', '', end['note'], '']
    if end['submitted']:
        L += ['正式作答：', '', end['answer'] or '（空）', '']
    L += ['## 证据与认知账本（程序按第三列、第四列输出追加，未做合并与核验）', '', led.render(), '']
    return '\n'.join(L)


def check_one(traj, res, led):
    n, seg, tid = len(traj['stages']), N.segments(traj), traj['id']
    out = dict(calls=n, invalid=[], missing=[], skipped=[])
    eval_hits = {c: 0 for c in (1, 2, 3, 4)}
    for k in range(1, n + 1):
        for c in (1, 2, 3, 4):
            r = res[f'{tid}/S{k:02d}_c{c}']
            if r['skip']:
                out['skipped'].append(f'S{k:02d}_c{c}')
            elif r.get('missing'):
                out['missing'].append(f'S{k:02d}_c{c}')
            elif not r['valid']:
                out['invalid'].append(f'S{k:02d}_c{c}')
            else:
                eval_hits[c] += sum(r['content'].count(w) for w in EVAL_WORDS)
    ev_q = dict(exact=0, near=0, not_found=0)
    ev_docs = dict(in_this_call=0, other=0, missing=0)
    for e in led.evidence:
        if not e['parsed']:
            continue
        docs = traj['stages'][e['stage'] - 1]['docs']
        here = '\n'.join(d['text'] for d in docs)
        for q in _quotes(e['fields'].get('对应原文片段')):
            v = sc.found_in(q, here)
            ev_q[v if v in ('exact', 'near') else 'not_found'] += 1
        nums = re.findall(r'\d{3,9}', e['fields'].get('文档编号') or '')
        cores = {re.sub(r'@\d+$', '', d['id']).split(':')[-1] for d in docs}
        ev_docs['missing' if not nums else 'in_this_call' if any(x in cores for x in nums) else 'other'] += 1
    cg_q = dict(exact=0, near=0, not_found=0)
    for e in led.cognition:
        if not e['parsed']:
            continue
        k = e['stage']
        src = seg[f'T{k}'] + ('\n' + traj['final']['text'] if k == n and traj['final']['submitted'] else '')
        for q in _quotes(e['fields'].get('对应思考原话')):
            v = sc.found_in(q, src)
            cg_q[v if v in ('exact', 'near') else 'not_found'] += 1
    col1_rows = col1_flag = 0
    for k in range(1, n + 1):
        r = res[f'{tid}/S{k:02d}_c1']
        if r['skip'] or not r['valid']:
            continue
        col1_rows += 1
        qw = _words(' '.join(traj['stages'][k - 1]['queries']))
        own = _words(seg[f'T{k - 1}']) | _words(traj['question'])
        col1_flag += bool((qw & _words(r['content'])) - own)
    out.update(evidence_records=len(led.evidence), evidence_unparsed=sum(not e['parsed'] for e in led.evidence),
               evidence_need_unclear=sum(e['needs'] == ['未明确'] for e in led.evidence), col3_no_info=len(led.no_info),
               cognition_records=len(led.cognition), cognition_unparsed=sum(not e['parsed'] for e in led.cognition),
               cognition_need_unclear=sum(e['needs'] == ['未明确'] for e in led.cognition),
               unknown_records=len(led.unknowns), col3_quotes=ev_q, col3_doc_ids=ev_docs, col4_quotes=cg_q,
               col1_rows=col1_rows, col1_rows_with_query_words_not_in_own_fragment=col1_flag, eval_word_hits=eval_hits)
    return out


def check(input_dir, needs_dir, jobs_path, raw_dir, out_dir):
    specs = [json.loads(l) for l in open(jobs_path, encoding='utf-8')]
    passes = list(dict.fromkeys(s['pass'] for s in specs))
    report = {}
    for ps in passes:
        res = load_results([s for s in specs if s['pass'] == ps], raw_dir)
        for tid in CASES:
            traj, needs = load_traj(input_dir, tid), load_needs(needs_dir, tid)
            led = build(traj, needs, res)
            report[f'{ps}/{tid}'] = check_one(traj, res, led)
            for sub, data, ext in (('CHAINS_FOR_CLAUDE', render_chain(traj, needs, res, led, ps), 'md'),
                                   ('LEDGERS', json.dumps(led.to_json(), ensure_ascii=False, indent=1), 'json')):
                d = os.path.join(out_dir, sub, ps)
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, f'{tid}.{ext}'), 'w', encoding='utf-8') as f:
                    f.write(data)
    vals = list(report.values())
    tot = lambda key, sub=None: sum((v[key][sub] if sub else v[key]) for v in vals)
    summary = dict(trajectories=len(vals), judge_calls=sum(4 * v['calls'] - len(v['skipped']) for v in vals),
                   invalid=sum(len(v['invalid']) for v in vals), missing=sum(len(v['missing']) for v in vals),
                   skipped_by_program=sum(len(v['skipped']) for v in vals),
                   evidence_records=tot('evidence_records'), evidence_unparsed=tot('evidence_unparsed'),
                   evidence_need_unclear=tot('evidence_need_unclear'), col3_no_info=tot('col3_no_info'),
                   cognition_records=tot('cognition_records'), cognition_unparsed=tot('cognition_unparsed'),
                   cognition_need_unclear=tot('cognition_need_unclear'), unknown_records=tot('unknown_records'),
                   col3_quotes={s: tot('col3_quotes', s) for s in ('exact', 'near', 'not_found')},
                   col3_doc_ids={s: tot('col3_doc_ids', s) for s in ('in_this_call', 'other', 'missing')},
                   col4_quotes={s: tot('col4_quotes', s) for s in ('exact', 'near', 'not_found')},
                   col1_rows=tot('col1_rows'),
                   col1_rows_with_query_words_not_in_own_fragment=tot('col1_rows_with_query_words_not_in_own_fragment'),
                   eval_word_hits={c: sum(v['eval_word_hits'][c] for v in vals) for c in (1, 2, 3, 4)})
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'M2IND_CHECKS.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(summary=summary, per_trajectory=report,
                       semantics='仅结构计数，不代表质量。col3_quotes/col4_quotes＝引用的原文能否在本次返回/本段思考中找到'
                                 '（not_found 含改写、拼接和跨段引用，需人工看）；col3_doc_ids＝第三列标的文档编号是否属于本次返回；'
                                 'col1_rows_with_query_words_not_in_own_fragment＝第一列写出了第 k 次查询里的词、但它读的思考片段和原题里都没有'
                                 '（第一列看不到查询，应接近 0）；eval_word_hits＝结论词次数（可能来自原文引用）。'),
                  f, ensure_ascii=False, indent=1)
    return summary


def main(argv):
    cmd = argv[1]
    if cmd == 'plan':
        r = plan(argv[2], argv[3], argv[4])
        print(json.dumps({k: v for k, v in r.items() if k != 'trajectories'}, ensure_ascii=False))
    elif cmd == 'jobs':
        specs = make_jobs(argv[2], argv[3], argv[4].split(','), argv[5])
        print(len(specs), 'specs,', sum(not s['skip'] for s in specs), 'judge calls')
    elif cmd == 'check':
        print(json.dumps(check(*argv[2:7]), ensure_ascii=False))
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
