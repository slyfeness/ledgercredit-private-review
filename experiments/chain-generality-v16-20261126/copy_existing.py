"""Select and copy existing training artifacts, with no model or network calls."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile
import sys


PROJECT = Path("/persist_data/home/weiyu/lanyi/projects/新实验")
BULK = Path("/file_storage01/home/weiyu/lanyi")
OUT = Path(sys.argv[1]) / "retrieval_found"
SAGE_SELECT = Path(sys.argv[2])


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def qhash(question):
    return sha256(re.sub(r"\s+", " ", question.strip()).casefold().encode("utf-8")).hexdigest()


def picked_rows(path, wanted):
    found = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not any('"' + item + '"' in line for item in wanted):
                continue
            row = json.loads(line)
            key = row["pilot_id"]
            if key in wanted:
                assert key not in found
                found[key] = row
    return found


def answers(value, aliases=None):
    rows = value if isinstance(value, list) else [value]
    rows += aliases if isinstance(aliases, list) else []
    ordered = list(dict.fromkeys(x for x in rows if isinstance(x, str) and x.strip()))
    assert ordered
    return ordered


def copy_sage():
    selected = read(SAGE_SELECT)
    outputs = PROJECT / "outputs"
    pool = outputs / "TRAJECTORY_POOL/SAGE"
    pilot = outputs / "MUSIQUE_SAGE_200_Pilot"
    ledger_paths = {"PILOT200_BATCH01": pilot / "private_answer_ledger.jsonl"}
    for batch in ("SAGE_EXISTING_BATCH02", "SAGE_NEW1000_BATCH03"):
        ledger_paths[batch] = pool / batch / "metadata/PRIVATE_EVALUATION_ONLY.jsonl"
    pilot_path = pilot / "PILOT200_FROZEN_MANIFEST.json"
    pilot_rows = read(pilot_path)
    assert isinstance(pilot_rows, list)
    pilot_by_id = {row["pilot_id"]: row for row in pilot_rows if row["dataset"] == "sage"}
    output, source, blocked = {}, {}, {}
    for batch, path in ledger_paths.items():
        part = {record["pilot_id"]: (tid, record) for tid, record in selected.items() if record["batch"] == batch}
        index_path = pilot_path if batch == "PILOT200_BATCH01" else path.with_name("MANIFEST.json")
        index = pilot_by_id if batch == "PILOT200_BATCH01" else {r["pilot_id"]: r for r in read(index_path)["records"]}
        for pilot_id, row in picked_rows(path, part).items():
            tid, item = part[pilot_id]
            meta = index[pilot_id]
            assert row["source_id"] == meta["source_id"] and row["dataset"] == "sage", tid
            assert item["source_id"] in (None, row["source_id"]), tid
            digest = qhash(meta["question"]) if batch == "PILOT200_BATCH01" else meta["question_sha256"]
            assert digest == item["question_sha256"], tid
            original = meta if batch == "PILOT200_BATCH01" else row
            raw_path = original.get("source_file", "")
            split = original.get("source_split") or ("train" if raw_path.endswith("_train.parquet") else "")
            if "train" not in split or not raw_path.endswith("_train.parquet"):
                blocked[tid] = {"reason": "train_origin_unverified", "ledger": str(path)}
                continue
            data = answers(row["answer"], row.get("answer_aliases"))
            output[tid] = data
            source[tid] = dict(pilot_id=pilot_id, source_id=row["source_id"], source_split=split,
                               source_file=raw_path, answer_ledger=str(path), identity_manifest=str(index_path),
                               question_sha256=digest, alias_count=len(data) - 1)
    missing = sorted(set(selected) - set(output))
    write(OUT / "GOLD_SAGE.internal.json", output)
    write(OUT / "SAGE_SOURCES.json", dict(records=source, found=len(output), requested=len(selected),
                                         missing=missing, blocked=blocked,
                                         source_ledgers={k: str(v) for k, v in ledger_paths.items()},
                                         pilot_manifest=str(pilot_path)))
    return len(output)


def select_distinct(rows, targets, used):
    ordered = sorted(rows, key=lambda row: (row["tool_calls"], row["run_id"]))
    chosen = []
    for fraction in targets:
        pivot = round(fraction * (len(ordered) - 1))
        for index in sorted(range(len(ordered)), key=lambda i: (abs(i - pivot), i)):
            row = ordered[index]
            if row["id"] not in used:
                used.add(row["id"])
                chosen.append(row)
                break
        else:
            raise AssertionError("A requested outcome group has insufficient distinct training questions")
    return chosen


def copy_dsw():
    root = BULK / "projects/deepsearch-world-pilot"
    run = root / "pilot-184534"
    data = root / "dedup-183955/PILOT_PRIVATE.json"
    training = {row["id"]: row for row in read(data)}
    assert len(training) == 16
    assert all(row["source_file"] in ("train.jsonl", "train_v1.jsonl")
               or Path(row["source_file"]).name in ("train.jsonl", "train_v1.jsonl") for row in training.values())
    model = read(run / "config_manifest.json")
    assert model["model"] == "Qwen3.5-9B"
    verdicts = [read(path) for path in sorted((run / "verdicts").glob("*.json"))]
    assert len(verdicts) == 128 and all(row["id"] in training for row in verdicts)
    have = [v for v in verdicts if v["status"] == "MODEL_FINAL_STOP" and v["tool_calls"] > 0]
    missing = [v for v in verdicts if v["status"] != "MODEL_FINAL_STOP" and v["tool_calls"] > 0]
    used = set()
    sample = select_distinct(have, (0, 1 / 3, 2 / 3, 1), used) + select_distinct(missing, (0, 0.5, 1), used)
    assert len(sample) == len(used) == 7
    root_out = OUT / "DSW"
    gold, paths, observed_keys = {}, {}, set()
    for run_info in sample:
        digest, tid = run_info["id"], run_info["run_id"]
        target = root_out / tid
        target.mkdir(parents=True, exist_ok=True)
        source = run / "trajectories" / tid
        trajectory_path, terminal_path = source / "trajectory.json", source / "TERMINAL.json"
        trajectory = read(trajectory_path)
        terminal = read(terminal_path)
        assert terminal["status"] == run_info["status"] and terminal["query_id"] == digest
        assert trajectory["rounds"] and trajectory["tool_events"]
        assert any({"exact_arguments", "exact_result"} <= event.keys() for event in trajectory["tool_events"])
        observed_keys.update(trajectory)
        for path in (trajectory_path, terminal_path):
            copyfile(path, target / path.name)
            assert sha(path) == sha(target / path.name)
        answer = training[digest]
        gold[tid] = answers(answer["answers"])
        paths[tid] = dict(query_id=digest, source_file=answer["source_file"], source_id=answer["source_id"],
                          source_line=answer["source_line"], trajectory=str(trajectory_path.resolve()),
                          terminal=str(terminal_path.resolve()), trajectory_sha256=sha(trajectory_path),
                          status=run_info["status"], submitted=run_info["status"] == "MODEL_FINAL_STOP",
                          actor_calls=run_info["actor_calls"], tool_calls=run_info["tool_calls"])
    split = read(root / "dedup-183955/DEDUP_REPORT.json")
    write(root_out / "GOLD_DSW.internal.json", gold)
    write(root_out / "SOURCES.json", dict(model=model["model"], revision=model["model_revision"],
                                          training_questions=len(training), recorded_trajectories=len(verdicts),
                                          paired_4b_trajectories=128,
                                          statuses=dict(Counter(r["status"] for r in verdicts)),
                                          top_fields=sorted(observed_keys), trajectory_root=str(run / "trajectories"),
                                          gold_source=str(data), heldout_count=split["sources"]["test_v1.jsonl"]["rows"],
                                          dedup_report=str(root / "dedup-183955/DEDUP_REPORT.json"),
                                          training_eligible_unique=split["deduplicated_questions"],
                                          excluded_heldout_training_overlap=split["train_heldout_overlap"],
                                          selected=paths))
    return len(paths)


requested = [("SAGE", copy_sage)] if sys.argv[3:] == ["SAGE"] else [("SAGE", copy_sage), ("DSW", copy_dsw)]
statuses = {}
for name, operation in requested:
    try:
        statuses[name] = {"copied": operation()}
    except Exception as error:
        import traceback
        traceback.print_exc()
        statuses[name] = {"error": type(error).__name__}
write(OUT / ("SAGE_COPY_STATUS.json" if len(requested) == 1 else "COPY_STATUS.json"), statuses)
print(json.dumps(statuses), flush=True)
if any("error" in status for status in statuses.values()):
    sys.exit(1)
