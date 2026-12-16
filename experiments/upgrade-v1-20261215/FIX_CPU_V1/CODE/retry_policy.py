"""Classify failures before scheduling a repaired retry."""
import argparse
import re
from pathlib import Path

MAX_RETRIES = 3

# A numeric, algorithmic, or uncertain failure cannot be retried by this launcher.
ALGORITHM_OR_NUMERIC = re.compile(
    r"non[- ]finite|(?:\bNaN\b|\bInf\b).*(?:reward|advantage|loss|gradient|logprob)|"
    r"(?:reward|advantage|loss|gradient|logprob).*(?:\bNaN\b|\bInf\b)|"
    r"shape mismatch|Sizes of tensors must match|dtype mismatch|algorithm.*(?:mismatch|error)", re.I
)
ENVIRONMENT = re.compile(
    r"AF_UNIX path too long|AF_UNIX path length|FileNotFoundError|ModuleNotFoundError|ImportError|"
    r"ROCR_VISIBLE_DEVICES|CUDA out of memory|Judge release could not be verified|"
    r"Address already in use|No such file or directory|Connection refused", re.I
)
TERMINAL_ERROR = re.compile(
    r"AssertionError|ArithmeticError|FloatingPointError|ValueError|RuntimeError|TypeError|AttributeError|"
    r"Bus error|Segmentation fault|CUDA error", re.I
)


def decision(log, retries_completed):
    if retries_completed < 0:
        raise ValueError("retries_completed must be >= 0")
    if ALGORITHM_OR_NUMERIC.search(log):
        return "stop_algorithm_or_numeric"
    final_lines=[line for line in log.splitlines() if ENVIRONMENT.search(line) or TERMINAL_ERROR.search(line)]
    if not final_lines or not ENVIRONMENT.search(final_lines[-1]):
        return "stop_and_report"
    if retries_completed >= MAX_RETRIES:
        return "stop_retry_limit"
    return "retry_after_environment_repair"


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("log",type=Path)
    parser.add_argument("retries_completed",type=int)
    args=parser.parse_args()
    print(decision(args.log.read_text(errors="replace"),args.retries_completed))


if __name__=="__main__":
    main()
