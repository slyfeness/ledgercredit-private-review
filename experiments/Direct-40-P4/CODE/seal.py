from prepare import *
import re,zipfile,sys,datetime,os
from collections import Counter
from parse_events import parse
def verify():
 m=read('MANIFEST.json')
 assert len(m)==40 and len({x['alias'] for x in m})==40
 config=read('CONFIG.json')
 assert config['system_sha']==sha(pr.encode())
 reqids=set()
 tests=read('VERIFY/tokenization.json')
 stats=Counter()
 assert len(tests)==40
 for x,z in zip(m,tests):
    nm=x['alias']
    assert nm==z['alias'] and z['actual']==x['input']
    alias=nm[:3];qid=pins['ids'][alias][0]
    path=f"trajectories/{qid}/{qid}__rep{nm[-1]}.json"
    f=P('TRAJECTORIES/'+nm+'.json').read_bytes()
    assert sha(f)==pins['manifest'][path]==x['sha256']
    data=json.loads(f)
    assert data['run_id']==x['run_id']
    nd=read('NEEDS/'+alias+'.json')
    needfile=x['needs_file'].split('/')[-1]
    body=(ref/needfile).read_bytes()
    assert blob(body)==x['needs_blob']==pins['us'][needfile]
    assert nd==[{k:a['raw'][k] for k in ('id','text')} for a in json.loads(body)['data']['items']]
    user=P('RENDERED/'+nm+'.md').read_text()
    loc=read('LOCATIONS/'+nm+'.json')
    stages=data['stages']
    assert len(loc)==len(data['rounds'])==len(stages)
    ev={a['event_id']:a for a in data['tool_events']}
    report=P('READ/'+nm+'.md').read_text()
    assert data['question'] in report
    assert all(item['text'] in report for item in nd)
    for st,r,v in zip(stages,data['rounds'],loc):
        txt=user[v['begin']:v['end']]
        assert st['stage_id']==v['stage_id']==r['stage_id']
        assert r['reasoning_content'] in txt and (not r['content'] or r['content'] in txt)
        assert all(user[w['begin']:w['end']] in report for w in v['pieces'])
        calls=[w for w in v['pieces'] if w['kind']=='search']
        assert [w['event_id'] for w in calls]==st['event_ids']
        for a in calls:
            e=ev[a['event_id']]
            assert json.loads(user[a['begin']:a['end']].split('\n\n',1)[1])=={'tool_name':e['tool_name'],'arguments':e['arguments']}
            docs=[k for k in v['pieces'] if k['kind']=='doc' and k['event_id']==a['event_id']]
            if e['visible_next']:
                origin=json.loads(e['return_text'])
                assert len(docs)==len(origin)==5
                for d,doc in zip(docs,origin):
                    assert d['docid']==doc['docid'] and float(d['score'])==doc['score'] and doc['snippet'] in user[d['begin']:d['end']]
                    assert d['call_id']==e['call_id']
                    stats['documents']+=1
            else:
                assert not docs
                stats['unseen']+=1
        stats['stages']+=1
    rb=P('REQUESTS/'+nm+'.json').read_bytes(); req=json.loads(rb)
    assert sha(rb)==x['request_sha256']
    assert req==dict(model='Qwen3.8-27B',messages=[{'role':'system','content':pr},{'role':'user','content':user}],temperature=.6,top_p=.95,n=1,chat_template_kwargs={'enable_thinking':True},max_tokens=98304-x['input'],return_token_ids=True)
    raw=P('RAW/'+nm+'.json').read_bytes()
    c=read('COST/'+nm+'.json')
    assert c['raw_sha']==sha(raw) and c['request_sha']==sha(rb)
    resp=json.loads(raw);ans=resp['choices'][0]
    assert len(resp['choices'])==1 and resp['model']==req['model'] and resp['id'] not in reqids
    reqids.add(resp['id'])
    assert sha(json.dumps(resp['prompt_token_ids'],separators=(',',':')).encode())==x['prompt_ids_sha']==z['hash']
    assert len(resp['prompt_token_ids'])==x['input']==resp['usage']['prompt_tokens']
    assert len(ans['token_ids'])==resp['usage']['completion_tokens']==c['output']
    original=ans['message']['content'] or ''
    assert original.encode()==P('OUTPUTS/'+nm+'.md').read_bytes() and original in report
    assert read('PARSED/'+nm+'.json')==parse(nm)
    assert 'READ/'+nm+'.md' in P('INDEX.md').read_text()
    stats['responses']+=1
 for dr in 'TRAJECTORIES RENDERED REQUESTS RAW OUTPUTS PARSED LOCATIONS READ'.split():
    assert len(list(P(dr).iterdir()))==40
 assert stats==dict(documents=1715,unseen=15,stages=329,responses=40)
 print('checks',dict(stats))
 return stats
def files():
 return sorted(p for p in P('.').rglob('*') if p.is_file() and p.name not in ['.lock','SHA256SUMS'])
def scan():
 hits=[]
 pat=re.compile(rb'(?i)(?:-----BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY-----|(?:AKIA|ASIA)[0-9A-Z]{16}|(?:gh[pousr]_|github_pat_|sk-(?:proj-)?)[A-Za-z0-9_-]{26,}|(?:password|secret|api[_-]?key|access[_-]?token)\s*["\x27]?\s*[:=]\s*["\x27][a-z0-9_+./=-]{12,}|authorization:\s*bearer\s+[a-z0-9_.-]{16,}|https?://[^/\s:]+:[^/\s]+@)')
 for p in files():
    assert not p.is_symlink() and not p.name.endswith(('.tmp','.part'))
    if pat.search(p.read_bytes()):hits.append(str(p))
 print('credential_scan',hits)
 assert not hits
def main():
 if '--scan' in sys.argv:scan();return
 assert P('VERIFY/INFERENCE_DONE.json').exists()
 stats=verify()
 scan()
 if '--verify' in sys.argv:return
 z=P('../Direct-40-P4.zip')
 assert not z.exists()
 dump('VERIFY/FINAL.json',dict(checked=stats,credential_hits=0,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),restricted=True,sensitive_config='Local path, model, loopback URLs and port metadata retained within restricted archive only.'))
 scan()
 names=files()
 sums=P('SHA256SUMS')
 sums.write_text(''.join(sha(p.read_bytes())+'  '+str(p)+'\n' for p in names))
 expected={n:h for h,n in [l.split('  ',1) for l in sums.read_text().splitlines()]}
 for p in names:assert sha(p.read_bytes())==expected[str(p)]
 expected[str(sums)]=sha(sums.read_bytes())
 temp=z.with_suffix('.zip.part')
 with zipfile.ZipFile(temp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as f:
    for p in names+[sums]:f.write(p,'Direct-40-P4/'+str(p))
 with zipfile.ZipFile(temp) as f:
    assert f.testzip() is None and len(f.namelist())==len(expected)
    for n,h in expected.items():assert sha(f.read('Direct-40-P4/'+n))==h
 temp.replace(z)
 digest=sha(z.read_bytes())
 z.with_suffix('.zip.sha256').write_text(digest+'  '+z.name+'\n')
 print(z,digest,z.stat().st_size,len(expected),datetime.datetime.now(datetime.timezone.utc).isoformat())
if __name__=='__main__':main()
