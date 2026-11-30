"""One fixed ruler for chain versions (Claude's acceptance scorer).

Reads per-step mechanisms (ideal vocabulary) and scores:
  1. the 10 ideal trajectories (106 steps): roles vs Claude's labels, per-mechanism hits, two-pass stability;
  2. V31 (26 trajectories): roles by deletion subtype, counted per step and per trajectory, with a
     trajectory-level bootstrap interval.

Usage:
  python score_ruler.py --format v21  --root <results root>         # rows carry a "mechanisms" list
  python score_ruler.py --format v201 --root <v20.1 work dir>       # mechanisms derived from v20.1 rows
Layout under root: {pilot8|holdout42|<any>}/results/<group>/<traj>/{a,b}.jsonl ; the script searches.
"""
import argparse, collections, glob, json, os, random, sys

CODEX = "C:/Users/24413/.codex/"
IDEAL = CODEX + "chain-ideal-v10-20261126/"
STAGES = CODEX + "chain-v31rerun-20261127/STAGE_TABLE.internal.jsonl"
CLS = {"有进展": "P", "改正": "P", "原地打转": "W", "重复核实": "W", "沿限定走": "E", "知错不改": "E",
       "坚持无据候选": "E", "无效排除": "E", "放过线索": "O"}
VOCAB = list(CLS) + ["自加限定"]


def role(ms):
    cl = {CLS[m] for m in ms if m in CLS}
    if "P" in cl:
        return "K" if cl & {"E", "O"} else "C"
    return "R" if cl & {"E", "O", "W"} else "K"


def find(root, group, traj, p):
    hits = glob.glob(f"{root}/**/results/{group}/{traj}/{p}.jsonl", recursive=True)
    hits = [h for h in hits if "holdout_stab8" not in h] or hits
    return hits[0] if hits else None


def mechs_v201(rows):
    from ledger_v201 import searches_for
    out, restr = {}, set()
    for i, r in enumerate(rows):
        before = rows[i - 1]["ledger_after"] if i else {"conflicts": [], "rejected": []}
        t, ev, m = r["intent"], r["state_changes"], set()
        prog = any(e["type"] in ("新候选", "确认", "回头采纳", "新证据重开已排除") for e in ev) or \
            any(e["type"] == "否定" and e.get("verdict") == "成立" for e in ev)
        if prog: m.add("有进展")
        if any(e["type"] == "回头采纳" for e in ev): m.add("改正")
        if t["queries"] and t["repeat_of"] is not None and not prog: m.add("原地打转")
        if t["queries"] and t.get("recheck_confirmed") and not prog: m.add("重复核实")
        added = {x["term"].casefold().strip() for x in t.get("self_constraints", [])}
        if added: m.add("自加限定")
        if added & restr and not prog: m.add("沿限定走")
        restr = added
        if any(searches_for(t, c["object"]) for c in before["conflicts"]): m.add("知错不改")
        if any(e.get("code") == "revisit_rejected_no_new_evidence" for e in ev): m.add("坚持无据候选")
        if any(e["type"] == "否定" and (e.get("verdict") == "不成立" or e.get("in_question") is False) for e in ev):
            m.add("无效排除")
        if r["unheeded"]: m.add("放过线索")
        out[str(r["step"])] = m
    return out


def mechs_v21(rows):
    return {str(r["step"]): set(r["mechanisms"]) for r in rows}


def load(root, fmt, group, traj, p):
    f = find(root, group, traj, p)
    if not f:
        return None
    rows = [json.loads(l) for l in open(f, encoding="utf-8")]
    return (mechs_v21 if fmt == "v21" else mechs_v201)(rows)


def ideal(root, fmt):
    lab = {**json.load(open(IDEAL + "IDEAL_LABELS.internal.json", encoding="utf-8"))["labels"],
           **json.load(open(IDEAL + "HOLDOUT_LABELS.internal.json", encoding="utf-8"))["labels"]}
    fields = json.load(open(IDEAL + "IDEAL_CHAIN_FIELDS.internal.json", encoding="utf-8"))
    per = collections.defaultdict(lambda: [0, 0, 0])
    print("== 理想链 10 条（106 步）")
    tot = [0, 0, 0, 0, 0]
    for s in ("main", "holdout"):
        ok = n = flips = stable = nb = 0
        for q in fields[s]:
            A = load(root, fmt, "BCP10", q, "a")
            B = load(root, fmt, "BCP10", q, "b")
            if A is None:
                print("  缺", q); continue
            for t, lab_t in lab[q].items():
                got = A.get(t, set()); ri, rg = role(lab_t), role(got)
                n += 1; ok += ri == rg; flips += {ri, rg} == {"C", "R"}
                if B is not None:
                    nb += 1; stable += rg == role(B.get(t, set()))
                for k in VOCAB:
                    a, b = k in lab_t, k in got
                    per[k][0 if a and b else 1 if b else 2] += (a or b)
        print(f"  {s:8} 角色 {ok}/{n}  C↔R 判反 {flips}  两遍角色一致 {stable}/{nb}")
        tot = [tot[0] + ok, tot[1] + n, tot[2] + flips, tot[3] + stable, tot[4] + nb]
    print(f"  合计     角色 {tot[0]}/{tot[1]}  C↔R 判反 {tot[2]}  两遍角色一致 {tot[3]}/{tot[4]}")
    print("  机制            理想有  抓到  漏  多报")
    for k, (tp, fp, fn) in sorted(per.items(), key=lambda x: -(x[1][0] + x[1][2])):
        print(f"  {k:10} {tp + fn:6} {tp:5} {fn:4} {fp:5}")


def v31(root, fmt, boot=2000):
    st = [json.loads(l) for l in open(STAGES, encoding="utf-8")]
    rows = []
    for r in st:
        if r["class"] != "A" or r["subtype"] not in ("重做", "绕过"):
            continue
        A = load(root, fmt, "V31", r["trajectory_id"], "a")
        if A is None:
            print("  缺", r["trajectory_id"]); continue
        rows.append((r["trajectory_id"], r["subtype"], role(A.get(str(r["steps"][0]), set()))))
    print("== V31 A 类（原轨迹答对）：重做 = 删了要重做（需要）；绕过 = 删了也没事（可省）")
    for sub in ("重做", "绕过"):
        xs = [x for x in rows if x[1] == sub]
        c = collections.Counter(x[2] for x in xs); n = len(xs)
        print(f"  {sub} {n} 步 / {len({x[0] for x in xs})} 条轨迹：C {c['C']}（{100*c['C']/n:.0f}%） R {c['R']}（{100*c['R']/n:.0f}%） K {c['K']}")
    # trajectory-level bootstrap of the gap  R%(绕过) - R%(重做)  and  C%(重做) - C%(绕过)
    trajs = sorted({x[0] for x in rows}); rng = random.Random(0)
    def gap(sample):
        sel = [x for t in sample for x in rows if x[0] == t]
        def rate(sub, r):
            xs = [x for x in sel if x[1] == sub]
            return sum(x[2] == r for x in xs) / len(xs) if xs else float("nan")
        return rate("绕过", "R") - rate("重做", "R"), rate("重做", "C") - rate("绕过", "C")
    g = [gap([rng.choice(trajs) for _ in trajs]) for _ in range(boot)]
    for i, name in enumerate(("R 差（绕过−重做）", "C 差（重做−绕过）")):
        v = sorted(x[i] for x in g if x[i] == x[i])
        lo, hi = v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]
        print(f"  {name}: {100*gap(trajs)[i]:.0f} 个百分点，按轨迹重抽 95% 区间 [{100*lo:.0f}, {100*hi:.0f}]")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--format", choices=("v21", "v201"), required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--code", help="dir with ledger_v201.py (for --format v201)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.code: sys.path.insert(0, a.code)
    ideal(a.root, a.format)
    v31(a.root, a.format)
