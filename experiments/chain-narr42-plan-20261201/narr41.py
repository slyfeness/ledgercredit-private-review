# -*- coding: utf-8 -*-
"""narr v4.1: frozen needs are supplied; the model writes why / targets / evidence / read per call,
plus ending and claim_checks. The program adds what it can compute and checks what it can check:
  - search feedback per row: how many documents came back, new vs old (and from which call),
    whether the return is identical to the previous call's;
  - claim_checks: legal call / status, documents cited as basis must have appeared by that call;
    checks are attached back to their rows and to the ledger;
  - normalized view (program-only, deterministic): packed target ids split; untagged read gets the row's
    target needs as its tag (ledger only). No semantic content is added.
  - late-information check ignores abbreviations whose spelled-out form appeared before the call.
CLI:
  python narr41.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
     <raw_root>/needs/<tid>.json (frozen needs, 'parsed') and <raw_root>/narr/<pass>/<tid>.json
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr3l as n3l
import narr4
from narr4s import normalize

STATUS = ('已定位', '部分定位', '尚未定位')
DOCREF = re.compile(r'(?:文档\s*)?((?:wiki25|browsecomp_plus|[A-Za-z0-9_]+):[0-9]+(?:@[0-9]+)?)|文档\s*([0-9]{2,})')
STOPWORDS = {'of', 'de', 'the', 'and', 'for', 'du', 'des', 'la', 'le', 'von', 'van'}
narr_messages = n3l.narr_messages        # system prompt + needs_text + trajectory with reading-range lines
items = n3l.items
row_of = n3.row_of
cell = n3.cell


# ------------------------------------------------------------------ search feedback and got

def feedback(traj, st):
    docs = st['docs']
    if not docs:
        return '本次无返回'
    new = [d for d in docs if d['new']]
    old = [d for d in docs if not d['new']]
    parts = [f'本次返回 {len(docs)} 篇：新 {len(new)} 篇']
    if old:
        src = sorted({d['first_step'] for d in old})
        parts.append(f"旧 {len(old)} 篇（来自第 {'、'.join(map(str, src))} 次调用）")
    k = st['n']
    if k > 1:
        prev = {d['id'] for d in traj['stages'][k - 2]['docs']}
        if prev and {d['id'] for d in docs} == prev:
            parts.append('与上一次返回完全相同')
    return '，'.join(parts)


def render_got(traj, st, r):
    returned = {d['id']: d for d in st['docs']}
    parts, cited = [], set()
    for e in items(r, 'evidence'):
        did = re.sub(r'^文档\s*', '', str(e.get('doc', '')).strip())
        key = sc.doc_key(did)
        cited.add(key)
        d = returned.get(did) or next((x for x in st['docs'] if sc.doc_key(x['id']) == key), None)
        head = f"第 {d['first_step']} 次调用的旧文档 {did}" if d is not None and not d['new'] else f'文档 {did}'
        parts.append(f"{head}：{e.get('note', '')}" + ('' if e.get('discussed', True) else narr4.NOT_DISCUSSED))
    rest = sum(1 for d in st['docs'] if sc.doc_key(d['id']) not in cited)
    body = '；'.join(parts) + (f'；其余 {rest} 篇未提取' if parts and rest else '')
    if st['docs'] and not parts:
        body = f'未提取（共 {len(st["docs"])} 篇）'
    return f"〔{feedback(traj, st)}〕" + (body if body else '')


narr4.render_got = render_got            # ledger search history uses the same rendering


# ------------------------------------------------------------------ late-information check with abbreviation fix

def initials(text):
    out = set()
    for m in re.finditer(r"(?:[A-Z][\w'-]*\s+(?:(?:of|de|the|and|du|des|la|le|von|van)\s+)?){1,}[A-Z][\w'-]*", text or ''):
        words = [w for w in m.group(0).split() if w.lower() not in STOPWORDS]
        if len(words) >= 2:
            ac = ''.join(w[0] for w in words).upper()
            for i in range(len(ac)):
                for j in range(i + 2, len(ac) + 1):
                    out.add(ac[i:j])
    return out


def late_tokens(traj, k, text):
    late = n3l.late_tokens(traj, k, text)
    if not late:
        return late
    seg = n3.segments(traj)
    st = traj['stages'][k - 1]
    before_raw = ' '.join([traj['question'], st['query']] + [seg.get(f'T{j}') or '' for j in range(k)])
    acr = initials(before_raw)
    return [t for t in late if not (t.isupper() and 2 <= len(t) <= 6 and t in acr)]


# ------------------------------------------------------------------ claim checks

def check_claims(traj, parsed):
    n = len(traj['stages'])
    first = n3.doc_first_call(traj)
    out, stats = [], {'claims': 0, 'claim_call_bad': 0, 'claim_status_bad': 0, 'claim_later_material': 0,
                      'claim_doc_unknown': 0, 'claims_located': 0, 'claims_partial': 0, 'claims_unlocated': 0}
    for c in (parsed or {}).get('claim_checks') or []:
        if not isinstance(c, dict):
            continue
        stats['claims'] += 1
        k = c.get('call')
        rec = {'call': k, 'claim': str(c.get('claim', '')), 'status': str(c.get('status', '')), 'basis': str(c.get('basis', '')), 'flags': []}
        if not isinstance(k, int) or not 1 <= k <= n:
            stats['claim_call_bad'] += 1
            rec['flags'].append('行号不合法')
        if rec['status'] not in STATUS:
            stats['claim_status_bad'] += 1
            rec['flags'].append('状态不合法')
        else:
            stats[{'已定位': 'claims_located', '部分定位': 'claims_partial', '尚未定位': 'claims_unlocated'}[rec['status']]] += 1
        for m in DOCREF.finditer(rec['basis']):
            did = m.group(1) or m.group(2)
            dk = sc.doc_key(did)
            if dk not in first:
                stats['claim_doc_unknown'] += 1
                rec['flags'].append(f'文档 {did} 不在本轨迹')
            elif isinstance(k, int) and first[dk] > k and rec['status'] in ('已定位', '部分定位'):
                stats['claim_later_material'] += 1
                rec['flags'].append(f'依据文档 {did} 第 {first[dk]} 次调用才返回，晚于该说法所在的第 {k} 行')
        out.append(rec)
    return out, stats


def check(traj, needs, parsed):
    res = narr4.check(traj, needs, parsed)
    # replace the late-info count with the abbreviation-aware version
    res['problems'] = [p for p in res['problems'] if '本次调用之后才出现的信息' not in p]
    res['target_late_info'] = 0
    for s in (parsed or {}).get('steps') or []:
        if isinstance(s, dict) and isinstance(s.get('call'), int) and 1 <= s['call'] <= len(traj['stages']):
            for t in items(s, 'targets'):
                late = late_tokens(traj, s['call'], t.get('target', ''))
                if late:
                    res['target_late_info'] += 1
                    res['problems'].append(f"第{s['call']}行 target 用了本次调用之后才出现的信息：{late}")
    claims, cst = check_claims(traj, parsed)
    res.update(cst)
    for c in claims:
        for f in c['flags']:
            res['problems'].append(f"依据核查 第{c['call']}行：{f}")
    res['identical_returns'] = sum(1 for st in traj['stages'] if '与上一次返回完全相同' in feedback(traj, st))
    return res


# ------------------------------------------------------------------ rendering

def render_chain_md(traj, needs, runs):
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '', '信息需求（冻结）：', n3.needs_text(needs), '']
    for name, p in runs.items():
        claims, _ = check_claims(traj, p)
        by_call = {}
        for c in claims:
            by_call.setdefault(c['call'], []).append(c)
        L += [f'## {name}', '', '| 次 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |', '|---|---|---|---|---|']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            gaps = '；'.join(f"{t.get('need')}：{t.get('target')}" for t in items(r, 'targets'))
            read = cell(r.get('read'))
            for c in by_call.get(st['n'], []):
                read += f"｜核查：{cell(c['claim'])}（{c['status']}）" + (f"⚠{'；'.join(c['flags'])}" if c['flags'] else '')
            L.append(f"| {st['n']} | {cell(r.get('why'))} | {cell(st['query'])} → {cell(gaps)} | {cell(render_got(traj, st, r))} | {read} |")
        L += ['', f"**结局**：{cell((p or {}).get('ending'))}", f"（日志：{n3.action_text(traj['stages'][-1])}）", '',
              '**依据核查明细**', '']
        for c in claims:
            L.append(f"- 第{c['call']}行 · {cell(c['claim'])} · {c['status']} · {cell(c['basis'])}" + (f" ⚠{'；'.join(c['flags'])}" if c['flags'] else ''))
        L.append('')
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    nroot = os.path.join(raw_root, 'narr')
    passes = sorted(d for d in os.listdir(nroot) if os.path.isdir(os.path.join(nroot, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)

    def load(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if os.path.exists(path) else {}

    raw_rep, norm_rep, fixes = {}, {}, {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        needs = load(os.path.join(raw_root, 'needs', t + '.json'))
        runs = {}
        for p in passes:
            runs[p] = load(os.path.join(nroot, p, t + '.json'))
            raw_rep.setdefault(p, {})[t] = check(traj, needs, runs[p])
            norm, fx = normalize(runs[p])
            fixes.setdefault(p, {})[t] = fx
            norm_rep.setdefault(p, {})[t] = check(traj, needs, norm)
            led, diag = narr4.build_ledger(traj, needs, norm)
            claims, _ = check_claims(traj, runs[p])
            os.makedirs(os.path.join(out_dir, 'LEDGERS', p), exist_ok=True)
            json.dump({'ledger': led, 'claim_checks': claims, 'diagnostics': diag},
                      open(os.path.join(out_dir, 'LEDGERS', p, t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            md = narr4.render_ledger_md(traj, needs, led, diag)
            md += '\n\n## 依据核查（按行）\n\n' + '\n'.join(f"- 第{c['call']}行 · {c['claim']} · {c['status']} · {c['basis']}" + (f" ⚠{'；'.join(c['flags'])}" if c['flags'] else '') for c in claims)
            open(os.path.join(out_dir, 'LEDGERS', p, t + '.md'), 'w', encoding='utf-8', newline='\n').write(md)
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_chain_md(traj, needs, runs))

    def totals(rep):
        out = {}
        for p, rs in rep.items():
            first = next(iter(rs.values()))
            out[p] = {k: sum(r[k] for r in rs.values()) for k in first if isinstance(first[k], int) and not isinstance(first[k], bool)}
            out[p]['coverage_ok_trajs'] = sum(1 for r in rs.values() if r['coverage_ok'])
        return out

    json.dump({'per_pass_totals': totals(raw_rep), 'normalized_totals': totals(norm_rep), 'fixes': fixes,
               'per_trajectory': raw_rep, 'per_trajectory_normalized': norm_rep},
              open(os.path.join(out_dir, 'NARR41_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'raw': totals(raw_rep), 'normalized': totals(norm_rep)}, ensure_ascii=False, indent=1))
