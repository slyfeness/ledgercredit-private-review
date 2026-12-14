"""Run from each experiment root, SIMPLE first. Sibling Pilot-11 supplies A0.
Keep the two pre-fix experiments at ../original/<experiment>. No inference."""
from parse_simple import *
import sys
p12='S1' not in groups
stem=P.cwd().name
oldroot=P('../original')
simple='m3-simple-01-20261214'
base=oldroot/stem
hist=read(base/'STATS.json')
if p12:
    from baseline import display,COMPS
    assert P('CODE/parse_simple.py').read_bytes()==(SIMPLE/'CODE/parse_simple.py').read_bytes()
    names=[*groups,'S1','S2','A0']
    sep=' vs '
else:
    COMPS=[('S1','S2'),('S1','A0'),('S2','A0')]
    names=[*groups,'A0']
    sep='-'
old={};data={};diff=[];amb=[];recipes={};audit={}
for k in sorted(logs):
    old[k]={};data[k]={}
    header=next(s for s in verified('INPUTS/'+k+'.md').splitlines() if s.startswith('| 次 |'))
    assert [s.strip() for s in header.strip('|').split('|')]==['次',*TITLES]
    for g in names:
        if g=='A0':
            old[k][g]=data[k][g]=get(k,g)
            continue
        path=P('.') if g in groups else SIMPLE
        before=read(oldroot/path.resolve().name/'MAPPED_OUTPUTS'/g/(k+'.json'))
        current=get(k,g) if g in groups else read(path/'MAPPED_OUTPUTS'/g/(k+'.json'))
        fname=k+'.json'
        rec=read(path/'RAW'/g/fname)
        q=read(path/'REQUESTS'/g/fname)
        body=(path/'OUTPUTS'/g/(k+'.md')).read_bytes()
        assert rec['request']==q and q['messages'][1]['content'].encode()==verified('INPUTS/'+k+'.md').encode()
        assert (rec['raw_response']['choices'][0]['message'].get('content') or '').encode()==body
        assert sha(body)==before['output_sha256']==current['output_sha256']
        assert before['compatible_sha256']==current['compatible_sha256']
        assert len(before['events'])==len(current['events'])
        assert not current['states']
        for key in ('invalid_labels','unparsed','outside','source_headers'):
            assert before[key]==current[key]
        audit.setdefault(g,{})[k]=dict(request=sha((path/'REQUESTS'/g/fname).read_bytes()),raw=sha((path/'RAW'/g/fname).read_bytes()),output=sha(body))
        for x,y in zip(before['events'],current['events']):
            assert {f:z for f,z in x.items() if f!='location'}=={f:z for f,z in y.items() if f!='location'}
            a=x['location'];b=y['location'];line=y['original_line']
            assert a['raw']==b['raw']==y['original_cells'][3] and y['original_raw']==body.decode().splitlines()[line-1]
            if b['unit']:
                assert b['unit'] in logs[k]['rows'] or b['unit']==logs[k]['tail']
                assert not b['issues'] and b['candidates']==[b['unit']]
            if g not in groups:continue
            item=dict(group=g,trajectory=k,line=line,position=b['raw'],before=a['unit'],after=b['unit'],rules=b.get('position_rules',[]),issues=b['issues'],candidates=b['candidates'])
            if a['unit']!=b['unit']:diff.append(item)
            if not b['unit']:
                assert not a['unit']
                if 'multiple_units' in b['issues']:item['reason']='多个生成单元'
                elif 'terminal_not_present' in b['issues'] and not logs[k]['tail']:item['reason']='无独立终局生成'
                else:item['reason']='、'.join(b['issues'])
                amb.append(item)
        old[k][g]=before
        data[k][g]=current
    (display if p12 else side)(k,data[k])
def matrix(d):
    return {sep.join([a,b]):dict(**compare(d,a,b),n=len(d)) for a,b in COMPS}
pre=matrix(old);post=matrix(data)
for key,r in hist['jaccard'].items():
    a,b=key.split(sep)
    assert compare({k:old[k] for k in r['by_trajectory']},a,b)['overall']==r['overall']
res=dict(events={g:dict(**events(data,g),trajectories=len(data)) for g in names},jaccard=post,
         before_same20=pre,prior_events={g:events(old,g) for g in names},
         coordinate_aliases={g:[dict(trajectory=k,line=x['original_line'],unit=x['location']['unit']) for k,v in data.items() for x in v[g]['events'] if 'prior' in x['location']] for g in names},
         costs=hist['costs'],diag01_ref=hist['diag01_ref'])
if p12:
    old12=read('SIMPLE_AUDIT.json')
    for g in ['S1','S2']:
        for k,info in old12['receipts'][g].items():
            assert audit[g][k]['raw']==info['raw'] and audit[g][k]['output']==info['output']
    orig=read(SIMPLE/'STATS.json')
    assert all(orig['events'][g]==res['events'][g] for g in ('S1','S2'))
    res['costs'].update({g:orig['costs'][g] for g in ('S1','S2')})
    res['source_S2_04']=audit['S2']['new20c_04']
    res['prior_19']=hist['jaccard']['P12-2 vs S2']['overall']
else:
    res['without04']=compare({k:v for k,v in data.items() if k!='new20c_04'},*groups)
    res['paired_without_o']=compare(data,*groups,omit_o=True)
    res['long']=hist['long']
def independently_verify(d,m):
    for name,z in m.items():
        for t in ('overall',*TYPES):
            if t not in z:continue
            def keyset(g):
                return {(k,x['cells'][0],x['cells'][1],x['location']['unit']) for k,b in d.items() for x in b[g]['events'] if x['location']['unit'] and (t=='overall' or x['cells'][0]==t) and ('A0' not in name or x['cells'][0]!='O')}
            x,y=map(keyset,name.split(sep))
            assert (z[t]['n'],z[t]['d'])==(len(x&y),len(x|y))
            assert len(z['by_trajectory'])==20
independently_verify(data,post)
independently_verify(old,pre)
for g in names:
    for f in ('total','counts','extra','failed','invalid','outside'):
        assert res['events'][g][f]==res['prior_events'][g][f]
    print(g,res['prior_events'][g]['unmapped'],res['events'][g]['unmapped'],Counter(i['reason'] for i in amb if i['group']==g),sum(i['group']==g and bool(i['before']) for i in diff))
    if g in groups:
        assert res['events'][g]['unmapped']==sum(i['group']==g for i in amb)
for name in post:
    print(name,pre[name]['overall'],post[name]['overall'])
write('STATS.json',res)
write('POSITION_AUDIT.json',dict(previous=hist['jaccard'][sep.join(groups)]['overall'],changes=diff,remaining=amb,verified=audit,positions_sha256=sha(P('CODE/parse_simple.py').read_bytes()),locations_sha256=sha(P('LOCATIONS.json').read_bytes()),model_calls=0))

