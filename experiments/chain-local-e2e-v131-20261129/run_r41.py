"""R41 runner using the frozen R4 receipt and retry implementation."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from time import monotonic

import run_r4 as frozen
from client_relay_r41 import Relay
from freeze_r41 import ROOT,COHORTS,HASH
from prepare_v12 import read,write,digest


def verify():
    cfg=read(ROOT/'R41_MATRIX.json')
    assert digest(ROOT/'PROMPT_R41.json')==HASH==cfg['prompt_sha256']['r41']
    assert digest(ROOT/'PROMPT_R4.json')==cfg['prompt_sha256']['r4']
    assert digest(ROOT/'STAGE1_DONE.json')==cfg['stage1_sha256']
    for cohort,group in cfg['input_sha256'].items():
        assert all(digest(COHORTS[cohort][0]/f'{a}.md')==h for a,h in group.items())
    return cfg['groups']


def messages(root,group,case,n):
    prompt=read(root/f'PROMPT_{group["prompt"].upper()}.json')
    original=(COHORTS[group['cohort']][0]/f'{case}.md').read_bytes().decode('utf-8')
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=original))]


def run(groups,relay):
    frozen.messages_for=messages
    frozen.request=relay.request
    endpoints=['http://127.0.0.1:1','http://127.0.0.1:2']
    total=[]
    start=monotonic()
    tokens={}
    for raw_group in groups:
        group=dict(raw_group,prompt=raw_group['version'],version='13')
        name=group['name']
        (ROOT/'RAW'/name).mkdir(parents=True,exist_ok=True)
        cases=list(group['cases'].items())
        print(f'{name} START {len(cases)}',flush=True)
        checking={}
        with ThreadPoolExecutor(max_workers=8) as workers:
            for i,(case,n) in enumerate(cases):
                tag=(group['cohort'],group['prompt'],case)
                if tag not in tokens:
                    checking[tag]=workers.submit(relay.request,endpoints[i%2]+'/tokenize',
                        dict(model='Qwen3.5-27B',messages=messages(ROOT,group,case,n),
                             add_generation_prompt=True,chat_template_kwargs={'enable_thinking':True}),None,180)
            for k,f in checking.items():
                tokens[k]=f.result()['count']
            table={name:{case:tokens[group['cohort'],group['prompt'],case] for case,n in cases}}
            futures={}
            for i,(a,n) in enumerate(cases):
                path=ROOT/'RAW'/name/f'{a}.json'
                if path.exists():
                    row=read(path)
                    assert (row['group'],row['trajectory_id'],row['expected_steps'])==(name,a,n)
                    total.append(row)
                else:
                    futures[workers.submit(frozen.execute,ROOT,group,a,n,endpoints[i%len(endpoints)],None,table)]=a
            for f in as_completed(futures):
                row=f.result()
                total.append(row)
                print(f'{name}/{row["trajectory_id"]} JSON={row["parsed"] is not None} finish={row.get("finish_reason")} '
                      f'retry={row["retries"]} elapsed={row["elapsed"]}',flush=True)
    assert len(total)==60
    write(ROOT/'QWEN27B_DONE_R41.json',dict(receipts=len(total),attempts=sum(len(r['attempts']) for r in total),
                                              valid_json=sum(r['parsed'] is not None for r in total),
                                              wall_seconds=round(monotonic()-start,3)))
    return 0


def main():
    groups=verify()
    assert len(groups)==5 and sum(len(x['cases']) for x in groups)==60
    assert all(g['backend']=='qwen27b' for g in groups)
    ready=read(ROOT/'RESIDENT_READY_R41.json')
    assert ready['job']=='205054' and len(ready['replicas'])==2
    assert all(r['context']==98304 and r['finish_reason']=='stop' for r in ready['replicas'])
    with Relay() as relay:
        return run(groups,relay)


if __name__=='__main__':
    raise SystemExit(main())
