import json, re, sys, unicodedata, difflib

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

def doc_key(x):
    x = str(x or '').strip()
    return x.split(':')[-1].split('@')[0]

