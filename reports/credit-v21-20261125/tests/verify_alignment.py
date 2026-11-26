"""Private alignment audit of the frozen original trajectories and v13.4 rows."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json

BASE=Path(__file__).resolve().parents[1]
STATE=BASE.parent/'chain-v134-scale-20261125/results_v134/STATE'

def run():
    result={'trajectories':[],'models':{},'mismatched_trajectories':0,'tool_calls':0,'model_calls':0,'generated_tokens':0,'native_prompt_tokens':0,'all_native_ids_present':True,'any_sampling_logprobs':False}
    models=Counter()
    for path in sorted((BASE/'private_inputs/originals').glob('*.json'),key=lambda p:int(p.stem.split('__')[0])):
        source=json.loads(path.read_bytes())
        rows=[json.loads(line) for line in (STATE/path.stem/'a.jsonl').read_text(encoding='utf-8').splitlines()]
        rounds=[row for row in source['rounds'] if row.get('request_sent') and row.get('response_received')]
        tool_rounds=[row for row in rounds if row.get('tool_calls')]
        errors=[]
        if len(rows)!=len(tool_rounds): errors.append('record_count_vs_tool_model_calls')
        queries=[]
        for row,model_call in zip(rows,tool_rounds):
            query=[]
            for tool in model_call['tool_calls']:
                arguments=tool['function']['arguments']
                if isinstance(arguments,str): arguments=json.loads(arguments)
                value=arguments.get('query')
                if isinstance(value,str):query.append(value)
                else:errors.append('nonstring_query')
            expected=' | '.join(query)
            equal=expected==row['record']['query']
            dispatched=[event for event in source['tool_events'] if event['round_id']==model_call['round_id']]
            dispatched_query=' | '.join((json.loads(event['exact_arguments']) if isinstance(event['exact_arguments'],str) else event['exact_arguments'])['query'] for event in sorted(dispatched,key=lambda event:event['tool_ordinal']))
            queries.append({'record_step':row['step'],'round_id':model_call['round_id'],'match':equal,'tool_calls_emitted':len(model_call['tool_calls']),'tool_calls_dispatched':len(dispatched),'matches_dispatched_queries':dispatched_query==row['record']['query'],'reason':None if equal else 'Ledger query includes dispatched tools only; native generation includes an additional undispatched parallel tool call.'})
            if not equal: errors.append('query_mismatch_step_'+str(row['step']))
        native=[]
        for row in rounds:
            response=row['raw_response'];choice=response['choices'][0]
            prompt=response.get('prompt_token_ids');generated=choice.get('token_ids')
            present=isinstance(prompt,list) and bool(prompt) and isinstance(generated,list) and bool(generated)
            result['all_native_ids_present'] &= present
            present_logprob=bool(choice.get('logprobs'))
            result['any_sampling_logprobs'] |= present_logprob
            if present and len(generated)!=row['completion_tokens']: errors.append('completion_count_mismatch_'+str(row['round_id']))
            native.append({'round_id':row['round_id'],'prompt_tokens':len(prompt or []),'generated_tokens':len(generated or []),'has_native_ids':present,'has_sampled_logprobs':present_logprob})
        models[source['metadata']['model']]+=1
        result['mismatched_trajectories']+=bool(errors)
        result['tool_calls']+=len(tool_rounds)
        result['model_calls']+=len(rounds)
        result['generated_tokens']+=sum(row['generated_tokens'] for row in native)
        result['native_prompt_tokens']+=sum(row['prompt_tokens'] for row in native)
        result['trajectories'].append({'trajectory_id':path.stem,'source_sha256':sha256(path.read_bytes()).hexdigest(),'model':source['metadata']['model'],'model_revision':source['metadata'].get('model_revision'),'tokenizer_revision':source['metadata'].get('tokenizer_revision'),'ledger_records':len(rows),'tool_model_calls':len(tool_rounds),'final_model_calls':len(rounds)-len(tool_rounds),'query_checks':queries,'native_calls':native,'errors':errors,'unmatched_units':[row['record_step'] for row in queries if not row['match']],'unfinished_generated_unit':8 if path.stem=='551__rep1' else None,'unfinished_reason':'Final content contains unparsed tool-call markup rather than a submission or abstention.' if path.stem=='551__rep1' else None})
    result['models']=dict(models)
    result['trajectory_count']=len(result['trajectories'])
    result['query_mismatched_units']=sum(len(row['unmatched_units']) for row in result['trajectories'])
    result['unfinished_units']=sum(row['unfinished_generated_unit'] is not None for row in result['trajectories'])
    result['all_dispatched_queries_match']=all(query['matches_dispatched_queries'] for row in result['trajectories'] for query in row['query_checks'])
    assert result['trajectory_count']==44
    (BASE/'private_tests/results/alignment.internal.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='trajectories'},ensure_ascii=False))

if __name__=='__main__':run()
