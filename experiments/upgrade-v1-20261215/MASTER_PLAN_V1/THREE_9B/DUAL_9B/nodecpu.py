"""Run one lifecycle event on the same allocated node as the trainers."""
from pathlib import Path
from urllib.request import build_opener, ProxyHandler
import os,time,sys,json
assert os.environ['SLURM_JOB_ID']=='227951'
op=sys.argv[1]
d=Path(sys.argv[2])
if op=='wait':
    path=d/sys.argv[3]
    for tick in range(175):
        if path.exists():print('ready');break
        time.sleep(.2)
    else:print('waiting')
elif op=='flag':
    (d/sys.argv[3]).write_text(sys.argv[4])
elif op in ('sleep','wake'):
    for k in ('pending','inflight','result'):assert not (d/k).exists()
    (d/'next').write_text(op)
    (d/'next').replace(d/'pending')
    assert sys.argv[3] in ('18613','18614')
    with build_opener(ProxyHandler({})).open(f'http://127.0.0.1:{sys.argv[3]}/v1/models',timeout=None) as resp:
        assert resp.status==200
        resp.read()
    info=json.loads((d/'result').read_text())
    (d/'result').rename(d/f'{sys.argv[4]}-{op}.json')
    print(json.dumps(info))
else:raise ValueError(op)
