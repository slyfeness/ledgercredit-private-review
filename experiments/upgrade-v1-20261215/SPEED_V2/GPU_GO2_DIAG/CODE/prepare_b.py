"""Stage after A/C. Use the same FSDP-to-engine weight publication for B."""
from pathlib import Path
import difflib
base=Path('work/CW-GRPO/verl/workers')
delta=[]
def edit(path,a,b):
    src=path.read_text()
    assert src.count(a)==1
    t=src.replace(a,b)
    compile(t,str(path),'exec')
    delta.extend(difflib.unified_diff(src.splitlines(True),t.splitlines(True),'a/'+str(path),'b/'+str(path)))
    path.write_text(t)
edit(base/'rollout/sglang_rollout/sglang_rollout.py','            if self.config.multi_turn.max_assistant_new_tokens is not None:\n                args["context_length"]','''            if os.environ["GO2_CASE"].endswith("/B"):
                args["disable_radix_cache"] = dist.get_rank()==0
            if self.config.multi_turn.max_assistant_new_tokens is not None:
                args["context_length"]''')
edit(base/'fsdp_workers.py','            output = self.rollout.generate_sequences(prompts=prompts)','''            if os.environ["GO2_CASE"].endswith("/B"):
                from teacher import score
                loop.run_until_complete(score(self.rollout._engine, torch.distributed.get_rank()==0))
                output=prompts
            else:
                output = self.rollout.generate_sequences(prompts=prompts)''')
edit(Path('code/infer_diag.py'),"    assert case.name=='C'",'''    if case.name=='B':
        trainer.actor_rollout_wg.generate_sequences(inputs.slice(0,2))
        for k in json.loads((data/'selection.json').read_text())['selected']:
            assert all((data/f'{k}.B_{state}.pt').exists() for state in ['on','off'])
        print("B_DONE",flush=True)
        return
    assert case.name=='C' ''')
Path('proof/TEACHER.patch').write_text(''.join(delta))
