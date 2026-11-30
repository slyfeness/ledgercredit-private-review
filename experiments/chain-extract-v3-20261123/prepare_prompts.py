from pathlib import Path
import json
from hashlib import sha256

p=Path("C:/Users/24413/.codex/attachments/6fe336e4-47dd-480c-9984-89330e23b163/已粘贴的文本.txt")
task=p.read_text(encoding="utf-8")
base=Path("code")
markers=["【C 拆条件】","【S 起点】","【A 动作与返回】","【B 结论与状态】","【F 终点】","【W 整条读取】","## 设置"]
hashes={}
for name,start,end in zip("CSABFW",markers,markers[1:]):
    raw=task.split(start+"\n",1)[1].split("\n\n"+end,1)[0].encode("utf-8")
    (base/f"prompt_v3_{name}.txt").write_bytes(raw)
    hashes[name]=sha256(raw).hexdigest()
cfg=json.loads((base/"config_v2_sw.json").read_bytes())
assert cfg["reasoning_effort"]=="medium"
(base/"config_v3.json").write_text(json.dumps(cfg,indent=2)+"\n",encoding="utf-8")
Path("PROMPT_HASHES.json").write_text(json.dumps(hashes,indent=2)+"\n",encoding="ascii")
print(json.dumps(hashes))
