"""Verify that both source sets cover exactly the same ten training trajectories."""
from hashlib import sha256
from pathlib import Path

from collect_v15 import sources
from v14_runner import dump, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
manifest = read(CODEX / "chain-v142-arms-20261126/INPUTS.json")
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and all(tid.split("__", 1)[0] in train for tid in manifest["v134_a_state_sha256"])
ideal = ROOT / "reference/IDEAL_CHAIN_LINES.internal.json"
planned = sources(manifest["v134_a_state_sha256"], CODEX / "chain-v134-scale-20261125/results_v134/STATE",
                  read(ideal)["chains"])
save(ROOT / "INPUTS.json", {"training_only_count": len(planned),
                            "v134_a_state_sha256": manifest["v134_a_state_sha256"],
                            "ideal_source_sha256": sha256(ideal.read_bytes()).hexdigest()})
print(dump({"training_only": len(planned), "matched_stages": sum(len(item["steps"]) for item in planned.values()),
            "no_submission": sum(not item["steps"][-1]["正式答案"] for item in planned.values())}))
