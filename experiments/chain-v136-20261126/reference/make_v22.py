# -*- coding: utf-8 -*-
"""Build credit_v22.py from credit_v211.py with exact, minimal replacements (v2.2).
With route_errors=False, e3_diagnostic=False, gate_two_pass=False the result equals v2.1.1 exactly."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "credit_v211.py"), encoding="utf-8").read()


def replace_once(text, old, new):
    assert text.count(old) == 1, old[:70]
    return text.replace(old, new)


src = replace_once(src, '"""LedgerCredit v2.1.1 credit module (reference implementation of SPEC_v2.1.md + v2.1.1 patch).',
'''"""LedgerCredit v2.2 credit module (SPEC_v2.2.md; on top of v2.1.1).

v2.2 changes (each behind a flag; all flags off reproduces v2.1.1 exactly):
1. route_errors: wrong-route errors E_route from ledger_v135 labels 知错不改 / 坚持无据候选 / 沿限定走
   (decision of query t -> unit t). One charge per unit; all route errors of a trajectory share one budget
   psi*eta*w_A, the j-th taking (1-gamma_o)*gamma_o^(j-1) of it. They replace O3 (冲突不改) and the waste tag
   自加限定(连续).
2. e3_diagnostic: unsupported assertions are diagnostics only (no E3).
3. gate_two_pass: a negative event (E/O/W) of pass a counts only if pass b has an event of the same family on
   the same unit; positive events come from pass a alone. Used when a trajectory carries records_b/derived_b.
Uptake (which facts were taken up) is decided by ledger_v135 and arrives in the records' verdicts.

v2.1.1 notes:''')

src = replace_once(src, '''    infeasible="drop",
)''', '''    infeasible="drop",
    route_errors=True,      # v2.2: wrong-route errors (ledger_v135 labels)
    e3_diagnostic=True,     # v2.2: unsupported assertions are diagnostics only
    gate_two_pass=True,     # v2.2: negative events need both passes (when pass b is supplied)
)
ROUTE_LABELS = ("知错不改", "坚持无据候选", "沿限定走")''')

src = replace_once(src, '''    run_conflict = run_ready = run_restrict = 0
''', '''    run_conflict = run_ready = run_restrict = 0
    route_count = 0
''')

src = replace_once(src, '''        if "冲突不改" in labels:
            ans = ch.get("answer")''', '''        route = [x for x in ROUTE_LABELS if x in labels] if pr["route_errors"] else []
        if route:
            R[t].append((pr["psi"] * eta * wA * (1 - g_) * g_ ** route_count, "错误路线:" + "、".join(route)))
            route_count += 1
        if "冲突不改" in labels and not pr["route_errors"]:
            ans = ch.get("answer")''')

src = replace_once(src, '''            if toks and any(tk in used_text for tk in toks) and n_e3 < 2:
                R[up].append((pr["psi"] * eta * wmin * 0.5, "无据断言(被用于决策)"))
                n_e3 += 1''', '''            if toks and any(tk in used_text for tk in toks) and n_e3 < 2:
                if pr["e3_diagnostic"]:
                    DIAG[up].append("（诊断）无据断言被用于决策")
                else:
                    R[up].append((pr["psi"] * eta * wmin * 0.5, "无据断言(被用于决策)"))
                n_e3 += 1''')

src = replace_once(src, '''        if run_restrict >= 2:
            wl.add("自加限定(连续)")''', '''        if run_restrict >= 2 and not pr["route_errors"]:
            wl.add("自加限定(连续)")''')

src = replace_once(src, '''def credit_for_group(trajs, params=PARAMS):''', '''def event_family(tag):
    for prefix, fam in (("浪费", "W"), ("错误路线", "route"), ("无效排除", "excl"), ("排除正确答案", "excl"),
                        ("没用", "O1"), ("冲突不改", "O3"), ("有证据不交卷", "O4"), ("无据断言", "E3")):
        if tag.startswith(prefix):
            return fam
    return tag


def gate_two_pass(R_a, R_b):
    """Keep a negative event of pass a only if pass b has one of the same family on the same unit."""
    out = {}
    for u, items in R_a.items():
        fams_b = {event_family(t) for _, t in R_b.get(u, [])}
        kept = [(m, t) for m, t in items if event_family(t) in fams_b]
        if kept:
            out[u] = kept
    return out


def credit_for_group(trajs, params=PARAMS):''')

src = replace_once(src, '''        units, P, R, D = extract_events(tr["records"], tr["derived"], tr["conds"], tr["outcome"], has_final,
                                        tr.get("costs"), tr.get("gold"), params)
        waste = sum(''', '''        units, P, R, D = extract_events(tr["records"], tr["derived"], tr["conds"], tr["outcome"], has_final,
                                        tr.get("costs"), tr.get("gold"), params)
        if params["gate_two_pass"] and tr.get("records_b") is not None and tr.get("derived_b") is not None:
            _, _, R_b, _ = extract_events(tr["records_b"], tr["derived_b"], tr["conds"], tr["outcome"], has_final,
                                          tr.get("costs"), tr.get("gold"), params)
            R = gate_two_pass(R, R_b)
        waste = sum(''')

open(os.path.join(HERE, "credit_v22.py"), "w", encoding="utf-8", newline="\n").write(src)
print("written credit_v22.py")
