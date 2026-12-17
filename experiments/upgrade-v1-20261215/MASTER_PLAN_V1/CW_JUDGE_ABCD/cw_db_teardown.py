from pathlib import Path
import re, json,os,ast
p=Path(os.environ['P'])
logs=(p/'cw_replay_local/controller-db.log').read_text()
ready=re.search(r'(\S+) JUDGE_READY',logs)[1]
stop=re.search(r'(\S+) JUDGE_ENDED 227951\.1713',logs)[1]
gpu=ast.literal_eval(re.search(r'cleanup 227951 RUNNING .*?(\{.*\})',logs)[1])
assert max(gpu.values())==0
assert 'temporary Judge without reasoning parser' in Path('logs/judge.raw').read_text()
res=dict(ready_utc=ready,stopped_utc=stop,step='227951.1713',idle_mib=gpu,parent='227951 RUNNING',judge_config='TP2, no reasoning parser, temp service',training=False)
print(res)
(Path(os.environ['OUT'])/'SERVICE.json').write_text(json.dumps(res,indent=2)+'\n')
