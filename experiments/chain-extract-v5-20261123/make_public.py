from pathlib import Path

r=Path("code/README.md")
r.write_text(r.read_text(encoding="utf-8").rstrip()+'''

## Version 5 with answer type and checking objects

```bash
python scripts/chain_extractor/chain_extractor_v5.py /path/to/trajectory.json /private/v5
```

The stepwise runner extracts the answer type and conditions, then includes that
type in A1, A2, B and F. It records checking objects separately from candidates
and prevents a matching name from being set as the main candidate. Known visible
document IDs are filtered from numerical claim keywords.

### Judge replica layout

The proposed four-GPU layout runs one loopback vLLM server per device at TP1
(four replicas), or two TP2 servers if the single-device memory budget fails.
Use the existing MXFP4 checkpoint and vLLM 0.19.1. For each replica, select its
devices with CUDA_VISIBLE_DEVICES, bind a distinct loopback port and pass
`--tensor-parallel-size 1 --max-num-seqs 128 --max-model-len 32768
--max-num-batched-tokens 8192 --gpu-memory-utilization 0.96
--enable-prefix-caching` with the compilation config
`{"cudagraph_mode":"FULL_AND_PIECEWISE","cudagraph_capture_sizes":[1,2,4,8,16,32]}`.
Leave eager mode disabled. Keep each chain on the same replica.

The v5 trial reused the resident TP4/DP1 eager service. Its sequence limit
was 24 and prefix caching was enabled. The four-GPU quota prevented this
replica layout from starting alongside the resident allocation.
''',encoding="utf-8",newline="\n")
s=(Path("C:/Users/24413/.codex/chain-extract-v4-20261123")/"publish_v4.py").read_text(encoding="utf-8")
s=s.replace("PUBLIC_PARENT = '8d9c6452151e162b6ff7c32591088feb176892cf'","PUBLIC_PARENT = '5c39be398654edcaf2fd7f0f7531d2dec64428bc'")
a=s.index("PUBLIC_FILES")
b=s.index("\n\n\ndef publish",a)
s=s[:a]+'''PUBLIC_FILES = {'README.md','chain_extractor_v3.py','chain_extractor_v5.py','test_chain_extractor_v5.py','config_v5.json',
                *(f'prompt_v5_{phase}.txt' for phase in ('C','S','A1','A2','B','F'))}
RESULT_FILES = {
    'RUN_LOG.md','CONDITIONS.jsonl','SPEED_v5.md',
    *(f'S/{q}__rep1/{run}/{name}' for q in ('170','528','301','853','55','429','1055','183')
      for run in ('R1','R2') for name in ('CHAIN.md','STATE.jsonl','CITES.jsonl','CLAIMS.jsonl','RAW.jsonl')),
}'''+s[b:]
s=s.replace('chain-extract-v4-20261123','chain-extract-v5-20261123')
s=s.replace("    private = mode == 'results'","    private = mode != 'public'")
s=s.replace("    if private:\n        files = contents(Path('results'), RESULT_FILES, json.loads(Path('RESULT_HASHES.json').read_bytes()))",
'''    if mode=='results':
        files = contents(Path('results'), RESULT_FILES, json.loads(Path('RESULT_HASHES.json').read_bytes()))
    elif mode=='speed':
        files = contents(Path('speed'), {'SPEED_v5.md'})''')
s=s.replace('''    if private:
        if status != 404:
            raise RuntimeError('requested private branch already exists')''',
'''    if mode=='results':
        parent=json.loads(Path('SPEED_COMMIT.json').read_bytes())['commit']
        if status!=200 or current['object']['sha']!=parent:
            raise RuntimeError('private report branch advanced since the speed receipt')
    elif mode=='speed':
        if status != 404:
            raise RuntimeError('requested private branch already exists')''')
s=s.replace("msg = 'Add v4 chain annotations for eight frozen trajectories' if private else 'Add isolated action and return extraction in v4'",
'''msg={'public':'Add answer type and checking-object tracking for v5',
         'speed':'Record v5 resident Judge replay timings',
         'results':'Add v5 annotations and run receipts'}[mode]''')
s=s.replace("    if private:\n        api.request('POST','/git/refs'","    if mode=='speed':\n        api.request('POST','/git/refs'")
s=s.replace("Path('RESULT_COMMIT.json' if private else 'CODE_COMMIT.json')", "Path({'results':'RESULT_COMMIT.json','speed':'SPEED_COMMIT.json','public':'CODE_COMMIT.json'}[mode])")
s=s.replace("choices=('public','results')","choices=('public','speed','results')")
Path("publish_v5.py").write_text(s,encoding="utf-8",newline="\n")
