from pathlib import Path
import os

pre=Path(os.environ["PRE"])
local=Path.cwd()
for folder in (pre,local):
    p=folder/"train_audit.py"
    s=p.read_text()
    s=s[:s.index("def check_reward")]+'''def check_reward(row, mask, count, decision, penalty):
    value = (0.25 if penalty else 1.0) if decision["label"] else 0.0
    # GRPO sums the entire reward row, then applies the generation mask to advantages.
    assert float(row.sum()) == value and float(row[count - 1]) == value
'''
    s=s.replace("import json\n","import json\nimport math\nimport collections\n\nimport torch\n",1)
    s+="""

def check_advantage(data, uids, normalized=True, epsilon=1e-6):
    mask = data['response_mask'].bool()
    rewards = data['token_level_rewards']
    assert mask.shape == rewards.shape
    groups = collections.defaultdict(list)
    for row, uid in enumerate(uids):
        groups[uid].append(row)
    assert len(uids) == mask.shape[0] and all(len(group) == 8 for group in groups.values())
    scores = rewards.double().sum(dim=-1).tolist()
    expected = [0.0] * len(scores)
    for indices in groups.values():
        group = [scores[row] for row in indices]
        mean = math.fsum(group) / len(group)
        sd = math.sqrt(math.fsum((x-mean)**2 for x in group)/(len(group)-1))
        for row in indices:
            expected[row] = (scores[row] - mean) / (sd + epsilon if normalized else 1)
    diagnostics = {}
    for key in ('advantages','returns'):
        tensor = data[key]
        assert tensor.shape == mask.shape
        assert torch.isfinite(tensor).all()
        assert not torch.any(tensor[~mask] != 0), key + ' must vanish outside response_mask'
        max_error = 0.0
        for row, value in enumerate(expected):
            present = tensor[row][mask[row]]
            assert not present.numel() or bool((present == present[0]).all()), (key, row)
            if present.numel():
                max_error = max(max_error, abs(float(present[0]) - value))
                assert math.isclose(float(present[0]), value, rel_tol=1e-5, abs_tol=1e-6), (key,row,float(present[0]),value)
        diagnostics[key+'_max_abs'] = max_error
    return diagnostics
"""
    compile(s,str(p),"exec")
    p.write_text(s)
    p=folder/"observe.py"
    s=p.read_text().replace(", check_reward\n", ", check_reward, check_advantage\n")
    marker=s.index(" if step<=")
    finish=s.index("  mismatches=0\n",marker)
    s=s[:marker]+''' u=batch.non_tensor_batch['uid'].tolist()
 x.update(check_advantage(d,u))
'''+s[marker:s.index("\n",marker)+1]+s[finish:]
    compile(s,str(p),"exec")
    p.write_text(s)
p=pre/"report_pre.py"
s=p.read_text().replace('        and (not r["assigned"] or r["terminal_generated"])\n','')
compile(s,str(p),"exec")
p.write_text(s)
p=Path("production_status.py")
s=p.read_text().replace('    pre=read(earlier/"STATS.json")\n    previous=pre["stages"][0]','    previous=next(r for r in records(earlier/"run"/"validation.jsonl") if r["step"]==0)')
a=s.index("                prior_train_seconds=")
b=s.index("\n    store(run/",a)
s=s[:a]+'''                baseline_status="PRE step 0, completed at 0.30")
'''.rstrip()+s[b:]
s=s.replace('    checks=records(run/"check.jsonl")\n','')
p.write_text(s)
