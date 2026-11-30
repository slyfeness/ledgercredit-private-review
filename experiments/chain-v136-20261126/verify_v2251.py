"""Compare the training port with the frozen training-only ledgers."""
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
from types import ModuleType

sys.dont_write_bytecode = True
TASK = Path(__file__).resolve().parent
REF = TASK / "reference"
OUT = TASK / "results"
OUT.mkdir(exist_ok=True)
CODEX = Path(os.environ["LEDGER_CODEX"])
sys.path[:0] = [str(Path(sys.argv[1]) / "ledger-grpo" / "src"), str(REF)]

from ledger_grpo.credit import allocate, config, events, group, ledger_v135, roles, utility
from ledger_grpo.credit.providers import RecordedLedgerProvider
from ledger_grpo.credit.schema import validate_ledger
import credit_v211 as reference_v211
import data_v135 as recorded


def read(path):
    return json.loads(path.read_bytes())


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def shim(name, params):
    module = ModuleType(name)
    module.PARAMS = params
    for implementation, names in [
        (events, ("extract_events", "gate_two_pass")),
        (roles, ("assign_roles",)),
        (utility, ("token_shares", "trajectory_reward")),
        (allocate, ("allocate",)),
        (group, ("credit_for_group",)),
    ]:
        for name in names:
            setattr(module, name, getattr(implementation, name))
    return module


def frozen_generator(path):
    """Run the immutable generator through the dump assignment, before its file write."""
    program = ast.parse(path.read_text(encoding="utf-8-sig"))
    end = next(i for i, node in enumerate(program.body) if isinstance(node, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "dump" for t in node.targets))
    program.body = program.body[:end + 1]
    namespace = {"__file__": str(path)}
    exec(compile(program, str(path), "exec"), namespace)
    return json.loads(json.dumps(namespace["dump"])), namespace


def compare(expected, actual, tolerance=0.0):
    stats = {"fields": 0, "floats": 0, "max_abs_float_difference": 0.0, "mismatches": 0}
    differences = []

    def fail(path):
        stats["mismatches"] += 1
        if len(differences) < 25:
            differences.append(path)

    def visit(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict):
            if a.keys() != b.keys():
                fail(path)
            for key in a.keys() & b.keys():
                visit(a[key], b[key], f"{path}.{key}")
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                fail(path)
            for i, (x, y) in enumerate(zip(a, b)):
                visit(x, y, f"{path}[{i}]")
        else:
            stats["fields"] += 1
            if type(a) is float and type(b) in (int, float):
                stats["floats"] += 1
                delta = abs(a - b)
                stats["max_abs_float_difference"] = max(stats["max_abs_float_difference"], delta)
                if not delta <= tolerance:
                    fail(path)
            elif a != b or type(a) != type(b):
                fail(path)

    visit(expected, actual, "$")
    return {**stats, "differences": differences}


training_ids = set(map(str, read(CODEX / "chain-v122-all14-20261125/input/split.json")["train"]))
ids = recorded.ids()
assert len(training_ids) == 664 and len(ids) == 44 and set(ids) <= training_ids
sys.modules["ledger_v135"] = ledger_v135
sys.modules["credit_v22"] = shim("credit_v22", config.PARAMS)
expected = read(REF / "BASELINE_units_v2251.internal.json")
actual, state = frozen_generator(REF / "make_baseline_v22.py")
assert actual["ids"] == expected["ids"] == ids
summary = {key: compare(expected[key], actual[key], 0 if key == "ledger" else 1e-12)
           for key in ("ledger", "per_trajectory", "pseudo_groups")}
summary["ledger"]["chains"] = len(actual["ledger"])
summary["per_trajectory"]["cases"] = sum(map(len, actual["per_trajectory"].values()))
summary["pseudo_groups"]["groups"] = len(actual["pseudo_groups"]["default"])
assert summary["ledger"]["chains"] == 88 and summary["pseudo_groups"]["groups"] == 6

output = io.StringIO()
with contextlib.redirect_stdout(output):
    runpy.run_path(str(REF / "test_v22.py"), run_name="__main__")
test_output = output.getvalue()
(OUT / "test_v22.ported.txt").write_text(test_output, encoding="utf-8")
summary["reference_test"] = {
    "stdout_lines_equal": test_output.splitlines() == (REF / "BASELINE_test_v22.txt").read_text(
        encoding="utf-8").splitlines(),
    "lines": len(test_output.splitlines()),
}

legacy_params = dict(reference_v211.PARAMS, route_errors=False, e3_diagnostic=False,
                     gate_two_pass=False, use_q3=True)
sys.modules["credit_v211"] = shim("credit_v211", legacy_params)
old = CODEX / "credit-impl-v211-20261126/reference/make_baseline_v211.py"
os.chdir(REF)
legacy, _ = frozen_generator(old)
summary["legacy_credit"] = compare(read(REF / "BASELINE_units_v211.internal.json"), legacy)

provider = RecordedLedgerProvider(recorded.STATE)
cfg = config.CreditConfig.from_preset("C_W")
paired, mismatches = {}, []
for q in ids:
    x = state["allc"][(q, "a")]
    loaded = provider.load(q + "__rep1", config=cfg, gold=x["gold"], t_belief=x["t_belief"], group=x["group"])
    for variant, records, derived in (("a", loaded.records, loaded.derived), ("b", loaded.records_b, loaded.derived_b)):
        records, derived, _ = validate_ledger(records, derived, loaded.conds)
        verified = state["led"][(q, variant)]
        if records != verified["record"]["steps"] or derived != verified["steps"]:
            mismatches.append(f"{q}/{variant}")
    paired[q] = dict(records=loaded.records, derived=loaded.derived, conds=loaded.conds,
                     records_b=loaded.records_b, derived_b=loaded.derived_b)
summary["recorded_provider"] = {"paired_trajectories": len(paired), "mismatches": mismatches}
summary["runtime_judge_requests"] = 0
summary["training_only_trajectories"] = len(ids)
write("PARITY.json", summary)
print(json.dumps(summary, ensure_ascii=False), flush=True)
assert all(not summary[key]["mismatches"] for key in (
    "ledger", "per_trajectory", "pseudo_groups", "legacy_credit", "recorded_provider"))
assert summary["reference_test"]["stdout_lines_equal"]
write("ported_units_v2251.internal.json", actual)
write("paired_ledgers.internal.json", paired)
