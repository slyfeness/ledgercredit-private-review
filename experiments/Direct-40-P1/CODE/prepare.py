from pathlib import Path as P
import json,hashlib,collections,os,datetime
from decimal import Decimal
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read(p):return json.loads(P(p).read_bytes())
def dump(p,x):P(p).write_text(json.dumps(x,indent=2,ensure_ascii=False))
base=P('/file_storage01/home/ACCOUNT/lanyi')
src=base/'reports/bcp100x4-github-20261202.8h7CHT/deliverables'
ref=base/'projects/ledger-grpo-pilot/E2E-40-01/RESULT/U6T/PARSED/U6T-1'
model=base/'models/Qwen3.8-27B'
pins=read('VERIFY/pins.json')
pr=P('PROMPT_DIRECT_P1.md').read_text()
assert sha(pr.encode())=='675bf8cf8247374ecc85446ddd8aa3a73bd89cb2cb2872fce4b8abb227ec0e9e'
assert sha(P('USER_TEMPLATE.md').read_bytes())=='e439ee375be6921f6a879b6761bb6d014a718ec2c0c86bf261641d2cba593c5e'
def render(f,items):
 question=f['question']
 original='# 原始题目\n\n'+question+'\n\n# 信息需求清单\n\n'+'\n'.join(i['id']+'. '+i['text'] for i in items)+'\n\n# 完整解题轨迹'
 u=original
 ix=[]
 def put(kind,key,txt,**more):
    nonlocal u
    u+='\n\n'
    start=len(u)
    u+=txt
    row['pieces'].append(dict(kind=kind,display=key,begin=start,end=len(u),**more))
    assert u[start:]==txt
 rs=f['rounds'];ev=f['tool_events']
 assert [s['order'] for s in f['stages']]==list(range(1,len(rs)+1))
 assert [x['event_id'] for x in ev]==list(map(str,range(1,len(ev)+1)))
 seen=[]
 for r,s in zip(rs,f['stages']):
    k=s['order'];rid=r['round_id'];sid=s['stage_id'];ty=s['stage_type']
    assert [rid]==s['round_ids'] and r['stage_id']==sid and r['stage_type']==ty
    assert sid==f['run_id']+f':S{k:03}' and k==rid
    sl=f'S{k:03}'
    row=dict(display=sl,stage_id=sid,round_id=rid,stage_type=ty,cost=s['cost'],begin=len(u)+2,pieces=[])
    u+='\n\n## Stage '+sl
    put('thought',f'T{k}',f'### T{k} 前置思考\n\n'+r['reasoning_content'])
    if ty=='final':
        assert r['content'] and r['content']==f['final_answer'] and k==len(rs)
        put('final','F','### F 最终回答\n\n'+r['content'])
    elif r['content']:
        put('content',f'X{k}',f'### X{k} 正文\n\n'+r['content'])
    events=[a for a in ev if a['stage_id']==sid]
    assert [a['event_id'] for a in events]==s['event_ids']
    assert len(events)==s['cost']['tool_calls'] and bool(events)==(ty=='tool')
    for e in events:
        j=e['event_id'];seen.append(j)
        assert e['round_id']==rid
        v=json.dumps(dict(tool_name=e['tool_name'],arguments=e['arguments']),ensure_ascii=False)
        put('search','Q'+j,'### Q'+j+' 搜索请求\n\n'+v,event_id=j,call_id=e['call_id'],visible=e['visible_next'])
    for e in events:
        j=e['event_id']
        assoc=dict(event_id=j,call_id=e['call_id'],visible=e['visible_next'])
        u+='\n\n### Q'+j+' 工具返回'
        if not e['visible_next']:
            put('unseen','Q'+j,'本次请求无智能体可见返回',**assoc)
            continue
        docs=json.loads(e['return_text'],parse_float=Decimal)
        assert [d['docid'] for d in docs]==e['document_ids']
        for rank,d in enumerate(docs,1):
            assert set(d)=={'docid','score','snippet'}
            key=f'D{j}.{rank}'
            put('doc',key,'['+key+'｜'+str(d['docid'])+']\n'+d['snippet']+'\n原始分数 '+str(d['score']),rank=rank,docid=d['docid'],score=str(d['score']),**assoc)
    row['end']=len(u);ix.append(row)
 assert seen==[a['event_id'] for a in ev]
 u+='\n\n# 真实终止情况\n\n'+f['termination']+('' if rs[-1]['stage_type']=='final' else '\n未提交')+'\n\n请按照要求逐Stage完成四类事件标注。'
 return u,ix
def main():
 assert not any(P('RAW').iterdir())
 assert blob((src/'SHA256SUMS').read_bytes())==pins['manifest_blob']
 manifest=[]
 counts=collections.Counter();end=collections.Counter()
 for alias,(qid,count) in pins['ids'].items():
    fn='BCPNEW20_'+alias[1:]+'.json'
    b=(ref/fn).read_bytes()
    assert blob(b)==pins['us'][fn]
    needs=[{k:v['raw'][k] for k in ('id','text')} for v in json.loads(b)['data']['items']]
    assert [x['id'] for x in needs]==[f'C{i+1}' for i in range(count)]
    dump('NEEDS/'+alias+'.json',needs)
    counts['needs']+=count
    counts['questions']+=1
    for i in range(1,5):
        nm=alias+'_'+str(i)
        rel=f'trajectories/{qid}/{qid}__rep{i}.json'
        b=(src/rel).read_bytes(); assert sha(b)==pins['manifest'][rel]
        f=json.loads(b)
        assert str(qid)==str(f['query_id']) and f['run_id']==f'{qid}__rep{i}' and int(f['repetition'])==i and f['model']=='Qwen3.5-9B'
        if i==1:question=f['question']
        assert f['question']==question
        P('TRAJECTORIES/'+nm+'.json').write_bytes(b)
        u,ix=render(f,needs)
        P('RENDERED/'+nm+'.md').write_text(u)
        dump('LOCATIONS/'+nm+'.json',ix)
        st=f['stages']
        counts['trajectories']+=1
        counts['stages']+=len(st);counts.update(s['stage_type'] for s in st)
        counts['multi']+=sum(len(s['event_ids'])>1 for s in st)
        counts['requests']+=len(f['tool_events'])
        counts['visible']+=sum(e['visible_next'] for e in f['tool_events'])
        counts['docs']+=sum(a['kind']=='doc' for r in ix for a in r['pieces'])
        end[f['termination']]+=1
        if nm=='B07_2':assert f['rounds'][1]['content'] in u and ix[1]['pieces'][1]['kind']=='content'
        manifest.append(dict(alias=nm,qid=qid,run_id=f['run_id'],source='experiments/browsecomp-plus-100x4-20261202/'+rel,sha256=sha(b),needs_file='experiments/E2E-40-01/U6T/PARSED/U6T-1/'+fn,needs_blob=pins['us'][fn],rendered=sha(u.encode()),stages=len(st),queries=len(f['tool_events']),termination=f['termination'],policy=sum(s['cost']['policy_tokens'] for s in st),tool=sum(e['return_tokens'] for e in f['tool_events'] if e['visible_next'])))
 print(counts,end,flush=True)
 assert counts==dict(questions=10,needs=60,trajectories=40,stages=329,tool=300,final=25,partial=4,multi=37,requests=358,visible=343,docs=1715)
 assert end==dict(MODEL_FINAL_STOP=25,CONTEXT_LIMIT_STOP=10,GENERATION_LENGTH_STOP=4,SAFETY_CEILING_STOP=1)
 dump('VERIFY/shape.json',dict(counts=counts,termination=end))
 from transformers import AutoTokenizer
 tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
 assert tok.chat_template== (model/'chat_template.jinja').read_text()
 for r in manifest:
    nm=r['alias']
    msg=[dict(role='system',content=pr),dict(role='user',content=P('RENDERED/'+nm+'.md').read_text())]
    ids=tok.apply_chat_template(msg,tokenize=True,enable_thinking=True,add_generation_prompt=True,return_dict=False)
    assert tok.decode(ids[-8:]).endswith('<think>\n'),repr(tok.decode(ids[-8:]))
    n=len(ids);r.update(input=n,max_tokens=98304-n,prompt_ids_sha=sha(json.dumps(ids,separators=(',',':')).encode()))
    print(nm,n,98304-n,flush=True)
    assert n<98304
    obj=dict(model='Qwen3.8-27B',messages=msg,temperature=.6,top_p=.95,n=1,chat_template_kwargs={'enable_thinking':True},max_tokens=98304-n,return_token_ids=True)
    dest=P('REQUESTS/'+nm+'.json')
    dump(dest,obj)
    r['request_sha256']=sha(dest.read_bytes())
 dump('MANIFEST.json',manifest)
 print('VERIFIED',len(manifest))
if __name__=='__main__':main()
