"""Bind the private CPU source bundle to the scanned public changes."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parent
REPO = Path(sys.argv[1])
BASE = "7481d78d114e62a4032ebbc02ffd64cad4f7b70b"
OUT = ROOT / "results"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).splitlines()


def normalize(value):
    return " ".join(value.split())


names = sorted(set(git("diff", "--name-only", BASE) + git("ls-files", "--others", "--exclude-standard")))
source = {name: (REPO / name).read_bytes() for name in names}
texts = {name: value.decode("utf-8") for name, value in source.items()}
prose = {name: normalize(value) for name, value in texts.items()}
findings = []
prompts = sorted((ROOT / "reference").glob("prompt_v134_Q*.txt"))
assert len(prompts) == 6
for file in prompts:
    prompt = normalize(file.read_text(encoding="utf-8"))
    windows = {prompt[i:i + 64] for i in range(len(prompt) - 63)}
    findings.extend((name, file.name) for name, doc in prose.items() if any(window in doc for window in windows))
secret = re.compile(r"(?:sk-[A-Za-z0-9_-]{28,}|gh[pousr]_[A-Za-z0-9_]{20,}|"
                    r"hf_[A-Za-z0-9]{30,}|(?:AKIA|ASIA)[A-Z0-9]{16})")
findings.extend((name, "credential candidate") for name, text in texts.items() if secret.search(text))
short = json.loads((ROOT / "private_tests/results/short_content_scan.json").read_bytes())
assert short["files_scanned"] == len(names)
for hit in short["matches"]:
    line = texts[hit["file"]].splitlines()[hit["line"] - 1]
    if not (hit["file"].endswith("/providers.py") and re.search(r'"Q[0-5]": "[0-9a-f]{64}"', line)):
        findings.append((hit["file"], "private short-content candidate"))
with tarfile.open(ROOT / "source_v22.tar.gz", "r:gz") as tar:
    bundled = [name for name in names if name.startswith("ledger-grpo/src/")]
    for name in bundled:
        with tar.extractfile(name.removeprefix("ledger-grpo/")) as stored:
            assert stored.read() == source[name], name
primary = json.loads((OUT / "public_scan.json").read_bytes())
assert primary["passed"] and primary["file_sha256"] == {
    name: hashlib.sha256(data).hexdigest() for name, data in source.items()
}
receipt = dict(files_scanned=len(names), checked_frozen_prompts=len(prompts), prompt_or_secret_findings=findings,
               short_scan_candidates=len(short["matches"]), short_scan_disposition="Frozen SHA-256 literal collisions only",
               cpu_pack_matches_changed_source_files=len(bundled), public_files=names, passed=not findings)
(OUT / "additional_scan.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
assert not findings, findings
print(json.dumps(receipt))
