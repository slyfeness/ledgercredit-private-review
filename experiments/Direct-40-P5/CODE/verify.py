from summarize import *
import sys
from prepare import render
def isolation(n,t):
    a=read(f'A/PARSED/{n}.json')
    return build(n,dict(rows=[r for r in a['rows'] if r['kind'] in ('P-ret','J')]))[0]==t
def check_bridge(n):
    # Independent origin checks with character offsets, not model-generated claims.
    tra=read(f'TRAJECTORIES/{n}.json')
    loc=read(f'LOCATIONS/{n}.json')
    src=text(f'RENDERED/{n}.md')
    assert render(tra,read(f'NEEDS/{n[:3]}.json'))==(src,loc)
    a=text(f'A/OUTPUTS/{n}.md')
    b=text(f'B/RENDERED/{n}.md')
    pa=parse(a,'A')
    assert pa==read(f'A/PARSED/{n}.json')
    js=read(f'J/{n}.json');mp=read(f'EVIDENCE/{n}.json')
    assert build(n,pa)==(b,js,mp) and isolation(n,b)
    assert b.startswith(src.split('# 完整解题轨迹')[0])
    jrows=[r for r in pa['rows'] if r['kind']=='J']
    assert len(jrows)==len(js)
    for i,(r,j) in enumerate(zip(jrows,js),1):
        assert j['id']=='J%03d'%i
        assert j['line']==r['line'] and j['stage']==r['stage']
        assert r['raw']==a.splitlines()[j['line']-1]
        assert '｜'.join([j['id']]+r['fields'][2:]) in b
    docs=mp['docs']; sequence=[]; seen=[]; owners={}; no_title=0
    mandatory={d for row in pa['rows'] if row['kind'] in ('J','P-ret') for d in drefs(row['raw']) if d in docs}
    for stage in loc:
        sid=stage['display']
        p0=b.index('## Stage '+sid)
        sequence.append(p0)
        for item in stage['pieces']:
            value=src[item['begin']:item['end']]
            k=item['display']
            if item['kind']=='unseen':
                assert '### '+k+' 工具返回\n\n'+value in b
                continue
            if item['kind']!='doc':
                start,end=mp['behavior'][k]
                assert b[start:end]==value
                mandatory.update(x for x in drefs(value) if x in docs)
            else:
                seen.append(k)
                d=docs[k]
                start,end=d['target']
                view=b[start:end]
                assert d['stage']==sid and d['query']=='Q'+item['event_id'] and d['docid']==str(item['docid'])
                assert view.startswith('['+k+'｜'+d['docid']+']')
                h=sha(value.split('\n',1)[1].rsplit('\n原始分数 ',1)[0].encode())
                assert h==d['sha256'] and owners.setdefault(h,k)==d['first']
                assert d['first_stage']==docs[d['first']]['stage']
                no_title+=int(d['title']=='（无标题字段）')
                if d['mode']=='full':assert view==value
                elif d['mode']=='alias':assert d['first'] in view and docs[d['first']]['mode']=='full'
                else:assert d['title'] in view and d['mode']=='index'
            sequence.append(start)
    assert sequence==sorted(set(sequence))
    assert seen==list(docs) and mandatory<=set(mp['selected'])
    for k in mandatory:assert docs[docs[k]['first']]['mode']=='full'
    assert mp['full']==sum(d['mode']=='full' for d in docs.values())
    return dict(alias=n,stages=len(loc),behaviors=len(mp['behavior']),J=len(js),documents=len(seen),B_full=mp['full'],no_title=no_title,selected_all=True,source_equal=True,raw_behavior_equal=True,allowed_only=True)
def verify():
    ids=set();checks=[];totals=Counter()
    m=read('MANIFEST.json');b=read('B/MANIFEST.json')
    assert len(m)==len(b)==40 and len({x['alias'] for x in m})==40
    diffs=read('VERIFY/P3_P5A_INPUT_DIFF.json')
    assert len(diffs)==40 and all(x['passed'] and x['other_parameters_equal'] for x in diffs)
    for x,y in zip(m,b):
        n=x['alias'];assert y['alias']==n
        assert sha(P(f'TRAJECTORIES/{n}.json').read_bytes())==x['sha256']
        check=check_bridge(n);checks.append(check)
        for ph,meta in [('A',x),('B',y)]:
            p=P(f'{ph}/REQUESTS/{n}.json')
            req=read(p);res=read(f'{ph}/RAW/{n}.json')
            cost=read(f'{ph}/COST/{n}.json')
            assert sha(p.read_bytes())==meta['request_sha256']==cost['request_sha']
            expected=for_a(text(f'RENDERED/{n}.md')) if ph=='A' else text(f'B/RENDERED/{n}.md')
            assert req==dict(model='Qwen3.8-27B',temperature=.6,top_p=.95,n=1,return_token_ids=True,chat_template_kwargs={'enable_thinking':True},
                             max_tokens=98304-meta['input'],messages=[dict(role='system',content=text(f'PROMPT_P5_{ph}.md')),dict(role='user',content=expected)])
            assert res['id'] not in ids and res['model']==req['model']
            ids.add(res['id'])
            assert len(res['prompt_token_ids'])==res['usage']['prompt_tokens']==meta['input']
            assert sha(json.dumps(res['prompt_token_ids'],separators=(',',':')).encode())==meta['prompt_ids_sha']
            assert res['usage']['completion_tokens']<=req['max_tokens']
            totals[ph]+=1
        assert read(f'A/COST/{n}.json')['replica']==read(f'B/COST/{n}.json')['replica']
    assert sum(x['stages'] for x in checks)==329 and sum(x['documents'] for x in checks)==1715
    assert len(ids)==80
    dump('VERIFY/BRIDGE.json',checks)
    dump('VERIFY/FINAL.json',dict(requests=totals,unique_raw=len(ids),source_verified=True,requests_verified=True,accounting='API token IDs and usage',inputs_verified=True))
    print('verified 80 calls',sum(x['J'] for x in checks),'J',sum(x['B_full'] for x in checks),'full docs')
if __name__=='__main__':verify()

