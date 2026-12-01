# -*- coding: utf-8 -*-
"""narr v4 self-needs (20 trajectories): the model returns question_needs and the chain in one JSON.
Per pass, the needs come from that pass's own reply. Two views are produced:
  raw        - the model output as is; the sealed narr4 checks are applied to it;
  normalized - program-only fixes, no new model output:
               packed target ids like "A/B/C" are split into one target per need;
               a read without any 【】 tag gets the row's target needs as its tag (for the ledger only).
CLI:
  python narr4s.py <inputs_dir> <raw_root> <out_dir> <tid,tid,...>
     <raw_root>/narr/<pass>/<tid>.json  (call records with 'parsed')
"""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_chain as sc
import narr3 as n3
import narr4

SPLIT = re.compile(r'[/／、,，]')


def messages(prompt, traj):
    """User template of the self-needs prompt has no {needs_text}; str.format ignores the extra key."""
    return narr4.narr_messages(prompt, traj, None)


def needs_of(parsed):
    q = (parsed or {}).get('question_needs')
    return q if isinstance(q, dict) else {}


def normalize(parsed):
    p = copy.deepcopy(parsed or {})
    fixes = {'split_targets': 0, 'tagged_reads': 0}
    for s in p.get('steps') or []:
        if not isinstance(s, dict):
            continue
        new_t = []
        for t in s.get('targets') or []:
            if isinstance(t, dict) and isinstance(t.get('need'), str) and SPLIT.search(t['need']):
                parts = [x.strip() for x in SPLIT.split(t['need']) if x.strip()]
                new_t += [dict(t, need=x) for x in parts]
                fixes['split_targets'] += 1
            else:
                new_t.append(t)
        s['targets'] = new_t
        read = str(s.get('read', '') or '')
        if read.strip() and not narr4.TAG_RE.search(read) and '返回后没有思考' not in read:
            ids = list(dict.fromkeys(t.get('need') for t in new_t if isinstance(t, dict) and t.get('need')))
            if ids:
                s['read'] = f"【{'/'.join(ids)}】" + read
                fixes['tagged_reads'] += 1
    return p, fixes


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    inputs, raw_root, out_dir, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    nroot = os.path.join(raw_root, 'narr')
    passes = sorted(d for d in os.listdir(nroot) if os.path.isdir(os.path.join(nroot, d)) and d.startswith('pass'))
    os.makedirs(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE'), exist_ok=True)

    def load(path):
        return (json.load(open(path, encoding='utf-8')).get('parsed') or {}) if os.path.exists(path) else {}

    raw_rep, norm_rep, needs_rep, fixes_rep = {}, {}, {}, {}
    for t in ids:
        traj = sc.parse_traj(open(os.path.join(inputs, t + '.md'), encoding='utf-8').read())
        L = [f"# {t}", '', f"题目：{traj['question']}", '']
        for p in passes:
            parsed = load(os.path.join(nroot, p, t + '.json'))
            needs = needs_of(parsed)
            needs_rep.setdefault(p, {})[t] = n3.check_needs(traj['question'], needs)
            raw_rep.setdefault(p, {})[t] = narr4.check(traj, needs, parsed)
            norm, fx = normalize(parsed)
            fixes_rep.setdefault(p, {})[t] = fx
            norm_rep.setdefault(p, {})[t] = narr4.check(traj, needs, norm)
            led, diag = narr4.build_ledger(traj, needs, norm)
            os.makedirs(os.path.join(out_dir, 'LEDGERS', p), exist_ok=True)
            json.dump({'needs': needs, 'ledger': led, 'diagnostics': diag},
                      open(os.path.join(out_dir, 'LEDGERS', p, t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            open(os.path.join(out_dir, 'LEDGERS', p, t + '.md'), 'w', encoding='utf-8', newline='\n').write(narr4.render_ledger_md(traj, needs, led, diag))
            chain = narr4.render_chain_md(traj, needs, {p: parsed})
            L += [chain.split('\n', 1)[1].replace(f"题目：{traj['question']}\n", '', 1), '']
        open(os.path.join(out_dir, 'CHAINS_FOR_CLAUDE', t + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))

    def totals(rep):
        out = {}
        for p, rs in rep.items():
            first = next(iter(rs.values()))
            out[p] = {k: sum(r[k] for r in rs.values()) for k in first if isinstance(first[k], int) and not isinstance(first[k], bool)}
            out[p]['coverage_ok_trajs'] = sum(1 for r in rs.values() if r['coverage_ok'])
        return out

    tot = totals(raw_rep)
    for p in passes:
        tot[p]['needs_valid'] = sum(1 for r in needs_rep[p].values() if r['valid'])
        tot[p]['needs_question_words_ok'] = sum(r['question_words_ok'] for r in needs_rep[p].values())
        tot[p]['needs_total'] = sum(r['n_needs'] for r in needs_rep[p].values())
    json.dump({'per_pass_totals': tot, 'normalized_totals': totals(norm_rep), 'fixes': fixes_rep, 'needs': needs_rep,
               'per_trajectory': raw_rep, 'per_trajectory_normalized': norm_rep},
              open(os.path.join(out_dir, 'NARR4S_CHECKS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'raw': tot, 'normalized': totals(norm_rep)}, ensure_ascii=False, indent=1))
