"""Keep the same sampler alive for two timed calls and defer both checks to after sampling."""
from pathlib import Path
import sys,os
base=Path(os.environ['OUT'])/'private'/('weight_restore'+sys.argv[1])
def change(k,a,b):
    f=base/k
    assert not f.is_symlink() and f.resolve().is_relative_to(base.resolve())
    s=f.read_text()
    assert s.count(a)==1,(k,a,s.count(a))
    s=s.replace(a,b)
    compile(s,str(f),'exec')
    f.write_text(s)
w='verl/workers/fsdp_workers.py'
change(w,'        if self._is_actor:  # For rollout only, we do not switch context.', '''        self._warm_pass=getattr(self,"_warm_pass",0)+1
        assert self._warm_pass in (1,2)
        if self._is_actor and self._warm_pass==1:''')
change(w,'''        if self._is_actor:
            sync_begin = perf_counter()
            loop.run_until_complete(self.trainer_mode())''','''        if self._is_actor and self._warm_pass==2:
            from time import perf_counter
            from measure import sync
            loop = get_event_loop()
            sync_begin = perf_counter()
            loop.run_until_complete(self.trainer_mode())''')
change('sglang/srt/managers/scheduler.py','    def flush_cache(self):','''    def flush_cache(self):
        from therm import record
        record(self)''')
tr='verl/trainer/ppo/ray_trainer.py'
s=(base/tr).read_text()
a=s.index('                    with resident_for_rollout(timing_raw), marked_timer("gen"')
b=s.index('                    if self.config.algorithm.adv_estimator == AdvantageEstimator.REMAX:',a)
change(tr,s[a:b],'''                    if pass_id==1:
                        assert not self.async_rollout_mode
                        from therm import mark
                        with resident_for_rollout(timing_raw):
                            out_pair=[]
                            for sample_pass in (1,2):
                                prompts_copy=warm_clone(gen_batch_output)
                                clocks={}
                                with marked_timer("gen", clocks, color="red"):
                                    reply=self.actor_rollout_wg.generate_sequences(prompts_copy)
                                    clocks.update(reply.meta_info.pop("timing"))
                                mark(sample_pass,clocks)
                                out_pair.append((reply,clocks))
                    gen_batch_output,active_timing=out_pair[pass_id-1]
                    timing_raw.update(active_timing)

''')
change('therm.py','def finish(batch,step,clocks):','''def mark(step,clocks):
    root=output()
    state={f.stem:len(f.read_text().splitlines()) for f in root.glob("mtp-*.jsonl")}
    assert len(state)==4
    (root/f'pair-{step}.json').write_text(json.dumps(dict(count=state,gen=clocks["gen"],engine=clocks["generate_sequences"])))

def finish(batch,step,clocks):''')
change('therm.py','        z=[json.loads(l) for l in f.read_text().splitlines()[used:]]','''        boundary=json.loads((root/f"pair-{step}.json").read_text())
        z=[json.loads(l) for l in f.read_text().splitlines()[used:boundary["count"][f.stem]]]''')
print('same resident engine enabled')
