from pathlib import Path
import ast
source = Path(r"C:/Users/24413/.codex/chain-extract-v7-20261124/prepare_v7.py").read_text(encoding="utf-8")
frozen=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="strict_steps")
body=ast.get_source_segment(source,frozen)
prefix='''from pathlib import Path
from collections import defaultdict
import sys, json
from hashlib import sha256
'''
suffix = '''
cases = ("270","299","319","301","405","183","233","342")
work = Path(sys.argv[1])
split=json.loads((work/"split.json").read_bytes())
assert sha256((work/"split.json").read_bytes()).hexdigest()=="f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67"
assert set(cases) <= set(map(str,split["train"])) and not set(cases)&set(map(str,split["test"]))
source = Path("/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO4_REGEN_20261122/natural_search/BrowseCompPlus/trajectories")
frozen = json.loads((Path(__file__).parent/"v7_selection_holdout.json").read_bytes())
assert set(frozen)==set(cases)
result={}
for q in cases:
    path=source/(q+"__rep1")/"trajectory.json"
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==frozen[q]["trace_sha256"]
    strict=strict_steps(json.loads(raw),range(frozen[q]["steps"]))
    assert strict==frozen[q]["strict"]
    result[q]=strict
(work/"STRICT.json").write_text(json.dumps(result,separators=(",",":"))+"\\n",encoding="utf-8")
print("Verified",sum(len(r) for r in result.values()),"stages and",sum(bool(x) for r in result.values() for x in r.values()),"strict stages")
'''
Path("compute_strict_v113.py").write_text(prefix+"\n"+body+"\n"+suffix,encoding="utf-8",newline="\n")
import json
selection=json.loads(Path(r"C:/Users/24413/.codex/chain-extract-v7-20261124/SELECTION.json").read_bytes())
keys=("270","299","319","301","405","183","233","342")
Path("v7_selection_holdout.json").write_text(json.dumps({q:selection["traces"][q] for q in keys},separators=(",",":"))+"\n",encoding="utf-8",newline="\n")
