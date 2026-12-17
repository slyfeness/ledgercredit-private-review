"""Isolated capture, exit before the second inference request and before any update."""
import os,json,hashlib
from pathlib import Path
root=Path(os.environ['GO2_ROOT'])
orig=root/'code/gi_adapter.py'
exec(compile(orig.read_bytes(),str(orig),'exec'),globals())
def run_env(trainer,prompts):
    cfg=trainer.config
    assert cfg.env.max_steps==4 and cfg.env.history_length==4 and cfg.env.search.topk==3
    assert cfg.data.max_prompt_length==4096 and cfg.data.truncation=='left'
    assert cfg.actor_rollout_ref.rollout.response_length==10000
    assert len(prompts)==16 and cfg.env.rollout.n==8
    from agent_system.multi_turn_rollout.rollout_loop import TrajectoryCollector
    manager=env_for(trainer)
    tok=trainer.tokenizer
    target=Path(os.environ['GO2_CASE'])
    step_fn=manager.step
    def once(text_actions):
        obs,_,done,infos=step_fn(text_actions)
        acts,valid=manager.projection_f(text_actions)
        assert len(text_actions)==len(done)==128
        data=[]
        for i,text in enumerate(text_actions):
            m=manager.memory[i]
            assert len(m)==1 and acts[i]==m[0]['search']
            a=m[0]['search'];info=str(m[0]['information'])
            assert obs['text'][i].count(f"Step 1:{a} {info}\n")==1
            chat=np.array([{'content':obs['text'][i],'role':'user'}])
            raw=tok.apply_chat_template(chat,add_generation_prompt=True,tokenize=False,**cfg.data.get('apply_chat_template_kwargs',{}))
            ids=tok.encode(raw,add_special_tokens=False)
            data.append(dict(index=i,task=manager.tasks[i],action=a,information=info,
                       done=bool(done[i]),valid=int(valid[i]),full_text=text,prompt=raw,
                       prompt_tokens=len(ids),prompt_sha=hashlib.sha256(raw.encode()).hexdigest()))
        with (target/'private_rows.json').open('x') as f:json.dump(data,f,ensure_ascii=False)
        (target/'DIAG_DONE').write_text('128\n')
        raise RuntimeError("GI_CAPTURE_ONLY_DONE")
    manager.step=once
    try:
        TrajectoryCollector(cfg,tok,processor=None).multi_turn_loop(gen_batch=prompts,actor_rollout_wg=trainer.actor_rollout_wg,envs=manager,is_train=True)
    finally:
        manager.envs.close()
    raise RuntimeError("GI_CAPTURE_ONLY_MISSING")
