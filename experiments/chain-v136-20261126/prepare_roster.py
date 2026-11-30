"""Check all 44 train-only trajectories and bind their original Q2 inputs."""
from collections import Counter
from difflib import SequenceMatcher
import json
import os
from pathlib import Path

import data_v135 as recorded
from rerun_q2 import digest, extract, read, rebuild, role_summary, save, wire
import test_credit_v2 as benchmark

ROOT = Path(__file__).resolve().parent
REF = ROOT / "reference"
CODEX = Path(os.environ["LEDGER_CODEX"])
old_prompt = (REF / "prompt_v134_Q2.txt").read_bytes().decode("utf-8")
prompt = (REF / "prompt_v136_Q2.txt").read_bytes().decode("utf-8")
changes = [op for op in SequenceMatcher(a=old_prompt.splitlines(), b=prompt.splitlines()).get_opcodes()
           if op[0] != "equal"]
assert sum(op[2] - op[1] for op in changes) == sum(op[4] - op[3] for op in changes) == 2
train = {str(q) for q in read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]}
ids = recorded.ids()
assert len(train) == 664 and len(ids) == 44 and set(ids) <= train
groups, gold = benchmark.groups()
belief = read(Path(recorded.META14))
cases, logical_q2, stages = {}, Counter(), Counter()
fact_counts = {variant: Counter() for variant in ("a", "b")}
roles, dropped, retained = Counter(), Counter(), 0
for q in ids:
    tid = q + "__rep1"
    tokens = {str(k): v for k, v in benchmark.load(q)[3].items()}
    meta = dict(qid=q, group=groups[q], gold=gold.get(q), t_belief=belief.get(q, {}).get("t_belief"),
                tokens=tokens, state_sha256={})
    built = {}
    for variant in ("a", "b"):
        raw = (Path(recorded.STATE) / tid / (variant + ".jsonl")).read_bytes()
        meta["state_sha256"][variant] = digest(raw)
        rows = [json.loads(line) for line in raw.splitlines()]
        stages[variant] += len(rows)
        for row in rows:
            for call in row["calls"]["Q2"]:
                original = call["attempts"][0]["receipt"]["request"]
                reconstructed, _ = wire(call, prompt)
                assert original["messages"][0]["content"] == old_prompt
                assert reconstructed["messages"][1] == original["messages"][1]
                extract(call)
                logical_q2[variant] += 1
        built[variant], conds, facts = rebuild(rows, None, meta)
        fact_counts[variant].update(facts)
    cases[tid] = meta
    new_roles, count, gate = role_summary(built["a"], built["b"], conds, meta)
    roles.update(new_roles)
    retained += count
    dropped.update(gate)
assert stages == {"a": 519, "b": 519} and retained == 16
roster = dict(training_only_count=44, old_prompt_sha256=digest(old_prompt.encode()),
              new_prompt_sha256=digest(prompt.encode()), logical_q2=logical_q2, cases=cases)
save(ROOT / "ROSTER.internal.json", roster)
preflight = dict(training_only_count=44, stages=stages, logical_q2=logical_q2, prompt_changed_lines=2,
                 old_fact_counts=fact_counts, old_roles=roles, old_dropped=dropped, old_retained=retained,
                 user_messages_matched=True)
save(ROOT / "results" / "B_PREFLIGHT.json", preflight)
print(json.dumps(preflight, ensure_ascii=False))
