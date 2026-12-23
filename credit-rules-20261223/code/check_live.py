"""Re-run the original 18 checks against the current staged trees, not the earlier installation."""
import os,json
from pathlib import Path
w=Path(os.environ['w'])
source=(w/'deliver/CODE/hashes.py').read_text()
assert source.count("(d/'ENV/search.sha256')")==1
code=source.split("(d/'ENV/search.sha256')")[0].replace("w=Path(os.environ['w'])","w=Path(os.environ['j'])")
source=source.replace("new=(w/'work'/name/path).read_bytes()","new=(Path.cwd()/path if name=='CW-GRPO' else w/'work'/name/path).read_bytes()")
source=source.replace("w/'work'/C/'verl/trainer/ppo/eg_recipe.py'","Path.cwd()/'verl/trainer/ppo/eg_recipe.py'")
ns={}
exec(compile(code,'pinned_protection_check','exec'),ns)
rows=ns['rows']
assert len(rows)==18 and all(a==b for label,a,b in rows)
assert [list(t) for t in rows]==json.loads((Path(os.environ['P'])/'PROTECTED.json').read_text())
(Path(__file__).parent/'HASHES.json').write_text(json.dumps(rows,indent=2)+'\n')
print('hashes',len(rows))
