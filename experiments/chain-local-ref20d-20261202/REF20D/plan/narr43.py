# -*- coding: utf-8 -*-
"""narr v4.3 = narr v4.2 program + fidelity flags. Everything here is deterministic; flags are suspicions for
content review, never automatic rewrites and never mechanism labels.

New in v4.3 (on top of narr42):
  - document ids: normalised only by provable rules (leading id; exact unique title among documents visible by that
    call). Raw value and mapping are kept; ambiguous titles stay as they are and are reported as pending.
    Checks run on both the raw and the normalised output.
  - why_borrowed_from_query: names / numbers in `why` that appear in the actual query but nowhere in the planning
    segments (plan_from .. T(k-1)), the question or the needs.
  - read_names_not_in_thinking: names / numbers in `read` that appear in no thinking segment T0..Tk, nor in the
    question or needs (material written as the agent's cognition is the typical cause).
  - read_judgment_without_quote: read states a judgment (认定/排除/采用/放弃/改口/确认) but read_quotes is empty.
  - old evidence: use_seg must be T(k-1) or Tk of its row (otherwise 错时).
  - leads: status must be one of seven; "始终未处理" items whose name occurs in any thinking segment are flagged;
    "未执行的计划" when the last thinking segment has no search intent is flagged.
  - termination wording: ending mentioning 预算耗尽/耗尽/用完 is flagged for review against the log.
  - claim types: six values (已核对未找到支持 and 无法定位 replace 没找到支持).
CLI:
  python narr43.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
"""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr4
import narr42
import narr41
from narr4s import normalize as norm_targets

TYPES = ('直接支持', '可推得', '部分支持', '与材料相反', '已核对未找到支持', '无法定位')
LEAD_STATUS = ('已讨论', '已搜索未确认', '部分利用', '明确放弃', '始终未处理', '未解决的目标', '未执行的计划')
IDRE = re.compile(r'^\s*(?:文档\s*)?((?:[A-Za-z0-9_]+:)?\d+(?:@\d+)?)(?=$|[\s（(:：,，;；])')
NAME = re.compile(r"[A-Z][A-Za-z'’\-]{2,}(?:\s+[A-Z][A-Za-z'’\-]{2,})*|\b\d{4}s?\b")
JUDGE_WORDS = re.compile(r'认定|排除|采用|放弃|改口|确认')
INTENT = re.compile(r"\b(let me|let's|i will|i'll|i need to|i should|search|look up|try)\b", re.I)
STOP = {'The', 'This', 'That', 'Agent', 'And', 'For', 'With', 'From', 'But', 'Not'}
items = narr42.items
cell = narr42.cell
row_of = narr42.row_of
seg_index = narr42.seg_index
as_list = narr42.as_list
narr_messages = narr42.narr_messages      # same input rendering as v4.2 (opened old documents labelled)
feedback = narr42.feedback
doc_status = narr42.doc_status


# ------------------------------------------------------------------ document id normalisation

def _visible(traj, k):
    return [(st['n'], d) for st in traj['stages'][:k] for d in st['docs']]


def fix_doc(traj, k, raw):
    """(normalised, how) with how in {'same', 'leading_id', 'title', 'ambiguous', 'unknown'}."""
    s = str(raw or '').strip()
    m = IDRE.match(s)
    if m:
        return m.group(1), ('same' if m.group(1) == s else 'leading_id')
    t = re.sub(r'^文档\s*', '', s).strip().lower()
    if not t:
        return s, 'unknown'
    vis = _visible(traj, k if isinstance(k, int) else len(traj['stages']))
    ids = sorted({d['id'] for _, d in vis if (d.get('title') or '').strip().lower() == t})
    if len(ids) == 1:
        return ids[0], 'title'
    if len(ids) > 1:
        return s, 'ambiguous'
    return s, 'unknown'


def normalize_docs(traj, parsed):
    p = copy.deepcopy(parsed or {})
    mapping = []
    for s in p.get('steps') or []:
        if not isinstance(s, dict):
            continue
        for e in items(s, 'evidence'):
            new, how = fix_doc(traj, s.get('call'), e.get('doc'))
            if how != 'same':
                mapping.append({'call': s.get('call'), 'field': 'evidence.doc', 'raw': e.get('doc'), 'normalised': new, 'how': how})
            e['doc'] = new
    for c in p.get('claim_checks') or []:
        if not isinstance(c, dict):
            continue
        out = []
        for x in as_list(c.get('docs')):
            new, how = fix_doc(traj, c.get('call'), x)
            if how != 'same':
                mapping.append({'call': c.get('call'), 'field': 'claim.docs', 'raw': x, 'normalised': new, 'how': how})
            out.append(new)
        c['docs'] = out
    return p, mapping


# ------------------------------------------------------------------ helpers

def clean(seg_text):
    return re.sub(r'<tool_call>.*', '', seg_text or '', flags=re.S)


def names(text, context=''):
    """Capitalised names and 4-digit numbers; drops stop words, need ids like A-D, and all-caps abbreviations
    whose spelled-out form occurs in `context`."""
    acr = narr41.initials(context) if context else set()
    out = set()
    for m in NAME.finditer(text or ''):
        w = m.group(0).strip()
        if w in STOP or re.fullmatch(r'[A-Z](?:-[A-Z])?', w):
            continue
        base = w[:-1] if w.endswith('s') and w[:-1].isupper() else w
        if base.isupper() and 2 <= len(base) <= 6 and base in acr:
            continue
        out.add(w)
    return out


def present(name, text):
    if re.fullmatch(r'\d{4}', name):
        return re.search(r'(?<!\d)' + name + r'(?!\d)', text) is not None
    return all(re.search(r'(?<![A-Za-z])' + re.escape(part) + r'(?![a-z])', text, re.I) for part in name.split())


def background(traj, needs):
    return traj['question'] + ' ' + n3.needs_text(needs)


# ------------------------------------------------------------------ checks

KEYS43 = ('why_borrowed_from_query', 'read_names_not_in_thinking', 'read_judgment_without_quote', 'read_plan_only_rows',
          'old_use_seg_bad', 'old_use_seg_missing', 'leads', 'lead_status_bad', 'lead_untouched_but_discussed',
          'lead_plan_without_intent', 'termination_wording', 'claim_type_bad43',
          'claims_checked_none', 'claims_unlocatable', 'doc_ids_normalised', 'doc_ids_ambiguous', 'doc_ids_unknown')


def check(traj, needs, parsed, mapping=None):
    """narr42 checks on the given output (claim types translated for counting) + v4.3 flags."""
    seg = n3.segments(traj)
    bg = background(traj, needs)
    p2 = copy.deepcopy(parsed or {})
    bad_types = 0
    for c in p2.get('claim_checks') or []:
        if isinstance(c, dict):
            t = c.get('type')
            if t not in TYPES:
                bad_types += 1
            if t in ('已核对未找到支持', '无法定位'):
                c['type'] = '没找到支持'
    res = narr42.check(traj, needs, p2)
    res['problems'] = [x for x in res['problems'] if '类型不合法' not in x]
    res['claim_type_bad'] = 0
    c = {k: 0 for k in KEYS43}
    c['claim_type_bad43'] = bad_types
    P = []
    for cc in (parsed or {}).get('claim_checks') or []:
        if isinstance(cc, dict):
            if cc.get('type') == '已核对未找到支持':
                c['claims_checked_none'] += 1
            elif cc.get('type') == '无法定位':
                c['claims_unlocatable'] += 1
            elif cc.get('type') not in TYPES:
                P.append(f"依据核查 第{cc.get('call')}行：类型不合法：{cc.get('type')}")
    n = len(traj['stages'])
    for s in (parsed or {}).get('steps') or []:
        if not isinstance(s, dict) or not isinstance(s.get('call'), int) or not 1 <= s['call'] <= n:
            continue
        k = s['call']
        st = traj['stages'][k - 1]
        why, read = str(s.get('why') or ''), str(s.get('read') or '')
        pf = seg_index(s.get('plan_from')) if s.get('plan_from') else k - 1
        pf = k - 1 if pf is None or pf > k - 1 else pf
        plan_text = ' '.join(clean(seg.get(f'T{j}')) for j in range(pf, k)) + ' ' + bg
        borrowed = [w for w in names(why, plan_text) if present(w, st['query']) and not present(w, plan_text)]
        if borrowed:
            c['why_borrowed_from_query'] += 1
            P.append(f'第{k}行 why 里的 {borrowed} 只在实际查询里出现，计划原文里没有（疑似按查询改写计划，待复核）')
        think_text = ' '.join(clean(seg.get(f'T{j}')) for j in range(0, k + 1)) + ' ' + bg
        unseen = [w for w in names(read, think_text) if not present(w, think_text)]
        if unseen:
            c['read_names_not_in_thinking'] += 1
            P.append(f'第{k}行 read 里的 {unseen} 在截至 T{k} 的思考里都没出现过（疑似把材料写成 agent 的认知，待复核）')
        if '本段只有下一步计划' in read:
            c['read_plan_only_rows'] += 1
        elif JUDGE_WORDS.search(read) and not as_list(s.get('read_quotes')):
            c['read_judgment_without_quote'] += 1
            P.append(f'第{k}行 read 有判断但没有 read_quotes')
        for e in items(s, 'evidence'):
            if e.get('kind') != '旧证据':
                continue
            us = seg_index(e.get('use_seg'))
            if us is None:
                c['old_use_seg_missing'] += 1
                P.append(f'第{k}行 旧证据没写 use_seg')
            elif us not in (k - 1, k):
                c['old_use_seg_bad'] += 1
                P.append(f"第{k}行 旧证据 use_seg={e.get('use_seg')}，不是 T{k - 1} 或 T{k}（错时，待复核）")
    all_think = ' '.join(clean(v) for v in seg.values())
    last = clean(seg.get(f'T{n}'))
    for ld in (parsed or {}).get('leads') or []:
        if not isinstance(ld, dict):
            continue
        c['leads'] += 1
        stt = ld.get('status')
        if stt not in LEAD_STATUS:
            c['lead_status_bad'] += 1
            P.append(f"leads 状态不合法：{stt}")
            continue
        nm = [w for w in names(str(ld.get('item', ''))) if not re.fullmatch(r'\d{4}s?', w)]
        if stt == '始终未处理' and nm and any(present(w, all_think) for w in nm):
            c['lead_untouched_but_discussed'] += 1
            P.append(f"leads「{ld.get('item')}」标为始终未处理，但 {[w for w in nm if present(w, all_think)]} 在思考里出现过（待复核）")
        if stt == '未执行的计划' and not INTENT.search(last):
            c['lead_plan_without_intent'] += 1
            P.append(f"leads「{ld.get('item')}」标为未执行的计划，但最后一段思考 T{n} 里没有搜索打算（待复核）")
    if re.search(r'预算耗尽|耗尽|用完', str((parsed or {}).get('ending') or '')):
        c['termination_wording'] += 1
        P.append('结局提到预算耗尽或调用用完，需对照日志的终止原因（待复核）')
    if mapping is not None:
        c['doc_ids_normalised'] = sum(1 for m in mapping if m['how'] in ('leading_id', 'title'))
        c['doc_ids_ambiguous'] = sum(1 for m in mapping if m['how'] == 'ambiguous')
        c['doc_ids_unknown'] = sum(1 for m in mapping if m['how'] == 'unknown')
    res.update(c)
    res['problems'] = res['problems'] + P
    return res


# ------------------------------------------------------------------ rendering

def render_got(traj, st, r, status=None):
    parts, cited = [], set()
    for e in items(r, 'evidence'):
        did = re.sub(r'^文档\s*', '', str(e.get('doc', '')).strip())
        if e.get('kind') == '旧证据':
            parts.append(f"旧证据（第 {e.get('from_call', '?')} 次返回的文档 {did}，{e.get('use_seg', '?')} 使用）：{e.get('note', '')}——{e.get('use', '')}")
        else:
            cited.add(sc.doc_key(did))
            parts.append(f"文档 {did}：{e.get('note', '')}" + ('' if e.get('discussed', True) else narr42.NOT_DISCUSSED))
    rest = sum(1 for d in st['docs'] if sc.doc_key(d['id']) not in cited)
    body = '；'.join(parts)
    if st['docs'] and rest:
        body += ('；' if body else '') + (f'其余 {rest} 篇未提取' if parts else f'未提取（共 {len(st["docs"])} 篇）')
    return f"〔{feedback(traj, st, status)}〕{body}"


narr4.render_got = lambda traj, st, r: render_got(traj, st, r)


def check_claims(traj, parsed):
    old = narr42.TYPES
    narr42.TYPES = TYPES
    try:
        return narr42.check_claims(traj, parsed)
    finally:
        narr42.TYPES = old


def render_chain_md(traj, needs, runs):
    status = doc_status(traj)
    L = [f"# {traj['id']}", '', f"题目：{traj['question']}", '', '信息需求（冻结）：', n3.needs_text(needs), '']
    for name, p in runs.items():
        claims = check_claims(traj, p)
        by_call = {}
        for cl in claims:
            by_call.setdefault(cl['call'], []).append(cl)
        L += [f'## {name}', '', '| 次 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |', '|---|---|---|---|---|']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            gaps = '；'.join(f"{t.get('need')}：{t.get('target')}" for t in items(r, 'targets'))
            why = cell(r.get('why')) + (' ⓠ' if as_list(r.get('plan_quote')) else '')
            read = cell(r.get('read')) + (' ⓠ' if as_list(r.get('read_quotes')) else '')
            for cl in by_call.get(st['n'], []):
                if cl['type'] != '直接支持' or cl['flags']:
                    read += f"｜核查：{cell(cl['claim'])}（{cl['type']}）" + (f"⚠{'；'.join(cl['flags'])}" if cl['flags'] else '')
            L.append(f"| {st['n']} | {why} | {cell(st['query'])} → {cell(gaps)} | {cell(render_got(traj, st, r, status))} | {read} |")
        L += ['', f"**结局**：{cell((p or {}).get('ending'))}", f"（日志：{n3.action_text(traj['stages'][-1])}）", '', '**线索与目标**', '']
        for ld in (p or {}).get('leads') or []:
            if isinstance(ld, dict):
                L.append(f"- {cell(ld.get('item'))} · {ld.get('status')} · {cell(ld.get('where'))}")
        L += ['', f'<details><summary>{name} 回查区：原话与依据核查</summary>', '']
        for st in traj['stages']:
            r = row_of(p, st['n'])
            k = st['n']
            pf = r.get('plan_from') or f'T{k - 1}'
            for q in as_list(r.get('plan_quote')):
                L.append(f"- 第{k}行 计划（{pf}）：“{cell(q)}”")
            for q in as_list(r.get('read_quotes')):
                L.append(f"- 第{k}行 理解（T{k}）：“{cell(q)}”")
            for e in items(r, 'evidence'):
                L.append(f"- 第{k}行 文档 {e.get('doc')}：“{cell(e.get('quote'))[:300]}”")
        L += ['', '依据核查：', '']
        for cl in claims:
            L.append(f"- 第{cl['call']}行 · {cell(cl['claim'])} · {cl['type']} · 原话“{cell(cl['claim_quote'])}” · 依据 {'、'.join(cl['docs']) or '—'}：{cell(cl['basis'])}"
                     + (f" · 之后：{cell(cl['later'])}" if cl['later'] else '') + (f" ⚠{'；'.join(cl['flags'])}" if cl['flags'] else ''))
        L += ['', '</details>', '']
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    nroot = os.path.join(raw_root, 'narr')
    passes = sorted(d for d in os.listdir(nroot) if os.path.isdir(os.path.join(nroot, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)
    os.makedirs(os.path.join(out_dir, 'NORMALISED'), exist_ok=True)

    def load(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if os.path.exists(path) else {}

    raw_rep, norm_rep, maps = {}, {}, {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        needs = load(os.path.join(raw_root, 'needs', t + '.json'))
        runs = {}
        for p in passes:
            raw = load(os.path.join(nroot, p, t + '.json'))
            norm, mapping = normalize_docs(traj, raw)
            maps.setdefault(p, {})[t] = mapping
            raw_rep.setdefault(p, {})[t] = check(traj, needs, raw)
            norm_rep.setdefault(p, {})[t] = check(traj, needs, norm, mapping)
            os.makedirs(os.path.join(out_dir, 'NORMALISED', p), exist_ok=True)
            json.dump({'parsed': norm, 'doc_id_mapping': mapping}, open(os.path.join(out_dir, 'NORMALISED', p, t + '.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
            runs[p] = norm
            led, diag = narr4.build_ledger(traj, needs, norm_targets(norm)[0])
            os.makedirs(os.path.join(out_dir, 'LEDGERS', p), exist_ok=True)
            json.dump({'ledger': led, 'claim_checks': check_claims(traj, norm), 'leads': norm.get('leads'), 'diagnostics': diag},
                      open(os.path.join(out_dir, 'LEDGERS', p, t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            open(os.path.join(out_dir, 'LEDGERS', p, t + '.md'), 'w', encoding='utf-8', newline='\n').write(narr4.render_ledger_md(traj, needs, led, diag))
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write(render_chain_md(traj, needs, runs))

    def totals(r):
        out = {}
        for p, rs in r.items():
            first = next(iter(rs.values()))
            out[p] = {k: sum(x[k] for x in rs.values()) for k in first if isinstance(first[k], int) and not isinstance(first[k], bool)}
            out[p]['coverage_ok_trajs'] = sum(1 for x in rs.values() if x['coverage_ok'])
        return out

    json.dump({'per_pass_totals_raw': totals(raw_rep), 'per_pass_totals_normalised': totals(norm_rep), 'doc_id_mapping': maps,
               'per_trajectory_raw': raw_rep, 'per_trajectory_normalised': norm_rep},
              open(os.path.join(out_dir, 'NARR43_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'normalised': totals(norm_rep)}, ensure_ascii=False, indent=1))
