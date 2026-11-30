"""Run the frozen experiment and keep original completion and reasoning receipts."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import os
from pathlib import Path
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit

from prepare_r4 import ROOT, OLD, INPUT_MANIFEST, PROMPT_R4
from prepare_v12 import digest, read, write
from run_v12 import parse, request, summarize_response, verify


def input_path(root, group, case):
    if group['mark'+'ed']:
        return root / ('FRESH10_INPUTS_MARKED' if group['cohort']=='fresh' else 'ORIG20_INPUTS_MARKED') / f'{case}.md'
    source = root/'FRESH10_INPUTS' if group['cohort']=='fresh' else OLD/'INPUTS_20'
    return source/f'{case}.md'


def build_payload(backend, group, messages, tokens=None):
    key = 'ledger-e2e-v134-20261129-' + group
    if backend=='deepseek':
        return dict(model='deepseek-reasoner',messages=messages,max_tokens=32768,user_id=key)
    cap = min(32768,98304-tokens-512)
    if cap <= 0:
        raise ValueError('No model context headroom.')
    return dict(model='Qwen3.5-27B',messages=messages,max_tokens=cap,
                temperature=.6,top_p=.95,chat_template_kwargs={'enable_thinking':True},cache_salt=key)


def check_r4(raw, expected):
    if not isinstance(raw,dict):
        return ['missing JSON object']
    errors = []
    path = raw.get('answer_path')
    if not isinstance(path,dict) or not isinstance(path.get('verified'),list) or not isinstance(path.get('answer_seen'),list):
        errors.append('answer_path: expected verified and answer_seen lists')
    elif any(not isinstance(x,dict) or not isinstance(x.get('fact'),str) or not isinstance(x.get('basis'),str)
             for x in path['verified']):
        errors.append('verified: invalid fact/basis item')
    elif not all(isinstance(x,dict) and type(x.get('step')) is int and 1 <= x['step'] <= expected
                 and isinstance(x.get('doc'),(str,int)) for x in path['answer_seen']):
        errors.append('answer_seen: invalid step/doc item')
    steps = raw.get('steps')
    if not isinstance(steps,list):
        errors.append('steps: missing list')
    else:
        numbers = [s.get('step') for s in steps if isinstance(s,dict) and type(s.get('step')) is int]
        if sorted(numbers) != list(range(1,expected+1)) or len(steps) != len(numbers):
            errors.append('steps: incorrect coverage')
        for index,item in enumerate(steps,1):
            if not isinstance(item,dict) or set(item)!={'step','want','got','turn'}:
                errors.append(f'steps[{index}]: wrong fields')
            elif not all(isinstance(item[k],str) for k in ('want','got','turn')):
                errors.append(f'steps[{index}]: wrong field types')
    turns = raw.get('key_turns')
    required = {'step','kind','what','why'}
    if not isinstance(turns,list) or any(not isinstance(t,dict) or not required<=set(t)
             or type(t['step']) is not int or not 1 <= t['step'] <= expected
             or t['kind'] not in ('分岔','错过','空转','拿到答案','多余')
             or not all(isinstance(t[k],str) for k in ('what','why')) for t in turns):
        errors.append('key_turns: invalid step/kind/what/why list')
    if not isinstance(raw.get('final_outcome'),str):
        errors.append('final_outcome: expected string')
    return errors


def verify_assets(root, backend):
    verify(root,'R4_INFERENCE_SHA256SUMS')
    cfg = read(root/'R4_MATRIX.json')
    assert digest(root/'PROMPT_V13.json')==cfg['prompt_sha256']['13']==PROMPT_R4
    assert digest(root/'PROMPT_V12.json')==cfg['prompt_sha256']['12']
    assert digest(root/'FRESH10_INPUTS/SHA256SUMS')==INPUT_MANIFEST
    for group in cfg['matrix']:
        if group['backend']==backend:
            mode = 'marked' if group['marked'] else 'unmarked'
            for case in group['cases']:
                assert digest(input_path(root,group,case))==cfg['input_sha256'][group['cohort']][case][mode]
    return cfg['matrix']


def messages_for(root, group, case, count):
    prompt = read(root/f'PROMPT_V{group["version"]}.json')
    prompt_text = input_path(root,group,case).read_bytes().decode('utf-8')
    return [{'role':'system','content':prompt['system']},
            {'role':'user','content':prompt['user'].format(expected_steps=count,prompt_text=prompt_text)}]


def execute(root, group, case, count, endpoint, key, table):
    name = group['name']
    qwen = group['backend']=='qwen27b'
    dst = root/'RAW'/name/f'{case}.json'
    if dst.is_file():
        raise RuntimeError(f'R4 receipt already exists: {name}/{case}.')
    messages = messages_for(root,group,case,count)
    tokens = None
    if qwen:
        tokens = request(endpoint+'/tokenize',dict(model='Qwen3.5-27B',messages=messages,
            add_generation_prompt=True,chat_template_kwargs={'enable_thinking':True}))['count']
        assert tokens==table[name][case]
    payload = build_payload(group['backend'],name,messages,tokens)
    start = monotonic()
    attempts = []
    for attempt in range(1,5 if qwen else 2):
        tick = monotonic()
        item = dict(attempt=attempt,parsed=None)
        malformed = False
        try:
            raw = request(endpoint+('/v1/chat/completions' if qwen else '/chat/completions'),
                          payload,key,timeout=3600 if qwen else 1800)
            item.update(summarize_response(raw))
            try:
                item['parsed'] = parse(item['content'])
            except (TypeError,ValueError) as err:
                malformed = True
                item['error'] = 'content_'+type(err).__name__
        except HTTPError as err:
            item.update(http_status=err.code,error='HTTPError')
            err.close()
        except (OSError,ValueError,KeyError,TypeError) as err:
            item['error'] = type(err).__name__
        item['elapsed'] = round(monotonic()-tick,3)
        if qwen and item.get('reasoning_content') is not None and item.get('reasoning_tokens') is None:
            try:
                item['reasoning_tokens'] = request(endpoint+'/tokenize',dict(model=payload['model'],
                    prompt=item['reasoning_content'],add_special_tokens=False))['count']
                item['reasoning_token_source']='retokenized_text_no_special_tokens'
            except (OSError,ValueError,KeyError):
                item['reasoning_token_count_error']=True
        attempts.append(item)
        if not malformed or not qwen or attempt==4:
            break
        sleep(attempt)
    row = dict(attempts[-1], group=name, trajectory_id=case, expected_steps=count,
          requested_model=payload['model'], request_prompt_tokens=tokens, max_tokens=payload['max_tokens'],
          cache_isolation=payload.get('cache_salt',payload.get('user_id')), retries=len(attempts)-1,
          attempts=attempts, completed_utc=datetime.now(timezone.utc).isoformat(), elapsed=round(monotonic()-start,3))
    row['format_errors'] = check_r4(row['parsed'],count) if group['version']=='13' else []
    write(dst,row)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('backend',choices=['qwen27b','deepseek'])
    parser.add_argument('root',type=Path)
    parser.add_argument('endpoints',nargs='*')
    args = parser.parse_args()
    root,backend = args.root.resolve(),args.backend
    qwen=backend=='qwen27b'
    matrix = verify_assets(root,backend)
    key = None
    if qwen:
        endpoints = args.endpoints
        assert len(endpoints)==2 and all(urlsplit(x).hostname=='127.0.0.1' for x in endpoints)
        table = read(root/'QWEN_CPU_PREFLIGHT_R4.json')
    else:
        endpoints,table = ['https://api.deepseek.com'],{}
        key = os.getenv('DEEPSEEK_API_KEY')
        if not key:
            raise SystemExit('DEEPSEEK_API_KEY missing.')
        try:
            request(endpoints[0]+'/models',key=key)
        except HTTPError as err:
            code=err.code
            err.close()
            write(root/'DEEPSEEK_AUTH_R4.json',dict(http_status=code))
            print(f'DeepSeek official model check: HTTP {code}. No study input sent.',flush=True)
            return 41 if code==401 else 2
        write(root/'DEEPSEEK_AUTH_R4.json',dict(http_status=200))
    rows = []
    started=monotonic()
    for g in (x for x in matrix if x['backend']==backend):
        name = g['name']
        (root/'RAW'/name).mkdir(parents=True,exist_ok=False)
        print(f'{name} START {len(g["cases"])}',flush=True)
        with ThreadPoolExecutor(max_workers=8) as pool:
            jobs = [pool.submit(execute,root,g,c,steps,endpoints[i%len(endpoints)],key,table)
                    for i,(c,steps) in enumerate(g['cases'].items())]
            for job in as_completed(jobs):
                r=job.result()
                rows.append(r)
                print(f'{name}/{r["trajectory_id"]} JSON={r["parsed"] is not None} finish={r.get("finish_reason")} '
                      f'retry={r["retries"]} elapsed={r["elapsed"]}',flush=True)
    assert len(rows)==(90 if qwen else 10)
    write(root/f'{backend.upper()}_DONE_R4.json',dict(receipts=len(rows),attempts=sum(len(x['attempts']) for x in rows),
          valid_json=sum(x['parsed'] is not None for x in rows), wall_seconds=round(monotonic()-started,3)))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
