# -*- coding: utf-8 -*-
"""Fill chain facts into the hand references, check sentence ids, derive state/mechanisms, render REF_<q>.md/json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ledger_v112 as L
from refs_v11 import REFS

HERE = Path(__file__).parent
V10 = Path(r"C:\Users\24413\.codex\chain-state-v10-20261124")
V81 = Path(r"C:\Users\24413\.codex\chain-reader-v81-20261124")
conds = json.loads((V10 / "CONDITIONS_v10.json").read_text(encoding="utf-8"))
gold = json.loads((V81 / "grading_all.internal.json").read_text(encoding="utf-8"))["gold"]
belief = {}
for line in (V81 / "BELIEF.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    if r["run"] == "R1":
        belief[r["query_id"]] = r["t_belief"]


def text_of(x):
    if isinstance(x, list):
        return " ".join(i.get("text", "") if isinstance(i, dict) else str(i) for i in x)
    return x or ""


problems = []
for q, ref in REFS.items():
    prep = json.loads((V10 / "prepared" / f"{q}__rep1.json").read_text(encoding="utf-8"))
    pst = {s["step"]: s for s in prep["steps"]}
    record = {"query_id": q, "group": ref["group"], "conditions": [c["id"] for c in conds[q]], "steps": []}
    returns_text = {}
    assert sorted(s["step"] for s in ref["steps"]) == sorted(pst), (q, "step set differs")
    for st in ref["steps"]:
        p = pst[st["step"]]
        sent = {}
        for r in p["returns"]:
            for d in r.get("returned", []):
                for x in d.get("sentences", []):
                    sent[x["id"]] = x["text"]
        returns_text[st["step"]] = " ".join(sent.values())
        for ev in st["evidence"]:
            missing = [s for s in ev["sents"] if s not in sent]
            if missing or not ev["sents"]:
                problems.append((q, st["step"], ev["key"], "sentence ids not in this step's new docs", missing))
            ev["text"] = " ".join(sent.get(s, "") for s in ev["sents"])
        for c in [c for tg in st["targets"] for c in tg["conditions"]] + [cc["id"] for ev in st["evidence"] for cc in ev["conditions"]]:
            if c not in record["conditions"]:
                problems.append((q, st["step"], "unknown condition", c))
        record["steps"].append({**st, "query": " | ".join(p["queries"]), "new_docs": p.get("new_docs"),
                                "old_docs": p.get("old_docs"), "strict": p.get("strict") or []})
    result = L.run(record, returns_text, gold=gold[q][0].strip(), t_belief=belief.get(q))
    (HERE / f"REF_{q}.json").write_text(json.dumps({"record": record, "derived": result, "returns_text": returns_text,
                                                     "gold": gold[q][0].strip(), "t_belief": belief.get(q)},
                                                    ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / f"REF_{q}.md").write_text(L.render(record, result, f"{q} 手写参考链（v11）"), encoding="utf-8")
    print(f"== {q}: t_evidence={result['t_evidence']} direct={result['t_evidence_direct']} t_belief={belief.get(q)}")
    for s in result["steps"]:
        print(f"  #{s['step']:>2} {s['tier']} | {'、'.join(s['labels'] + s['position'])} | " +
              " ".join(f"{c}{v[0]}" for c, v in s["view"].items()) + f" | answer={s['chain']['answer']}")
print("problems:", problems or "none")
