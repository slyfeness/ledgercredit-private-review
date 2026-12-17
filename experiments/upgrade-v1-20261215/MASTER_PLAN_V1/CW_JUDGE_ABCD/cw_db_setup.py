from pathlib import Path
import os
src=Path('staging/master_plan_v1/code')
def edit(file,to,how):
 a=file.read_text()
 for b,c in how:
  assert a.count(b)==1,(b,a.count(b))
  a=a.replace(b,c)
 if to.endswith('.py'):compile(a,to,'exec')
 (src/to).write_text(a)
edit(Path("code/services.sh"),"cw_unparsed.sh",[('os.execv(args[0],args)','''pos=args.index("--reasoning-parser")
assert args[pos+1]=="qwen3"
del args[pos:pos+2]
print("temporary Judge without reasoning parser",flush=True)
os.execv(args[0],args)''')])
edit(src/'replay186_controller.py','cw_db_controller.py',[
 ('bench/cw-replay','bench/cw-db'),("for a in 'ABC'","for a in ('D','B0')"),
 ('rt.start_service("judge",rt.PORT)','''spawn=rt.spawn
  def launch(n,log,script,*a,**kw):
   assert script=="services.sh" and a[0]=="judge"
   return spawn(n,log,str(work/'code/cw_unparsed.sh'),*a,**kw)
  rt.spawn=launch
  rt.start_service("judge",rt.PORT)'''),
 ('code/replay186.py','code/cw_db.py')])
edit(src/'replay186.py','cw_db.py',[
 ("for arm in ('A','B','C'):","for arm in ('D','B0'):"),
 ('if arm=="B":extra','if arm=="B0":extra'),
 ('     direct=attempt_parse(s)\n     fallback=attempt_parse(reason) if not s else None\n     decision=fallback if arm=="C" and not s else direct\n     attempts.append(dict(start=now,seconds=time.time()-now,response=response,direct=value(direct),elig_reason=value(fallback)))','''     assert not reason
     ids=c['token_ids']
     assert ids and len(ids)==response['usage']['completion_tokens']
     decision,info=judge_body(arm,ids,c['finish_reason'],tokenizer)
     attempts.append(dict(start=now,seconds=time.time()-now,response=response,direct=value(decision),boundary=info))'''),
 ('   print(time.time(),"START",arm,flush=True)','''   print(time.time(),"START",arm,flush=True)'''),
 (' api=OpenAI(base_url=addr)',' os.environ["OPENAI_"+"API"+"_"+"KEY"]="local-unused"\n api=OpenAI(base_url=addr)'),
 ('def run():', '''def judge_body(arm,ids,finish,tok):
 eos={tok.token_to_id('<|im_end|>'),tok.token_to_id('<|endoftext|>')}
 if ids[-1] in eos:ids=ids[:-1]
 close=tok.token_to_id('</think>')
 ends=[i for i,x in enumerate(ids) if x==close]
 meta=dict(ends=len(ends))
 if arm=='B0':
  return attempt_parse(tok.decode(ids,skip_special_tokens=False)),meta
 assert arm=='D'
 # The chat template prefills the opening tag. Only accept a unique,
 # complete trailing fenced answer after an explicit closing token.
 candidates=[]
 for pos in ends:
  body=tok.decode(ids[pos+1:],skip_special_tokens=False)
  if body.strip().startswith("```json") and body.strip().endswith("```"):
   parsed=attempt_parse(body)
   if parsed is not None:candidates.append((pos,parsed))
 meta['candidates']=len(candidates)
 if finish=='stop' and len(candidates)==1:
  meta['index']=candidates[0][0]
  return candidates[0][1],meta
 return None,meta
def run():''')])
print('staged')
