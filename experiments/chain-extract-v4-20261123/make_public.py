from pathlib import Path

p=Path("code/README.md")
p.write_text(p.read_text(encoding="utf-8").rstrip()+'''

## Version 4 with separate action and return requests

Version 4 takes an existing condition list. Save the selected question's condition
record as a private JSON file containing a `conditions` array.

```bash
python scripts/chain_extractor/chain_extractor_v4.py /path/to/trajectory.json /private/v4-s --group S --conditions /private/conditions.json
python scripts/chain_extractor/chain_extractor_v4.py /path/to/trajectory.json /private/v4-w --group W --conditions /private/conditions.json
```

S sends the action and return in separate calls. When the B response omits a
judgment for an open condition, the runner makes one follow-up and merges only
the missing judgments. W sends each step with the allowed citation ranges.
The claims audit uses terms from cited source sentences, removes question
numbers and filters capitalized names. Outputs include the same files as v3.
All results and request traces belong in private storage.
''',encoding="utf-8",newline="\n")
s=(Path('C:/Users/24413/.codex/chain-extract-v3-20261123')/'publish_v3.py').read_text(encoding="utf-8")
s=s.replace("PUBLIC_PARENT = '97566db5de35b68ead478de4f0a63269fa141c28'","PUBLIC_PARENT = '8d9c6452151e162b6ff7c32591088feb176892cf'")
a=s.index("PUBLIC_FILES")
b=s.index("\n\n\ndef publish",a)
s=s[:a]+'''PUBLIC_FILES = {'README.md','chain_extractor_v3.py','chain_extractor_v4.py','test_chain_extractor_v4.py','config_v4.json',
                *(f'prompt_v4_{phase}.txt' for phase in ('S','A1','A2','B','F','W','C'))}
RESULT_FILES = {
    'RUN_LOG.md',
    *(f'{group}/{q}__rep1/{run}/{name}' for group in ('S','W')
      for q in ('170','528','301','853','55','429','1055','183') for run in ('R1','R2')
      for name in ('CHAIN.md','STATE.jsonl','CITES.jsonl','CLAIMS.jsonl','RAW.jsonl','STEP_CHECK.json')
      if group=='W' or name!='STEP_CHECK.json'),
}'''+s[b:]
s=s.replace('chain-extract-v3-20261123','chain-extract-v4-20261123')
s=s.replace('Add v3 sentence-ID trial annotations','Add v4 chain annotations for eight frozen trajectories')
s=s.replace('Add scoped sentence-ID chain extraction in v3','Add isolated action and return extraction in v4')
a=s.index('    tree = []')
b=s.index("    _, diff_tree",a)
s=s[:a]+'''    tree_sha = base['tree']['sha']
    entries = [(directory + name,raw) for name,raw in files.items()]
    for offset in range(0,len(entries),8):
        chunk=entries[offset:offset+8]
        tree=[{'path':path,'mode':'100644','type':'blob','content':raw.decode('utf-8')}
              for path,raw in chunk]
        _, new_tree=api.request('POST','/git/trees',{'base_tree':tree_sha,'tree':tree},(201,))
        tree_sha=new_tree['sha']
'''+s[b:]
Path("publish_v4.py").write_text(s,encoding="utf-8",newline="\n")
