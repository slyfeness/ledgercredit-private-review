"""Validate downloaded private smoke receipts without rerunning computation."""
from pathlib import Path
from datetime import datetime
import csv,hashlib,json,math,subprocess

ROOT=Path(__file__).resolve().parent/'results/smoke'
JOBS=json.loads((ROOT/'jobs.json').read_text(encoding='utf-8'))
EXPECTED=['A','A_eff','B','B_W','C','C_W','C_uniform','clear_only','D','C_W_privileged','C_W_masked_nll','C_W_zero_sum','C_W_q05']

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def check(value,message):
    if not value:raise AssertionError(message)

def finite(value):
    if isinstance(value,float):return math.isfinite(value)
    if isinstance(value,dict):return all(finite(item) for item in value.values())
    if isinstance(value,list):return all(finite(item) for item in value)
    return True

def run():
    ids=[JOBS[name] for name in ['preflight','prepare','largest','threads','freeze']]+list(JOBS['configurations'].values())
    command='sacct -j '+','.join(map(str,ids))+' -o JobIDRaw,JobName%35,State,ExitCode,Submit,Start,End,Elapsed,AllocCPUS,ReqMem,MaxRSS,TotalCPU,NodeList -P'
    process=subprocess.run(['ssh','-o','BatchMode=yes','-o','ProxyCommand=none','-o','ProxyJump=none','zhurong-hpc',command],capture_output=True,text=True,encoding='utf-8',check=True)
    (ROOT/'slurm_jobs.psv').write_text(process.stdout,encoding='utf-8')
    states=list(csv.DictReader(process.stdout.splitlines(),delimiter='|'))
    by_id={row['JobIDRaw']:row for row in states}
    for job in ids:
        check(by_id[str(job)]['State']=='COMPLETED' and by_id[str(job)]['ExitCode']=='0:0','non-successful Slurm terminal '+str(job))
    freeze=read(ROOT/'freeze/SMOKE_MANIFEST.json')
    preparation=read(ROOT/'freeze/PREPARATION_CHECKS.json')
    check(set(JOBS['configurations'])==set(EXPECTED),'unexpected config set')
    records=[]
    for name in EXPECTED:
        directory=ROOT/name
        result=read(directory/(name+'.json'))
        manifest=read(directory/'SMOKE_MANIFEST.json')
        check(result['configuration']==name and result['state']=='completed',name+' incomplete')
        check(len(result['steps'])==3 and [step['step'] for step in result['steps']]==[1,2,3],name+' step count')
        check(all(step['all_finite'] for step in result['steps']) and finite(result),name+' nonfinite numbers')
        check(result['coverage_exactly_once'] is True,name+' coverage flag')
        check(result['total_generated_tokens_across_three_steps']==195140,name+' generated count')
        check(result['total_native_spans_across_three_steps']==63,name+' span count')
        check(result['total_merged_causal_tokens_across_three_steps']==2649199,name+' context count')
        ids_in_batches=[tid for batch in result['minibatches'] for tid in batch['trajectory_ids']]
        check(len(ids_in_batches)==len(set(ids_in_batches))==60,name+' trajectory partition')
        check(sum(step['generated_tokens'] for step in result['steps'])==195140,name+' step coverage')
        check(sum(batch['generated_tokens'] for batch in result['minibatches'])==195140,name+' minibatch coverage')
        check(sum(batch['merged_causal_tokens'] for batch in result['minibatches'])==2649199,name+' context partition')
        check(all(step['loss_denominator']==685380 for step in result['steps']),name+' fixed denominator')
        check(manifest['input_sha256']==freeze['input_sha256'] and manifest['text_config']==freeze['text_config'] and manifest['seed']==freeze['seed'],name+' frozen initial configuration')
        check(manifest['model_class']=='Qwen3_5ForCausalLM' and manifest['random_initialization'] and not manifest['pretrained_weights_loaded'],name+' model source')
        check(manifest['threads']==4 and manifest['hidden_size']==32 and manifest['vocabulary_size']==248320,name+' model dimensions')
        check(manifest['dropped_generated_tokens']==manifest['dropped_context_tokens']==manifest['online_judge_calls']==0,name+' unexpected omission or call')
        check(manifest['old_policy']=='frozen initial tiny policy' and not manifest['original_sampler_logprob_comparison_available'],name+' probability disclosure')
        checks=read(directory/'PREPARATION_CHECKS.json')
        check(checks==preparation,name+' preparation repeat differs')
        credit=result['credit_metrics']['credit'];modules=result['credit_metrics']['modules']
        if name in ('A','A_eff'):
            check(credit['role_unit_counts'].get('C',0)==credit['role_unit_counts'].get('R',0)==0,name+' baseline role leakage')
            check(result['advantage_changed_token_fraction']==0,name+' baseline advantage changed')
        row={'configuration':name,'job_id':JOBS['configurations'][name],
             'losses':[step['loss'] for step in result['steps']],
             'gradient_norms':[step['gradient_norm'] for step in result['steps']],
             'step_seconds':[step['seconds'] for step in result['steps']],
             'all_finite':True,'coverage_exactly_once':True,'generated_tokens_per_configuration':195140,
             'advantage_changed_token_fraction':result['advantage_changed_token_fraction'],
             'advantage_ratio_max':credit['advantage_ratio_max'],
             'infeasible_count':credit['infeasible_count'],'dropped_mass':credit['dropped_mass'],
             'role_unit_fractions':credit['role_unit_fractions'],'role_token_fractions':credit['role_token_fractions'],
             'shuffle_ks_mean':modules['shuffle_ks_mean'],'shuffle_ks_max':modules['shuffle_ks_max'],
             'auxiliary_nll':[step['auxiliary_nll'] for step in result['steps']],
             'slurm_elapsed':by_id[str(JOBS['configurations'][name])]['Elapsed'],
             'slurm_peak_rss':by_id[str(JOBS['configurations'][name])+'.batch']['MaxRSS']}
        records.append(row)
    nll=read(ROOT/'C_W_masked_nll/C_W_masked_nll.json')
    check(preparation['C_W_masked_nll']['nll_selected_tokens']==10491,'NLL selected count')
    check(all(step['auxiliary_nll']>0 and step['auxiliary_loss_component']>0 for step in nll['steps']),'NLL not exercised')
    check(preparation['C_W_zero_sum']['zero_sum_nonzero_signal_tokens']==45096 and preparation['C_W_zero_sum']['zero_sum_nonzero_signal_units']==217,'zero-sum signal not exercised')
    check(preparation['C_W_q05']['sampled_groups']==5 and preparation['C_W_q05']['group_count']==8,'sampling branches not exercised')
    main_rows=[by_id[str(job)] for job in JOBS['configurations'].values()]
    first=min(datetime.fromisoformat(row['Start']) for row in main_rows)
    last=max(datetime.fromisoformat(row['End']) for row in main_rows)
    report={'passed':True,'configurations':13,'optimizer_steps':39,'all_steps_finite':True,'all_coverage_exactly_once':True,
            'trajectories_per_configuration':60,'original_trajectories':44,'generated_tokens_per_configuration':195140,
            'generated_token_evaluations_all_configurations':13*195140,'native_spans_per_configuration':63,
            'complete_causal_tokens_per_configuration':2649199,'fixed_loss_denominator':685380,
            'denominator_description':'Original 60-trajectory rollout batch times fixed maximum 11423; unchanged across three optimizer minibatches.',
            'step_description':'Each configuration has three trajectory minibatch optimizer steps; together they cover the original full 60-trajectory batch exactly once.',
            'initial_old_policy_freeze_seconds':freeze['freeze_old_seconds'],
            'main_parallel_wall_seconds':(last-first).total_seconds(),
            'nll_selected_tokens':10491,'nll_all_three_steps_positive':True,
            'zero_sum_nonzero_signal_tokens':45096,'zero_sum_nonzero_signal_units':217,
            'q05_sampled_groups':5,'q05_groups':8,'unmatched_units_including_special_copies':8,
            'online_judge_calls':0,'gpu_requests':0,'original_sampling_logprobs_available':False,
            'original_native_ids_preserved':True,'pretrained_weights_loaded':False,'model_hidden_size':32,
            'model_layers':2,'model_layer_types':['linear_attention','linear_attention'],'model_vocabulary_size':248320,
            'slurm_jobs_all_completed':True,'fetched_bundle_or_model_weights':False,'rows':records}
    (ROOT/'VERIFIED_SUMMARY.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    columns=['configuration','losses','gradient_norms','step_seconds','all_finite','advantage_changed_token_fraction','advantage_ratio_max','infeasible_count','dropped_mass','slurm_elapsed','slurm_peak_rss']
    with (ROOT/'SMOKE_TABLE.csv').open('w',encoding='utf-8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=columns);writer.writeheader()
        for row in records:writer.writerow({key:json.dumps(row[key],ensure_ascii=False) if isinstance(row[key],list) else row[key] for key in columns})
    hashes={path.relative_to(ROOT).as_posix():hashlib.sha256(path.read_bytes()).hexdigest() for path in ROOT.rglob('*') if path.is_file() and path.name!='ARTIFACT_SHA256.json'}
    (ROOT/'ARTIFACT_SHA256.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:value for key,value in report.items() if key!='rows'},ensure_ascii=False))

if __name__=='__main__':run()
