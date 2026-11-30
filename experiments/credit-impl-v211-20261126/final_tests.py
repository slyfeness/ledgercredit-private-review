"""Capture final offline regression and immutable-reference checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--task', type=Path, required=True)
    args = p.parse_args()
    out = args.task / 'results'
    out.mkdir(exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    env['PYTHONPATH'] = os.pathsep.join(str(v) for v in (
        args.task.parent/'credit-impl-v21-20261125/test_dependencies', args.repo/'ledger-grpo'/'src',
        args.repo/'ledger-grpo'/'scripts', args.repo/'src'))
    import sys
    runs = []
    for name, cwd, command in [
        ('ledger_grpo', args.repo/'ledger-grpo', [sys.executable, '-m', 'pytest', 'tests', '-q']),
        ('phase1', args.repo, [sys.executable, '-m', 'pytest', 'tests', '-q']),
        ('credit_synthetic', args.repo/'ledger-grpo', [sys.executable, '-m', 'pytest', '-q'] +
            [str(path.relative_to(args.repo/'ledger-grpo')) for path in sorted((args.repo/'ledger-grpo'/'tests').glob('test_credit*.py'))]),
    ]:
        started = time.monotonic()
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8')
        text = result.stdout + result.stderr
        (out/(name+'.txt')).write_text(text, encoding='utf-8')
        counts = {key: int(re.findall(r'(\d+) '+key, text)[-1]) if re.findall(r'(\d+) '+key, text) else 0
                  for key in ('passed', 'failed', 'skipped')}
        row = dict(suite=name, command=command, exit_code=result.returncode, seconds=time.monotonic()-started, **counts)
        runs.append(row)
        print(json.dumps(row), flush=True)
        if result.returncode:
            raise RuntimeError(name+' failed; see captured output')
    immutable = []
    reference = args.task/'reference'
    for line in (reference/'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        expected, name = line.split(maxsplit=1)
        name = name.lstrip('* ')
        actual = hashlib.sha256((reference/name).read_bytes()).hexdigest()
        immutable.append(dict(file=name, expected=expected, actual=actual, match=actual == expected))
    if not all(row['match'] for row in immutable):
        raise RuntimeError('frozen reference changed')
    (out/'reference_hashes.json').write_text(json.dumps(immutable, indent=2), encoding='utf-8')
    (out/'test_runs.json').write_text(json.dumps(dict(runs=runs, online_judge_requests=0), indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
