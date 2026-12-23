import os, pathlib, json, re, difflib
from pathlib import Path
prev=Path(os.environ['x'])
base=Path('work/CW-GRPO/verl')
roll=base/'workers/rollout'
changes=[]
def update(path,edits):
    path=Path(path)
    src=(prev/path).read_text()
    txt=src
    for a,b in edits:
        assert txt.count(a)==1,(path,a)
        txt=txt.replace(a,b)
    if path.suffix=='.py': compile(txt,str(path),'exec')
    path.write_text(txt)
    changes.extend(difflib.unified_diff(src.splitlines(True),txt.splitlines(True),'a/'+str(path),'b/'+str(path)))

log=prev/'cases/CW-GRPO-base-4B/attempt-4/train.raw'
by_port={}
with log.open(errors='replace') as stream:
    for line in stream:
        if 'server_args=ServerArgs(' not in line: continue
        pair=re.search(r'\bport=(\d+),.*?\brandom_seed=(\d+),',line)
        if pair: by_port[int(pair[1])]=int(pair[2])
ports=sorted(by_port)
assert len(ports)==4 and ports==list(range(ports[0],ports[0]+8,2)),by_port
seeds=[by_port[k] for k in ports]
Path('proof/SEEDS.json').write_text(json.dumps({'previous_ports_to_seed':by_port,'by_rank':seeds},indent=2)+'\n')
update(roll/'schemas.py',[
('    qwen_audit_record: dict =','    named_calls: int = 0\n    unknown_calls: int = 0\n    qwen_audit_record: dict ='),
('rounds.append({"sampled": len(ids), "matched": len(ids)})','rounds.append({"sampled": len(ids), "matched": len(ids), "offset": offset})'),
('"rounds": rounds,','"rounds": rounds, "unknown": self.unknown_calls, "named": self.named_calls,'),
('{"rendered": end - start,','{"end": end - prompt_width, "rendered": end - start,')])
update(roll/'sglang_rollout/sglang_rollout.py',[
('                            if function.name not in self._tool_map:', '                            _req.named_calls += 1\n                            if function.name not in self._tool_map:\n                                _req.unknown_calls += 1'),
('            if self.config.multi_turn.max_assistant_new_tokens is not None:\n                args["context_length"]', '            if "CW-GRPO-base-4B/" in os.environ.get("GO2_CASE",""):\n                args["random_seed"] = '+repr(seeds)+'[dist.get_rank()]\n            if self.config.multi_turn.max_assistant_new_tokens is not None:\n                args["context_length"]')])
update(base/'trainer/ppo/ray_trainer.py',[
('                                metrics.update(logprob_diagnostics(batch))','                                metrics.update(logprob_diagnostics(batch))\n                                from gate import check\n                                check(batch, self.tokenizer, self.global_steps)')])
for sh in ['services.sh','run_case.sh']:
    update('code/'+sh,[('$w/gpu-go2"','$w/gpu-go2-fix"')])
update('code/resume.py',[
('/gpu-go2"','/gpu-go2-fix"'),('    stage=0\n','    stage=3 if engine=="cw" else 0\n'),
('r"non.finite|','r"PADMASK_NUMERIC_STOP|non.finite|'),
('        stamp(f"CASE_END','        gate=dest/"delta-1.json"\n        if name=="CW-GRPO-base-4B" and gate.exists() and not json.loads(gate.read_text())["accepted"]:\n            status="algorithm_or_numeric"\n        stamp(f"CASE_END'),
('            stamp("GO2_FINISHED_RESIDENT_JUDGE_OFF")','            stamp("GO2_FINISHED_RESIDENT_JUDGE_OFF")\n    if terminal_reason!="complete": raise SystemExit(1)')])
Path('patch/INSTRUMENTATION.patch').write_text(''.join(changes))
print('AUDIT_WIRED',seeds)
