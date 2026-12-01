# -*- coding: utf-8 -*-
"""mech v1: judge mechanisms on top of the narr v2 chain; the program verifies every cited line,
double-checks D1 against the raw documents, and records termination from the log.

Driver (Codex) per trajectory and pass:
    traj  = sc.parse_traj(md)                        # NOGOLD input
    narr  = <narr v2 parsed JSON of this pass>
    msgs  = mech_messages(P_MECH, traj, narr)        -> model call -> mech_parsed
    v     = validate(traj, narr, mech_parsed)
    for c in d1_candidates(v):
        msgs = d1_messages(P_D1, traj, c)            -> model call -> d1_parsed[c['key']]
    out   = finalize(traj, v, d1_parsed)             # final mechanisms + termination
    gold  = gold_backstop(LABELS_JSON, traj['id'])   # frozen gold-based labels, report only, never shown to a model
Everything in this file is deterministic and model-free.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr2

TYPES = ('N1', 'N2', 'N3', 'D1', 'D2', 'D3', 'D4', 'O', 'EX')
EV_RE = re.compile(r'^\s*第\s*(\d+)\s*步\s*([^：:\s]+)\s*[：:]\s*(.*)$', re.S)
ELLIPSIS = re.compile(r'…+|\.{3,}')
DOC_CAP, DOCS_CAP = 20000, 120000
MATERIAL = ('查到什么', '查到的原文')
LEAK_MARK, UNVERIFIED_MARK = '才返回〕', '原文核对不上〕'

# Which generation of the agent a mechanism belongs to (for credit assignment).
# Generation j = the model output that ends with the j-th tool call: generation 1 is the pre-call
# thinking + call 1; generation k+1 is the thinking after return k + call k+1 (or the final answer).
# A chain row k shows query k (made in generation k) and the reading of return k (made in generation k+1).
SEGMENT_OF = {'N1': 0, 'N3': 0, 'D4': 0,                      # the query of step k  -> generation k
              'N2': 1, 'D1': 1, 'D2': 1, 'D3': 1, 'EX': 1, 'O': 1}  # thinking after return k -> generation k+1


def segment(t, k):
    return None if k is None or t not in SEGMENT_OF else k + SEGMENT_OF[t]


def vnorm(s):
    """Loose form for citation matching: NFKC + casefold, no whitespace, no quote marks."""
    s = narr2.loose(s)
    return re.sub(r'[\s「」『』《》"\'“”‘’]', '', s)


# ------------------------------------------------------------------ mechanism call

def mech_messages(prompt, traj, narr_parsed):
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(question=traj['question'],
                                                               chain_text=narr2.chain_text(traj, narr_parsed))}]


def check_evidence(line, fields, n):
    m = EV_RE.match(str(line or ''))
    if not m:
        return {'ok': False, 'why': '格式不是「第N步 栏目名：原文」'}
    k, name, body = int(m.group(1)), m.group(2), m.group(3)
    if name not in narr2.CITABLE:
        return {'ok': False, 'step': k, 'field': name, 'why': f'栏目名「{name}」不可引用'}
    if not 1 <= k <= n:
        return {'ok': False, 'step': k, 'field': name, 'why': f'第{k}步不存在'}
    segs = [vnorm(x) for x in ELLIPSIS.split(body)]
    segs = [x for x in segs if x]
    if sum(len(x) for x in segs) < 8:
        return {'ok': False, 'step': k, 'field': name, 'why': '引文不足 8 个字'}
    cell_text = fields[(k, name)]
    cellv = vnorm(cell_text)
    for x in segs:
        if x not in cellv:
            return {'ok': False, 'step': k, 'field': name, 'why': '引文和该格原文对不上'}
    # taint: the cited part carries a program marker (leaked document / unverified source sentence)
    parts = cell_text.split('；') if name == '查到的原文' else [cell_text]
    hit = [p for p in parts if all(x in vnorm(p) for x in segs)] or parts
    tainted = any(LEAK_MARK in p or UNVERIFIED_MARK in p for p in hit)
    return {'ok': True, 'step': k, 'field': name, 'why': '', 'tainted': tainted}


def validate(traj, narr_parsed, mech_parsed):
    """Keep a mechanism only when its type/step are legal and its cited lines verify.
    Structural requirements (from the prompt): N1/N3 need same_as < step; D1 needs a verified
    「怎么理解」 at its step and a verified material line (查到什么 / 查到的原文) at or before it;
    O needs a verified material line at its step (the clue) and a verified line at a later step.
    D1 and O are dropped when the material they cite carries a leak / unverified marker."""
    n = len(traj['stages'])
    fields = narr2.chain_fields(traj, narr_parsed)
    mp = mech_parsed if isinstance(mech_parsed, dict) else {}
    needs = [x for x in (mp.get('needs') or []) if isinstance(x, dict)]
    need_ids = {str(x.get('id', '')).strip() for x in needs}
    items = []
    for i, m in enumerate(mp.get('mechanisms') or []):
        if not isinstance(m, dict):
            items.append({'raw': m, 'kept': False, 'why': ['不是对象']})
            continue
        why = []
        t = str(m.get('type', '')).strip().upper()
        k = m.get('step')
        k = int(k) if isinstance(k, (int, float)) or (isinstance(k, str) and k.strip().isdigit()) else None
        sa = m.get('same_as')
        sa = int(sa) if isinstance(sa, (int, float)) or (isinstance(sa, str) and sa.strip().isdigit()) else None
        if t not in TYPES:
            why.append(f'类型 {t} 不合法')
        if k is None or not 1 <= k <= n:
            why.append('step 不合法')
        if t in ('N1', 'N3') and (sa is None or k is None or not 1 <= sa < k):
            why.append('same_as 缺失或不在本步之前')
        evs = m.get('evidence') if isinstance(m.get('evidence'), list) else []
        checks = [check_evidence(e, fields, n) for e in evs]
        ok = [c for c in checks if c['ok']]
        if not ok:
            why.append('没有一条引文核对通过')
        if t == 'D1' and k is not None:
            if not any(c['field'] == '怎么理解' and c['step'] == k for c in ok):
                why.append('D1 缺本步「怎么理解」的核对通过引文')
            if not any(c['field'] in MATERIAL and c['step'] <= k for c in ok):
                why.append('D1 缺材料（查到什么／查到的原文）的核对通过引文')
        if t == 'O' and k is not None:
            if not any(c['field'] in MATERIAL and c['step'] == k for c in ok):
                why.append('O 缺线索那一步材料（查到什么／查到的原文）的核对通过引文')
            if not any(c['step'] > k for c in ok):
                why.append('O 缺后面本该用上线索那一步的核对通过引文')
        if t in ('D1', 'O') and any(c.get('tainted') and c['field'] in MATERIAL + ('怎么理解',) for c in ok):
            why.append('引用的材料带「倒灌」或「原文核对不上」标记')
        need = str(m.get('need', '') or '').strip()
        items.append({'idx': i, 'type': t, 'step': k, 'segment': segment(t, k),
                      'same_as': sa if t in ('N1', 'N3') else None,
                      'need': need, 'need_known': need in need_ids, 'evidence': evs, 'ev_checks': checks,
                      'note': str(m.get('note', '') or ''), 'kept': not why, 'why': why})
    return {'needs': needs, 'items': items,
            'counts': {'proposed': len(items), 'kept': sum(1 for x in items if x['kept']),
                       'evidence_lines': sum(len(x.get('ev_checks', [])) for x in items),
                       'evidence_ok': sum(1 for x in items for c in x.get('ev_checks', []) if c['ok'])}}


# ------------------------------------------------------------------ D1 double-check on raw documents

def d1_key(x):
    return f"D1_{x['step']}_{x['idx']}"


def d1_candidates(v):
    """Each candidate's 'key' is also its RAW file suffix: RAW/d1/<pass>/<tid>__<key>.json"""
    return [dict(x, key=d1_key(x)) for x in v['items'] if x['kept'] and x['type'] == 'D1']


def d1_docs(traj, c):
    """This step's documents first, then the documents of earlier steps cited as material.
    Different returned snippets of the same document (e.g. a search snippet and an opened page)
    are listed separately: deduplicated by the full returned id, not by the base document number."""
    k = c['step']
    steps = [k] + sorted({e['step'] for e in c['ev_checks'] if e['ok'] and e['field'] in MATERIAL and e['step'] < k},
                         reverse=True)
    out, seen, total = [], set(), 0
    for s in steps:
        for d in traj['stages'][s - 1]['docs']:
            key = d['id']
            if key in seen:
                continue
            seen.add(key)
            text = (d['text'] or '')[:DOC_CAP]
            block = f"### 文档 {d['id']} {d['title']}（第{d['first_step']}步返回）\n{text}"
            if total + len(block) > DOCS_CAP:
                break
            out.append(block)
            total += len(block)
    return '\n\n'.join(out) if out else '（本步没有返回文档）'


def d1_messages(prompt, traj, c):
    claim = '\n'.join([f"第{c['step']}步：{c['note']}"] + [str(e) for e in c['evidence']])
    user = prompt['user'].format(question=traj['question'], step=c['step'], docs=d1_docs(traj, c),
                                 after=traj['stages'][c['step'] - 1]['after'] or '（空）', claim=claim)
    return [{'role': 'system', 'content': prompt['system']}, {'role': 'user', 'content': user}]


def d1_verdict(traj, c, parsed):
    """Keep D1 only if verdict is 误读, agent_quote is in this step's thinking, and doc_quote
    (when given) is in the documents shown to the checker."""
    p = parsed if isinstance(parsed, dict) else {}
    verdict = str(p.get('verdict', '')).strip()
    aq, dq = str(p.get('agent_quote', '') or ''), str(p.get('doc_quote', '') or '')
    a_ok = sc.found_in(aq, traj['stages'][c['step'] - 1]['after']) in ('exact', 'near')
    d_ok = (not dq.strip()) or sc.found_in(dq, d1_docs(traj, c)) in ('exact', 'near')
    keep = verdict == '误读' and a_ok and d_ok
    why = [] if keep else [w for w, bad in (('判定不是误读', verdict != '误读'), ('agent 原话核对不上', not a_ok),
                                           ('材料原文核对不上', not d_ok)) if bad]
    return {'verdict': verdict, 'agent_quote_ok': a_ok, 'doc_quote_ok': d_ok, 'keep': keep, 'why': why,
            'doc_quote': dq, 'agent_quote': aq, 'note': str(p.get('note', '') or '')}


# ------------------------------------------------------------------ final

def termination(traj):
    last = traj['stages'][-1]
    if traj['final']['submitted']:
        kind = '已交卷' if traj['final']['text'] else '交卷但内容为空'
    elif last['remaining'] == 0:
        kind = '未交卷：调用次数用完'
    else:
        kind = '未交卷：调用次数未用完（日志未写明原因，可能是生成被截断）'
    return {'kind': kind, 'submitted': traj['final']['submitted'], 'remaining_at_end': last['remaining']}


def finalize(traj, v, d1_parsed):
    d1_parsed = d1_parsed or {}
    final, dropped, have = [], [], set()
    for x in v['items']:
        if not x['kept']:
            dropped.append({k: x.get(k) for k in ('type', 'step', 'why')})
            continue
        if (x['type'], x['step']) in have:
            dropped.append({'type': x['type'], 'step': x['step'], 'why': ['与前一条同类型同一步，重复']})
            continue
        rec = {k: x[k] for k in ('type', 'step', 'segment', 'need', 'same_as', 'evidence', 'note')}
        if x['type'] == 'D1':
            key = d1_key(x)
            chk = d1_verdict(traj, x, d1_parsed.get(key)) if key in d1_parsed else \
                {'keep': False, 'why': ['缺少核对结果'], 'verdict': ''}
            rec['d1_check'] = chk
            if not chk['keep']:
                dropped.append({'type': 'D1', 'step': x['step'], 'why': ['二次核对未通过：' + '、'.join(chk['why'])]})
                continue
        have.add((x['type'], x['step']))
        final.append(rec)
    return {'needs': v['needs'], 'mechanisms': final, 'dropped': dropped, 'termination': termination(traj),
            'counts': dict(v['counts'], final=len(final))}


# ------------------------------------------------------------------ gold backstop (report only)

OUTCOME = {'C': '答对', 'W': '答错', 'N': '未交卷'}


def gold_backstop(labels_json_path, tid):
    """Read the frozen r4.5.1 gold-based labels (R451_LABELS_V2_NEW20C.json, accepted_labels).
    Never shown to any model; reported beside the chain-based mechanisms."""
    a = json.load(open(labels_json_path, encoding='utf-8'))['labels'][tid]['accepted_labels']
    return {'outcome': OUTCOME.get(a.get('L10'), a.get('L10')),
            'answer_in_docs_steps': a.get('L1', []),
            'O_gold_steps': a.get('L3', []),          # answer in docs at t, not mentioned at t or t+1
            'EX_gold_steps': a.get('L4_explicit', []),  # agent explicitly excluded the answer
            'late_steps': a.get('L6', []),            # held the answer but kept going (correct trajectories)
            'held_then_lost_steps': a.get('L5', [])}  # held the answer, ended wrong or unsubmitted


def render_md(traj, results, gold=None):
    """results: {pass_name: finalize() output}."""
    L = [f"# {traj['id']} 机制判定", '', f"题目：{traj['question']}", '']
    for name, r in results.items():
        L += [f"## {name}", '', '信息需求：' + '；'.join(f"{x.get('id')} {x.get('text')}" for x in r['needs']), '',
              f"结局（日志）：{r['termination']['kind']}", '',
              '| 类型 | 步 | 归属生成段 | 需求 | 同于 | 说明 | 引文 |', '|---|---|---|---|---|---|---|']
        for m in sorted(r['mechanisms'], key=lambda x: (x['step'], x['type'])):
            ev = '<br>'.join(narr2.cell(e) for e in m['evidence'])
            L.append(f"| {m['type']} | {m['step']} | {m.get('segment')} | {m['need']} | {m['same_as'] or ''} | "
                     f"{narr2.cell(m['note'])} | {ev} |")
        if r['dropped']:
            L += ['', '程序剔除：' + '；'.join(f"{d['type']}@{d['step']}（{'、'.join(d['why'])}）" for d in r['dropped'])]
        L.append('')
    if gold:
        L += ['## 标准答案兜底（冻结标签，只报告）', '', json.dumps(gold, ensure_ascii=False)]
    return '\n'.join(L)


def load_parsed(path):
    if not os.path.exists(path):
        return None
    return json.load(open(path, encoding='utf-8')).get('parsed')


def run_offline(inputs, raw_root, labels_json, out_dir, tids):
    """RAW layout: <raw_root>/narr/<pass>/<tid>.json, <raw_root>/mech/<pass>/<tid>.json,
    <raw_root>/d1/<pass>/<tid>__<key>.json (each a call record with a 'parsed' field)."""
    passes = sorted(d for d in os.listdir(os.path.join(raw_root, 'mech'))
                    if os.path.isdir(os.path.join(raw_root, 'mech', d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'MECH_FOR_CLAUDE'), exist_ok=True)
    final = {}
    for t in tids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        res = {}
        for p in passes:
            narr = load_parsed(os.path.join(raw_root, 'narr', p, t + '.json')) or {}
            mech = load_parsed(os.path.join(raw_root, 'mech', p, t + '.json')) or {}
            v = validate(traj, narr, mech)
            d1 = {c['key']: load_parsed(os.path.join(raw_root, 'd1', p, f"{t}__{c['key']}.json"))
                  for c in d1_candidates(v)}
            d1 = {k: x for k, x in d1.items() if x is not None}
            res[p] = finalize(traj, v, d1)
        gold = gold_backstop(labels_json, t) if labels_json else None
        final[t] = {'passes': res, 'gold_backstop': gold}
        open(os.path.join(out_dir, 'MECH_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n') \
            .write(render_md(traj, res, gold))
    tot = {}
    for p in passes:
        c = {'proposed': 0, 'kept': 0, 'final': 0, 'evidence_lines': 0, 'evidence_ok': 0, 'by_type': {}}
        for t in tids:
            r = final[t]['passes'][p]
            for k in ('proposed', 'kept', 'final', 'evidence_lines', 'evidence_ok'):
                c[k] += r['counts'][k]
            for m in r['mechanisms']:
                c['by_type'][m['type']] = c['by_type'].get(m['type'], 0) + 1
        tot[p] = c
    json.dump({'per_pass_totals': tot, 'per_trajectory': final},
              open(os.path.join(out_dir, 'MECH_FINAL.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return tot


if __name__ == '__main__':
    # python mech1.py <inputs_dir> <raw_root> <labels_json|-> <out_dir> <tid,tid,...>
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv
    print(json.dumps(run_offline(a[1], a[2], None if a[3] == '-' else a[3], a[4], a[5].split(',')),
                     ensure_ascii=False, indent=1))
