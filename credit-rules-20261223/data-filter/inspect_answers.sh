source env.sh
"$py" - <<'PY'
import json,os
from pathlib import Path
D=Path(os.environ['D']);B=Path(os.environ['B'])
sel={'Pulmonaria obscura','Canada'}
meta={r['qid']:r for name in ('info','mus') for r in json.loads((D/(name+'.json')).read_bytes())}
for f in sorted((D/'batches').glob('*.json')):
 for row in json.loads(f.read_bytes())['rows']:
  s=row['stats']
  a=s['answer']
  if any(x in a for x in sel) and ('</think>' in a or '<answer>' in a):
   msg=row['messages'][-1]
   g=json.loads((D/'grades'/(s['uid']+'.json')).read_bytes())
   print(s['qid'],repr(meta[s['qid']]['reference']),repr(a),msg['role'],repr(msg['content'][-340:]),g.get('skip'))
print('historical controls')
cs=[json.loads(l) for l in (B/'run/extra.jsonl').read_text().splitlines()]
from collections import Counter
print(Counter((r['key'][:5],r['large']) for r in cs if r['key'].startswith(('mixed','wrong'))))
PY
