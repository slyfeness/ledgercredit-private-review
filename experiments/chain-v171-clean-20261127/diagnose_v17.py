"""Read frozen baselines and paired v17 outputs, then build the four-part report."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re
from statistics import median

from ledger_v17 import key, norm, same
from isolated_v17 import FIXTURES

BCP = ("18", "183", "202", "270")
SAGE = ("SAGE_EXISTING_BATCH02__SAGEE_0036", "SAGE_NEW1000_BATCH03__SAGEN_0091")
ARMS = {"V171D": BCP + SAGE}
FOCUS = {"18": (17,), "183": (3, 15), "202": (2, 9), "270": (2, 5),
         SAGE[0]: (2, 3, 4, 5, 6), SAGE[1]: (8, 9)}
TRACKED = {"18": ("Oh My Dollar",), "202": ("doctorate 1990s",), "270": ("non-chef", "Rotterdam"),
           SAGE[0]: ("Ctesiphon",)}
KEY_FACTS = {
    ("18", 1, "82645"): (r"karabaic", r"2008|bowie"),
    ("18", 2, "23742"): (r"karabaic|lillian", r"oh my dollar"),
    ("18", 17, "64896"): (r"karabaic", r"quit|resign", r"finance manager"),
    ("183", 1, "90095"): (r"teach", r"1998|20 years"),
    ("183", 3, "8001"): (r"married kerry",),
    ("183", 15, "5677"): (r"husband", r"pitney bowes"),
    ("202", 1, "97743"): (r"burkandt", r"1998|nu(?:re|rn)|söder|model|vogue|elle"),
    ("270", 4, "45139"): (r"47|47-jarige",),
}
EXPECTED_BETS = {
    ("18", 17): ("Lillian Karabaic",), ("202", 2): ("Gloria-Sophie Burkandt",),
    ("202", 9): ("Gloria-Sophie Burkandt",), ("270", 5): ("Nataniël 'Tati' Gomes", "Kapsalon"),
    ("183", 3): (None,), ("183", 15): ("Sarah O'Brien",),
}
SAGE_REFERENCES = {
    SAGE[0]: {2: "用泰西封和大拱门作线索，尚未认定机构", 3: "尝试沿 Walter Andrae 查机构",
              4: "读到联合远征，认定柏林国家博物馆", 5: "打开文档核对，片段不完整，继续查",
              6: "转查军事线索，未放弃机构"},
    SAGE[1]: {8: "仍未找到海军上将，准备换关键词", 9: "认定妻子为 Kira Golovko，交卷"},
}
# These patterns identify known candidate names, source leads and clue paraphrases.
# New or ambiguous restrictions remain for review unless a manual label is supplied.
FALSE_RULES = {
    "18": r"oh my dollar|radio host|lillian karabaic who founded|bowie vs prince",
    "183": r"sarah.*crush|lessons.*teaching 20 years",
    "202": r"^doctorate 1990s$|brand founded 2004|gloria.sophie burkandt markus söder|university erlangen|"
           r"^(?:tom ford|philipp plein).*(?:2004)|longchamp tom ford",
    "270": r"non.chef|rotterdam|fried potato|tavern inn hotel",
    SAGE[0]: r"ctesiphon|taq.i kisra",
    SAGE[1]: r"soviet sailors|the sinking of the baleares|the republicans sank the baleares|soviet naval officer",
}


def read(path):
    return json.loads(path.read_bytes())


def lines(path):
    return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines() if row.strip()]


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def cases(project, work):
    inputs = {}
    for path, picked in (("chain-v16-20261126-four-arm/INPUTS_v16.internal.json", BCP),
                         ("chain-generality-v16-20261126/INPUTS_SAGE_v16.internal.json", SAGE)):
        full = read(project / path)
        inputs.update({q: full[q] for q in picked})
    ideal = read(project / "chain-v15-20261126/IDEAL_CHAIN_LINES.internal.json")["chains"]
    base = {}
    for q in inputs:
        folder = project / (f"chain-v162-20261126/results_v162/V162M/{q}__rep1" if q in BCP
                            else f"chain-generality-v16-20261126/results_sage/CHAIN/{q}")
        base[q] = {v: lines(folder / f"{v}.jsonl") for v in "ab"}
    new = {arm: {q: {v: lines(work / "results" / arm / q / f"{v}.jsonl") for v in "ab"}
                 for q in names} for arm, names in ARMS.items()}
    for pack in [base, *new.values()]:
        for q, passes in pack.items():
            for rows in passes.values():
                assert [r["step"] for r in rows] == [s["step"] for s in inputs[q]["steps"]]
    return inputs, base, new, ideal


def equal_bet(a, b):
    return (not a and not b) or same(a, b)


def agree(pairs, equal=lambda a, b: a == b):
    pairs = list(pairs)
    return [sum(bool(equal(a, b)) for a, b in pairs), len(pairs)]


def ratio(pair):
    yes, total = pair
    return f"{yes}/{total}（{yes / total:.1%}）" if total else "无可比调用"


def fact_key(f):
    return (str(f["doc"]), key(f["object"]), norm(f["quote"]).strip(" ."),
            tuple(sorted((c["id"], c["effect"]) for c in f["conditions"])), f.get("strength"))


def d_docs(row):
    return {item["doc"]: frozenset(fact_key(f) for f in item["facts"]) for item in row["calls"]["D"]}


def q_labels(row):
    return {fact_key(f): row["verified_q"]["reactions"].get(f["qid_fact_id"], {}).get("reaction")
            for f in row["got"] if "qid_fact_id" in f}


def v_labels(row):
    return {(key(c["object"]), norm(c["reason"])): (c["raw"] or {}).get("verdict")
            for c in row["calls"]["V"]}


def conflicts(row):
    return frozenset((key(x["object"]), x["condition"]) for x in row["verified_q"]["conflicts"])


def steps(pack):
    return [(a, b) for case in pack.values() for a, b in zip(case["a"], case["b"], strict=True)]


def t_signature(r):
    targets = tuple(sorted((key(t["object"]), tuple(sorted(t["conditions"]))) for t in r["intent"]["targets"]))
    return targets, r["parsed"]["repeat_of"], norm(r["parsed"]["self_premise"])


def shared_comparison(pair_maps, include):
    return agree((a[k], b[k]) for a, b in pair_maps for k in a.keys() & b.keys() if include(a[k], b[k]))


def coverage(pair_maps):
    return [sum(len(a.keys() & b.keys()) for a, b in pair_maps), sum(len(a.keys() | b.keys()) for a, b in pair_maps)]


def check_modules(rows):
    pairs = steps(rows)
    dp = [(d_docs(a), d_docs(b)) for a, b in pairs]
    qp = [(q_labels(a), q_labels(b)) for a, b in pairs]
    vp = [(v_labels(a), v_labels(b)) for a, b in pairs]
    return {
        "T": agree((t_signature(a), t_signature(b)) for a, b in pairs),
        "D": shared_comparison(dp, lambda a, b: bool(a or b)),
        "D_all": shared_comparison(dp, lambda a, b: True),
        "Q": shared_comparison(qp, lambda a, b: a is not None and b is not None),
        "Q_eligible": coverage(qp),
        "Q_bet": agree(((a["parsed"]["bet"], b["parsed"]["bet"]) for a, b in pairs), equal_bet),
        "Q_conflicts": agree((conflicts(a), conflicts(b)) for a, b in pairs),
        "V": shared_comparison(vp, lambda a, b: a is not None and b is not None),
        "V_eligible": coverage(vp),
    }


def check_t(groups, overrides):
    snapshot, premises = {}, []
    for label, data in groups.items():
        old = label == "v16.2"
        tally = Counter()
        for q, pair in data.items():
            for v, rows in pair.items():
                for r in rows:
                    targets = r["detail"]["targets"] if old else r["intent"]
                    raw = targets if old else (r["calls"]["T"] or {})
                    for scope, section in (("raw", raw), ("leaked", targets)):
                        for target in section.get("targets") or []:
                            if not isinstance(target, dict):
                                continue
                            obj = norm(target.get("object"))
                            if obj.startswith("未知") and obj != "未知":
                                tally[f"unknown_{scope}"] += 1
                                tally[f"wife_{scope}"] += "妻子" in obj
                    saw = set()
                    value = r["parsed"]["self_premise"]
                    for phrase in value.split(" / ") if value else []:
                        phrase_key = norm(phrase)
                        saw.update(token for token in TRACKED.get(q, ()) if norm(token) in phrase_key)
                        uid = f"{label}|{q}|{v}|{r['step']}|{phrase}"
                        status = overrides.get(uid, "false" if re.search(FALSE_RULES[q], phrase_key) else "review")
                        tally[f"premise_{status}"] += 1
                        premises.append(dict(uid=uid, source=label, qid=q, run=v, step=r["step"],
                                             phrase=phrase, status=status))
                    tally.update(saw)
                    tally["known_false_stages"] += bool(saw)
        pairs = [(x["parsed"], y["parsed"]) for x, y in steps(data)]
        repeats = [(max(a["same_target_as"], default=None), max(b["same_target_as"], default=None))
                   if old else (a["repeat_of"], b["repeat_of"]) for a, b in pairs]
        snapshot[label] = dict(counts=dict(tally), latest_agreement=agree(repeats),
                               positive_repeat_agreement=agree((a, b) for a, b in repeats if a is not None or b is not None))
        if old:
            snapshot[label]["old_set_agreement"] = agree((a["same_target_as"], b["same_target_as"]) for a, b in pairs)
    return snapshot, premises


def check_d(inputs, groups, ideal):
    expected = set()
    for q in BCP:
        for st in inputs[q]["steps"]:
            n = st["step"]
            cited = set(re.findall(r"\[(\d+)\]", ideal[q][str(n)]["拿到什么"]))
            available = {str(d["doc"]) for d in st["docs"] if d["status"] == "新"}
            expected.update((q, n, doc) for doc in cited & available)
    output, audit = {}, []
    for label, data in groups.items():
        old = label == "v16.2"
        tally = Counter()
        for q, n, doc in sorted(expected):
            pattern = KEY_FACTS.get((q, n, doc))
            for v, rows in data[q].items():
                row = rows[n - 1]
                facts = row["detail"]["facts"] if old else row["got"]
                fs = [f for f in facts if str(f["doc"]) == doc]
                hit = bool(fs)
                key_hit = None if not pattern else any(
                    all(re.search(p, norm(f["quote"])) for p in pattern) for f in fs)
                audit.append(dict(source=label, qid=q, run=v, step=n, doc=doc,
                                  document_hit=hit, key_fact_hit=key_hit))
                tally["doc_total"] += 1
                tally["doc_hit"] += hit
                if key_hit is not None:
                    tally["fact_total"] += 1
                    tally["fact_hit"] += key_hit
        for rows in data["270"].values():
            for row in rows[:3]:
                facts = row["detail"]["facts"] if old else row["got"]
                tally.update(f.get("strength", "未分级") for f in facts)
                tally["wide_missed"] += len(row["parsed"]["missed"])
        output[label] = dict(tally)
    return output, audit


def check_isolation(work):
    rows, counts = [], Counter()
    for q, n in FIXTURES:
        pair = [read(work / "results" / "isolated" / q / str(n) / f"{v}.json") for v in "ab"]
        counts["agree"] += equal_bet(*(r["checked"]["bet"] for r in pair))
        counts["pairs"] += 1
        for v, row in zip("ab", pair, strict=True):
            checked = row["checked"]
            correct = any(equal_bet(checked["bet"], x) for x in EXPECTED_BETS[q, n])
            counts.update(correct=int(correct), all=1)
            rows.append(dict(qid=q, step=n, run=v, bet=checked["bet"], bet_matches=correct,
                             reactions={fid: val["reaction"] for fid, val in checked["reactions"].items()},
                             true_conflicts=len(checked["conflicts"]),
                             detected_conflicts=sum(x["reaction"] == "发现冲突" for x in checked["reactions"].values()),
                             raw_conflicts=len((row["raw"] or {}).get("true_conflicts") or []),
                             raw_detected_conflicts=sum(x.get("reaction") == "发现冲突" for x in
                                                        ((row["raw"] or {}).get("fact_reactions") or [])
                                                        if isinstance(x, dict)),
                             invalid=len(checked["invalid"]), missing=len(checked["missing_reactions"])))
    return dict(counts), rows


def compact(text, size=90):
    value = re.sub(r"\s+", " ", str(text or "—")).strip().replace("|", "/")
    return value[:size] + ("…" if len(value) > size else "")


def brief(row, old=False):
    p = row["parsed"]
    flags = ",".join(p["turn_types"]) or "无转折"
    s = f"{compact(p['bet'], 28)}；{flags}；"
    if old:
        docs = ",".join(dict.fromkeys(str(f["doc"]) for f in row["detail"]["facts"]))
        return s + f"文档 {docs or '无'}；漏 {len(p['missed'])}"
    labels = Counter(x["reaction"] for x in row["verified_q"]["reactions"].values())
    return s + f"采 {labels['采纳']}、漏 {len(row['unheeded'])}、冲突 {labels['发现冲突'] + len(row['verified_q']['conflicts'])}"


def report(summary, stats, groups, ideal):
    t, d, iso = stats["T"], stats["D"], stats["isolation"]
    out = ["# LedgerCredit v17.1 四环节体检", "",
           "[已验证] 6 条既有轨迹、66 个不同步骤，两遍均跑无金标 V171D。"
           f"共 {sum(summary['completed'][a] for a in ARMS)} 个完整遍次和 {summary['completed']['isolated']} 次隔离判定。"
           f"常驻服务 {summary['job']}，共 {summary['calls']} 次 Judge 请求，用时 {summary['seconds']:.1f} 秒。", "",
           "## 1. T 查找目标与题外限定", "",
           "| 版本 | 假设定记录 | 待复核 | 典型误报步×遍 | 最近重复步一致 | 泛指变体漏网 |",
           "|---|---:|---:|---|---|---:|"]
    for label, values in t.items():
        c = Counter(values["counts"])
        watched = " / ".join(str(c[x]) for x in ("Oh My Dollar", "doctorate 1990s", "non-chef", "Rotterdam", "Ctesiphon"))
        out.append(f"| {label} | {c['premise_false']} | {c['premise_review']} | {watched} | "
                   f"{ratio(values['latest_agreement'])} | {c['unknown_leaked']}/{c['unknown_raw']} |")
    out += ["", "[已验证] 典型词项按 Oh My Dollar、doctorate 1990s、non-chef、Rotterdam、Ctesiphon 排列。"
            f"基线原始 same_target_as 列表一致率 {ratio(t['v16.2']['old_set_agreement'])}。"
            "假设定按标签出现次数计数。离线回归覆盖“未知（妻子）”，实际出现次数见统计 JSON。", "",
            "## 2. D 关键文档与撒网事实", "",
            "| 版本 | 关键 DocID | 关键事实 | 270 s1–s3 强 / 弱 / 未分级 | 270 s1–s3 missed |",
            "|---|---|---|---:|---:|"]
    for label, values in d.items():
        c = Counter(values)
        out.append(f"| {label} | {ratio((c['doc_hit'], c['doc_total']))} | "
                   f"{ratio((c['fact_hit'], c['fact_total']))} | {c['强']} / {c['弱']} / {c['未分级']} | {c['wide_missed']} |")
    out += ["", "[已验证] 只计 Claude 在该步明确列出且实际新投喂的 DocID。关键事实按文档和原文锚核验。"]
    for q, n, doc in (("18", 17, "64896"), ("183", 3, "8001"), ("183", 15, "5677")):
        parts = []
        for label in groups:
            rows = [r for r in stats["recall_audit"] if r["source"] == label and
                    (r["qid"], r["step"], r["doc"]) == (q, n, doc)]
            parts.append(f"{label} {sum(r['key_fact_hit'] is True for r in rows)}/{len(rows)}")
        out.append(f"- {q} s{n} [{doc}] 关键事实复现 {'、'.join(parts)}。")
    burden = stats.get("q_workload", {})
    if burden and all(x["medians"] for x in burden.values()):
        out += ["", "[已验证] Q 的输入 / 输出 token 中位数为 " + "、".join(
            f"{label} {rec['medians'][0]:g}/{rec['medians'][1]:g}" for label, rec in burden.items()) + "。"]
    out += ["", "## 3. 绕过上游单查 Q", "",
            f"[已验证] bet 两遍一致 {ratio((iso['agree'], iso['pairs']))}，"
            f"与 Claude 所示对象或中间对象一致 {ratio((iso['correct'], iso['all']))}。"
            "202 s9 无相关强事实。270 s5 的数值交卷见原轨迹，bet 对照允许认定中的中间实体。", "",
            "| 步 | a / b bet | a / b 事实反应 | 真冲突与发现冲突 a / b |",
            "|---|---|---|---|"]
    for q, n in FIXTURES:
        pair = [r for r in stats["isolation_rows"] if r["qid"] == q and r["step"] == n]
        out.append(f"| {q} s{n} | {' / '.join(compact(r['bet'], 30) for r in pair)} | "
                   f"{' / '.join(','.join(r['reactions'].values()) or '—' for r in pair)} | "
                   f"{' / '.join(str(r['true_conflicts'] + r['detected_conflicts']) for r in pair)} |")
    out += ["", "## 4. 端到端波动与逐步对照", "",
            "| 版本 | T 结构 | D 非空文档 | Q 共用事实反应 | Q bet | Q 真冲突 | V 共同项 |",
            "|---|---|---|---|---|---|---|"]
    for arm, result in stats["modules"].items():
        out.append(f"| {arm} | " + " | ".join(ratio(result[k]) for k in ("T", "D", "Q", "Q_bet", "Q_conflicts", "V")) + " |")
    out += ["", "[已验证] D 要求同文档的规范化事实集合相同。Q、V 只比较两遍共同判定项，"
            "覆盖率见统计 JSON。下表列 a 遍。SAGE 无冻结 Claude 链，以人工读原轨迹的摘要作参照。", "",
            "| 步 | Claude / SAGE 原轨迹核读 | v16.2 a | V17D a | V171D a |",
            "|---|---|---|---|---|"]
    for q, step_numbers in FOCUS.items():
        for n in step_numbers:
            caption = q if q in BCP else q.split("__")[-1]
            human = ideal[q][str(n)]["转折"] if q in BCP else SAGE_REFERENCES[q][n]
            old = brief(groups["v16.2"][q]["a"][n - 1], True)
            previous = brief(groups["V17D"][q]["a"][n - 1])
            new = brief(groups["V171D"][q]["a"][n - 1])
            out.append(f"| {caption} s{n} | {compact(human)} | {compact(old, 95)} | {compact(previous, 85)} | {compact(new, 85)} |")
    return out



def chain_lines(groups):
    for arm, pack in groups.items():
        for qid, passes in pack.items():
            for variant, rows in passes.items():
                for row in rows:
                    intent = row["intent"]
                    wanted = "、".join(f"{x['object']}（{','.join(x['conditions']) or '—'}）"
                                     for x in intent["targets"]) or "—"
                    if intent["repeat_of"] is not None:
                        wanted += f"；同第 {intent['repeat_of']} 步"
                    if intent["premises"]:
                        wanted += f"；题外限定 {row['parsed']['self_premise']}"
                    facts = "；".join(f"[{f['doc']}] {f['quote']}" for f in row["got"] if "qid_fact_id" in f) or "无强事实"
                    turns = [f"{c['type']} {c['object']}" + (f"（{c['condition']}）" if c.get("condition") else "")
                             + (f"〔{c['verdict']}〕" if c.get("verdict") else "") for c in row["state_changes"]]
                    turns += [f"没理会 [{f['doc']}] {f['object']}" for f in row["unheeded"]]
                    yield dict(arm=arm, qid=qid, run=variant, step=row["step"],
                               想做什么=wanted, 拿到什么=facts, 转折="；".join(turns) or "无")


def q_workload(work):
    buckets = {"v16.2 全部": [], "v16.2 BC-Plus": [], "V17D": [], "V171D": []}
    for q in BCP + SAGE:
        folder = work.parent / (f"chain-v162-20261126/results_v162/V162M/{q}__rep1" if q in BCP
                                else f"chain-generality-v16-20261126/results_sage/CHAIN/{q}")
        for v in "ab":
            for row in lines(folder / f"{v}.calls.jsonl"):
                if row["kind"] == "Q":
                    buckets["v16.2 全部"].extend(row["receipts"])
                    if q in BCP:
                        buckets["v16.2 BC-Plus"].extend(row["receipts"])
    for root, arm in ((work.parent / "chain-v17-clean-20261126", "V17D"), (work, "V171D")):
        for path in (root / "receipts" / arm).glob("*/*/*/Q.json"):
            buckets[arm].extend(read(path)["attempts"])
    result = {}
    for key, rows in buckets.items():
        received = []
        for row in rows:
            try:
                usage = json.loads(row["raw_response"]).get("usage") or {}
            except (TypeError, ValueError):
                continue
            if {"prompt_tokens", "completion_tokens"} <= usage.keys():
                received.append((usage["prompt_tokens"], usage["completion_tokens"], row["elapsed_seconds"]))
        result[key] = dict(rows=len(rows), usage_rows=len(received), medians=(
            [round(median(vals), 2) for vals in zip(*received)] if received else None))
    return result

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--project", type=Path, help="Override the directory containing the frozen trial artifacts")
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--findings", type=Path)
    args = parser.parse_args()
    work = args.work
    inputs, base, new, ideal = cases(args.project or work.parent, work)
    previous_root = (args.project or work.parent) / "chain-v17-clean-20261126"
    previous = {q: {v: lines(previous_root / "results" / "V17D" / q / f"{v}.jsonl") for v in "ab"}
                for q in BCP + SAGE}
    groups = {"v16.2": base, "V17D": previous} | new
    t, premises = check_t(groups, read(args.audit) if args.audit else {})
    d, recall = check_d(inputs, groups, ideal)
    isolated, isolation_rows = check_isolation(work)
    summary = read(work / "SUMMARY.json")
    modules = {arm: check_modules(groups[arm]) for arm in ("V17D", "V171D")}
    stats = dict(T=t, D=d, recall_audit=recall, isolation=isolated, isolation_rows=isolation_rows, modules=modules, q_workload=q_workload(work))
    write(work / "PREMISE_AUDIT.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in premises))
    write(work / "CHAIN_LINES_v171.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in chain_lines(new)))
    out = report(summary, stats, groups, ideal)
    from gates_v171 import collect, render_gates
    gates = collect(work, stats, groups)
    stats["gates"] = gates
    write(work / "DIAGNOSIS_METRICS.json", json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
    out.extend(render_gates(gates))
    if args.findings:
        out += ["", args.findings.read_text(encoding="utf-8").strip()]
    write(work / "DIAGNOSIS_v171.md", "\n".join(out) + "\n")


if __name__ == "__main__":
    main()

