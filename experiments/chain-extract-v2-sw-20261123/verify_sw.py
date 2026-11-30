from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import json
import sys

sys.path.insert(0, "code")
from chain_extractor import request_body
from chain_extractor_v2 import read_prompts, verified_facts
from chain_extractor_whole import check_steps, whole_payload
from publish_sw import RESULT_FILES

SOURCE = Path('C:/Users/24413/.codex/chain-extract-v1-20261123/inputs')
ROOT = Path('results')
IDS = ['170','528','301','853','55','429','1055','183']


def read_jsonl(path):
    return [json.loads(value) for value in path.read_bytes().splitlines() if value]


def verify():
    manifest = json.loads(Path('RESULT_HASHES.json').read_bytes())
    actual = {p.relative_to(ROOT).as_posix():sha256(p.read_bytes()).hexdigest()
              for p in ROOT.rglob('*') if p.is_file()}
    assert actual == manifest and set(actual) == RESULT_FILES
    config = json.loads(Path('code/config_v2_sw.json').read_bytes())
    assert config['reasoning_effort'] == 'medium' and config['max_tokens'] == 16384
    prompts = {**read_prompts(Path('code')),'W':Path('code/prompt_v2_W.txt').read_text(encoding='utf-8')}
    conditions = read_jsonl(ROOT/'CONDITIONS.jsonl')
    assert [r['query_id'] for r in conditions] == IDS
    metrics = Counter()
    per_run = {}

    def valid_receipt(r, phase, payload, cap=16384):
        assert r['request'] == request_body(prompts[phase],payload,{**config,'max_tokens':cap})
        metrics['requests'] += 1
        metrics['fail_parse'] += r['error']=='json_parse_failed'
        metrics['finish_length'] += r['finish_reason']=='length'
        metrics['reasoning_saved'] += r['reasoning_full'] is not None
        metrics['output_tokens'] += r['output_tokens'] or 0
        metrics['http_200'] += r['http_status']==200

    for result in conditions:
        q=result['query_id']
        data=json.loads((SOURCE/q/'PREPARED.json').read_bytes())
        question=data['question']
        payload={'question':question}
        assert len(result['attempts']) in (1,2)
        for attempt in result['attempts']:
            valid_receipt(attempt['receipt'],'C',payload)
            metrics['condition_requests'] += 1
            payload={'question':question,'previous_validation_errors':attempt['validation']['reasons']}
        metrics['condition_retries'] += result['retried']
        metrics['condition_fallback'] += result['sentence_fallback']
        if not result['sentence_fallback']:
            assert result['validation']['valid']
        if q not in IDS[:2]:
            continue
        rings=data['rings']
        ids=[row['id'] for row in result['conditions']]
        common={'question':question,'conditions':result['conditions']}
        for group in ('S','W'):
            for run in ('R1','R2'):
                folder=ROOT/group/(q+'__rep1')/run
                raw=read_jsonl(folder/'RAW.jsonl')
                states=read_jsonl(folder/'STATE.jsonl')
                audits=read_jsonl(folder/'VERIFY.jsonl')
                runstats={'requests':len(raw),'steps':len(rings)-2,
                          'output_tokens':sum(r['output_tokens'] or 0 for r in raw),
                          'states_carried':sum(s['state_carried_due_to_failure'] for s in states),
                          'quotes':dict(Counter(a['status'] for a in audits))}
                per_run[f'{group}/{q}/{run}']=runstats
                metrics[group+'_requests'] += len(raw)
                if group=='W':
                    marked=json.loads((folder/'STEP_CHECK.json').read_bytes())
                    assert len(raw) in range(1,6)
                    assert [r['attempt'] for r in raw]==list(range(1,len(raw)+1))
                    expanded=False
                    for i,r in enumerate(raw):
                        assert r['phase']=='W'
                        cap=r['request']['max_tokens']
                        if cap==32768:
                            assert not expanded and i==len(raw)-1 and i>0
                            assert raw[i-1]['finish_reason']=='length'
                            expanded=True
                        else:
                            assert cap==16384
                        if i<len(raw)-1:
                            assert r['error'] in ('json_parse_failed','output_length_limit')
                        valid_receipt(r,'W',whole_payload(data,result['conditions']),cap)
                    _, expected=check_steps(raw[-1]['parsed'],[ring['stage'] for ring in rings[1:-1]])
                    assert marked==dict(expected,length_retry=expanded,request_error=raw[-1]['error'])
                    runstats.update(length_retry=expanded,step_check=marked['exact_order_and_count'],
                                    whole_failed=bool(marked['request_error']))
                    metrics['W_whole_failed'] += bool(marked['request_error'])
                    if marked['request_error']:
                        assert not states and not audits
                        continue
                assert [s['type'] for s in states]==['start',*['call']*(len(rings)-2),'final']
                assert [s['stage'] for s in states]==list(range(len(rings)))
                assert (folder/'CHAIN.md').read_text(encoding='utf-8').count("## \u7b2c ")==len(rings)-2
                retained=set()
                for r in states:
                    state=r['state']
                    names={c['name'] for c in state['candidates']}
                    assert retained <= names and len(names)==len(state['candidates'])
                    assert sum(c['status']=='\u5f53\u524d' for c in state['candidates'])<=1
                    assert set(state['confirmed']).isdisjoint(state['open'])
                    assert set(state['confirmed']) | set(state['open']) == set(ids)
                    retained=names
                if group=='W':
                    continue
                phases={(k[0],k[1]):list(rows) for k,rows in groupby(raw,lambda r:(r['phase'],r['stage']))}
                expected=[('S',0),*((phase,ring['stage']) for ring in rings[1:-1] for phase in ('A','B')),
                          ('F',len(rings)-1)]
                assert list(phases)==expected
                def phase_receipt(phase,stage,payload):
                    rows=phases[phase,stage]
                    assert len(rows) in range(1,5)
                    assert all(r['error']=='json_parse_failed' for r in rows[:-1])
                    assert [r['attempt'] for r in rows]==list(range(1,len(rows)+1))
                    metrics['S_parse_retries']+=len(rows)-1
                    for row in rows:
                        valid_receipt(row,phase,payload)
                    return rows[-1]
                phase_receipt('S',0,{**common,'thinking_before_first_call':rings[0]['thinking']})
                history=[]
                for ring in rings[1:-1]:
                    i=ring['stage']
                    before=states[i-1]['state']
                    a=phase_receipt('A',i,{**common,'state':before,'thinking_before':ring['thinking_before'],
                                           'calls':ring['calls']})
                    new,_=verified_facts(a['parsed'],ring)
                    phase_receipt('B',i,{**common,'state':before,'prior_verified_facts':history,
                                         'new_verified_facts':new,'thinking_after':ring['thinking_after']})
                    history.extend({'stage':i,**v} for v in new)
                phase_receipt('F',len(rings)-1,{**common,'state':states[-2]['state'],'verified_facts':history,
                                                **{k:v for k,v in rings[-1].items() if k!='type'}})
    print(json.dumps({'verified_files':len(actual),'metrics':dict(metrics),'per_run':per_run},indent=2))


if __name__=="__main__":
    verify()
