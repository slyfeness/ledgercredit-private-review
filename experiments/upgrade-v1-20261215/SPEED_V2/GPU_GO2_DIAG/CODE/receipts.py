from pathlib import Path
import os,hashlib
root=Path('delivery/SPEED_V2/GPU_GO2_DIAG')
s=['# 位置张量的构造和使用','', '下列行号来自本次诊断使用的 CW 工作副本。B 的配置分支在 rollout 中多占两行，A/C 运行时该处以下的行号减 2。','']
for path,blocks in [('rollout/sglang_rollout/sglang_rollout.py',[(1322,1324),(1335,1337),(1357,1373)]),('actor/dp_actor.py',[(110,116),(250,263)])]:
    src=Path("work/CW-GRPO/verl/workers")/path
    lines=src.read_text().splitlines()
    s.extend(['## '+str(src),'','SHA-256 `'+hashlib.sha256(src.read_bytes()).hexdigest()+'`',''])
    for start,end in blocks:
        s.extend(['```']+[f'{i:5}  '+lines[i-1] for i in range(start,end+1)]+['```',''])
(root/'POSITION_SOURCE.md').write_text('\n'.join(s)+'\n')
for tag in ('D','E'):
    log=max(Path('cases/DE').glob(tag+'-*.log'),key=lambda x:x.stat().st_mtime)
    lines=[x for x in log.read_text().splitlines() if x.startswith(('SCORED ','BACKEND '))]
    assert len(lines)>=1
    (root/f'LOGS/{tag}.txt').write_text('\n'.join(lines)+'\n')

import re
for name in ('A01','A23','B'):
    log=max(Path('cases',name).glob('train-*.log'),key=lambda x:x.stat().st_mtime)
    lines=[re.sub(r'\x1b\[[0-9;]*m','',x) for x in log.read_text(errors='replace').splitlines() if ('Mamba Cache is allocated.' in x or ('max_total_num_tokens=' in x and 'context_len=' in x) or 'SCORED B_' in x or 'B_DONE' in x or 'SAMPLING_DONE' in x) and len(x)<500]
    (root/f'LOGS/{name}.txt').write_text('\n'.join(lines)+'\n')
lines=[]
for src,term in [('cases/B/train-304.log','RuntimeError: Not enough memory.'),('cases/DE/D-306.log','torch.OutOfMemoryError:')]:
    rows=[s for s in Path(src).read_text(errors='replace').splitlines() if term in s]
    lines.append(src+'  '+rows[0][rows[0].index(term):])
(root/'LOGS/memory.txt').write_text('\n'.join(lines)+'\n')
