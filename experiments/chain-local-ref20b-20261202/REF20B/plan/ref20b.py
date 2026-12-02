# -*- coding: utf-8 -*-
"""REF20B: candidate discovery with the scan method + thinking, four arms on the same 20 trajectories.

  A2  original scan prompt, original reference chain (rerun of REF20 scan-think, to see run-to-run noise)
  P   improved prompt (N3/N1/N2/D4 counting unit, protection judged by later behaviour, per-need pass), original chain
  PC  improved prompt, reference chain + program relation notes:
        - thinking repetition: how many sentences of Tk are near-identical to sentences of earlier segments (and which),
          and how many sentences repeat inside Tk itself (computed from the raw thinking)
        - query repetition: this query equals / nearly equals the query of call j (computed from the log)
        - per-need timeline: rows whose target names the need (taken from the chain's target column)
  R   improved prompt (raw wording), raw trajectory: full thinking, queries, new documents in full, old documents by id

CLI:
  python ref20b.py render-annot <ref_md> <inputs_nogold> <needs_dir> <out_dir>
  python ref20b.py render-raw   <inputs_nogold> <needs_dir> <tids> <out_dir>
  python ref20b.py jobs         <spec> <tids> <out_jobs>     spec: ARM=PROMPT_FILE=CHAIN_DIR;ARM=...   (all thinking on)
  python ref20b.py collect      <jobs_dir> <results_dir> <out_json>
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ref20
import ledger5
import narr3 as n3

WORD = re.compile(r"[a-z0-9']+")
MIN_TOKENS = 6
NEAR = 0.8
SIMILAR = 0.6


def toks(s):
    return set(WORD.findall((s or '').lower()))


def jacc(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def segments(traj):
    seg = {0: traj['stages'][0].get('pre') or '' if traj['stages'] else ''}
    for st in traj['stages']:
        seg[st['n']] = st.get('after') or ''
    return seg


def think_repetition(traj):
    """{k: (n_sents, n_near_earlier, [source segments by count], n_repeat_inside, n_similar_earlier)} for k >= 1, sentences with >= MIN_TOKENS tokens."""
    seg = segments(traj)
    sents = {j: [toks(s) for s in ledger5.split_sents(t)] for j, t in seg.items()}
    sents = {j: [s for s in v if len(s) >= MIN_TOKENS] for j, v in sents.items()}
    out = {}
    for k in sorted(seg):
        if k == 0:
            continue
        cur = sents[k]
        src, rep, sim = {}, 0, 0
        for s in cur:
            if any(jacc(s, e) >= SIMILAR for j in range(0, k) for e in sents[j]):
                sim += 1
            best = None
            for j in range(0, k):
                if any(jacc(s, e) >= NEAR for e in sents[j]):
                    best = j
            if best is not None:
                rep += 1
                src[best] = src.get(best, 0) + 1
        inside = 0
        for i, s in enumerate(cur):
            if any(jacc(s, cur[m]) >= NEAR for m in range(i)):
                inside += 1
        out[k] = (len(cur), rep, [f'T{j}' for j, _ in sorted(src.items(), key=lambda x: -x[1])[:3]], inside, sim)
    return out


def query_repetition(traj):
    out = {}
    seen = []
    for st in traj['stages']:
        notes = []
        for q in (st.get('queries') or [st['query']]):
            tq = toks(q)
            if not tq:
                continue
            same = [j for j, p in seen if p == tq]
            near = [j for j, p in seen if p != tq and jacc(p, tq) >= NEAR]
            if same:
                notes.append(f'与第{same[0]}次查询完全相同')
            elif near:
                notes.append(f'与第{near[0]}次查询几乎相同（词重合≥80%）')
        out[st['n']] = sorted(set(notes))
        for q in (st.get('queries') or [st['query']]):
            seen.append((st['n'], toks(q)))
    return out


LETTER_RANGE = re.compile(r'([A-Z])\s*[—–-]\s*([A-Z])')


def need_letters(target):
    head = re.split(r'[：:]', target, maxsplit=1)[0]
    got = set()
    for a, b in LETTER_RANGE.findall(head):
        got |= {chr(c) for c in range(ord(a), ord(b) + 1)}
    got |= set(re.findall(r'(?<![A-Za-z])([A-Z])(?![a-z])', LETTER_RANGE.sub('', head)))
    return sorted(got)


def render_annot(tid, ref, traj, needs):
    base = ref20.render(tid, ref, traj, needs)
    tr = think_repetition(traj)
    qr = query_repetition(traj)
    lines = base.split('\n')
    out = []
    for l in lines:
        if l.startswith('| 行 |'):
            out.append(l[:-1] + '| 关系标注（程序） |')
            continue
        if l.startswith('|---|'):
            out.append(l + '---|')
            continue
        m = re.match(r'\| (\d+) \|', l)
        if m:
            k = int(m.group(1))
            n, rep, src, inside, sim = tr.get(k, (0, 0, [], 0, 0))
            notes = list(qr.get(k, []))
            if n:
                t = f'T{k} 共 {n} 句：{rep} 句（{round(100 * rep / n)}%）与之前思考段的句子几乎相同'
                if src:
                    t += '（主要来自 ' + '、'.join(src) + '）'
                t += f'，{sim} 句（{round(100 * sim / n)}%）相似'
                if inside:
                    t += f'；本段内有 {inside} 句重复出现'
                notes.append(t)
            else:
                notes.append(f'T{k} 没有思考' if not (traj['stages'][k - 1].get('after') or '').strip() else f'T{k} 句子过短，未计算')
            out.append(l + ' ' + '；'.join(notes).replace('|', '／') + ' |')
            continue
        out.append(l)
    timeline = {}
    for r in ref['rows']:
        for x in need_letters(r['target']):
            timeline.setdefault(x, []).append(r['k'])
    add = ['', '**各需求被追的行（程序，取自"在追什么"一列）**', '']
    for x in sorted(timeline):
        add.append(f'- 需求 {x}：第 ' + '、'.join(map(str, timeline[x])) + ' 行')
    add += ['', '关系标注的算法：句子按词集合比较，重合 ≥80% 算"几乎相同"，≥60% 算"相似"（相似包含几乎相同），少于 6 个词的句子不计；查询按词集合比较。只说明文字上的重复，不说明是否构成问题。', '']
    return '\n'.join(out + add)


def render_raw(tid, traj, needs):
    seen = ref20.first_seen(traj)
    L = [f'# {tid}（原始记录）', '', f"题目（程序）：{traj['question']}", '', '信息需求（冻结，程序）：', n3.needs_text(needs), '',
         '## T0（第 1 次调用前的思考，原文）', (traj['stages'][0].get('pre') or '（无）').strip() if traj['stages'] else '（无）', '']
    for st in traj['stages']:
        k = st['n']
        L += [f'## 第 {k} 行', f'实际查询（程序）：{ref20.queries_of(st)}', f'返回（程序）：{ref20.narr42.feedback(traj, st)}', '']
        shown = set()
        for d in st['docs']:
            i = d['id']
            if i in shown:
                continue
            shown.add(i)
            title = (d.get('title') or '').strip()
            text = re.sub(r'\s+', ' ', d.get('text') or '').strip()
            if '@' in i:
                L.append(f'- [打开的片段] {i}《{title}》（原文档首见第{seen.get(i.split("@")[0], "?")}次）：{text}')
            elif seen.get(i) == k:
                L.append(f'- [新] {i}《{title}》：{text}')
            else:
                L.append(f'- [旧] {i}《{title}》：第{seen.get(i)}次已返回，内容相同，略')
        L += ['', f'### T{k}（第 {k} 次返回后的思考，原文）', (st.get('after') or '（无）').strip(), '']
    L += [f'**结局（日志，程序）**：{ref20.termination(traj)}', '']
    return '\n'.join(L)


def rows_of(md):
    rows = [int(x) for x in re.findall(r'^\| (\d+) \|', md, re.M)]
    rows += [int(x) for x in re.findall(r'^## 第 (\d+) 行$', md, re.M)]
    return max(rows) if rows else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == 'render-annot':
        ref_md, inputs, needs_dir, out = sys.argv[2:6]
        os.makedirs(out, exist_ok=True)
        refs = ref20.parse_ref(open(ref_md, encoding='utf-8').read())
        for tid in sorted(refs):
            traj, needs = ref20.ctx(inputs, needs_dir, tid)
            open(os.path.join(out, tid + '.md'), 'w', encoding='utf-8', newline='\n').write(render_annot(tid, refs[tid], traj, needs))
        print('annotated', len(refs))
    elif cmd == 'render-raw':
        inputs, needs_dir, tids, out = sys.argv[2], sys.argv[3], sys.argv[4].split(','), sys.argv[5]
        os.makedirs(out, exist_ok=True)
        for tid in tids:
            traj, needs = ref20.ctx(inputs, needs_dir, tid)
            open(os.path.join(out, tid + '.md'), 'w', encoding='utf-8', newline='\n').write(render_raw(tid, traj, needs))
        print('raw', len(tids))
    elif cmd == 'jobs':
        spec, tids, out = sys.argv[2], sys.argv[3].split(','), sys.argv[4]
        os.makedirs(out, exist_ok=True)
        for part in spec.split(';'):
            arm, pf, cdir = part.split('=')
            P = open(os.path.join(HERE, pf), encoding='utf-8').read().strip()
            for tid in tids:
                md = open(os.path.join(cdir, tid + '.md'), encoding='utf-8').read()
                json.dump({'messages': ref20.messages(P, md), 'meta': {'tid': tid, 'arm': arm, 'run': 'think', 'enable_thinking': True,
                                                                     'n_rows': rows_of(md), 'prompt': pf}},
                          open(os.path.join(out, f'{tid}__{arm}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('jobs', len(os.listdir(out)))
    elif cmd == 'collect':
        jdir, rdir, out = sys.argv[2:5]
        res = {}
        for f in sorted(os.listdir(jdir)):
            if not f.endswith('.json'):
                continue
            meta = json.load(open(os.path.join(jdir, f), encoding='utf-8'))['meta']
            p = os.path.join(rdir, f)
            parsed = json.load(open(p, encoding='utf-8')).get('parsed') if os.path.exists(p) else None
            cands, log = ref20.clean(parsed, meta['n_rows'])
            if parsed is None:
                log.append('没有结果文件或解析失败')
            res[f[:-5]] = {'tid': meta['tid'], 'arm': meta['arm'], 'run': meta['arm'], 'candidates': cands, 'log': log}
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(json.dumps({k: len(v['candidates']) for k, v in res.items()}, ensure_ascii=False))
    else:
        raise SystemExit('unknown command')
