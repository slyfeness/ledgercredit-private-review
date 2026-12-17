"""Prepare or deploy the opt-in sampler adapter only when no other step holds the workload lock."""
from pathlib import Path
import hashlib,json,os,difflib,sys
y=Path(os.environ['OUT'])
src=Path(os.environ['j'])/'work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py'
raw=src.read_text()
old='args.update(speculative_algorithm="NEXTN",speculative_num_steps=2,'
new='''os.environ["SGLANG_ENABLE_SPEC_V2"]="1"
                args.update(speculative_algorithm="NEXTN",speculative_num_steps=2,
                            mamba_scheduler_strategy="extra_buffer",
                            max_running_requests=32,mem_fraction_static=0.45,
                            speculative_draft_model_path=actor_module,
                            speculative_draft_load_format="safetensors",
                            enable_draft_weights_cpu_backup=True,'''
cut='        # Most naive implementation, can extract tensor and send via gloo if too slow'
changed='''        if self._tp_rank==0 and os.environ.get("GO2_FAST_MTP")=="1" and os.environ.get("GO2_MODE")=="GiGPO":
            from json import dumps as dump_spec_metrics
            from pathlib import Path as SpecLogPath
            with (SpecLogPath(os.environ["GO2_CASE"])/f"mtp-{dist.get_rank()}.jsonl").open("a") as mf:
                for item in output:
                    info=item["meta_info"]
                    mf.write(dump_spec_metrics(dict(epoch=__import__("time").time(),**{k:v for k,v in info.items() if k.startswith("spec_") or k=="completion_tokens"}))+"\\n")
'''
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
assert raw.count(old)==1 and 'speculative_draft_load_format=' not in raw
assert cut in raw
result=raw.replace(old,new).replace(cut,changed+cut,1)
assert result.count('log.write(dump_spec_metrics(fields)')==1
result=result.replace('log.write(dump_spec_metrics(fields)','log.write(dump_spec_metrics(dict(epoch=__import__("time").time(),**fields))')
compile(result,str(src),'exec')
proof=dict(before=digest(raw),after=digest(result))
if sys.argv[1]=='prepare':
    (y/'sampler.patch').write_text(''.join(difflib.unified_diff(raw.splitlines(True),result.splitlines(True),'a/'+src.name,'b/'+src.name)))
    (y/'SAMPLER.json').write_text(json.dumps(proof,indent=2)+'\n')
elif sys.argv[1]=='deploy':
    import fcntl, resume
    assert proof==json.loads((y/'SAMPLER.json').read_text())
    with resume.LOCK.open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert raw==src.read_text()
        with (y/'private'/'original-sampler.py').open('x') as out:out.write(raw)
        tmp=src.with_suffix('.opt')
        with tmp.open('x') as out:out.write(result)
        tmp.chmod(src.stat().st_mode)
        tmp.replace(src)
else:raise ValueError()
print(proof)
