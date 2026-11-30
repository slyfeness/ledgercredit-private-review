"""Verify the four training rosters and the exact 20 v16 DG snapshots."""
from pathlib import Path

from collect_v163 import materials
from v14_runner import dump, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
V16 = CODEX / "chain-v16-20261126"
GENERALITY = CODEX / "chain-generality-v16-20261126"
locked = read(V16 / "release/RESULT_COMMIT.json")
assert locked["verified"] and locked["repo"] == "slyfeness/ledgercredit-private-review"
delivered = read(V16 / "release/DELIVERY_SHA256.json")
input_data = read(ROOT / "INPUTS_v163.internal.json")
hashes = {f"results_v16/{phase}/{qid}__rep1/{v}.json": delivered[f"results_v16/{phase}/{qid}__rep1/{v}.json"]
          for phase in ("T", "DG") for qid in input_data["BCP10"] for v in "ab"}
pref = dict(training_only=50, v16_commit=locked["commit"], v16_cache_hashes=hashes)
inputs, gold, _ = materials(ROOT, ROOT / "reference", V16, pref)
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and set(inputs["BCP10"]) <= train
assert {tid.split("__rep")[0] for tid in inputs["V31"]} <= train
v31 = read(GENERALITY / "found/V31/SOURCES.json")
assert set(inputs["V31"]) == set(v31["step_counts"]) and len(v31["step_counts"]) == 26
v16_inp, v16_answers = (read(V16 / name) for name in ("INPUTS_v16.internal.json", "GOLD_v16.internal.json"))
for qid, row in inputs["BCP10"].items():
    assert row["question"] == v16_inp[qid]["question"] and row["steps"] == v16_inp[qid]["steps"]
    assert gold["BCP10"][qid] == v16_answers[qid]
sage_origin = read(GENERALITY / "INPUTS_SAGE_v16.internal.json")
sage_gold = read(GENERALITY / "found/GOLD_SAGE.internal.json")
sage_source = read(GENERALITY / "found/SAGE_SOURCES.json")["records"]
assert set(inputs["SAGE7"]) == set(sage_origin)
for qid, row in inputs["SAGE7"].items():
    assert row["question"] == sage_origin[qid]["question"] and row["steps"] == sage_origin[qid]["steps"]
    assert row["conditions"] == read(GENERALITY / "results_sage/Q0" / f"{qid}.json")["parsed"]["conditions"]
    assert "train" in sage_source[qid]["source_split"] and gold["SAGE7"][qid] in sage_gold[qid]
dsw = read(GENERALITY / "found/DSW/SOURCES.json")["selected"]
dsw_gold = read(GENERALITY / "found/DSW/GOLD_DSW.internal.json")
assert set(dsw) == set(inputs["DSW7"])
for tid, source in dsw.items():
    assert Path(source["source_file"]).name in ("train.jsonl", "train_v1.jsonl")
    assert gold["DSW7"][tid] in dsw_gold[tid]
save(ROOT / "PREFLIGHT.json", pref)
print(dump(dict(training_trajectories=len([key for group in inputs.values() for key in group]),
                v16_files=len(hashes), v31_train=len(v31["step_counts"]), dsw_train=len(dsw))))
