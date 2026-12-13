"""Usage from delivered directory: python CODE/replay.py (read-only, no dependencies)."""
import json
from pathlib import Path
from hashlib import sha256
from service_backend_m2ind import read
from mapping import tables
from adapter import parse,convert,compatible
root=Path(__file__).resolve().parent
if root.name=='CODE':root=root.parent
if (root/'SHA256SUMS').exists():
    for row in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        h,name=row.split('  ',1)
        assert sha256((root/name).read_bytes()).hexdigest()==h,name
def txt(name):return (root/name).read_text(encoding='utf8')
schema=txt('PROMPT_B.md').split('# 第四部分：')[1]
logs=read(root/'LOCATIONS.json')
for k,log in logs.items():
    for g in ('A','B'):
        result=read(root/'RAW'/g/(k+'.json'))['raw_response']['choices'][0]['message'].get('content') or ''
        assert result.encode()==(root/'OUTPUTS'/g/(k+'.md')).read_bytes()
    a=tables(txt('OUTPUTS/A/'+k+'.md'),log)
    old=read(root/'MAPPED_OUTPUTS/A'/(k+'.json'))
    assert all(a[x]==old[x] for x in a)
    facts=parse(txt('OUTPUTS/B/'+k+'.md'),schema)
    ev,st,mp,audit=convert(facts,log)
    for n,data in [('PARSED_FACTS',facts),('GENERATED_EVENTS',ev),('GENERATED_STATES',st),('CONVERSION_LOGS',audit)]:
        assert json.loads(json.dumps(data))==read(root/n/(k+'.json')),(k,n)
    assert mp==read(root/'MAPPED_OUTPUTS/B'/(k+'.json'))['records']
    assert compatible(ev,st)==txt('COMPATIBLE_OUTPUTS/'+k+'.md')
print('Verified',len(logs),'paired records.')

