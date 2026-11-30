from pathlib import Path
p=Path("code/mechanisms_v7.py")
s=p.read_text(encoding="utf-8").replace("from collections import Counter, defaultdict\n","")
s=s.replace('                count["R1"]+=len(a)\n                count["R2"]+=len(b)\n                count["both"]+=len(a & b)',
'''                def step_count(coordinates):
                    return len({coord[0] for coord in coordinates}) if name in CONDITION_FLAGS else len(coordinates)
                count["R1"]+=step_count(a)
                count["R2"]+=step_count(b)
                count["both"]+=step_count(a & b)''')
s=s.replace('    dist=[]','''    condition_counts=[]
    for name in CONDITION_FLAGS:
        for group,items in by_group.items():
            sets=[(event_coords(r["R1"],name),event_coords(r["R2"],name)) for r in items]
            condition_counts.append((name,group,sum(len(a) for a,b in sets),sum(len(b) for a,b in sets),
                                     sum(len(a & b) for a,b in sets)))
    lines+=["","## 按条件计的采纳事件",""]+markdown_table(("事件","组","R1","R2","两遍一致"),condition_counts)
    dist=[]''')
p.write_text(s,encoding="utf-8",newline="\n")
p=Path("code/README.md")
p.write_text(p.read_text(encoding="utf-8").rstrip()+'''

## Version 7

```bash
python scripts/chain_extractor/chain_extractor_v7.py /path/to/trajectory.json /private/v7
python -m unittest discover -s scripts/chain_extractor -v
```

V7 keeps the v6 stepwise protocol and resident service settings. Condition
groups have a lower bound tied to the number of applicable source clauses.
A2 citation records retain valid condition IDs and record rejected IDs.
Candidate aliases can use the same surname and a shorter set of name tokens.
The code preserves distinct expanded names if a short form matches more
than one of them.

The mechanism functions in `mechanisms_v7.py` operate on saved state rows,
compatible source step metadata and audited claims. They align pairwise
results by recorded call-round number. Practical sufficiency is retrospective
and reads only the trajectory's submitted answer sentences. Reference states
can be compared by passing the externally sealed reference rows. Keep all raw
trajectories, run results and reference states in private storage.
''',encoding="utf-8",newline="\n")
