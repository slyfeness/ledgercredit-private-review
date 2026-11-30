"""Certify the archived inputs before any Judge requests."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from v14_runner import dump, open_archives, phase_bodies, read, save


ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
V134 = CODEX / "chain-v134-scale-20261125" / "results_v134" / "STATE"
V137 = CODEX / "chain-v137-20261126"
roster = read(V137 / "ROSTER.internal.json")
frozen = read(V137 / "release" / "DELIVERY_SHA256.json")
train = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
assert len(train) == 664 and len(roster["cases"]) == 44
assert all(str(row["qid"]) in train for row in roster["cases"].values())
files = {tid: {"v134": row["state_sha256"], "v137": {
    v: frozen[f"results_v137/STATE/{tid}/{v}.jsonl"] for v in "ab"}}
    for tid, row in roster["cases"].items()}
cases = open_archives(files, V134, V137 / "results_v137" / "STATE", "paired")
audit, size = Counter(), Counter()
for stages in cases.values():
    for step in stages:
        a, b = (step[v][1]["evidence"] for v in "ab")
        audit["evidence_diff"] += a != b
        bodies = [phase_bodies(item[2], item[1]["evidence"]) for item in step.values()]
        for i, phase in enumerate(("QP", "QT", "QM")):
            audit[f"{phase}_input_diff"] += bodies[0][i] != bodies[1][i]
            for variant, record in zip("ab", bodies, strict=True):
                payload = record[i]
                audit[f"{phase}_{variant}_planned"] += payload is not None
                if payload is not None:
                    size[phase] = max(size[phase], len(dump(payload)))
assert audit["QP_input_diff"] == 0
summary = {"train_only": 44, "paired_stages": 519, "paired_policy_preflight": audit, "max_payload_chars": size,
           "v137_commit": read(V137 / "release" / "RESULT_COMMIT.json")["commit"]}
save(ROOT / "PREFLIGHT.json", summary)
save(ROOT / "SOURCES.internal.json", {"train_only": 44, "files": files})
print(dump(summary))
