from pathlib import Path
import difflib
p=Path("work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py")
t=p.read_text()
key='                args["disable_radix_cache"] = dist.get_rank()==0'
assert t.count(key)==1
new=t.replace(key,key+"""
                if args["disable_radix_cache"]:
                    # With radix off SGLang otherwise allocates 1024 states. Match A01 rank 0.
                    args["max_mamba_cache_size"]=93
                    args["disable_overlap_schedule"]=True""")
compile(new,str(p),'exec')
p.write_text(new)
Path('proof/POOL.patch').write_text(''.join(difflib.unified_diff(t.splitlines(True),new.splitlines(True),'a/'+str(p),'b/'+str(p))))
