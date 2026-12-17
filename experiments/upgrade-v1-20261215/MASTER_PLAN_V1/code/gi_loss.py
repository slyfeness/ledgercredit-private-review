"""Call unmodified policy, low-variance KL and masked means from the pinned verl-agent."""
import ast,os,torch
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

@lru_cache(maxsize=1)
def upstream():
    root=Path(os.environ["GO2_ROOT"])/"work/verl-agent/verl"
    def load(path,names,scope):
        f=root/path
        nodes=[n for n in ast.parse(f.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
        assert len(nodes)==len(names)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(f),"exec"),scope)
        return SimpleNamespace(**{f:scope[f] for f in names})
    vf=load("utils/torch_functional.py",["masked_mean"],dict(torch=torch))
    return load("trainer/ppo/core_algos.py",["compute_policy_loss","kl_penalty","agg_loss"],dict(torch=torch,verl_F=vf))

def terms(x,old,adv,mask,ref,config,ent=None):
    alg=upstream()
    assert config.loss_agg_mode=="token-mean"
    pg,clip,approx,lower=alg.compute_policy_loss(
        old_log_prob=old,log_prob=x,advantages=adv,response_mask=mask,
        cliprange=config.clip_ratio,cliprange_low=config.clip_ratio_low,
        cliprange_high=config.clip_ratio_high,clip_ratio_c=config.clip_ratio_c,loss_agg_mode=config.loss_agg_mode)
    policy=pg
    if config.entropy_coeff:
        policy=policy-config.entropy_coeff*alg.agg_loss(ent,mask,config.loss_agg_mode)
    assert config.use_kl_loss and config.kl_loss_type=="low_var_kl"
    kl=alg.agg_loss(alg.kl_penalty(x,ref,config.kl_loss_type),mask,config.loss_agg_mode)
    policy=policy+config.kl_loss_coef*kl
    return policy,pg,dict(zip(["actor/pg_clipfrac","actor/ppo_kl","actor/pg_clipfrac_lower","actor/kl_loss"],
                            [clip.detach().item(),approx.detach().item(),lower.detach().item(),kl.detach().item()]))
