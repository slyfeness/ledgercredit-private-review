# -*- coding: utf-8 -*-
"""Small mechanism-judging comparison for chain versions (v2 / v4.2 / v4.3), same Judge, same prompts, same
raw-text look-up rights for every version.

Every chain is rendered into one neutral text (no version name). Two steps per chain, as one conversation:
  step 1  Judge reads question + frozen needs + neutral chain; lists instances with status 成立 / 待回查 and the raw
          windows it wants (Tk segments, documents as returned at call m), at most 12;
  step 2  the program cuts exactly those windows from the raw trajectory; Judge gives final verdicts
          成立 / 不成立 / 证据不足, may add instances only with raw-text basis.
Nothing here labels mechanisms; scoring against the sealed reference is done by Claude's scorer.

CLI (all paths explicit; the manifest maps blinded chain ids to sources and is never put into prompts):
  python mech43.py render  <inputs_dir> <manifest.json> <out_dir>                 -> <id>.chain.md, <id>.step1.json
  python mech43.py step2   <inputs_dir> <manifest.json> <step1_dir> <out_dir>     -> <id>.step2.json, <id>.windows.json
  python mech43.py collect <manifest.json> <step1_dir> <step2_dir> <out.json>     -> predictions per chain
manifest: [{"chain_id": "c07", "kind": "v4x" | "v2", "tid": "new20c_09", "parsed": "<path to json with 'parsed'>",
            "needs": "<path to frozen needs json>"}]
step1_dir / step2_dir hold <id>.json call records with 'content' (the model reply, JSON text) and 'parsed'.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr42

TYPES = ('N1', 'N2', 'N3', 'D1', 'D2', 'D3', 'D4', 'O')
MAX_LOOKUPS = 12
SEG_LIMIT = 8000
DOC_LIMIT = 4000
items = narr42.items
cell = narr42.cell
as_list = narr42.as_list


def load_prompts():
    return {'step1': open(os.path.join(HERE, 'PROMPT_MECH43_STEP1.md'), encoding='utf-8').read().strip(),
            'step2': open(os.path.join(HERE, 'PROMPT_MECH43_STEP2.md'), encoding='utf-8').read().strip()}


# ------------------------------------------------------------------ neutral rendering

def _row(parsed, k, key='call'):
    for s in (parsed or {}).get('steps') or []:
        if isinstance(s, dict) and s.get(key) == k:
            return s
    return {}


def got_v4x(traj, st, r):
    parts = []
    for e in items(r, 'evidence'):
        if e.get('kind') == '旧证据':
            parts.append(f"旧证据（第 {e.get('from_call', '?')} 次返回）：{e.get('note', '')}——{e.get('use', '')}")
        else:
            parts.append(f"文档 {e.get('doc')}：{e.get('note', '')}" + ('' if e.get('discussed', True) else '〔返回后的思考未讨论这一条〕'))
    return '；'.join(parts) if parts else ('无证据摘录' if st['docs'] else '')


def rows_v4x(traj, parsed):
    claims = {}
    for c in (parsed or {}).get('claim_checks') or []:
        if isinstance(c, dict):
            claims.setdefault(c.get('call'), []).append(c)
    out = []
    for st in traj['stages']:
        k = st['n']
        r = _row(parsed, k)
        before = cell(r.get('why')) + ''.join(f"（计划原话：{cell(q)}）" for q in as_list(r.get('plan_quote')))
        after = cell(r.get('read')) + ''.join(f"（原话：{cell(q)}）" for q in as_list(r.get('read_quotes')))
        for c in claims.get(k, []):
            after += f"〔整理者核查：{cell(c.get('claim'))}——{c.get('type')}：{cell(c.get('basis'))}〕"
        out.append({'k': k, 'before': before, 'got': got_v4x(traj, st, r), 'after': after})
    end = cell((parsed or {}).get('ending'))
    leads = [f"{cell(x.get('item'))}（{x.get('status')}，{cell(x.get('where'))}）" for x in (parsed or {}).get('leads') or [] if isinstance(x, dict)]
    if leads:
        end += ' 线索与目标：' + '；'.join(leads)
    return out, end


def rows_v2(traj, parsed):
    out = []
    for st in traj['stages']:
        k = st['n']
        r = _row(parsed, k, 'step')
        prev = _row(parsed, k - 1, 'step') if k > 1 else {}
        before = cell(r.get('want'))
        if prev:
            before += f"（上一段思考的打算：{cell(prev.get('next'))}）"
            if prev.get('plan_quote'):
                before += f"（计划原话：{cell(prev.get('plan_quote'))}）"
        got = cell(r.get('got'))
        for f in r.get('facts') or []:
            if isinstance(f, dict) and f.get('quote'):
                got += f"（文档 {f.get('doc')} 原文：{cell(f.get('quote'))[:300]}）"
        out.append({'k': k, 'before': before, 'got': got, 'after': cell(r.get('read'))})
    end = cell((parsed or {}).get('ending'))
    if (parsed or {}).get('overview'):
        end = f"（整理者对题目的概述：{cell(parsed['overview'])}）" + end
    return out, end


def render_neutral(kind, traj, parsed, needs):
    rows, end = (rows_v4x if kind == 'v4x' else rows_v2)(traj, parsed)
    status = narr42.doc_status(traj)
    L = [f"题目：{traj['question']}", '', '信息需求：', n3.needs_text(needs), '', '解题经过：', '']
    for r in rows:
        st = traj['stages'][r['k'] - 1]
        L += [f"第 {r['k']} 行",
              f"- 调用前：{r['before'] or '（无）'}",
              f"- 实际查询（程序）：{st['query']}",
              f"- 本次返回：〔程序：{narr42.feedback(traj, st, status)}〕{r['got']}",
              f"- 返回后：{r['after'] or '（无）'}", '']
    L += [f"结局：{end}", f"（程序，日志：{n3.action_text(traj['stages'][-1])}）"]
    return '\n'.join(L)


def step1_messages(prompts, chain_text):
    return [{'role': 'system', 'content': prompts['step1']},
            {'role': 'user', 'content': chain_text + '\n\n请按要求输出 JSON。'}]


# ------------------------------------------------------------------ look-up windows

LOOK_SEG = re.compile(r'^T(\d+)$')
LOOK_DOC = re.compile(r'^第\s*(\d+)\s*次返回\s*[:：]\s*(\S+)$')


def parse_lookups(step1_parsed):
    out = []
    for ins in (step1_parsed or {}).get('instances') or []:
        if isinstance(ins, dict):
            for x in as_list(ins.get('lookups')):
                x = x.strip()
                if x not in out:
                    out.append(x)
    return out[:MAX_LOOKUPS]


def cut(text, limit):
    text = re.sub(r'<tool_call>.*', '', text or '', flags=re.S).strip()
    if len(text) <= limit:
        return text
    h = limit // 2
    return text[:h] + '\n……（中略）……\n' + text[-h:]


def window(traj, look):
    seg = n3.segments(traj)
    m = LOOK_SEG.match(look)
    if m:
        name = f'T{int(m.group(1))}'
        if name not in seg:
            return f'【{look}】不存在这一段思考。'
        return f'【{name}】\n' + (cut(seg[name], SEG_LIMIT) or '（空）')
    m = LOOK_DOC.match(look)
    if m:
        k, did = int(m.group(1)), m.group(2)
        if not 1 <= k <= len(traj['stages']):
            return f'【{look}】调用号不存在。'
        st = traj['stages'][k - 1]
        d = next((x for x in st['docs'] if x['id'] == did), None) or next((x for x in st['docs'] if sc.doc_key(x['id']) == sc.doc_key(did)), None)
        if d is None:
            return f'【{look}】第 {k} 次返回里没有这篇文档。'
        if d['text']:
            return f"【第{k}次返回 · 文档 {d['id']} {d['title']}】\n" + cut(d['text'], DOC_LIMIT)
        first = next((x for s2 in traj['stages'] for x in s2['docs'] if sc.doc_key(x['id']) == sc.doc_key(d['id']) and x['text']), None)
        return (f"【第{k}次返回 · 文档 {d['id']} {d['title']}】本次是再次返回，内容同第 {d['first_step']} 次：\n"
                + (cut(first['text'], DOC_LIMIT) if first else '（找不到首次返回的内容）'))
    return f'【{look}】格式不对，无法截取（应为 Tk 或 第m次返回:文档编号）。'


def step2_messages(prompts, chain_text, step1_content, step1_parsed, traj):
    looks = parse_lookups(step1_parsed)
    wins = '\n\n'.join(window(traj, x) for x in looks) if looks else '（上一轮没有要求查看原文。）'
    msgs = step1_messages(prompts, chain_text) + [{'role': 'assistant', 'content': step1_content},
                                                  {'role': 'user', 'content': prompts['step2'].replace('{windows}', wins)}]
    return msgs, looks


# ------------------------------------------------------------------ collect

def collect_one(step1_parsed, step2_parsed):
    s1 = {i.get('id'): i for i in (step1_parsed or {}).get('instances') or [] if isinstance(i, dict)}
    fin = {f.get('id'): f for f in (step2_parsed or {}).get('final') or [] if isinstance(f, dict)}
    preds, chain_only = [], []
    for iid, ins in s1.items():
        base = {'type': ins.get('type'), 'row': ins.get('row'), 'need': ins.get('need'), 'basis': ins.get('basis'),
                'step1_status': ins.get('status'), 'lookups': as_list(ins.get('lookups'))}
        if ins.get('status') == '成立':
            chain_only.append(base)
        f = fin.get(iid)
        verdict = (f or {}).get('verdict') or '未给结论'
        preds.append(dict(base, verdict=verdict, note=(f or {}).get('note', ''), source='step1'))
    for a in (step2_parsed or {}).get('added') or []:
        if isinstance(a, dict):
            preds.append({'type': a.get('type'), 'row': a.get('row'), 'need': a.get('need'), 'basis': a.get('basis'),
                          'step1_status': None, 'lookups': [], 'verdict': a.get('verdict') or '成立', 'note': '', 'source': 'added'})
    return {'predictions': preds, 'chain_only': chain_only}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    P = load_prompts()

    def traj_of(inputs, tid):
        return sc.parse_traj(open(os.path.join(inputs, tid + '.md'), encoding='utf-8').read())

    def parsed_of(path):
        return json.load(open(path, encoding='utf-8')).get('parsed') or {}

    if cmd == 'render':
        inputs, manifest, out = sys.argv[2:5]
        os.makedirs(out, exist_ok=True)
        for m in json.load(open(manifest, encoding='utf-8')):
            traj = traj_of(inputs, m['tid'])
            text = render_neutral(m['kind'], traj, parsed_of(m['parsed']), parsed_of(m['needs']))
            open(os.path.join(out, m['chain_id'] + '.chain.md'), 'w', encoding='utf-8', newline='\n').write(text)
            json.dump({'messages': step1_messages(P, text)}, open(os.path.join(out, m['chain_id'] + '.step1.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    elif cmd == 'step2':
        inputs, manifest, s1dir, out = sys.argv[2:6]
        os.makedirs(out, exist_ok=True)
        for m in json.load(open(manifest, encoding='utf-8')):
            traj = traj_of(inputs, m['tid'])
            text = render_neutral(m['kind'], traj, parsed_of(m['parsed']), parsed_of(m['needs']))
            rec = json.load(open(os.path.join(s1dir, m['chain_id'] + '.json'), encoding='utf-8'))
            msgs, looks = step2_messages(P, text, rec.get('content') or '', rec.get('parsed') or {}, traj)
            json.dump({'messages': msgs}, open(os.path.join(out, m['chain_id'] + '.step2.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump({'lookups': looks}, open(os.path.join(out, m['chain_id'] + '.windows.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    elif cmd == 'collect':
        manifest, s1dir, s2dir, out = sys.argv[2:6]
        res = {}
        for m in json.load(open(manifest, encoding='utf-8')):
            p1 = (json.load(open(os.path.join(s1dir, m['chain_id'] + '.json'), encoding='utf-8')) or {}).get('parsed') or {}
            f2 = os.path.join(s2dir, m['chain_id'] + '.json')
            p2 = (json.load(open(f2, encoding='utf-8')) or {}).get('parsed') or {} if os.path.exists(f2) else {}
            res[m['chain_id']] = dict(collect_one(p1, p2), tid=m['tid'], lookups=len(parse_lookups(p1)))
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(res), 'chains collected')
    else:
        raise SystemExit('unknown command')
