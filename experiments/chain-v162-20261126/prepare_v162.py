"""Tie all reused sources to the delivered private v16 commit."""
from pathlib import Path

from collect_v162 import QUESTIONS, sources
from v14_runner import dump, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
V16 = CODEX / "chain-v16-20261126"
receipt = read(V16 / "release/RESULT_COMMIT.json")
assert receipt["repo"] == "slyfeness/ledgercredit-private-review" and receipt["verified"]
delivered = read(V16 / "release/DELIVERY_SHA256.json")
original = {line.split(maxsplit=1)[1].lstrip(" *"): line.split()[0]
            for line in (V16 / "SHA256SUMS").read_text(encoding="utf-8").splitlines()}
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and set(QUESTIONS) <= train
paths = [f"results_v16/{arm}/{qid}__rep1/{variant}.json"
         for arm in ("T", "D", "DG") for qid in QUESTIONS for variant in "ab"]
pref = {"training_only": len(QUESTIONS), "paired_stages": 106, "v16_commit": receipt["commit"],
        "v16_files": {"INPUTS_v16.internal.json": original["INPUTS_v16.internal.json"]}
                     | {name: delivered[name] for name in paths},
        "v16_prompts": {f"prompt_v16_{kind}.txt": original[f"reference/prompt_v16_{kind}.txt"]
                        for kind in ("T", "D", "DG", "C", "V")}}
old_q = CODEX / "chain-v161-20261126/reference/prompt_v161_Q.txt"
assert old_q.read_bytes() == (ROOT / "reference/prompt_v162_Q.txt").read_bytes()
_, shared, _ = sources(pref, V16, V16 / "reference", ROOT / "reference")
pref["same_q_as_v161"] = True
pref["merged_added_facts"] = sum(len(docs["merged"][step]) - len(docs["DG"][step])
                                 for _, docs in shared.values() for step in docs["DG"])
save(ROOT / "PREFLIGHT.json", pref)
print(dump({"training_only": len(QUESTIONS), "paired_stages": 106, "frozen_t_d_dg_files": len(paths)}))
