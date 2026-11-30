from pathlib import Path

r=Path("code/README.md")
r.write_text(r.read_text(encoding="utf-8").rstrip()+'''

## Version 3 with sentence IDs

Run either input method with the frozen medium-effort settings. Pass the S run's
condition file to the W run to compare with the same conditions.

```bash
python scripts/chain_extractor/chain_extractor_v3.py /path/to/trajectory.json /private/v3-s --group S
python scripts/chain_extractor/chain_extractor_v3.py /path/to/trajectory.json /private/v3-w --group W --conditions /private/v3-s/CONDITIONS.json
```

The supplied scripts split text into numbered sentences before sending it to the local Judge.
Citation IDs are checked against the field's visible text. Narrative text is kept
when citation IDs fail. Facts and state operations require an allowed sentence ID.
The claims audit checks numeric terms and capitalized names from the cited sentences
against the return text available at that point.

Use the same output folder to resume a run with the same input and settings. Outputs
include `CHAIN.md`, `STATE.jsonl`, `CITES.jsonl`, `CLAIMS.jsonl` and `RAW.jsonl`.
W also records `STEP_CHECK.json`. Keep all outputs private.
''',encoding="utf-8",newline="\n")
s=(Path('C:/Users/24413/.codex/chain-extract-v2-sw-20261123')/'publish_sw.py').read_text(encoding="utf-8")
s=s.replace("PUBLIC_PARENT = '85afeddce839f8ed4eb6456769b0c006a2d3d748'","PUBLIC_PARENT = '97566db5de35b68ead478de4f0a63269fa141c28'")
start=s.index("PRIVATE_PARENT")
end=s.index("RESULT_FILES",start)
s=s[:start]+'''PUBLIC_FILES = {'README.md','chain_extractor_v3.py','test_chain_extractor_v3.py','config_v3.json',
                *(f'prompt_v3_{phase}.txt' for phase in 'CSABFW')}
'''+s[end:]
s=s.replace("'CHAIN.md','STATE.jsonl','VERIFY.jsonl','RAW.jsonl','STEP_CHECK.json'","'CHAIN.md','STATE.jsonl','CITES.jsonl','CLAIMS.jsonl','RAW.jsonl','STEP_CHECK.json'")
s=s.replace('reports/chain-extract-v2-20261123/side-by-side-medium/','reports/chain-extract-v3-20261123/')
s=s.replace('review/chain-extract-v2-20261123','review/chain-extract-v3-20261123')
s=s.replace('    parent = PRIVATE_PARENT if private else PUBLIC_PARENT\n','')
s=s.replace('''    _, current = api.request('GET', ref)
    if current['object']['sha'] != parent:
        raise RuntimeError('branch head advanced since the pinned run')''','''    status, current = api.request('GET', ref, allowed=(200,404))
    if private:
        if status != 404:
            raise RuntimeError('requested private branch already exists')
        _, head = api.request('GET','/git/ref/heads/main')
        parent = head['object']['sha']
    else:
        parent = PUBLIC_PARENT
        if status != 200 or current['object']['sha'] != parent:
            raise RuntimeError('public branch head advanced since the pinned run')''')
s=s.replace('''    _, current = api.request('GET',ref)
    if current['object']['sha']!=parent:
        raise RuntimeError('branch head advanced during publication')
    api.request('PATCH',ref.replace('/git/ref/','/git/refs/',1),{'sha':commit['sha'],'force':False})''','''    if private:
        api.request('POST','/git/refs',{'ref':'refs/heads/'+branch,'sha':commit['sha']},(201,))
    else:
        _, current = api.request('GET',ref)
        if current['object']['sha']!=parent:
            raise RuntimeError('branch head advanced during publication')
        api.request('PATCH',ref.replace('/git/ref/','/git/refs/',1),{'sha':commit['sha'],'force':False})''')
s=s.replace('Add v2 stepwise and whole-trajectory trial annotations', 'Add v3 sentence-ID trial annotations')
s=s.replace('Add whole-trajectory chain extraction with shared validation','Add scoped sentence-ID chain extraction in v3')
Path("publish_v3.py").write_text(s,encoding="utf-8",newline="\n")
