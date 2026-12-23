import json,os,time,uuid,random,math,shutil,statistics as st,re,collections
from pathlib import Path
import torch,numpy as np
from judges import grade,Z
from train_audit import candidate_answer, receipt, check_reward, check_advantage
import production_status
import bcp_monitor as mon
from verl.utils.reward_score.search_r1_like_qa_em import extract_solution,em_check,count_answer_tags
from position_audit import verify
run=Path(os.environ['GO2_CASE'])
split=json.loads((Z/'split.json').read_text())
def dum(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.generic):return x.item()
 if hasattr(x,'model_dump'):return x.model_dump()
 return str(x)
def write(p,x):
 with (run/p).open('a') as f:print(json.dumps(x,default=dum,ensure_ascii=False,allow_nan=False),file=f)
def grouped(rows):
 g=collections.defaultdict(list)
 for r in rows:g[r['qid']].append(r)
 return g
def summary(rows,val):
 g=grouped(rows)
 assert len(g)==(100 if val else 16) and all(len(v)==(2 if val else 8) for v in g.values())
 group=[dict(qid=q,correct=sum(r['hit'] for r in v),zero_var=len({r['reward'] for r in v})==1) for q,v in g.items()]
 out={k:st.mean(float(r[k]) for r in rows) for k in ('reward','hit','em','gen','tokens','think','calls','rounds','submitted','turn_limit','context_limit','at_cap','queries','duplicates')}
 out.update(all_wrong=st.mean(r['correct']==0 for r in group),all_right=st.mean(r['correct']==(2 if val else 8) for r in group),zero_var=st.mean(r['zero_var'] for r in group),format_error_rate=sum(r['bad_format'] for r in rows)/sum(r['rounds'] for r in rows),repeat_rate=sum(r['duplicates'] for r in rows)/max(1,sum(r['queries'] for r in rows)),cap_per_call=sum(r['cap_count'] for r in rows)/sum(r['rounds'] for r in rows))
 if val:out['pass2']=1-out['all_wrong']
 try:mon.record(run,rows)
 except Exception as exc:mon.report_error(run,rows[0]['step'],'record',exc)
 write('groups.jsonl',dict(step=rows[0]['step'],validation=val,groups=group))
 return out
def score(self,batch,step,val):
 data=batch.batch;m=batch.non_tensor_batch;tok=self.tokenizer
 answers=[];info=[];rows=[]
 for i,extra in enumerate(m['extra_info']):
  q=str(extra['index']);assert q in split['val' if val else 'train']
  msg=m['messages'][i]['messages']
  final=msg[-1]['content'] or ''
  a=candidate_answer(msg[-1])
  gold=list(m['reward_model'][i]['ground_truth']['target'])
  answers.append(dict(question=extra['question'],reference=gold,answer=a))
  info.append((q,bool(a and em_check(a,gold)),max(count_answer_tags(final))>10))
 tag=('val' if val else 'train')+str(step)
 pred=grade('outcome',answers,tag)
 reward=torch.zeros_like(data['responses'],dtype=torch.float32)
 closing=tok.convert_tokens_to_ids('</think>')
 endings=mon.terminals(run)
 rollout=self.config.actor_rollout_ref.rollout
 limit=int(rollout.multi_turn.max_assistant_turns)
 cap=int(rollout.multi_turn.max_assistant_new_tokens)
 eos={tok.convert_tokens_to_ids(k) for k in ('<|im_end|>','<|endoftext|>')}
 for i,((qid,em,penalty),out,resp) in enumerate(zip(info,pred,answers)):
  mask=data['response_mask'][i].bool()
  count=int(data['attention_mask'][i,data['prompts'].shape[1]:].sum())
  length=int(data['attention_mask'][i].sum())
  v=float(out['label'])*(.25 if penalty else 1)
  reward[i,count-1]=v
  audit_id=str(m['sampled_rollout_audit'][i]['request_id'])
  evidence=receipt(audit_id)
  if not val:
   check_reward(reward[i],mask,count,out,penalty)
  turns=m['sampled_rollout_audit'][i]['rounds']
  msg=m['messages'][i]['messages']
  lens=[];thought=[];n=0;queries=[];bad=0
  generated=[t for t in msg if t['role']=='assistant']
  for k,part in enumerate(turns):
   start=part['offset'];l=part['sampled']
   ids=data['responses'][i,start:start+l].tolist()
   lens.append(l);thought.append(ids.index(closing) if closing in ids else l)
   txt=tok.decode(ids,skip_special_tokens=False)
   calls=generated[k].get("tool_calls") or [] if k<len(generated) else []
   bad+=int(('<tool_call' in txt or '</tool_call>' in txt) and (not calls or txt.count('<tool_call>')!=len(calls)))
   for call in calls:
    fn=call.get('function',{})
    if fn.get('name')!='search':continue
    n+=1;args=fn.get('arguments') or {}
    if isinstance(args,str):
     try:args=json.loads(args)
     except ValueError:continue
    if isinstance(args,dict):
     qs=args.get('query_list',[])
     if isinstance(qs,list):queries.extend(' '.join(str(s).casefold().split()) for s in qs)
  submitted=bool(resp['answer'])
  row=dict(qid=qid,step=step,validation=val,request=str(m['request_id'][i]),decision=out.get("skip","judged"),hit=out['label'],em=em,reward=v,penalty=penalty,tokens=length,gen=sum(lens),think=sum(thought),rounds=len(lens),turn_tokens=lens,thinking_tokens=thought,calls=n,queries=len(queries),duplicates=len(queries)-len(set(queries)),bad_format=bad,submitted=submitted,at_cap=cap in lens,cap_count=lens.count(cap))
  mon.categorize(row,msg,txt if turns else '',ids if turns else [],limit,cap,int(rollout.max_model_len),eos,endings.get((str(m["sampled_rollout_audit"][i]["request_id"]),len(lens))))
  if sum(lens)!=int(mask.sum()):raise ValueError('generation coverage mismatch')
  row.update(evidence,answer=resp['answer'])
  rows.append(row)
  write('reward_audit.jsonl',dict(stats=row,judge=out,assigned=float(reward[i].sum()),terminal_index=count-1,terminal_generated=bool(mask[count-1])))
  write('trajectories.jsonl',row)
  write(tag+'.jsonl',dict(stats=row,messages=msg,ids=data['input_ids'][i][data['attention_mask'][i].bool()].tolist(),rounds=turns,decision=out))
 if val:return rows
 write('result.jsonl',dict(step=step,**summary(rows,False)))
 return reward,{}

def validation(self,step):
 from verl import DataProto
 from retrieval_residency import resident_for_rollout
 t=time.monotonic();rows=[]
 for d in self.val_dataloader:
  batch=DataProto.from_single_dict(d)
  batch.non_tensor_batch['uid']=np.array([str(uuid.uuid4()) for _ in range(len(batch))],dtype=object)
  batch=batch.repeat(repeat_times=2,interleave=True)
  gen=self._get_gen_batch(batch)
  gen.meta_info={'global_steps':step}
  timing={}
  started=time.time()
  with resident_for_rollout(timing):out=self.actor_rollout_wg.generate_sequences(gen)
  write('validation_batches.jsonl',dict(step=step,started=started,ended=time.time(),timing=timing,worker=out.meta_info.get('timing',{})))
  batch=batch.union(out)
  rows.extend(score(self,batch,step,True))
 metrics=summary(rows,True)
 write('validation.jsonl',dict(step=step,seconds=time.monotonic()-t,**metrics))
 return {'val/'+k:v for k,v in metrics.items()}
def audit(batch,step,credit_rule="grpo"):
 d=batch.batch
 mask=d['response_mask'].bool()
 vals=d['advantages'][mask].detach().float()
 assert torch.isfinite(vals).all()
 x=dict(step=step,adv_mean=vals.mean().item(),adv_sd=vals.std().item(),adv_zero=(vals==0).float().mean().item(),quantiles=vals.quantile(torch.tensor([0.,.05,.5,.95,1.],device=vals.device)).tolist(),**verify(d))
 u=batch.non_tensor_batch['uid'].tolist()
 if credit_rule=="grpo":
  x.update(check_advantage(d,u))
 else:
  x["credit_rule"]=credit_rule
 if step<=2:
  mismatches=0
  for i,row in enumerate(batch.non_tensor_batch['sampled_rollout_audit']):
   ref=torch.zeros_like(mask[i])
   for part in row['rounds']:
    assert part['matched']==part['sampled']
    ref[part['offset']:part['offset']+part['sampled']]=True
   mismatches+=int((ref!=mask[i]).sum())
  assert not mismatches
  x['mask_errors']=mismatches
  torch.save(dict(uid=u,audit=batch.non_tensor_batch['sampled_rollout_audit'].tolist(),**{k:d[k].cpu() for k in ['response_mask','responses','token_level_scores','advantages','returns','old_log_probs','sampled_inference_log_probs']}),run/f'checkB-{step}.pt')
 write('check.jsonl',x)
def space(step):
 free=shutil.disk_usage(run).free
 write('disk.jsonl',dict(step=step,free=free))
 if free<64*2**30:raise RuntimeError("checkpoint storage")
def retain(step):
 production_status.checkpoint(run, step)
def finish(metrics,timing,step):
 obj={k:float(v) for k,v in metrics.items() if k.startswith(('actor/','sample_audit/','timing_s/','perf/','critic/','response_length/')) and isinstance(v,(int,float,np.number))}
 write('optimization.jsonl',dict(step=step,metrics=obj,timing=timing,wall=time.time()))
 if not all(math.isfinite(v) for v in obj.values()):raise FloatingPointError('nonfinite metrics')
 try:mon.finish(run,step,obj,timing)
 except Exception as exc:mon.report_error(run,step,'finish',exc)


 if step in (1,3) or step%20==0:
  production_status.milestone(run,step)
def after_initial_validation(step):
 if step==0:
  production_status.initial(run)
def inherit_validation(config):
 from credit_startup import copy_validation
 copy_validation(run,config)

def complete(step):
 assert step == 100
 (run/'TRAIN_DONE').write_text(f'{step}\n')
