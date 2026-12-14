import hashlib, json, os, re, sys

import stage_chain as sc

import narr44 as N

SALT = 'ledger-m2ind-{pass_}-{tid}-S{k:02d}-c{c}'

COL_NAMES = {1: '第一列：为什么准备这样搜', 2: '第二列：实际搜了什么 → 在追什么',
             3: '第三列：搜索得到了什么', 4: '第四列：怎样理解这次返回'}

def load_traj(input_dir, tid):
    src = os.path.join(input_dir, tid+'.json')
    if os.path.isfile(src):
        with open(src,encoding='utf8') as internal: return json.load(internal)
    with open(os.path.join(input_dir, f'{tid}.md'), encoding='utf-8') as f:
        return sc.parse_traj(f.read())

def load_needs(needs_dir, tid):
    with open(os.path.join(needs_dir, f'{tid}.json'), encoding='utf-8') as f:
        return json.load(f)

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

def messages_sha(messages):
    return hashlib.sha256(json.dumps(messages, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()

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

