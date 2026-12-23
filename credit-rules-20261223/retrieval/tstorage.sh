source env.sh
export CUDA_VISIBLE_DEVICES="" DIRECT_IO=1
nice -n 15 "$ep" -u - <<'PY'
from storage import *
import hashlib
n=Path('fast/card0.fp16').stat().st_size//1536
a,m=read_half(dict(splits=[0,n]))
assert len(a)==1
for j in range(64):
 d=json.load(open(f'fast/{j:03}.json'))
 start=d['offset']
 assert hashlib.sha256(memoryview(a[0]).cast('B')[start:start+d['rows']*1536]).hexdigest()==d['sha']
print('direct reader checked',n)
PY
