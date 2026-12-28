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
pr=P('PROMPT_P5_A.md').read_text()
assert sha(pr.encode())=='9e9f8e83f30d32ec240c073245c374ae8f95a8f6accf57d1e80c1528c59c10e9'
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
def for_a(u):
 suffix='\n\n请按照要求逐Stage完成四类事件标注。'
 assert u.endswith(suffix)
 return u[:-len(suffix)]
def main():
 from transformers import AutoTokenizer
 p1=P(os.getenv('P3_ROOT','/file_storage02/home/ACCOUNT/lanyi/ledger-grpo-pilot/Direct-40-P3-public/gitdir/experiments/Direct-40-P3'))
 assert not list(P('A/RAW').iterdir())
 assert read('VERIFY/pins.json')==read(p1/'VERIFY/pins.json')
 assert P('USER_TEMPLATE.md').read_bytes()==(p1/'USER_TEMPLATE.md').read_bytes()
 assert P('CODE/parse_events.py').read_bytes()==(p1/'CODE/parse_events.py').read_bytes()
 tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
 assert tok.chat_template==(model/'chat_template.jinja').read_text()
 manifest=read(p1/'MANIFEST.json')
 assert [m['alias'] for m in manifest]==[a+'_'+str(i) for a in 'B03 B05 B06 B07 B10 B12 B13 B15 B18 B20'.split() for i in range(1,5)]
 counts=collections.Counter()
 ends=collections.Counter()
 diffs=[]
 for m in manifest:
    nm=m['alias']
    files=['TRAJECTORIES/'+nm+'.json','NEEDS/'+nm[:3]+'.json','RENDERED/'+nm+'.md','LOCATIONS/'+nm+'.json']
    for f in files:
        assert P(f).read_bytes()==(p1/f).read_bytes(),f
    raw,needs,user,loc=files
    t=read(raw)
    assert sha(P(raw).read_bytes())==m['sha256']
    msg,positions=render(t,read(needs))
    assert msg.encode()==P(user).read_bytes() and positions==read(loc)
    if nm.endswith('_1'):
        counts['needs']+=len(read(needs))
        counts['questions']+=1
    counts['trajectories']+=1
    counts['stages']+=len(positions)
    counts.update(r['stage_type'] for r in positions)
    counts['multi']+=sum(len(s['event_ids'])>1 for s in t['stages'])
    counts['requests']+=len(t['tool_events'])
    counts['visible']+=sum(e['visible_next'] for e in t['tool_events'])
    counts['docs']+=sum(s['kind']=='doc' for r in positions for s in r['pieces'])
    ends[t['termination']]+=1
    request=P('REQUESTS/'+nm+'.json')
    old=read(p1/request)
    assert sha((p1/request).read_bytes())==m['request_sha256']
    prior=old['messages'][0]['content']
    old_user=old['messages'][1]['content']
    assert prior.encode()==(p1/'PROMPT_DIRECT_P3.md').read_bytes()
    assert old_user==msg and m['input']+old['max_tokens']==98304
    ids=tok.apply_chat_template(old['messages'],tokenize=True,enable_thinking=True,add_generation_prompt=True,return_dict=False)
    assert sha(json.dumps(ids,separators=(',',':')).encode())==m['prompt_ids_sha']
    msg=for_a(msg)
    messages=[dict(role='system',content=pr),dict(role='user',content=msg)]
    ids=tok.apply_chat_template(messages,tokenize=True,enable_thinking=True,add_generation_prompt=True,return_dict=False)
    assert tok.decode(ids[-8:]).endswith('<think>\n') and len(ids)<98304
    req=dict(model='Qwen3.8-27B',messages=messages,temperature=.6,top_p=.95,n=1,chat_template_kwargs={'enable_thinking':True},max_tokens=98304-len(ids),return_token_ids=True)
    request=P('A')/request
    dump(request,req)
    back=read(request)
    back['messages'][0]['content']=prior
    back['max_tokens']=old['max_tokens']
    assert back["messages"][1]["content"]==for_a(old_user)
    back["messages"][1]["content"]=old_user
    assert back==old
    diffs.append(dict(alias=nm,trajectory_sha256=m['sha256'],needs_sha256=sha(P(needs).read_bytes()),P3_user_sha256=sha(old_user.encode()),P5A_user_sha256=sha(msg.encode()),source_user_equal=True,removed_only_p3_instruction=True,stage_and_locations_equal=True,location_sha256=sha(P(loc).read_bytes()),P3_system_sha256=sha(prior.encode()),P5A_system_sha256=sha(pr.encode()),P3_input=m['input'],P5A_input=len(ids),P3_max_tokens=old['max_tokens'],P5A_max_tokens=req['max_tokens'],other_parameters_equal=True,passed=True))
    m.update(input=len(ids),max_tokens=req['max_tokens'],prompt_ids_sha=sha(json.dumps(ids,separators=(',',':')).encode()),request_sha256=sha(request.read_bytes()))
    print(nm,len(ids),req['max_tokens'])
 assert counts==dict(questions=10,needs=60,trajectories=40,stages=329,tool=300,final=25,partial=4,multi=37,requests=358,visible=343,docs=1715)
 shape=dict(counts=counts,termination=ends)
 assert shape==read(p1/'VERIFY/shape.json')
 dump('VERIFY/shape.json',shape)
 dump('VERIFY/P3_P5A_INPUT_DIFF.json',diffs)
 dump('MANIFEST.json',manifest)
 print('VERIFIED',len(manifest),counts)
if __name__=='__main__':main()
