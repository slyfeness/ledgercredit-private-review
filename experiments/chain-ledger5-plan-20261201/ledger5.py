# -*- coding: utf-8 -*-
"""LEDGER v5 pilot: stage-local extraction + program-assembled ledger.

Instead of one long call that writes the whole chain, the work is split by what the mechanisms need:
  phase EVID  (one call per return with visible text, all in parallel): facts from the returned documents only.
              The model never sees the agent's thinking here, so it cannot turn material into cognition.
  phase STAGE (one call per stage, all in parallel): plan sentences of T(k-1), targets, judgments in Tk (each must cite
              Tk sentence ids), which facts of this return Tk discussed, which earlier facts were used, claims to check.
  phase CLAIM (one call per claim, all in parallel): support type, given only material visible when the claim was made
              (all extracted facts up to then + the program's top overlapping raw sentences).
  program     sentence ids, fact ids, validation, source attribution (memory words in the cited sentence), statuses of
              clues (appeared / discussed / searched / used / never handled), unresolved needs, ending, and an output in the
              v4.3 field layout so narr43.py can check and render it and mech43b can judge it.
All model outputs cite ids; the program fills every quote from the ids, so there is nothing to copy wrongly.

CLI (dirs hold one json per call; result files are call records with 'parsed'):
  python ledger5.py evid-jobs   <inputs> <needs_dir> <tids> <out_jobs>
  python ledger5.py stage-jobs  <inputs> <needs_dir> <tids> <evid_results> <out_jobs> <props_out>
  python ledger5.py claim-jobs  <inputs> <needs_dir> <tids> <props_dir> <stage_results> <out_jobs>
  python ledger5.py assemble    <inputs> <needs_dir> <tids> <props_dir> <stage_results> <claim_results> <out_raw_root> <pass>
     -> <out_raw_root>/narr/<pass>/<tid>.json ({'parsed': v4.3 layout, 'l5': program flags}) and <out_raw_root>/needs/
job / result file names: <tid>__<k>.json (evid, stage), <tid>__<k>__<i>.json (claim)
"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr42
import narr43

SENT_MAX = 500
KINDS = ('认定', '排除', '采用', '放弃', '改口', '仍不确定', '重述')
CLAIM_KINDS = ('归到材料', '关键推断')
TYPES = narr43.TYPES
MEMORY = re.compile(r"\b(i know|i recall|i remember|from memory|my knowledge|based on my knowledge|as far as i know|from what i know)\b", re.I)
STOP = set('the a an of and or to in on for with by from at as is was were be been this that these those it its his her their '
           'they he she we i you not but which who what when where how why about into than then there here also only more most '
           'some any all can could would should will may might must have has had do does did let me search searching result results'.split())
CLAIM_CANDIDATES = 10
as_list = narr42.as_list


def load_prompts():
    return {k: open(os.path.join(HERE, f), encoding='utf-8').read().strip()
            for k, f in (('evid', 'PROMPT_L5_EVID.md'), ('stage', 'PROMPT_L5_STAGE.md'), ('claim', 'PROMPT_L5_CLAIM.md'))}


# ------------------------------------------------------------------ sentence ids

def split_sents(text):
    out = []
    for line in (text or '').split('\n'):
        line = line.strip()
        if not line:
            continue
        for p in re.split(r'(?<=[.!?。！？])\s+(?=[A-Z0-9"“‘(\[*#])', line):
            p = p.strip()
            while len(p) > SENT_MAX:
                cut = p.rfind(' ', 0, SENT_MAX)
                cut = cut if cut > 100 else SENT_MAX
                out.append(p[:cut].strip())
                p = p[cut:].strip()
            if p:
                out.append(p)
    return out


def index(traj):
    """T: {j: [sent]}, R: {k: [{'doc','title','sents'}]} (only documents whose text is visible at call k), ids: {sid: (text, kind, meta)}"""
    seg = n3.segments(traj)
    T, R, ids = {}, {}, {}
    for name, txt in seg.items():
        j = int(name[1:])
        T[j] = split_sents(re.sub(r'<tool_call>.*', '', txt or '', flags=re.S))
        for i, s in enumerate(T[j], 1):
            ids[f'T{j}.{i}'] = (s, 'T', {'seg': j})
    for st in traj['stages']:
        k = st['n']
        # only text that is new at this call (first return, or the snippet of an opened document); re-returned documents carry
        # a copy of their first text in the parser, which the agent was not shown again (input says 内容略)
        R[k] = [{'doc': d['id'], 'title': (d.get('title') or '').strip(), 'sents': split_sents(d['text'])} for d in st['docs'] if d.get('text') and d.get('new')]
        for di, dd in enumerate(R[k], 1):
            for i, s in enumerate(dd['sents'], 1):
                ids[f'R{k}.{di}.{i}'] = (s, 'R', {'call': k, 'doc': dd['doc']})
    return {'T': T, 'R': R, 'ids': ids}


def text_of(idx, sid):
    return idx['ids'][sid][0] if sid in idx['ids'] else ''


def seg_lines(idx, j):
    return [f'[T{j}.{i}] {s}' for i, s in enumerate(idx['T'].get(j, []), 1)] or ['（空）']


def head(traj, needs):
    return [f"题目：{traj['question']}", '', '信息需求：', n3.needs_text(needs), '']


# ------------------------------------------------------------------ phase EVID

def evid_calls(traj, idx):
    return [k for k in sorted(idx['R']) if idx['R'][k]]


def evid_messages(P, traj, needs, k, idx):
    st = traj['stages'][k - 1]
    L = head(traj, needs) + [f"第 {k} 次搜索的实际查询（程序）：{st['query']}", '', '本次返回的文档（已分句编号）：', '']
    for di, dd in enumerate(idx['R'][k], 1):
        L.append(f"### R{k}.{di} = 文档 {dd['doc']}《{dd['title']}》")
        L += [f'[R{k}.{di}.{i}] {s}' for i, s in enumerate(dd['sents'], 1)]
        L.append('')
    return [{'role': 'system', 'content': P['evid']}, {'role': 'user', 'content': '\n'.join(L) + '\n请按要求输出 JSON。'}]


def build_props(traj, idx, evid_parsed):
    """evid_parsed: {k: parsed}. Returns (props {Ek.n: {...}}, log)."""
    props, log = {}, []
    for k in sorted(evid_parsed):
        n = 0
        for p in (evid_parsed[k] or {}).get('props') or []:
            if not isinstance(p, dict):
                continue
            raw = as_list(p.get('sents'))
            ok = [s for s in raw if s in idx['ids'] and idx['ids'][s][1] == 'R' and idx['ids'][s][2]['call'] == k]
            if len(ok) < len(raw):
                log.append({'call': k, 'kind': 'bad_sents', 'sents': [s for s in raw if s not in ok], 'text': str(p.get('text', ''))[:120]})
            if not ok:
                continue
            n += 1
            pid = f'E{k}.{n}'
            src = ' '.join(text_of(idx, s) for s in ok)
            flags = []
            for y in re.findall(r'(?<!\d)\d{4}(?!\d)', str(p.get('text', ''))):
                if y not in src:
                    flags.append(f'年份 {y} 不在所引原句里')
            flags += [f'年份先后矛盾：{f}' for f in narr42.year_order_flags(str(p.get('text', '')))]
            props[pid] = {'id': pid, 'call': k, 'text': str(p.get('text', '')), 'sents': ok, 'needs': as_list(p.get('needs')),
                          'doc': idx['ids'][ok[0]][2]['doc'], 'flags': flags}
    return props, log


# ------------------------------------------------------------------ phase STAGE

def props_lines(props, pred):
    return [f"[{p['id']}]（第 {p['call']} 次返回，文档 {p['doc']}）{p['text']}" for p in props.values() if pred(p)]


def stage_messages(P, traj, needs, k, idx, props):
    st = traj['stages'][k - 1]
    n = len(traj['stages'])
    L = head(traj, needs)
    L += [f'## 本次调用之前的思考 T{k - 1}（分句编号）'] + seg_lines(idx, k - 1) + ['']
    L += [f"## 第 {k} 次调用的实际查询（程序）：{st['query']}", f"本次返回（程序）：{narr42.feedback(traj, st)}", '']
    L += ['## 本次返回中提取的事实（整理者）'] + (props_lines(props, lambda p: p['call'] == k) or ['（无）']) + ['']
    L += ['## 更早返回中提取的事实（整理者）'] + (props_lines(props, lambda p: p['call'] < k) or ['（无）']) + ['']
    L += [f'## 本次返回之后的思考 T{k}（分句编号）'] + seg_lines(idx, k) + ['']
    tail = f'这是第 {k} 次调用，共 {n} 次。'
    if k == n:
        fin = traj['final']
        tail += '这是最后一次调用。最终状态（程序）：' + ('正式交卷' if fin['submitted'] else '未有效交卷') + '。'
    L.append(tail)
    return [{'role': 'system', 'content': P['stage']}, {'role': 'user', 'content': '\n'.join(L) + '\n请按要求输出 JSON。'}]


def _seg(idx, sid):
    return idx['ids'][sid][2]['seg'] if sid in idx['ids'] and idx['ids'][sid][1] == 'T' else None


def clean_stage(traj, idx, props, k, parsed):
    """Keep only ids that exist and sit where they must; record everything dropped."""
    p = parsed if isinstance(parsed, dict) else {}
    log = []

    def keep(sids, allowed, where):
        out = []
        for s in as_list(sids):
            j = _seg(idx, s)
            if j is not None and j in allowed:
                out.append(s)
            else:
                log.append(f'{where}：句子编号 {s} 不在 T{"/T".join(map(str, sorted(allowed)))} 里，已丢弃')
        return out

    def uses(lst, seg_allowed, where):
        out = []
        for u in lst or []:
            if not isinstance(u, dict):
                continue
            pr = props.get(str(u.get('prop', '')))
            if pr is None or pr['call'] >= k:
                log.append(f"{where}：事实 {u.get('prop')} 不存在或不早于本次，已丢弃")
                continue
            out.append({'prop': pr['id'], 'how': str(u.get('how', '')), 'sents': keep(u.get('sents'), seg_allowed, where)})
        return out

    plan = p.get('plan') if isinstance(p.get('plan'), dict) else {}
    out = {'plan': {'sents': keep(plan.get('sents'), set(range(0, k)), '计划'), 'reason': str(plan.get('reason') or ''),
                    'used_earlier': uses(plan.get('used_earlier'), {k - 1}, '计划使用')},
           'targets': [t for t in p.get('targets') or [] if isinstance(t, dict)],
           'judgments': [], 'plan_only': bool(p.get('plan_only')),
           'discussed': [], 'used_earlier': uses(p.get('used_earlier'), {k}, 'Tk 使用'),
           'claims': [], 'final_plan': keep(p.get('final_plan'), {k}, '最终计划') if k == len(traj['stages']) else []}
    for j in p.get('judgments') or []:
        if not isinstance(j, dict):
            continue
        s = keep(j.get('sents'), {k}, '判断')
        if not s:
            log.append(f"判断没有 T{k} 原句支撑，已丢弃：{str(j.get('text', ''))[:60]}")
            continue
        kind = j.get('kind') if j.get('kind') in KINDS else '仍不确定'
        if j.get('kind') not in KINDS:
            log.append(f"判断类型不合法：{j.get('kind')}，记为仍不确定")
        out['judgments'].append({'need': str(j.get('need') or ''), 'kind': kind, 'text': str(j.get('text', '')), 'sents': s})
    for e in as_list(p.get('discussed')):
        if e in props and props[e]['call'] == k:
            out['discussed'].append(e)
        else:
            log.append(f'discussed 里的 {e} 不是本次返回的事实，已丢弃')
    for c in p.get('claims') or []:
        if not isinstance(c, dict):
            continue
        s = keep(c.get('sents'), {k - 1, k}, '说法')
        if s:
            out['claims'].append({'text': str(c.get('text', '')), 'sents': s, 'kind': c.get('kind') if c.get('kind') in CLAIM_KINDS else '关键推断'})
    return out, log


# ------------------------------------------------------------------ phase CLAIM

def words(s):
    return {w for w in re.findall(r"[a-z][a-z'\-]{2,}|\d{3,}", (s or '').lower()) if w not in STOP}


def claim_horizon(idx, claim):
    return max(_seg(idx, s) for s in claim['sents'])


def claim_messages(P, traj, idx, props, claim):
    h = claim_horizon(idx, claim)
    cw = words(' '.join(text_of(idx, s) for s in claim['sents']))
    cands = []
    for sid, (s, kind, meta) in idx['ids'].items():
        if kind == 'R' and meta['call'] <= h:
            sc_ = len(cw & words(s))
            if sc_:
                cands.append((sc_, meta['call'], sid))
    cands.sort(key=lambda x: (-x[0], -x[1], x[2]))
    top = [sid for _, _, sid in cands[:CLAIM_CANDIDATES]]
    L = [f"题目：{traj['question']}", '',
         f"Agent 的说法：{claim['text']}",
         'Agent 原话：' + ' '.join(f'[{s}] {text_of(idx, s)}' for s in claim['sents']),
         f'说法出现在思考段 T{h}，所以只能用第 {h} 次及之前返回的材料。' if h > 0 else '说法出现在第一次搜索之前，没有可用的返回材料。', '',
         '## 当时可见的事实（整理者提取）'] + (props_lines(props, lambda p: p['call'] <= h) or ['（无）']) + ['',
         '## 程序挑出的候选原句'] + ([f"[{s}]（第 {idx['ids'][s][2]['call']} 次返回，文档 {idx['ids'][s][2]['doc']}）{text_of(idx, s)}" for s in top] or ['（无）'])
    return [{'role': 'system', 'content': P['claim']}, {'role': 'user', 'content': '\n'.join(L) + '\n请按要求输出 JSON。'}], h


def clean_claim(idx, props, h, parsed):
    p = parsed if isinstance(parsed, dict) else {}
    log = []
    t = p.get('type') if p.get('type') in TYPES else None
    if t is None:
        log.append(f"核查类型不合法：{p.get('type')}")
    sents = [s for s in as_list(p.get('sents')) if s in idx['ids'] and idx['ids'][s][1] == 'R' and idx['ids'][s][2]['call'] <= h]
    if len(sents) < len(as_list(p.get('sents'))):
        log.append('核查引用了不存在或当时不可见的原句，已丢弃')
    pr = [e for e in as_list(p.get('props')) if e in props and props[e]['call'] <= h]
    if len(pr) < len(as_list(p.get('props'))):
        log.append('核查引用了不存在或当时不可见的事实，已丢弃')
    return {'type': t or '无法定位', 'basis': str(p.get('basis', '')), 'sents': sents, 'props': pr}, log


# ------------------------------------------------------------------ program assembly

def source_note(idx, sids):
    return '（Agent 自称凭知识）' if any(MEMORY.search(text_of(idx, s)) for s in sids) else ''


def distinctive(text, question):
    return [w for w in narr43.names(text, question) if not narr43.present(w, question) and not re.fullmatch(r'\d{4}', w)]


def assemble(traj, needs, idx, props, stages, claims):
    """stages: {k: cleaned stage}; claims: {k: [(claim, cleaned claim)]}. Returns (parsed in v4.3 layout, program flags)."""
    n = len(traj['stages'])
    q = traj['question'] + ' ' + n3.needs_text(needs)
    flags = []
    steps = []
    used = collections.defaultdict(list)          # prop id -> [(call, seg)]
    discussed = collections.defaultdict(list)     # prop id -> [call]
    for st in traj['stages']:
        k = st['n']
        so = stages.get(k) or {'plan': {'sents': [], 'reason': '', 'used_earlier': []}, 'targets': [], 'judgments': [], 'plan_only': False,
                               'discussed': [], 'used_earlier': [], 'claims': [], 'final_plan': []}
        ps = so['plan']['sents']
        pf = min((_seg(idx, s) for s in ps), default=k - 1)
        why = so['plan']['reason'] or '思考中没有说明'
        plan_text = ' '.join(text_of(idx, s) for s in ps) + ' ' + ' '.join(narr43.clean(n3.segments(traj).get(f'T{j}')) for j in range(pf, k)) + ' ' + q
        borrowed = [w for w in narr43.names(why, plan_text) if narr43.present(w, st['query']) and not narr43.present(w, plan_text)]
        if borrowed:
            flags.append(f'第{k}行 计划理由里的 {borrowed} 只在实际查询里出现，所引计划原句里没有（待复核）')
        ev = []
        for pid, p in props.items():
            if p['call'] == k:
                disc = pid in so['discussed']
                if disc:
                    discussed[pid].append(k)
                ev.append({'doc': p['doc'], 'kind': '本次新内容', 'note': p['text'], 'quote': ' '.join(text_of(idx, s) for s in p['sents']),
                           'needs': p['needs'] or ['暂无法对应'], 'discussed': disc, 'prop': pid})
        for lst, seg in ((so['plan']['used_earlier'], f'T{k - 1}'), (so['used_earlier'], f'T{k}')):
            for u in lst:
                p = props[u['prop']]
                used[p['id']].append((k, seg))
                ev.append({'doc': p['doc'], 'kind': '旧证据', 'from_call': p['call'], 'use_seg': seg, 'use': u['how'], 'note': p['text'],
                           'quote': ' '.join(text_of(idx, s) for s in p['sents']), 'needs': p['needs'] or ['暂无法对应'], 'prop': p['id']})
        js = so['judgments']
        for j in js:
            src = ' '.join(text_of(idx, s) for s in j['sents'])
            miss = [w for w in narr43.names(j['text'], q) if not narr43.present(w, src) and not narr43.present(w, q)]
            if miss:
                flags.append(f"第{k}行 判断里的 {miss} 不在所引的 T{k} 原句里（待复核）")
        if js:
            read = '；'.join((f"【{j['need']}】" if j['need'] else '') + f"{j['kind']}：{j['text']}" + source_note(idx, j['sents']) for j in js)
        elif not idx['T'].get(k):
            read = '返回后没有思考'
        else:
            read = '本段只有下一步计划，没有对返回的判断' if so['plan_only'] else '本段没有对返回的判断'
        rq = []
        for j in js:
            for s in j['sents']:
                t = text_of(idx, s)
                if t not in rq:
                    rq.append(t)
        steps.append({'call': k, 'why': why, 'plan_from': f'T{pf}', 'plan_quote': [text_of(idx, s) for s in ps],
                      'targets': so['targets'], 'evidence': ev, 'read': read, 'read_quotes': rq})
    # claim checks
    cc = []
    for k in sorted(claims):
        for claim, res in claims[k]:
            docs = []
            for s in res['sents']:
                d = idx['ids'][s][2]['doc']
                if d not in docs:
                    docs.append(d)
            for e in res['props']:
                if props[e]['doc'] not in docs:
                    docs.append(props[e]['doc'])
            cc.append({'call': k, 'claim': claim['text'] + source_note(idx, claim['sents']), 'claim_quote': text_of(idx, claim['sents'][0]),
                       'type': res['type'], 'docs': docs, 'basis': res['basis'], 'later': ''})
    # statuses of clues and candidates, unresolved needs, ending: all by program
    leads = []
    queries = {st['n']: st['query'] for st in traj['stages']}
    for pid, p in props.items():
        if used[pid]:
            continue
        names = distinctive(' '.join(text_of(idx, s) for s in p['sents']), q)
        searched = [c for c in range(p['call'] + 1, n + 1) if any(narr43.present(w, queries[c]) for w in names)]
        if discussed[pid]:
            continue
        if searched:
            leads.append({'item': p['text'], 'status': '已搜索未确认', 'where': f"第 {p['call']} 次返回（{pid}），之后第 {'、'.join(map(str, searched))} 次查询含相关名字"})
        else:
            leads.append({'item': p['text'], 'status': '始终未处理', 'where': f"第 {p['call']} 次返回（{pid}），思考未提到，之后也未使用或搜索"})
    cand = collections.OrderedDict()
    for st in steps:
        for kind_text in (st['read'],):
            for w in distinctive(kind_text, q):
                cand.setdefault(w, []).append(st['call'])
    for w, calls in cand.items():
        dropped = any(w in j['text'] and j['kind'] in ('排除', '放弃') for k in stages for j in stages[k]['judgments'])
        searched = [c for c in queries if narr43.present(w, queries[c])]
        status = '明确放弃' if dropped else ('已搜索未确认' if searched else '已讨论')
        leads.append({'item': w, 'status': status, 'where': f"思考里讨论于第 {'、'.join(map(str, sorted(set(calls))))} 行" + (f"，第 {'、'.join(map(str, searched))} 次查询含此名" if searched else '')})
    last = {}
    for k in sorted(stages):
        for j in stages[k]['judgments']:
            for nd in re.split(r'[/／、,，]', j['need']):
                if nd.strip():
                    last[nd.strip()] = (k, j)
    unresolved = []
    for x in n3.needs_list(needs):
        lk = last.get(x['id'])
        if lk is None or lk[1]['kind'] in ('仍不确定', '排除', '放弃'):
            unresolved.append(x['id'])
            leads.append({'item': f"需求 {x['id']}：{x.get('text', '')}", 'status': '未解决的目标', 'where': f'最后判断在第 {lk[0]} 行' if lk else '没有任何判断'})
    fin = traj['final']
    if not fin['submitted']:
        for s in (stages.get(n) or {}).get('final_plan') or []:
            leads.append({'item': text_of(idx, s), 'status': '未执行的计划', 'where': f'T{n}'})
    parts = [('正式提交：' + re.sub(r'\s+', ' ', fin['text'])[:120]) if fin['submitted'] else '未有效交卷（日志）']
    for nd in sorted(last):
        k, j = last[nd]
        parts.append(f"【{nd}】{j['kind']}：{j['text']}（第{k}行）")
    if unresolved:
        parts.append('仍未解决：' + '、'.join(unresolved))
    parsed = {'steps': steps, 'ending': '；'.join(parts), 'leads': leads, 'claim_checks': cc}
    return parsed, flags


# ------------------------------------------------------------------ CLI helpers

def _load_records(d, prefix):
    out = {}
    if not os.path.isdir(d):
        return out
    for f in os.listdir(d):
        if f.startswith(prefix + '__') and f.endswith('.json'):
            key = tuple(int(x) for x in f[len(prefix) + 2:-5].split('__'))
            out[key] = (json.load(open(os.path.join(d, f), encoding='utf-8')) or {}).get('parsed')
    return out


def _dump(path, obj):
    json.dump(obj, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    P = load_prompts()
    inputs, needs_dir, tids = sys.argv[2], sys.argv[3], sys.argv[4].split(',')

    def ctx(t):
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        needs = json.load(open(os.path.join(needs_dir, t + '.json'), encoding='utf-8'))['parsed']
        return traj, needs, index(traj)

    if cmd == 'evid-jobs':
        out = sys.argv[5]
        os.makedirs(out, exist_ok=True)
        for t in tids:
            traj, needs, idx = ctx(t)
            for k in evid_calls(traj, idx):
                _dump(os.path.join(out, f'{t}__{k}.json'), {'messages': evid_messages(P, traj, needs, k, idx), 'meta': {'tid': t, 'call': k}})
    elif cmd == 'stage-jobs':
        evid_dir, out, props_out = sys.argv[5:8]
        os.makedirs(out, exist_ok=True); os.makedirs(props_out, exist_ok=True)
        for t in tids:
            traj, needs, idx = ctx(t)
            ev = {key[0]: v for key, v in _load_records(evid_dir, t).items()}
            props, log = build_props(traj, idx, ev)
            _dump(os.path.join(props_out, t + '.json'), {'props': props, 'log': log, 'missing_evid_calls': [k for k in evid_calls(traj, idx) if k not in ev]})
            for st in traj['stages']:
                _dump(os.path.join(out, f"{t}__{st['n']}.json"), {'messages': stage_messages(P, traj, needs, st['n'], idx, props), 'meta': {'tid': t, 'call': st['n']}})
    elif cmd == 'claim-jobs':
        props_dir, stage_dir, out = sys.argv[5:8]
        os.makedirs(out, exist_ok=True)
        for t in tids:
            traj, needs, idx = ctx(t)
            props = json.load(open(os.path.join(props_dir, t + '.json'), encoding='utf-8'))['props']
            for (k,), parsed in sorted(_load_records(stage_dir, t).items()):
                so, _ = clean_stage(traj, idx, props, k, parsed)
                for i, c in enumerate(so['claims'], 1):
                    msgs, h = claim_messages(P, traj, idx, props, c)
                    _dump(os.path.join(out, f'{t}__{k}__{i}.json'), {'messages': msgs, 'meta': {'tid': t, 'call': k, 'i': i, 'horizon': h, 'claim': c}})
    elif cmd == 'assemble':
        props_dir, stage_dir, claim_dir, out_root, pas = sys.argv[5:10]
        os.makedirs(os.path.join(out_root, 'narr', pas), exist_ok=True); os.makedirs(os.path.join(out_root, 'needs'), exist_ok=True)
        summary = {}
        for t in tids:
            traj, needs, idx = ctx(t)
            pj = json.load(open(os.path.join(props_dir, t + '.json'), encoding='utf-8'))
            props = pj['props']
            stages, slog = {}, []
            raw_stages = {key[0]: v for key, v in _load_records(stage_dir, t).items()}
            for k, parsed in raw_stages.items():
                stages[k], lg = clean_stage(traj, idx, props, k, parsed)
                slog += [f'第{k}行 {x}' for x in lg]
            claims, clog = collections.defaultdict(list), []
            craw = _load_records(claim_dir, t)
            for k in sorted(stages):
                for i, c in enumerate(stages[k]['claims'], 1):
                    if (k, i) not in craw:
                        clog.append(f'第{k}行 第{i}条说法没有核查结果')
                        continue
                    res, lg = clean_claim(idx, props, claim_horizon(idx, c), craw[(k, i)])
                    claims[k].append((c, res))
                    clog += [f'第{k}行 第{i}条 {x}' for x in lg]
            parsed, flags = assemble(traj, needs, idx, props, stages, claims)
            l5 = {'prop_log': pj['log'], 'prop_flags': {p: v['flags'] for p, v in props.items() if v['flags']}, 'stage_log': slog, 'claim_log': clog,
                  'program_flags': flags, 'missing_stage_calls': [st['n'] for st in traj['stages'] if st['n'] not in raw_stages],
                  'missing_evid_calls': pj.get('missing_evid_calls', [])}
            _dump(os.path.join(out_root, 'narr', pas, t + '.json'), {'parsed': parsed, 'l5': l5})
            _dump(os.path.join(out_root, 'needs', t + '.json'), {'parsed': needs})
            summary[t] = {k: len(v) for k, v in l5.items()}
        print(json.dumps(summary, ensure_ascii=False, indent=1))
    else:
        raise SystemExit('unknown command')
