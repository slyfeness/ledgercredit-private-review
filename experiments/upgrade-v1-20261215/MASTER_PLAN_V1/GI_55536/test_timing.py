import os, ast, tempfile, textwrap, json
from pathlib import Path
from types import SimpleNamespace as NS
j=Path(os.environ['j'])
s=(j/'work/CW-GRPO/verl/utils/py_functional.py').read_text()
exec(ast.get_source_segment(s,next(n for n in ast.parse(s).body if getattr(n,'name','')=='union_two_dict')))
def join(self,b):
    self.meta_info=union_two_dict(self.meta_info,b.meta_info)
    return self
src=(j/'work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py').read_text()
block=textwrap.dedent(src.split("batch.non_tensor_batch['traj_uid'] = traj_uid\n",1)[1].split('            text_actions =',1)[0])
with tempfile.TemporaryDirectory(dir=os.environ['OUT']) as tmp:
    os.environ.update(GO2_MODE='GiGPO',GO2_CASE=tmp)
    shared={'flag':True}
    for _step in range(4):
        batch=NS(meta_info=shared)
        batch.union=lambda obj:join(batch,obj)
        batch_output=NS(meta_info={'flag':True,'timing':{'generate_sequences':1.0+_step}})
        exec(block)
    assert shared=={'flag':True}
    logs=[json.loads(x) for x in (Path(tmp)/'gi-turn-time.jsonl').read_text().splitlines()]
    assert [x['timing']['generate_sequences'] for x in logs]==[1.,2.,3.,4.]
    batch_output=NS(meta_info={'flag':False})
    try:exec(block)
    except AssertionError as exc:assert 'flag in meta' in str(exc)
    else:raise AssertionError('unrelated conflict suppressed')
    print("4 round timers preserved independently; non-timing conflicts still rejected")
