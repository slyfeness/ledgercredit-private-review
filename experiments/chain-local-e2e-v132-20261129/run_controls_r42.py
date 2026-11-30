"""Run the dependent, gold-separated controls without modifying the original matrix."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
from queue import Queue,Empty
from threading import Lock
from time import monotonic,sleep
import re

from client_relay_r42 import Relay
from fast_r42 import Sampler,ENDPOINTS,MODEL
from freeze_r42 import ROOT,COHORTS
from prepare_controls_r42 import NOGOLD,PROMPTS,remove_gold
from prepare_v12 import digest,read,write
from run_r4 import build_payload
from run_v12 import parse,summarize_response


def bind():
    matrix=read(ROOT/'R42_CONTROLS_MATRIX.json')
    assert matrix['main_matrix_sha256']==digest(ROOT/'R42_MATRIX.json')
    assert matrix['prompt_sha256']==PROMPTS
    assert all(digest(ROOT/n)==h for n,h in PROMPTS.items())
    for cohort,rows in matrix['input_proof'].items():
        for a,proof in rows.items():
            original=COHORTS[cohort][0]/f'{a}.md'
            blind=NOGOLD[cohort]/f'{a}.md'
            assert digest(original)==proof['full_sha256'] and digest(blind)==proof['blind_sha256']
            assert remove_gold(original.read_bytes())[0]==blind.read_bytes()
    assert [len(g['cases']) for g in matrix['groups']]==[10,10,10]
    return matrix['groups']


def user_messages(name,**fields):
    prompt=read(ROOT/name)
    return [dict(role='system',content=prompt['system']),dict(role='user',content=prompt['user'].format(**fields))]


def step_contract(value,n):
    if not isinstance(value,dict) or set(value)!={'steps'} or not isinstance(value['steps'],list):
        return False
    steps=value['steps']
    if len(steps)!=n or not all(isinstance(x,dict) and set(x)=={'step','want','got','turn'}
           and type(x['step']) is int and all(isinstance(x[k],str) for k in ('want','got','turn')) for x in steps):
        return False
    return sorted(x['step'] for x in steps)==list(range(1,n+1))


def judge_contract(value,n):
    if not isinstance(value,dict) or not {'answer_path','step_judgments','key_turns','final_outcome'}<=value.keys():
        return False
    path=value['answer_path']
    if not isinstance(path,dict) or not isinstance(path.get('route'),str) or not isinstance(path.get('answer_seen'),list):
        return False
    steps=value['step_judgments']
    if not isinstance(value['key_turns'],list) or not isinstance(value['final_outcome'],str):
        return False
    if not isinstance(steps,list) or not all(isinstance(x,dict) and {'step','judgment','basis'}<=x.keys()
           and type(x['step']) is int and 1<=x['step']<=n
           and all(isinstance(x[k],str) for k in ('judgment','basis')) for x in steps):
        return False
    return len({x['step'] for x in steps})==len(steps)


def merged(a,b):
    judgments={j['step']:j for j in b['step_judgments']}
    steps=[]
    for step in a['steps']:
        row=step.copy()
        j=judgments.get(row['step'])
        if j:
            row['turn'] += f'\n〔评判：{j["judgment"]}（依据：{j["basis"]}）〕'
        steps.append(row)
    return dict(steps=steps,**{key:b[key] for key in ('answer_path','key_turns','final_outcome')})


def request_case(relay,endpoint,msg,tag,thinking,validator=None,max_tries=4):
    start=monotonic()
    tokens=relay.request(endpoint+'/tokenize',dict(model=MODEL,messages=msg,add_generation_prompt=True,
             chat_template_kwargs={'enable_thinking':thinking}),timeout=180)['count']
    payload=build_payload('qwen27b',tag,msg,tokens)
    payload['chat_template_kwargs']={'enable_thinking':thinking}
    attempts=[]
    for trial in range(1,max_tries+1):
        tick=monotonic()
        row=dict(attempt=trial,parsed=None)
        retry=False
        try:
            result=relay.request(endpoint+'/v1/chat/completions',payload,timeout=3600)
            row.update(summarize_response(result))
            try:
                row['parsed']=parse(row.get('content'))
                row['json_raw']=re.search(r'\{[\s\S]*\}',row['content'])[0]
            except (TypeError,ValueError) as err:
                row['error']='content_'+type(err).__name__
                retry=True
            if row['parsed'] is not None and validator and not validator(row['parsed']):
                row['error']='stage_schema'
                retry=True
            if not thinking and row.get('reasoning_content'):
                row['error']='thinking_not_disabled'
                retry=False
        except (OSError,ValueError,KeyError,TypeError) as err:
            row.update(error=type(err).__name__,http_status=getattr(err,'code',None))
        if thinking and row.get('reasoning_content') and row.get('reasoning_tokens') is None:
            try:
                row['reasoning_tokens']=relay.request(endpoint+'/tokenize',dict(model=MODEL,
                    prompt=row['reasoning_content'],add_special_tokens=False),timeout=120)['count']
                row['reasoning_token_source']='retokenized_text_no_special_tokens'
            except (OSError,ValueError,KeyError):
                row['reasoning_token_count_error']=True
        row['elapsed']=round(monotonic()-tick,3)
        attempts.append(row)
        if not retry or trial==max_tries:
            break
        sleep(trial)
    return dict(attempts[-1],attempts=attempts,retries=len(attempts)-1,
        elapsed=round(monotonic()-start,3),requested_model=MODEL,
        request_prompt_tokens=tokens,max_tokens=payload['max_tokens'],cache_isolation=payload['cache_salt'],
        enable_thinking=thinking)


def no_thought(row):
    return isinstance(row.get('content'),str) and bool(row['content'].strip()) and \
         not (row.get('reasoning_content') or '').strip() and not (row.get('reasoning_tokens') or 0) and \
         not re.search(r'</?think(?:\s|>)',row['content'],re.I)


def no_think_case(relay,endpoint,group,a,n,probe=False):
    text=(COHORTS['new10b'][0]/f'{a}.md').read_bytes().decode('utf-8')
    msg=user_messages('PROMPT_V13_R42.json',expected_steps=n,prompt_text=text)
    tag=group['name']+('_capability_probe' if probe else '')
    row=request_case(relay,endpoint,msg,tag,False,max_tries=1 if probe else 4)
    if not no_thought(row):
        row.update(parsed=None,mode_check_failed=True)
    return row


def two_case(relay,endpoint,g,a,n):
    src=COHORTS[g['cohort']][0]/f'{a}.md'
    blind=NOGOLD[g['cohort']]/f'{a}.md'
    folder=ROOT/'RAW_PASSES'/g['name']/a
    folder.mkdir(parents=True,exist_ok=True)
    a_msg=user_messages('PROMPT_TWOPASS_A_BLIND.json',expected_steps=n,
                         prompt_text=blind.read_bytes().decode('utf-8'))
    first_path=folder/'pass_a.json'
    if first_path.exists():
        first=read(first_path)
    else:
        first=request_case(relay,endpoint,a_msg,g['name']+'_pass_a',True,lambda x:step_contract(x,n))
        write(first_path,first)
    second=None
    if first['parsed'] is not None and step_contract(first['parsed'],n):
        original=src.read_bytes()
        _,gold,_=remove_gold(original)
        b_msg=user_messages('PROMPT_TWOPASS_B_JUDGE.json',expected_steps=n,gold=gold,
              prompt_text=original.decode('utf-8'),pass1_json=first['json_raw'])
        path=folder/'pass_b.json'
        if path.exists():
            second=read(path)
        else:
            second=request_case(relay,endpoint,b_msg,g['name']+'_pass_b',True,lambda x:judge_contract(x,n))
            write(path,second)
    valid_b=bool(second and second['parsed'] is not None and judge_contract(second['parsed'],n))
    output=merged(first['parsed'],second['parsed']) if valid_b else None
    attempts=[dict(x,phase=phase) for part,phase in ((first,'A'),(second,'B')) if part for x in part['attempts']]
    return dict(parsed=output,pass_a_parsed=first['parsed'],
                pass_b_judgments=second['parsed']['step_judgments'] if valid_b else [],
                pass_a_path=first_path.relative_to(ROOT).as_posix(),
                pass_b_path=(folder/'pass_b.json').relative_to(ROOT).as_posix() if second else None,
                content=None,reasoning_content=first.get('reasoning_content'),requested_model=MODEL,
                first_json_complete=bool(attempts[0].get('parsed') and second and second['attempts'][0].get('parsed')),
                finish_reason=(second or first).get('finish_reason'),
                elapsed=first['elapsed']+(second['elapsed'] if second else 0),attempts=attempts,
                retries=first['retries']+(second['retries'] if second else 0))

def run(groups,relay):
    start=monotonic()
    nothink=next(g for g in groups if g['kind']=='nothink')
    probe_case,probe_n=min(nothink['cases'].items(),key=lambda r:(r[1],r[0]))
    proof=no_think_case(relay,ENDPOINTS[0],nothink,probe_case,probe_n,probe=True)
    probe=dict(case=probe_case,passed=no_thought(proof),receipt=proof)
    if not probe['passed']:
        probe['reason']='The no-thinking request did not produce a nonempty completion free of visible reasoning.'
    write(ROOT/'NOTHINK_PROBE_R42.json',probe)
    print(f'R42 no-thinking capability passed={probe["passed"]}',flush=True)
    queue=Queue()
    scopes=[iter([(g,a,n) for a,n in g['cases'].items()]) for g in groups if g['kind']=='two' or probe['passed']]
    running=True
    while running:
        running=False
        for stream in scopes:
            next_case=next(stream,None)
            if next_case:
                queue.put(next_case)
                running=True
    planned=queue.qsize()
    assert planned==(30 if probe['passed'] else 20)
    rows=[]
    lock=Lock()
    violation=False

    def worker(replica):
        nonlocal violation
        endpoint=ENDPOINTS[replica]
        while True:
            try:
                g,a,n=queue.get_nowait()
            except Empty:
                return
            with lock:
                suppress=g['kind']=='nothink' and violation
            if suppress:
                continue
            path=ROOT/'RAW'/g['name']/f'{a}.json'
            path.parent.mkdir(parents=True,exist_ok=True)
            if path.is_file():
                row=read(path)
            elif g['kind']=='two':
                row=two_case(relay,endpoint,g,a,n)
            else:
                row=no_think_case(relay,endpoint,g,a,n)
            row.update(group=g['name'],trajectory_id=a,expected_steps=n,completed_utc=datetime.now(timezone.utc).isoformat())
            if not path.is_file():
                write(path,row)
            with lock:
                violation|=g['kind']=='nothink' and row.get('mode_check_failed',False)
                rows.append(row)
                print(f'{len(rows)}/{planned} {g["name"]}/{a} JSON={row["parsed"] is not None} retries={row["retries"]}',
                      flush=True)
    inference=monotonic()
    with Sampler(relay) as sample, ThreadPoolExecutor(max_workers=24) as pool:
        work=[pool.submit(worker,r) for r in range(2) for _ in range(12)]
        for future in as_completed(work):
            future.result()
    decode_seconds=monotonic()-inference
    two=[r for r in rows if 'twopass' in r['group']]
    nt=[r for r in rows if r['group']==nothink['name']]
    assert len(two)==20
    nt_valid=sum(r.get('parsed') is not None and no_thought(r) for r in nt)
    result=sample.summary()|dict(wall_seconds=round(monotonic()-start,3),decode_seconds=round(decode_seconds,3),
            receipts=len(rows),attempts=sum(len(r['attempts']) for r in rows),
            twopass_complete=len(two),twopass_valid=sum(r['parsed'] is not None for r in two),
            twopass_a_attempts=sum(a.get('phase')=='A' for r in two for a in r['attempts']),
            twopass_b_attempts=sum(a.get('phase')=='B' for r in two for a in r['attempts']),
            nothink_probe_passed=probe['passed'],nothink_mode_violation=violation,nothink_valid=nt_valid,
            nothink_receipts=len(nt),nothink_available=probe['passed'] and nt_valid==10 and not violation,
            valid_json=sum(r['parsed'] is not None for r in rows),
            output_tokens_all_attempts=sum((a.get('usage') or {}).get('completion_tokens') or 0 for r in rows for a in r['attempts']),
            global_workers=24,workers_per_replica=12)
    write(ROOT/'QWEN27B_CONTROLS_DONE_R42.json',result)


if __name__=='__main__':
    groups=bind()
    ready=read(ROOT/'RESIDENT_READY_R42_CONTROLS.json')
    assert ready['job']=='205054' and ready['mtp_enabled'] and len(ready['replicas'])==2
    with Relay('speed-controls/runtime') as transport:
        run(groups,transport)


