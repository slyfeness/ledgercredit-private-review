import unicodedata
from pathlib import Path
import os,json,hashlib
folder=Path(os.environ['GO2_CASE']).parent/'trace'
pending={}
def tools_seen(req,results,n,t0,t1):
 uid=str(req.request_id)
 rec=[dict(text=r.text,metrics=m) for r,_,m in results]
 pending[uid]=(n,rec)
 with (folder/f'{uid}.jsonl').open('a') as out:print(json.dumps(dict(turn=n,events=rec,start=t0,end=t1),ensure_ascii=False,default=str),file=out)
def on_input(req,ids,processor,params):
 uid=str(req.request_id)
 tok=getattr(processor,'tokenizer',processor)
 if uid not in pending:
  with (folder/f'{uid}.setup').open('w') as f:json.dump(dict(params=params,length=len(ids)),f,default=str)
  return
 n,rec=pending.pop(uid)
 a,b=req.qwen_tool_ranges[-1]
 delta=tok.decode(ids[a:b],skip_special_tokens=False,clean_up_tokenization_spaces=False)
 checks=[]
 for j,ev in enumerate(rec):
  raw=ev['text'] or ''
  good=ev['metrics'].get('status')=='success'
  at=delta.find(raw)
  if at<0:at=delta.find(unicodedata.normalize("NFC",raw))
  nt=len(tok.encode(raw,add_special_tokens=False))
  checks.append(dict(ok=at>=0,tokens=nt,success=good,docs=ev['metrics'].get('total_results'),at=at))
  if good and (at<0 or (nt>256 and ev['metrics'].get('total_results')==3 and not (folder/f'{uid}.example').exists())):
   (folder/f'{uid}.example').write_text(json.dumps(dict(uid=uid,turn=n,raw=raw,received=delta,input_slice=ids[a:b],offset=a,raw_tokens=nt,exact=at>=0),ensure_ascii=False))
 with (folder/f'{uid}.checks').open('a') as out:print(json.dumps(dict(turn=n,checks=checks,delta_tokens=b-a)),file=out)
def ds_end(req,t0,t1):
 (folder/(str(req.request_id)+'.time')).write_text(json.dumps([t0,t1]))
