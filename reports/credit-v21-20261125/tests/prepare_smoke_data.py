"""CPU/Slurm-only private native-token preparation for the mechanical smoke."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from hashlib import sha256
import json
import os
import time

import torch
from transformers import AutoTokenizer
from ledger_grpo.hf_native import native_turn_layout
from ledger_grpo.credit.schema import Unit, Trajectory, Group, validate_ledger

ROOT=Path(os.environ['CREDIT_SMOKE_ROOT'])
manifest=json.loads((ROOT/'smoke_manifest.internal.json').read_text(encoding='utf-8'))
tokenizer=AutoTokenizer.from_pretrained(os.environ['CREDIT_TOKENIZER'],local_files_only=True,trust_remote_code=False)
started=time.monotonic()
natives,trajectories,stats=[],[],[]
for item in manifest:
    raw_bytes=Path(item['remote_original']).read_bytes()
    raw=json.loads(raw_bytes)
    rounds=[row for row in raw['rounds'] if row.get('request_sent') and row.get('response_received')]
    segments=[]
    for row in rounds:
        response=row['raw_response']; choice=response['choices'][0]
        prompt,actions=response['prompt_token_ids'],choice['token_ids']
        assert prompt and actions and len(actions)==row['completion_tokens']
        assert max(prompt+actions)<len(tokenizer)
        segments.append({'prompt_ids':prompt,'completion_ids':actions,'vllm_logprobs':[0.0]*len(actions)})
    native={'id':item['trajectory_id'],'query_id':item['qid'],'segments':segments}
    layout=native_turn_layout(native)
    units=[];tool_number=0
    for index,(row,turn) in enumerate(zip(rounds,layout['turns'],strict=True)):
        tools=row.get('tool_calls') or []
        if tools:
            tool_number+=1;uid=tool_number;kind='tool'
        elif item['group'] in ('C','W') and index==len(rounds)-1:
            uid='F';kind='final'
        else:
            # The original unparsed tool-text ending is not a final submission.
            uid=tool_number+1;kind='unfinished'
        events=[event for event in raw['tool_events'] if event['round_id']==row['round_id']]
        returned=sum(len(tokenizer.encode(event['exact_result'],add_special_tokens=False)) for event in events)
        units.append(Unit(uid,[(turn['token_start'],turn['token_end'])],len(segments[index]['completion_ids']),returned,
            [tool['function']['name'] for tool in tools],index,kind))
    records,derived,conds=validate_ledger(item['records'],item['derived'],item['conds'])
    unmatched=list(item['unmatched_units'])+[unit.unit_id for unit in units if unit.kind=='unfinished']
    tr=Trajectory(qid=item['qid'],rollout=0,units=units,outcome={'Y':item['group']=='C','submitted':item['group'] in ('C','W')},gold=item['gold'],
        records=records,derived=derived,conds=conds,response_mask=layout['response_mask'],traj_id=item['trajectory_id'],
        metadata={'unmatched_units':unmatched,'source_model':raw['metadata']['model'],'source_sha256':sha256(raw_bytes).hexdigest(),'missing_native_logprobs':True})
    assert sum(unit.generated_tokens for unit in units)==sum(layout['response_mask'])
    assert len(records)==tool_number
    natives.append(native);trajectories.append(tr)
    stats.append({'trajectory_id':tr.traj_id,'native_calls':len(rounds),'tool_calls':tool_number,'native_spans':len(layout['spans']),
        'native_prompt_tokens':sum(len(segment['prompt_ids']) for segment in segments),
        'merged_input_tokens':sum(len(span['prompt_ids'])+len(span['completion_ids']) for span in layout['spans']),
        'generated_tokens':sum(unit.generated_tokens for unit in units),'returned_tokens':sum(unit.returned_tokens for unit in units),
        'unit_count':len(units),'unfinished_units':[unit.unit_id for unit in units if unit.kind=='unfinished'],'unmatched_units':unmatched})
    print(json.dumps({'prepared':len(natives),'generated_tokens':stats[-1]['generated_tokens'],'native_spans':stats[-1]['native_spans']}),flush=True)
assert len(natives)==len(trajectories)==44
base_count=len(natives)
groups=[Group('pseudo-'+str(i//8),trajectories[i:i+8],allow_mixed_qids=True) for i in range(0,44,8)]

def duplicate(index,suffix,rollout):
    tr=deepcopy(trajectories[index]);native=deepcopy(natives[index])
    tr.traj_id+='__'+suffix;tr.rollout=rollout;native['id']=tr.traj_id
    natives.append(native);trajectories.append(tr)
    return tr

wrong_indices=[index for index,tr in enumerate(trajectories[:44]) if not tr.outcome['Y']][:8]
wrong=[duplicate(index,'allwrong',100+i) for i,index in enumerate(wrong_indices)]
groups.append(Group('all-wrong',wrong,allow_mixed_qids=True))
zero_index=next(i for i,tr in enumerate(trajectories[:44]) if tr.qid=='853')
zero=[duplicate(zero_index,'zero-'+str(i),200+i) for i in range(8)]
groups.append(Group('all-zero-advantage',zero,allow_mixed_qids=True))
assert len(natives)==len(trajectories)==60
limit=max(sum(unit.generated_tokens for unit in tr.units) for tr in trajectories)
bundle={'native':natives,'groups':groups,'max_generated_tokens':limit,'missing_native_logprobs':True,
    'tokenizer_path':os.environ['CREDIT_TOKENIZER'],'source_trajectory_count':44,'all_trajectory_count':60,
    'group_description':'Six mixed-question engineering groups, plus eight all-wrong and eight copies of one trajectory.',
    'native_logprob_policy':'Original sampling logprobs absent. Zero placeholders must be replaced with the frozen initial tiny policy before any loss.',
    'stats':stats}
torch.save(bundle,ROOT/'smoke_bundle.pt')
result={'source_trajectories':44,'batch_trajectories':60,'groups':len(groups),'generated_tokens_original':sum(row['generated_tokens'] for row in stats),
 'generated_tokens_with_special_groups':sum(sum(unit.generated_tokens for unit in tr.units) for tr in trajectories),
 'source_native_calls':sum(row['native_calls'] for row in stats),'source_native_spans':sum(row['native_spans'] for row in stats),
 'source_merged_input_tokens':sum(row['merged_input_tokens'] for row in stats),'source_prompt_tokens':sum(row['native_prompt_tokens'] for row in stats),
 'max_generated_tokens':limit,'source_models':dict(Counter(tr.metadata['source_model'] for tr in trajectories[:44])),
 'native_ids_preserved':True,'retokenized_generated_tokens':False,'sampling_logprobs_available':False,
 'return_token_count_method':'Exact original dispatched tool-result text encoded with the installed Qwen3.5 tokenizer; no truncation.',
 'unmatched_units':sum(len(row['unmatched_units']) for row in stats),'unfinished_units':sum(len(row['unfinished_units']) for row in stats),
 'tokenizer_length':len(tokenizer),'seconds':time.monotonic()-started,'job_id':os.environ['SLURM_JOB_ID'],'trajectory_rows':stats}
(ROOT/'prepare_smoke.internal.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='trajectory_rows'}),flush=True)
