"""Code and immutable inputs covered by the launch approval."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT=Path.cwd()
APPROVED=ROOT/"APPROVED.sha256"

def all_files(root, suffixes, ancestors=()):
    real=root.resolve()
    if real in ancestors:
        raise ValueError("Recursive symlink "+str(root))
    if not root.is_dir():
        if root.suffix in suffixes:
            yield root
        return
    for path in sorted(root.iterdir()):
        if path.name not in ("__pycache__",".git"):
            yield from all_files(path,suffixes,(*ancestors,real))

def hash_file(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def manifest():
    suffixes={".py",".sh",".yaml",".yml",".toml",".jinja"}
    sources=set(ROOT.glob("*.py")) | set(ROOT.glob("*.sh")) | set(ROOT.glob("*.yaml"))
    sources.update(all_files(ROOT/"verl",suffixes))
    sources.update(all_files(Path(os.environ["G"])/"code",suffixes))
    scripts=Path(os.environ["E"])
    sources.update(scripts/p for p in ("env.sh","wait_ready.sh","common.py","live.py","storage.py"))
    sources.update(ROOT/p for p in ("data/catalog.json","data/seed-ordered.json","data/seed-ordered-provenance.json",
                                     "train.parquet","val.parquet","split.json","LAUNCH_SETTINGS.json"))
    judge=Path(os.environ["OUTCOME"])
    sources.update(judge/f for f in ("candidate.txt","answer_extract.py","SHA256SUMS"))
    sources.update((Path(os.environ["CH"]), Path(os.environ["w"])/"deliver/ENV/activate.sh",
                    Path(os.environ["w"])/"think10k-cpu/evidence/CONFIG/GRPO.argv"))
    result=[]
    by_real={}
    for p in sorted(sources):
        real=p.resolve(strict=True)
        if real not in by_real:
            by_real[real]=hash_file(real)
        result.append(f"{by_real[real]}  {p}\n")
    return "".join(result)

if __name__=="__main__":
    actual=manifest()
    if sys.argv[1:]==["--verify"]:
        if not APPROVED.is_file() or APPROVED.read_text()!=actual:
            raise SystemExit("APPROVED.sha256 missing or does not cover the actual files")
        print("Approved code and immutable inputs verified",len(actual.splitlines()),flush=True)
    elif sys.argv[1:]==["--candidate"]:
        if APPROVED.exists():
            raise SystemExit("Approved release is sealed")
        (ROOT/"APPROVAL_CANDIDATE.sha256").write_text(actual)
        print("Candidate manifest only",len(actual.splitlines()),flush=True)
    else:
        raise SystemExit("Use --candidate or --verify")
