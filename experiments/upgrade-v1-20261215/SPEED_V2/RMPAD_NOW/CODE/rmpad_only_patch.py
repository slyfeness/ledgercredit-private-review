"""Make per-step gates and the authorized memory retries explicit for RMPAD_NOW."""
from pathlib import Path
import difflib

changes=[]
def edit(path,old,new):
    p=Path(path)
    assert not p.is_symlink()
    before=p.read_text()
    assert before.count(old)==1,(path,old)
    after=before.replace(old,new)
    if p.suffix==".py":
        compile(after,str(p),"exec")
    p.write_text(after)
    changes.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),"a/"+path,"b/"+path))

edit("code/configure.py",'''    keys=("GO2_FAST_PROFILE","GO2_REMOVE_PADDING","GO2_DYNAMIC_BATCH","GO2_FAST_MTP",''',
     '''    keys=("GO2_FAST_PROFILE","GO2_REMOVE_PADDING","GO2_DYNAMIC_BATCH","GO2_FAST_MTP","GO2_RMPAD_NOW",''')
edit("code/gate.py","""    if dest.parent.name=='CW-GRPO-base-4B' and step==1 and not report['accepted']:""",
     """    if (os.environ.get("GO2_RMPAD_NOW")=="1" or (dest.parent.name=='CW-GRPO-base-4B' and step==1)) and not report['accepted']:""")
edit("work/verl-agent/verl/trainer/ppo/ray_trainer.py",'''                        jappend("delta-pre-update.jsonl", {"step": int(self.global_steps), **policy_delta})''','''                        jappend("delta-pre-update.jsonl", {"step": int(self.global_steps), **policy_delta})
                        if __import__("os").environ.get("GO2_RMPAD_NOW")=="1":
                            if policy_delta["mean"]>0.03 or policy_delta["p95"]>0.15:
                                raise FloatingPointError("GO2_NUMERIC_STOP GiGPO sampled vs old logprob threshold")''')
edit("code/run_case.sh",'''if [[ "$memory_stage" == 3 ]]; then export GO2_LOGIT_CHUNK_ROWS=1024; fi''','''if [[ "$memory_stage" == 3 ]]; then export GO2_LOGIT_CHUNK_ROWS=1024; fi
if [[ "${GO2_RMPAD_NOW:-}" == 1 && -n "${GO2_LOGIT_CHUNK_OVERRIDE:-}" ]]; then
  export GO2_LOGIT_CHUNK_ROWS="$GO2_LOGIT_CHUNK_OVERRIDE"
fi''')
edit("code/resume.py",'''        if status=="memory_environment" and stage<3:''','''        if os.environ.get("GO2_RMPAD_NOW")=="1":
            return False
        if status=="memory_environment" and stage<3:''')
edit("code/resume.py",'''        dest=directory/name/f"attempt-{attempt}"''','''        if os.environ.get("GO2_RMPAD_NOW")=="1":
            stage=3 if engine=="cw" else 0
        dest=directory/name/f"attempt-{attempt}"''')
Path("proof/RMPAD_ONLY.patch").write_text("".join(changes))
