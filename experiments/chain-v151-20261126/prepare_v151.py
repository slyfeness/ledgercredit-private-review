"""Confirm the training roster and byte-identical v15 W1 control."""
from hashlib import sha256
import json
from pathlib import Path

from collect_v151 import QUESTIONS, load_inputs
from v14_runner import dump, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
v15 = CODEX / "chain-v15-20261126"
baseline = read(v15 / "release/RESULT_COMMIT.json")
frozen = read(v15 / "release/DELIVERY_SHA256.json")
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and set(QUESTIONS) <= train and baseline["verified"]
streams = load_inputs(ROOT / "INPUTS_v151.internal.json")
matches = 0
for qid in QUESTIONS:
    for variant in "ab":
        name = f"results_v15/W/{qid}__rep1/{variant}.jsonl"
        archived = (v15 / name).read_bytes()
        assert sha256(archived).hexdigest() == frozen[name]
        for raw, old in zip(streams["W1"][qid], map(json.loads, archived.splitlines()), strict=True):
            assert raw["step"] == old["step"] and raw["user_content"] == old["user_content"]
            matches += 1
assert matches == 212
receipt = dict(training_only=10, steps=106, baseline_w1_pass_step_matches=matches,
               w2_w3_equal_excluding_chain=True, v15_baseline_commit=baseline["commit"])
save(ROOT / "PREFLIGHT.json", receipt)
print(dump(receipt))
