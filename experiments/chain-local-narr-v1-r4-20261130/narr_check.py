# -*- coding: utf-8 -*-
"""Objective checks + readable rendering for narr v1 chains (no judging of quality).

Checks per pass and trajectory:
  - coverage: steps 1..n present exactly once
  - quotes: every 「...」 in want/got/read/next must be found in THIS step's after-thought
            (loose: ignore quote marks, whitespace, markdown); else 'other_step' if found in another
            step's thinking, else 'missing'
  - doc refs: every 「文档 X」 mention must have been returned at this step or earlier;
            refs first returned at a LATER step are counted as leakage; unknown ids are listed

CLI:
  python narr_check.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
  where <raw_root>/<pass>/<tid>.json holds the call record with a 'parsed' field.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_chain as sc

QUOTE_RE = re.compile(r'「([^」]{4,})」')
DOC_RE = re.compile(r'文档\s*([A-Za-z0-9_]+:[0-9]+(?:@[0-9]+)?|[0-9]{2,})')
FIELDS = ('want', 'got', 'read', 'next')


def loose(s):
    return re.sub(r'\s+', ' ', re.sub(r'["\'`“”‘’]', '', sc.norm(s or '')))


def first_seen(traj):
    out = {}
    for s in traj['stages']:
        for d in s['docs']:
            out.setdefault(sc.doc_key(d['id']), s['n'])
    return out


def check(traj, parsed):
    n = len(traj['stages'])
    steps = (parsed or {}).get('steps') or []
    nums = [s.get('step') for s in steps if isinstance(s, dict)]
    res = {'n_steps': n, 'coverage_ok': sorted(x for x in nums if isinstance(x, int)) == list(range(1, n + 1)),
           'quotes_total': 0, 'quotes_here': 0, 'quotes_other_step': 0, 'quotes_missing': 0,
           'doc_refs': 0, 'doc_refs_leak': 0, 'doc_refs_unknown': 0,
           'rows': 0, 'chars_want': 0, 'chars_got': 0, 'chars_read': 0, 'chars_next': 0,
           'not_discussed_phrases': 0, 'problems': []}
    seen = first_seen(traj)
    afters = [loose(s['after']) for s in traj['stages']]
    for s in steps:
        if not isinstance(s, dict) or not isinstance(s.get('step'), int) or not 1 <= s['step'] <= n:
            continue
        k = s['step']
        text = ' '.join(str(s.get(f, '')) for f in FIELDS)
        res['rows'] += 1
        for f in FIELDS:
            res['chars_' + f] += len(str(s.get(f, '')))
        res['not_discussed_phrases'] += text.count('未见讨论')
        for q in QUOTE_RE.findall(text):
            res['quotes_total'] += 1
            lq = loose(q)
            if lq and lq in afters[k - 1]:
                res['quotes_here'] += 1
            elif lq and any(lq in a for a in afters):
                res['quotes_other_step'] += 1
                res['problems'].append(f'第{k}步 引文出自别的步：「{q[:80]}」')
            else:
                res['quotes_missing'] += 1
                res['problems'].append(f'第{k}步 引文在思考里找不到：「{q[:80]}」')
        for did in DOC_RE.findall(text):
            res['doc_refs'] += 1
            key = sc.doc_key(did)
            if key not in seen:
                res['doc_refs_unknown'] += 1
                res['problems'].append(f'第{k}步 文档 {did} 不在本轨迹里')
            elif seen[key] > k:
                res['doc_refs_leak'] += 1
                res['problems'].append(f'第{k}步 提到文档 {did}，它第{seen[key]}步才返回（倒灌）')
    return res


def cell(x):
    return str(x or '').replace('|', '｜').replace('\n', ' ')


def render(traj, runs):
    """runs: {pass_name: parsed}"""
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '']
    for name, p in runs.items():
        L.append(f"**{name} 概述**：{cell((p or {}).get('overview'))}")
    L.append('')
    for st in traj['stages']:
        k = st['n']
        L += [f"### 第 {k} 步　查询：{cell(st['query'][:200])}", '', '| 遍 | 想查什么 | 查到什么 | 怎么理解 | 接着做什么 |', '|---|---|---|---|---|']
        for name, p in runs.items():
            row = next((s for s in (p or {}).get('steps') or [] if isinstance(s, dict) and s.get('step') == k), {})
            L.append(f"| {name} | {cell(row.get('want'))} | {cell(row.get('got'))} | {cell(row.get('read'))} | {cell(row.get('next'))} |")
        L.append('')
    for name, p in runs.items():
        L.append(f"**{name} 结局**：{cell((p or {}).get('ending'))}")
    L.append(f"\n实际结局：{'交卷 ' + traj['final']['text'][:200] if traj['final']['submitted'] else '未交卷'}")
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    passes = sorted(d for d in os.listdir(raw_root) if os.path.isdir(os.path.join(raw_root, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)
    report = {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        runs = {}
        for p in passes:
            f = os.path.join(raw_root, p, t + '.json')
            rec = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
            runs[p] = rec.get('parsed') or {}
            report.setdefault(p, {})[t] = check(traj, runs[p])
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render(traj, runs))
    tot = {}
    for p, rs in report.items():
        keys = [k for k in next(iter(rs.values())) if isinstance(next(iter(rs.values()))[k], int)]
        tot[p] = {k: sum(r[k] for r in rs.values()) for k in keys}
        tot[p]['coverage_ok_trajs'] = sum(1 for r in rs.values() if r['coverage_ok'])
    json.dump({'per_pass_totals': tot, 'per_trajectory': report}, open(os.path.join(out_dir, 'NARR_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(tot, ensure_ascii=False, indent=1))
