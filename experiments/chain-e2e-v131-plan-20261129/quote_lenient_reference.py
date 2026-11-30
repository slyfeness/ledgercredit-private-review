import json, re, os, sys
from collections import Counter
R = "C:/Users/24413/.codex/chain-local-e2e-v13-20261129"
INP = {'fresh10': R + '/FRESH10_INPUTS', 'orig20': "C:/Users/24413/.codex/chain-local-e2e-v12-20traj-20261129/INPUTS_20"}

def after_map(path):
    t = open(path, encoding='utf-8').read()
    parts = re.split(r'^## 步 (\d+)\s*$', t, flags=re.M)
    m = {}
    for k in range(1, len(parts), 2):
        b = parts[k + 1]
        a = b.split('\n调用后思考:', 1)
        m[int(parts[k])] = a[1].split('本步后剩余工具调用')[0] if len(a) > 1 else ''
    return m

def norm(s):
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('"', "'")
    s = re.sub(r'[*`_]', '', s)
    return re.sub(r'\s+', ' ', s).strip().lower()

def pieces(q):
    q = re.sub(r'(\.\.\.|…)+', '\u0001', q)
    return [p.strip(' .,;:') for p in q.split('\u0001') if len(p.strip(' .,;:')) >= 8]

def cjk(s):
    return len(re.findall(r'[\u4e00-\u9fff]', s)) > len(s) * 0.3

out = {}
for g in sorted(os.listdir(R + '/RAW')):
    if 'v12' in g: continue
    cohort = g.split('_')[0]
    c = Counter()
    for f in sorted(os.listdir(f'{R}/RAW/{g}')):
        if not f.endswith('.json'): continue
        tid = f[:-5]
        am = after_map(f"{INP[cohort]}/{tid}.md")
        p = json.load(open(f'{R}/RAW/{g}/{f}', encoding='utf-8')).get('parsed') or {}
        for st in p.get('steps', []):
            turn = st.get('turn', '') or ''
            after = norm(am.get(int(st['step']), ''))
            qs = re.findall(r'「(.*?)」', turn)
            if not after:
                c['empty_after'] += 1; continue
            c['steps'] += 1
            if not qs:
                c['no_quote'] += 1; continue
            verdict = 'ok'
            for q in qs:
                if cjk(q): verdict = 'translated'; break
                ps = pieces(q)
                if not ps: continue
                if not all(norm(x) in after for x in ps):
                    verdict = 'mismatch'; break
            c[verdict] += 1
    out[g] = dict(c)
    s = c['steps']
    print(f"{g:38s} steps={s:3d} ok={c['ok']:3d} ({c['ok']/s:.0%})  no_quote={c['no_quote']:3d} mismatch={c['mismatch']:3d} translated={c['translated']:2d}  empty_after={c['empty_after']}")
