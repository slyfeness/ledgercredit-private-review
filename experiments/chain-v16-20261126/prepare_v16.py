"""Freeze the v16 training roster and the already verified v15.1 W2 sources."""
from hashlib import sha256
from pathlib import Path

from collect_v16 import materials
from collect_v151 import QUESTIONS
from v14_runner import dump, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
v151 = CODEX / "chain-v151-20261126"
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and set(QUESTIONS) <= train
names = {"v151_inputs_sha256": "INPUTS_v151.internal.json", "v151_prompt_sha256": "reference/prompt_v151_W.txt"}
manifest = {line.split(maxsplit=1)[1].lstrip(" *"): line.split()[0]
            for line in (v151 / "SHA256SUMS").read_text(encoding="utf-8").splitlines()}
hashes = {field: manifest[relative] for field, relative in names.items()}
assert all(sha256((v151 / path).read_bytes()).hexdigest() == hashes[field] for field, path in names.items())
_, _, _, _, counts = materials(ROOT / "INPUTS_v16.internal.json", ROOT / "GOLD_v16.internal.json",
                               v151 / names["v151_inputs_sha256"], v151 / names["v151_prompt_sha256"], hashes)
receipt = dict(training_only=10, stages=counts["stages"], new_docs=counts["new_docs"],
               base_logical_calls=2 * (5 * counts["stages"] + 2 * counts["new_docs"]), **hashes)
save(ROOT / "PREFLIGHT.json", receipt)
print(dump(receipt))
