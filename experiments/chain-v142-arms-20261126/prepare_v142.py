"""Bind the ten training-only sources and the already published v14 baseline."""
from hashlib import sha256
from pathlib import Path

from collect_v142 import IDS, sources
from v14_runner import dump, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
v134 = CODEX / "chain-v134-scale-20261125/results_v134/STATE"
v14 = CODEX / "chain-v14-20261126"
prior_sources = read(v14 / "SOURCES.internal.json")
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and all(tid.split("__", 1)[0] in train for tid in IDS)
archive = {tid: prior_sources["files"][tid]["v134"]["a"] for tid in IDS}
planned = sources(archive, v134)
baseline = read(v14 / "release/RESULT_COMMIT.json")
baseline_hashes = read(v14 / "release/DELIVERY_SHA256.json")
assert baseline["verified"] and baseline["branch"] == "review/chain-v14-20261126"
for tid, steps in planned.items():
    for variant in "ab":
        name = f"results_v14/STATE/{tid}/{variant}.jsonl"
        assert sha256((v14 / name).read_bytes()).hexdigest() == baseline_hashes[name]
        assert len((v14 / name).read_bytes().splitlines()) == len(steps)
save(ROOT / "INPUTS.json", {"training_only_count": len(IDS), "v134_a_state_sha256": archive,
                            "v14_baseline_commit": baseline["commit"], "v14_baseline_directory": baseline["directory"]})
print(dump({"training_only": len(IDS), "stages": sum(map(len, planned.values())), "baseline_verified": True}))
