"""Check local historical identities without printing questions or answers."""
from collections import Counter
import json
from pathlib import Path
import sys

P = Path("/persist_data/home/weiyu/lanyi/projects/新实验/outputs")
selected = json.loads(Path(sys.argv[1]).read_bytes())
for batch in ("PILOT200_BATCH01", "SAGE_EXISTING_BATCH02", "SAGE_NEW1000_BATCH03"):
    path = (P / "MUSIQUE_SAGE_200_Pilot/private_answer_ledger.jsonl" if batch == "PILOT200_BATCH01" else
            P / "TRAJECTORY_POOL/SAGE" / batch / "metadata/PRIVATE_EVALUATION_ONLY.jsonl")
    wanted = {r["pilot_id"]: r for r in selected.values() if r["batch"] == batch}
    matches = [r for r in map(json.loads, path.read_bytes().splitlines()) if r["pilot_id"] in wanted]
    differences = [(r["pilot_id"], wanted[r["pilot_id"]]["source_id"], r["source_id"], r["dataset"])
                   for r in matches if r["source_id"] != wanted[r["pilot_id"]]["source_id"] or r["dataset"] != "sage"]
    print(batch, len(wanted), len(matches), len(differences), differences[:8])
    print(Counter((Path(r.get("source_file", "")).name, type(r["answer"]).__name__) for r in matches))
m = json.loads((P / "MUSIQUE_SAGE_200_Pilot/PILOT200_FROZEN_MANIFEST.json").read_bytes())
print("pilot manifest keys", sorted(m[0]), Counter((row["dataset"], row.get("source_split")) for row in m))
