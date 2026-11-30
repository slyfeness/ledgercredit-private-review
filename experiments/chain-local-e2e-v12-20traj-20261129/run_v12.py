"""Execute frozen completion groups with one private JSON receipt per case."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener

from prepare_v12 import IDS, digest, read, write


def verify(root, manifest='INFERENCE_SHA256SUMS'):
    for line in (root/manifest).read_text(encoding='ascii').splitlines():
        expected,name=line.split('  ',1)
        if digest(root/name)!=expected:
            raise ValueError(f'Frozen file mismatch: {name}')


def request(url, payload=None, key=None, timeout=60):
    headers={'Content-Type':'application/json'}
    if key:
        headers['Authorization']='Bearer '+key
    body=json.dumps(payload,ensure_ascii=False).encode('utf-8') if payload is not None else None
    with build_opener(ProxyHandler({})).open(Request(url,data=body,headers=headers),timeout=timeout) as response:
        return json.load(response)


def parse(content):
    match=re.search(r'\{[\s\S]*\}',content or '')
    if match is None:
        raise ValueError('No JSON object in content.')
    value=json.loads(match[0])
    if not isinstance(value,dict):
        raise ValueError('Expected a JSON object.')
    return value


def load_case(root, version, alias, expected):
    prompt=read(root/f'PROMPT_V{version}.json')
    text=(root/'INPUTS_20'/f'{alias}.md').read_text(encoding='utf-8')
    return [{'role':'system','content':prompt['system']},
            {'role':'user','content':prompt['user'].format(expected_steps=expected,prompt_text=text)}]


def summarize_response(raw):
    choice=(raw.get('choices') or [{}])[0]
    message=choice.get('message') or {}
    canonical=message.get('reasoning_content')
    reasoning=canonical if canonical is not None else message.get('reasoning')
    usage=raw.get('usage') or {}
    count=(usage.get('completion_tokens_details') or {}).get('reasoning_tokens')
    return dict(response_model=raw.get('model'),system_fingerprint=raw.get('system_fingerprint'),
                response_id=raw.get('id'),usage=usage,finish_reason=choice.get('finish_reason'),
                reasoning_content=reasoning,reasoning_source='reasoning_content' if canonical is not None else 'reasoning' if reasoning is not None else None,
                content=message.get('content'),reasoning_tokens=count,reasoning_token_source='provider' if count is not None else None)


def complete(root, backend, endpoint, key, cfg, group, version, alias, expected):
    is_qwen=backend=='qwen27b'
    params=cfg[backend]
    model=params['model']
    messages=load_case(root,version,alias,expected)
    payload=dict(model=model,messages=messages,max_tokens=params['max_tokens'])
    prefill=None
    isolation=cfg['cache_namespace']+'-'+group
    if is_qwen:
        prefill=request(endpoint+'/tokenize',dict(model=model,messages=messages,add_generation_prompt=True,
                                                  chat_template_kwargs={'enable_thinking':True}))['count']
        prechecked=read(root/'QWEN_CPU_PREFLIGHT.json')[f'v{version}'][alias]['prompt_tokens']
        if prefill!=prechecked:
            raise ValueError(f'{alias}: server tokenizer differs from CPU preflight.')
        payload.update(max_tokens=min(params['max_tokens'],params['context']-prefill-512),
                       temperature=params['temperature'],top_p=params['top_p'],
                       chat_template_kwargs={'enable_thinking':True},cache_salt=isolation)
    else:
        payload['user_id']=isolation
    if payload['max_tokens']<=0:
        raise ValueError(f'{alias}: no completion headroom.')
    started=monotonic()
    attempts=[]
    final=None
    for attempt in range(1,params['json_retries']+2):
        tick=monotonic()
        item=dict(attempt=attempt,parsed=None)
        json_failure=False
        try:
            raw=request(endpoint+'/v1/chat/completions' if is_qwen else endpoint+'/chat/completions',payload,key,
                        timeout=params['timeout_seconds'])
            item.update(summarize_response(raw))
            try:
                item['parsed']=parse(item['content'])
            except (ValueError,TypeError) as error:
                item['error']='content_'+type(error).__name__
                json_failure=True
        except HTTPError as error:
            item.update(http_status=error.code,error='HTTPError')
            error.close()
        except (OSError,ValueError,TypeError,KeyError) as error:
            item['error']=type(error).__name__
        item['elapsed']=round(monotonic()-tick,3)
        if is_qwen and item.get('reasoning_content') is not None and item.get('reasoning_tokens') is None:
            try:
                item['reasoning_tokens']=request(endpoint+'/tokenize',dict(model=model,prompt=item['reasoning_content'],
                                                  add_special_tokens=False))['count']
                item['reasoning_token_source']='retokenized_text_no_special_tokens'
            except (OSError,ValueError,KeyError):
                item['reasoning_token_count_error']=True
        attempts.append(item)
        final=item
        if not json_failure or attempt>params['json_retries']:
            break
        sleep(attempt)
    result=dict(group=group,trajectory_id=alias,expected_steps=expected,requested_model=model,
                request_prompt_tokens=prefill,max_tokens=payload['max_tokens'],cache_isolation=isolation,
                retries=len(attempts)-1,attempts=attempts,completed_utc=datetime.now(timezone.utc).isoformat())
    for field in ('parsed','reasoning_content','content','usage','finish_reason','response_model','system_fingerprint',
                  'response_id','reasoning_tokens','reasoning_token_source','error','http_status'):
        result[field]=final.get(field)
    result['elapsed']=round(monotonic()-started,3)
    write(root/'RAW'/group/f'{alias}.json',result)
    return result


def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('backend',choices=('qwen27b','deepseek'))
    cli.add_argument('root',type=Path)
    cli.add_argument('endpoints',nargs='*')
    a=cli.parse_args()
    root=a.root.resolve()
    verify(root)
    cfg=read(root/'RUN_CONFIG.json')
    key=None
    if a.backend=='deepseek':
        key=os.getenv('DEEPSEEK_API_KEY')
        if not key:
            raise SystemExit('DEEPSEEK_API_KEY is required.')
        a.endpoints=[cfg['deepseek']['endpoint']]
        try:
            request(a.endpoints[0]+'/models',key=key)
        except HTTPError as error:
            write(root/'DEEPSEEK_AUTH.json',dict(http_status=error.code))
            print(f'Official authentication HTTP {error.code}. No experiment request sent.',flush=True)
            return 41 if error.code==401 else 2
        write(root/'DEEPSEEK_AUTH.json',dict(http_status=200))
    else:
        assert len(a.endpoints)==2
        assert all(urlsplit(x).hostname=='127.0.0.1' and urlsplit(x).scheme=='http' for x in a.endpoints)
    expected=read(root/'CASE_INDEX.json')
    all_records=[]
    for version in ('11','12'):
        for iteration in (1,2):
            group=f'{a.backend}_v{version}_pass{iteration}'
            directory=root/'RAW'/group
            directory.mkdir(parents=True,exist_ok=False)
            print(f'{group} START 20 independent requests',flush=True)
            with ThreadPoolExecutor(max_workers=cfg[a.backend]['workers']) as executor:
                futures={executor.submit(complete,root,a.backend,a.endpoints[i%len(a.endpoints)],key,cfg,group,
                             version,alias,expected[alias]['steps']):alias for i,alias in enumerate(IDS)}
                for f in as_completed(futures):
                    row=f.result()
                    all_records.append(row)
                    print(f'{group}/{futures[f]}: parsed={row["parsed"] is not None} '
                          f'finish={row["finish_reason"]} retry={row["retries"]} elapsed={row["elapsed"]}',flush=True)
            print(f'{group} DONE',flush=True)
    assert len(all_records)==80
    write(root/f'{a.backend.upper()}_DONE.json',dict(receipts=len(all_records),valid_json=sum(x['parsed'] is not None for x in all_records),
                                                      attempts=sum(len(x['attempts']) for x in all_records)))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
