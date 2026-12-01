"""Count exact text differences in the archived tool returns; do not change model inputs."""
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent
ORIGINAL=ROOT.parent/'chain-local-e2e-v135-r451-20261130'
native=ORIGINAL/'native_m2_reference.py'
tree=ast.parse(native.read_text(encoding='utf-8'))
ns={'json':json,'re':re}
defs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('obj','return_docs')]
exec(compile(ast.Module(body=defs,type_ignores=[]),str(native),'exec'),ns)
roster=json.loads((ORIGINAL/'NEW20C_SOURCE_SELECTION.json').read_bytes())['roster']
results=[]
for alias,r in sorted(roster.items()):
    path=ORIGINAL/'NEW20C_INPUTS_V11'/f'{alias}.json'
    assert sha256(path.read_bytes()).hexdigest()==r['raw_sha256']
    raw=json.loads(path.read_bytes())
    ids={}; baseids={}; count=Counter(); differences=[]
    for e in sorted(raw['tool_events'],key=lambda e:(e['round_id'],e.get('tool_ordinal',0))):
        args=ns['obj'](e['exact_arguments'])
        search=isinstance(args.get('query'),str)
        opening=e['tool_name'].rsplit('-',1)[-1]=='open'
        if not search and not opening:continue
        for doc in ns['return_docs'](e,'search' if search else 'open',args):
            did=doc['doc'];identity=re.sub(r'@\d+$','',did);body=doc['text']
            h=sha256(body.encode('utf-8')).hexdigest();count['returned_fragments']+=1
            for name,key,seen in [('exact_id',did,ids),('base_id',identity,baseids)]:
                if key in seen:
                    count[name+'_repeat']+=1
                    if seen[key][0]!=h:
                        count[name+'_different_from_first']+=1
                        differences.append(dict(mode=name,round_id=e['round_id'],doc=did,
                            first_round=seen[key][1],first_sha256=seen[key][0],current_sha256=h))
                else:seen[key]=(h,e['round_id'])
    results.append(dict(alias=alias,source_sha256=r['raw_sha256'],counts=dict(count),differences=differences))
totals=Counter()
for r in results:totals.update(r['counts'])
(ROOT/'INPUT_FRAGMENT_AUDIT.json').write_text(json.dumps(dict(method='Exact decoded text comparison; exact doc ID and base ID stripping numeric @offset are separate. Counts are tool-return occurrences, not semantic new information or proof of delivery.',totals=dict(totals),trajectories=results),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(dict(totals))
