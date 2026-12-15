"""Replay exactly the active methods against fixed, synthetic AMEND1 results."""
import os,json,io,contextlib
from pathlib import Path
import unit_io as old
from upstream import definitions
from rl_only import C,G,METHODS

def load_active():
    scope=vars(old).copy()
    cw=definitions(C,old.core,['compute_grpo_outcome_advantage','compute_cw_grpo_advantage'],scope)
    cw['AdvantageEstimator']=old.NS(GAE='gae',GAE_ROUND='gae-round',GRPO='grpo',CW_GRPO='cw-grpo')
    cw['core_algos']=old.NS(compute_grpo_outcome_advantage=cw['compute_grpo_outcome_advantage'],get_adv_estimator_fn={'cw-grpo':cw['compute_cw_grpo_advantage']}.__getitem__)
    definitions(C,'verl/trainer/ppo/ray_trainer.py',['compute_advantage','extract_judge_reward_tensor'],cw)
    definitions(C,'verl/workers/rollout/sglang_rollout/utils.py',['get_round_last_token_mask'],cw)
    gi=definitions(G,'gigpo/core_gigpo.py',['compute_step_discounted_returns','compute_gigpo_outcome_advantage','episode_norm_reward','build_step_group','are_similar','to_hashable','step_norm_reward'],vars(old).copy())
    for repo,filename,env in [(C,'verl/utils/reward_score/search_r1_like_qa_em.py',cw),(G,'agent_system/environments/env_package/search/third_party/skyrl_gym/envs/search/utils.py',gi)]:
        definitions(repo,filename,['normalize_answer','em_check','extract_solution','compute_score']+(['count_answer_tags'] if repo==C else []),env)
    return cw,gi

def replay():
    cw,gi=load_active()
    report={}
    for method in METHODS:
        for mode in ['success','failure','mixed']:
            key=method+'/'+mode
            rows=old.fixture(mode,method)
            if method=='EG-GRPO':
                old.evidence(rows)
            else:
                for r in rows:
                    r['format_ok']=True
                    val='right' if r['correct'] else 'wrong'
                    r['synthetic_solution']='<answer>'+val+'</answer>'
                    r['synthetic_target']=['right']
                    with contextlib.redirect_stdout(io.StringIO()):
                        value=(gi if method=='GiGPO' else cw)['compute_score'](r['synthetic_solution'],{'target':['right']})
                    r['reward']=float(value)
                if method=='GiGPO':old.gigpo(rows,gi)
                else:old.classic(rows,method,cw,None)
            for row in rows:
                if method!='CW-GRPO':del row['uv']
                if method!='GiGPO':del row['states']
                if method in ('GRPO','CW-GRPO'):row['rounds']=['search']*row['retrieval_count']+['answer']
            expected=json.loads(Path('UNIT_IO',key+'.json').read_bytes())
            actual=json.loads(json.dumps(dict(method=method,scenario=mode,trajectories=rows),allow_nan=False))
            if len(rows)!=8 or actual!=expected:raise ValueError(key)
            report[key]=dict(rows=len(rows),turns=sum(r['turns'] for r in rows),equal=True)
    return report

if __name__=='__main__':
    out=dict(job=os.environ['SLURM_JOB_ID'],batches=replay())
    print('MATCH',len(out['batches']))
    Path('RL_ONLY/replay.json').write_text(json.dumps(out,indent=2)+'\n')
