"""Bindings for an isolated veRL process, with no upstream edit, no external calls."""
from pathlib import Path
import os,sys,json,re,string,hashlib,functools,itertools
from urllib.request import build_opener,ProxyHandler,Request,HTTPRedirectHandler
from variants import deep_on_cw,cw_request
sys.path.insert(0,str(Path(os.environ['base'])/'deliver/CODE'))
from upstream import definitions
_counter=itertools.count()
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError('redirect denied')

@functools.cache
def helpers():
    env=dict(re=re,json=json,string=string)
    definitions('CW-GRPO','verl/workers/reward_manager/llm_judge.py',['_trace_to_text','_parse_round_response'],env,['JUDGE_PROMPT'])
    assert hashlib.sha256(env['JUDGE_PROMPT'].encode()).hexdigest()=='fbe2b1d81a477022e6cc5272b7499f01e8ac55ed5d1d20b4e235c44ff6419c7c'
    definitions('CW-GRPO','verl/utils/reward_score/search_r1_like_qa_em.py',['extract_solution','em_check','normalize_answer'],env)
    return env

def local_post(payload):
    ports=[int(x) for x in os.environ['SMOKE_JUDGE_PORTS'].split(',')]
    if len(set(ports))!=2 or len(ports)!=2 or not all(0<p<65536 for p in ports):raise ValueError('two local ports required')
    url='http://127.0.0.1:'+str(ports[next(_counter)%2])+'/v1/chat/completions'
    req=Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with build_opener(ProxyHandler({}),NoRedirect()).open(req) as f:
        reply=json.load(f)['choices'][0]['message']
    if reply.get('reasoning') or reply.get('reasoning_content'):raise RuntimeError('thinking must be off')
    return reply['content']

def local_judge(trace,max_retries=3,transport=local_post):
    src=helpers()
    body=cw_request(src['JUDGE_PROMPT'],src['_trace_to_text'](trace),'Qwen3.8-27B')
    for _ in range(max_retries):
        try:
            value=transport(body)
            parsed=src['_parse_round_response'](value)
            if parsed is not None:return parsed
        except (OSError,ValueError,KeyError,IndexError):
            continue
    return {'retrieval_reward':0,'thinking_reward':0,'reason':''}

def reply_score(messages,targets):
    """The CW host uses structured search tool invocations. A call may carry several queries."""
    env=helpers()
    n=0
    for msg in messages:
        if msg['role']=='assistant':
            for tc in (msg.get('tool_calls') or []):
                if tc['function']['name']!='search':raise ValueError('unexpected tool')
                n+=1
    last=messages[-1]
    answer=env['extract_solution'](last['content'] or '') if last['role']=='assistant' else None
    return dict(correct=answer is not None and bool(env['em_check'](answer,targets)),format_ok=answer is not None,retrieval_count=n)

def deep_compute(batch):
    rows=[]
    nt=batch.non_tensor_batch
    for i,key in enumerate(nt['uid']):
        score=reply_score(nt['messages'][i]['messages'],nt['reward_model'][i]['ground_truth']['target'])
        rows.append(dict(row=i,uid=key,**score))
    return deep_on_cw(batch,rows)

def install(method):
    """In-process hooks only. Call in the corresponding worker before dispatch."""
    if method=='CW-GRPO':
        import verl.workers.reward_manager.cw_grpo as mgr
        mgr.llm_judge=local_judge
    elif method=='DeepRAG-RL':
        import verl.trainer.ppo.ray_trainer as ray_trainer
        ray_trainer.compute_reward=lambda batch,fn:deep_compute(batch)
    elif method=='EG-GRPO':
        from variants import empty_eg
        import verl.trainer.ppo.eg_recipe as recipe
        def reward(batch):
            # Do not replace the independent outcome judge with a different reward.
            original=batch.non_tensor_batch['eg_annotation']
            for row in original:
                row.update(K=0,first=[])
            return empty_eg().reward(batch)
        recipe.reward=reward
        recipe.apply=empty_eg().apply
    else:raise ValueError('no hook for '+method)
