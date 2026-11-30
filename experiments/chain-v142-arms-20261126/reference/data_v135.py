# -*- coding: utf-8 -*-
"""Load the 44 v13.4 chains (both passes) for the v13.5 / v2.2 reference (PRIVATE paths, no dataset content here).
Returns text and next-thinking text are rebuilt from the recorded Judge requests:
- returns_text[t]: sentences of the new documents sent to Q2 at step t (documents seen before were already
  in the text of an earlier step, so gold-first-seen and assertion checks are unchanged; the one known
  difference is 527 step 8, a diagnostic-only assertion);
- next_text[t]: the next thinking + next query (+ final answer) sent to Q3 at step t."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODEX = os.environ.get("LEDGER_CODEX", "C:/Users/24413/.codex")
STATE = f"{CODEX}/chain-v134-scale-20261125/results_v134/STATE"
META14 = f"{CODEX}/chain-v122-all14-20261125/input/METADATA.json"
REFDIR = f"{CODEX}/chain-v113-holdout-20261124"
REF_IDS = ["205", "18", "853", "270", "301", "183"]
sys.path.insert(0, HERE)
import test_credit_v2 as TT  # noqa: E402  (groups(), gold, token proxy)


def req(call):
    it = call[0] if isinstance(call, list) else call
    return json.loads(it["attempts"][0]["receipt"]["request"]["messages"][1]["content"])


def ids():
    return sorted([d.split("__")[0] for d in os.listdir(STATE)], key=int)


def rows(q, v):
    return [json.loads(l) for l in open(f"{STATE}/{q}__rep1/{v}.jsonl", encoding="utf-8")]


def inputs(q, rs):
    q1 = req(rs[0]["calls"]["Q1"])
    question = q1["题目原文"]
    conds = [c["id"] for c in q1["条件清单"]]
    returns_text, next_text = {}, {}
    for r in rs:
        sents = []
        for call in r["calls"]["Q2"]:
            for d in req(call)["返回句子"]:
                sents += [s["text"] for s in d["sentences"]]
        returns_text[r["step"]] = " ".join(sents)
        u3 = req(r["calls"]["Q3"])
        th = " ".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in (u3.get("下一轮思考") or []))
        next_text[r["step"]] = th + " " + " ".join(map(str, u3.get("下一次查询") or [])) + " " + str(u3.get("正式答案") or "")
    meta = json.load(open(META14, encoding="utf-8"))
    t_belief = meta.get(q, {}).get("t_belief")
    return question, conds, returns_text, next_text, t_belief


def load_all():
    grp, gold = TT.groups()
    out = {}
    for q in ids():
        for v in "ab":
            rs = rows(q, v)
            question, conds, rt, nt, tb = inputs(q, rs)
            record = {"query_id": q, "group": grp[q], "conditions": conds, "steps": [r["record"] for r in rs]}
            out[(q, v)] = dict(record=record, returns_text=rt, next_text=nt, question=question, t_belief=tb,
                               gold=gold.get(q), group=grp[q], stored_derived=[r["derived"] for r in rs])
    return out, grp, gold


def load_ref(q):
    return json.load(open(f"{REFDIR}/REF_{q}.json", encoding="utf-8"))
