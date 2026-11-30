"""Copy only the existing final annotations on the frozen BC-Plus training roster."""
from collections import Counter
from hashlib import sha256
import csv
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
CODEX = ROOT.parent
location = Path(sys.argv[1])
source = location / "FINAL_ANNOTATIONS.jsonl"
selection = location / "SELECTION.csv"
roster = set(json.loads((CODEX / "chain-v137-20261126/ROSTER.internal.json").read_bytes())["cases"])
training = set(map(str, json.loads((CODEX / "chain-v122-all14-20261125/input/split.json").read_bytes())["train"]))
assert len(roster) == 44 and all(trajectory.split("__rep")[0] in training for trajectory in roster)
index = list(csv.DictReader(selection.read_text(encoding="utf-8-sig").splitlines()))
lines = source.read_bytes().splitlines(keepends=True)
assert len(index) == len(lines)
seen, rows = Counter(), []
schema = set()
expected_pairs = {(entry["trajectory_id"], entry["stage_id"]) for entry in index if entry["trajectory_id"] in roster}
observed_pairs = set()
for record in lines:
    matched = re.search(rb'"trajectory_id"\s*:\s*"([0-9]+__rep[0-9]+)"', record)
    assert matched
    tid = matched.group(1).decode("ascii")
    if tid not in roster:
        continue
    row = json.loads(record)
    assert row["trajectory_id"] == tid and (tid, row["stage_id"]) not in observed_pairs
    observed_pairs.add((tid, row["stage_id"]))
    assert row["dataset"] == "BrowseCompPlus"
    seen[tid] += 1
    schema.update(row.keys())
    rows.append(record)
assert observed_pairs == expected_pairs
out = ROOT / "found/V31"
out.mkdir(exist_ok=True, parents=True)
(out / "FINAL_ANNOTATIONS.jsonl").write_bytes(b"".join(rows))
details = dict(filename=str(source.as_posix()), index=str(selection.as_posix()), source_sha256=sha256(source.read_bytes()).hexdigest(),
               total_source_stages=len(index), total_source_trajectories=len({row["trajectory_id"] for row in index}),
               roster_requested=len(roster), stages_copied=len(rows), trajectories_copied=len(seen),
               step_counts=dict(seen), missing_trajectory_ids=sorted(roster - set(seen)), schema=sorted(schema),
               paths_checked=[
                   "/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO4_REGEN_20261122/tao_rollouts/AB_REVIEW_V31_20261123",
                   "/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO4_REGEN_20261122/tao_rollouts/V31_TABLES_FULL_AB_EVIDENCE_20261123",
                   "/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO4_REGEN_20261122/tao_rollouts/V31_TABLES_PILOT10_BCP_SCICODE",
               ])
(out / "SOURCES.json").write_text(json.dumps(details, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
print(json.dumps({k: details[k] for k in ("total_source_stages","total_source_trajectories","trajectories_copied","stages_copied")}))
