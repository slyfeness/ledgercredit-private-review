from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import json,re

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

root = Path.cwd()
unpacked=root/"results"
verified=json.loads((root/"VERIFIED.json").read_bytes())["files"]
paths={p.relative_to(unpacked).as_posix():digest(p) for p in unpacked.rglob("*") if p.is_file()}
assert paths==verified and len(paths)==33
target=root/"delivery"
data=target/"results"
for relative,h in paths.items():
    if relative=="REPORT.md":
        continue
    dest=data/relative
    dest.parent.mkdir(parents=True,exist_ok=True)
    copyfile(unpacked/relative,dest)
    assert digest(dest)==h
manifest=json.loads((root/"input/INPUT_MANIFEST.json").read_bytes())
for tid,v in manifest["source"].items():
    source=root/"input/prepared"/f"{tid}.json"
    dest=data/"prepared"/source.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    copyfile(source,dest)
    assert digest(dest)==v["prepared_sha256"]
source=root/"CONDITIONS_holdout.json"
copyfile(source,target/source.name)
assert digest(target/source.name)==manifest["conditions_sha256"]
report=(unpacked/"REPORT.md").read_text(encoding="utf-8")
report=re.sub(r"\((CHAIN|STATE)/",r"(results/\1/",report)
report+="\n[STATE](results/STATE/) · [prepared](results/prepared/) · [条件清单](CONDITIONS_holdout.json)\n"
(target/"REPORT.md").write_text(report,encoding="utf-8",newline="\n")
cache=json.loads((root/"CACHE.json").read_bytes())
receipt=json.loads((root/"RUN_RECEIPT.json").read_bytes())
assert receipt["prefix_cache"]==cache and f"{cache['hit_rate']:.2%}" in report
assert len([p for p in target.rglob("*") if p.is_file()])==42
print("42 delivery files, prepared SHA-256 and cache statistic verified")
