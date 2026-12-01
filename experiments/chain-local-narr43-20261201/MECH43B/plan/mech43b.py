# -*- coding: utf-8 -*-
"""Stage 2 of the v4.3 round, with three representation arms plus the two earlier chain versions.
Same Judge, same two-step prompts, same raw look-up rights (at most 16 windows) for every chain.

kinds
  skeleton : arm A. Program skeleton only: actual query, new/old counts, returned document ids and titles,
             length of the thinking before/after each call, final status from the log. No model-written text.
  struct   : arm B. Skeleton + the structured parts of a v4.3 output: plan quotes (verbatim), targets,
             evidence propositions (with discussed / old-evidence use), read quotes (verbatim), claim checks, leads.
             The narrative fields why / read / ending are left out. Derived from the same v4.3 output as arm C,
             so B and C differ only by the narrative.
  v4x      : arm C (v4.3) and the v4.2 baseline. Skeleton + full chain.
  v2       : earlier v2 chain. Skeleton + v2 chain.
The skeleton is identical across kinds. No version name enters any prompt.
CLI is the same as mech43.py:
  python mech43b.py render  <inputs_dir> <manifest.json> <out_dir>
  python mech43b.py step2   <inputs_dir> <manifest.json> <step1_dir> <out_dir>
  python mech43b.py collect <manifest.json> <step1_dir> <step2_dir> <out.json>
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr42
import mech43

mech43.MAX_LOOKUPS = 16
cell = narr42.cell
items = narr42.items
as_list = narr42.as_list


def load_prompts():
    return {'step1': open(os.path.join(HERE, 'PROMPT_MECH43B_STEP1.md'), encoding='utf-8').read().strip(),
            'step2': open(os.path.join(HERE, 'PROMPT_MECH43_STEP2.md'), encoding='utf-8').read().strip()}


def seg_len(traj, name):
    t = n3.segments(traj).get(name) or ''
    return len(re.sub(r'<tool_call>.*', '', t, flags=re.S).strip())


def skeleton_lines(traj, st, status):
    k = st['n']
    docs = '；'.join(f"{d['id']}《{(d.get('title') or '').strip()[:80]}》" for d in st['docs']) or '无'
    return [f"- 实际查询（程序）：{st['query']}",
            f"- 本次返回（程序）：{narr42.feedback(traj, st, status)}。文档：{docs}",
            f"- 原始思考长度（程序）：调用前 T{k - 1} 约 {seg_len(traj, f'T{k - 1}')} 字，返回后 T{k} 约 {seg_len(traj, f'T{k}')} 字"]


def rows_struct(traj, parsed):
    claims = {}
    for c in (parsed or {}).get('claim_checks') or []:
        if isinstance(c, dict):
            claims.setdefault(c.get('call'), []).append(c)
    out = []
    for st in traj['stages']:
        k = st['n']
        r = mech43._row(parsed, k)
        before = ''.join(f"（计划原话，{r.get('plan_from') or f'T{k - 1}'}：{cell(q)}）" for q in as_list(r.get('plan_quote')))
        tg = '；'.join(f"{t.get('need')}：{cell(t.get('target'))}" for t in items(r, 'targets'))
        if tg:
            before += f"（在追：{tg}）"
        after = ''.join(f"（返回后原话：{cell(q)}）" for q in as_list(r.get('read_quotes')))
        for c in claims.get(k, []):
            after += f"〔整理者核查：{cell(c.get('claim'))}——{c.get('type')}：{cell(c.get('basis'))}〕"
        out.append({'k': k, 'before': before, 'got': mech43.got_v4x(traj, st, r), 'after': after})
    leads = [f"{cell(x.get('item'))}（{x.get('status')}，{cell(x.get('where'))}）" for x in (parsed or {}).get('leads') or [] if isinstance(x, dict)]
    return out, ('线索与目标：' + '；'.join(leads)) if leads else ''


def rows_for(kind, traj, parsed):
    if kind == 'skeleton':
        return [{'k': st['n'], 'before': '', 'got': '', 'after': ''} for st in traj['stages']], ''
    if kind == 'struct':
        return rows_struct(traj, parsed)
    if kind == 'v4x':
        return mech43.rows_v4x(traj, parsed)
    if kind == 'v2':
        return mech43.rows_v2(traj, parsed)
    raise ValueError(kind)


def render_neutral(kind, traj, parsed, needs):
    rows, end = rows_for(kind, traj, parsed)
    status = narr42.doc_status(traj)
    L = [f"题目：{traj['question']}", '', '信息需求：', n3.needs_text(needs), '', '解题经过：', '']
    for r in rows:
        st = traj['stages'][r['k'] - 1]
        L.append(f"第 {r['k']} 行")
        L += skeleton_lines(traj, st, status)
        if r['before']:
            L.append(f"- 调用前（整理者）：{r['before']}")
        if r['got']:
            L.append(f"- 本次返回的证据（整理者）：{r['got']}")
        if r['after']:
            L.append(f"- 返回后（整理者）：{r['after']}")
        L.append('')
    if end:
        L.append(f"结局（整理者）：{end}")
    L.append(f"结局（程序，日志）：{n3.action_text(traj['stages'][-1])}")
    return '\n'.join(L)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    P = load_prompts()

    def traj_of(inputs, tid):
        return sc.parse_traj(open(os.path.join(inputs, tid + '.md'), encoding='utf-8').read())

    def parsed_of(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if path else {}

    if cmd == 'render':
        inputs, manifest, out = sys.argv[2:5]
        os.makedirs(out, exist_ok=True)
        for m in json.load(open(manifest, encoding='utf-8')):
            text = render_neutral(m['kind'], traj_of(inputs, m['tid']), parsed_of(m.get('parsed')), parsed_of(m['needs']))
            open(os.path.join(out, m['chain_id'] + '.chain.md'), 'w', encoding='utf-8', newline='\n').write(text)
            json.dump({'messages': mech43.step1_messages(P, text)}, open(os.path.join(out, m['chain_id'] + '.step1.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    elif cmd == 'step2':
        inputs, manifest, s1dir, out = sys.argv[2:6]
        os.makedirs(out, exist_ok=True)
        for m in json.load(open(manifest, encoding='utf-8')):
            traj = traj_of(inputs, m['tid'])
            text = render_neutral(m['kind'], traj, parsed_of(m.get('parsed')), parsed_of(m['needs']))
            rec = json.load(open(os.path.join(s1dir, m['chain_id'] + '.json'), encoding='utf-8'))
            msgs, looks = mech43.step2_messages(P, text, rec.get('content') or '', rec.get('parsed') or {}, traj)
            json.dump({'messages': msgs}, open(os.path.join(out, m['chain_id'] + '.step2.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump({'lookups': looks}, open(os.path.join(out, m['chain_id'] + '.windows.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    elif cmd == 'collect':
        manifest, s1dir, s2dir, out = sys.argv[2:6]
        res = {}
        for m in json.load(open(manifest, encoding='utf-8')):
            p1 = (json.load(open(os.path.join(s1dir, m['chain_id'] + '.json'), encoding='utf-8')) or {}).get('parsed') or {}
            f2 = os.path.join(s2dir, m['chain_id'] + '.json')
            p2 = ((json.load(open(f2, encoding='utf-8')) or {}).get('parsed') or {}) if os.path.exists(f2) else {}
            res[m['chain_id']] = dict(mech43.collect_one(p1, p2), tid=m['tid'], lookups=len(mech43.parse_lookups(p1)))
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(res), 'chains collected')
    else:
        raise SystemExit('unknown command')
