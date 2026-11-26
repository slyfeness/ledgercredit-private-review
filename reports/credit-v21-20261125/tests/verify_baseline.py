"""Private frozen-data parity check. Never calls a Judge or edits references."""
import argparse
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
import types


def compare(a, b, path="root", result=None):
    result = result if result is not None else {"max_float_difference": 0., "mismatches": []}
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            result["mismatches"].append({"path": path, "reason": "keys"})
        for k in a.keys() & b.keys():
            compare(a[k], b[k], path + "/" + str(k), result)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            result["mismatches"].append({"path": path, "reason": "length"})
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, path + "/" + str(i), result)
    elif isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)) and not isinstance(b, bool):
        difference = abs(a - b)
        result["max_float_difference"] = max(result["max_float_difference"], difference)
        if difference > 1e-12:
            result["mismatches"].append({"path": path, "reason": "numeric"})
    elif a != b:
        result["mismatches"].append({"path": path, "reason": "literal"})
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--task", type=Path, required=True)
    args = p.parse_args()
    ref = args.task / "reference"
    out = args.task / "results" / "parity"
    out.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(args.repo / "ledger-grpo" / "src"), str(ref)]
    shim = types.ModuleType("credit_v21")
    for module in ("config", "events", "utility", "roles", "allocate", "group"):
        m = __import__("ledger_grpo.credit." + module, fromlist=["*"])
        for name, value in vars(m).items():
            if not name.startswith("__"):
                setattr(shim, name, value)
    sys.modules["credit_v21"] = shim
    # Execute the unmodified baseline generator in an isolated output directory.
    os.chdir(out)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        runpy.run_path(str(ref / "make_baseline.py"), run_name="__main__")
    actual = json.loads((out / "BASELINE_units.internal.json").read_text(encoding="utf-8"))
    expected = json.loads((ref / "BASELINE_units.internal.json").read_text(encoding="utf-8"))
    parity = compare(expected, actual)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        runpy.run_path(str(ref / "test_credit_v21.py"), run_name="__main__")
    text = stdout.getvalue()
    (out / "test_credit_v21.ported.txt").write_text(text, encoding="utf-8")
    baseline_text = (ref / "BASELINE_test_credit_v21.txt").read_text(encoding="utf-8-sig")
    parity["reference_stdout_lines_equal"] = text.splitlines() == baseline_text.splitlines()
    parity["reference_all_passed"] = text.rstrip().endswith("ALL PASSED")
    parity["audit"] = compare(
        json.loads((ref / "audit_v21_main.json").read_text(encoding="utf-8")),
        json.loads((out / "audit_v21_main.json").read_text(encoding="utf-8")))
    parity["trajectories"] = len(expected["ids"])
    parity["configurations"] = len(expected["per_trajectory"])
    parity["pseudo_groups_per_mode"] = len(expected["pseudo_groups"]["default"])
    parity["judge_calls"] = 0
    (out / "SUMMARY.json").write_text(json.dumps(parity, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(parity, ensure_ascii=False))
    assert not parity["mismatches"] and not parity["audit"]["mismatches"]
    assert parity["reference_stdout_lines_equal"] and parity["reference_all_passed"]


if __name__ == "__main__":
    main()
