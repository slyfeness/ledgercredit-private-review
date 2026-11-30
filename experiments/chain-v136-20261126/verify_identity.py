"""Exercise v13.4 materialization with identity responses and test resume offline."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import data_v135
from rerun_q2 import rebuild, run_call


files = ["rerun_q2.py", "judge.py", "run_v136.sh", "reference/ledger_v135.py", "reference/ledger_v134.py",
         "reference/credit_v22.py", "reference/prompt_v134_Q2.txt", "reference/prompt_v136_Q2.txt"]
Path("CONTROL_SHA256SUMS").write_text("".join(
    sha256(Path(name).read_bytes()).hexdigest() + "  " + Path(name).name + "\n" for name in files
), encoding="utf-8", newline="\n")
roster = json.loads(Path("ROSTER.internal.json").read_bytes())["cases"]
verified = 0
for tid, meta in roster.items():
    for variant in ("a", "b"):
        raw = (Path(data_v135.STATE) / tid / (variant + ".jsonl")).read_bytes()
        rows = [json.loads(line) for line in raw.splitlines()]
        reconstructed = deepcopy(rows)
        before, _, _ = rebuild(rows, None, meta)
        after, _, _ = rebuild(reconstructed, [row["calls"]["Q2"] for row in rows], meta)
        assert all(a["record"]["evidence"] == b["record"]["evidence"]
                   for a, b in zip(rows, reconstructed, strict=True)), (tid, variant)
        assert before["steps"] == after["steps"], (tid, variant)
        verified += 1


class Fake:
    def __init__(self):
        self.n = 0

    def complete(self, request):
        self.n += 1
        return {"request": request, "finish_reason": "length" if self.n == 1 else "stop",
                "error": None, "parsed": {"facts": []}}


original = next(call for row in rows for call in row["calls"]["Q2"])
with TemporaryDirectory() as tmp:
    client = Fake()
    path = Path(tmp) / "receipt.json"
    new, fresh = run_call(path, original, "Synthetic revised system", client)
    assert fresh and new["passed"] and client.n == 2
    assert new["attempts"][0]["receipt"]["request"] == new["attempts"][1]["receipt"]["request"]
    same, fresh = run_call(path, original, "Synthetic revised system", client)
    assert same == new and not fresh and client.n == 2
print(f"Verified {verified} identity rebuilds and resumable exact-byte truncation retry.")
