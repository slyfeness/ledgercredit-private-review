"""Offline replay. Read frozen OUTPUTS, MAPPED_OUTPUTS and STATS only."""
import json,hashlib
from collections import Counter
from pathlib import Path
from final_stage import extract
from split import EVENTS
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
def index(doc):
    out={}
    for part in ('events','states'):
        for r in doc[part]:
            key=(part,r['original_line'])
            assert key not in out
            out[key]=r
    return out
def replay(load,locations):
    assert sha(locations)=='5a1d5766e20c4bb5a4634a972352023102a829a3bffcf6d4fa13c4ca48d94c63'
    locs=json.loads(locations)
    assert len(locs)==20
    audit={'locations_sha256':sha(locations),'groups':{}}
    outputs={}
    stats=json.loads(load(20,'STATS.json'))
    for n in (19,20):
        for p in (1,2):
            g=f'C{n}-{p}'
            base=json.loads(load(n,'STATS.json'))['events'][g]
            changes=[];left=[];issues=[];structure={};counts=Counter()
            kept=Counter();states=0;aux=[];results={}
            for k,log in sorted(locs.items()):
                assert k.startswith('new20c_')
                raw=load(n,f'OUTPUTS/{g}/{k}.md')
                body=raw.decode()
                path=f'MAPPED_OUTPUTS/{g}/{k}.json'
                old=json.loads(load(n,path))
                assert old['output_sha256']==sha(raw)
                analysis,text,new,conv=extract(body,log)
                new.update(key=k,output_sha256=sha(raw),log_sha256=log['log_sha'],compatible_sha256=sha(text.encode()))
                oldby=index(old);newby=index(new)
                assert oldby.keys()==newby.keys()
                for key,r in newby.items():
                    prev=oldby[key]
                    assert prev['original_cells']==r['original_cells']
                    kind=r['original_cells'][0]
                    a=prev['location'];b=r['location']
                    assert a['raw']==b['raw']
                    if a['unit']:
                        assert a==b,(g,k,key)
                    if key[0]=='states' and kind!='STATE':continue
                    if kind=='STATE':states+=1
                    else:counts[kind]+=1
                    item=dict(key=k,line=key[1],kind=kind,place=b['raw'])
                    if a['unit']:
                        kept['states' if kind=='STATE' else 'events']+=1
                    elif b['unit']:
                        changes.append(dict(item,unit=b['unit']))
                    else:
                        left.append(dict(item,candidates=b['candidates'],issues=b['issues']))
                summary=analysis['summary']
                structure[k]={f:summary[f] for f in base['structure'][k]}
                unparsed=set(summary['unparsed'])
                old_bad=set(base['structure'][k]['unparsed'])
                assert unparsed<=old_bad
                for row in summary['opportunity_table']:
                    if row['line'] in old_bad:
                        assert body.splitlines()[row['line']-1]==row['raw']
                        aux.append(dict(key=k,**row))
                assert old_bad-unparsed=={r['line'] for r in aux if r['key']==k}
                invalid={x['original_line'] for x in conv['issues'] if x['code']=='invalid_type'}
                for line in sorted(unparsed):
                    issues.append(dict(key=k,line=line,problem='invalid' if line in invalid else 'failed',raw=body.splitlines()[line-1]))
                for r in conv['rows']:
                    z=r.get('location')
                    if not z or z['unit'] or r['cells'][0] not in EVENTS|{'STATE'}:continue
                    issues.append(dict(key=k,line=r['original_line'],problem='unmapped_state' if r['cells'][0]=='STATE' else 'unmapped',place=z['raw'],raw=r['raw'],reason=z['issues']))
                out=encode(new)
                results[k]=dict(body=sha(raw),before=sha(encode(old)),after=sha(out))
                if n==20:outputs[path]=out
            assert counts==Counter(base['counts']) and states==base['states']
            assert kept['events']==base['total']-base['unmapped'] and kept['states']==base['states']-base['unmapped_state']
            tally=Counter(i['problem'] for i in issues)
            before={t:base[t] for t in ('failed','invalid','unmapped','unmapped_state')}
            after={t:tally[t] for t in before}
            assert all(after[t]<=before[t] for t in before)
            assert len(changes)+len(left)==before['unmapped']+before['unmapped_state']
            audit['groups'][g]=dict(before=before,after=after,preserved=dict(kept),newly_mapped=changes,remaining=left,auxiliary_rows=aux,files=results)
            if n==20:stats['events'][g]=dict(base,**after,issues=issues,structure=structure)
    assert len(outputs)==40
    outputs['STATS.json']=encode(stats)
    outputs['MAPPING_AUDIT.json']=encode(audit)
    return outputs

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    for name in ('p19','p20','locations','out'):
        parser.add_argument('--'+name,required=True,type=Path)
    args=parser.parse_args()
    def read(n,path):return ({19:args.p19,20:args.p20}[n]/path).read_bytes()
    files=replay(read,args.locations.read_bytes())
    args.out.mkdir(parents=True,exist_ok=False)
    for path,b in files.items():
        p=args.out/path
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(b)
