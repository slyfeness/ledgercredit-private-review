from pathlib import Path
import sys,json,shutil,hashlib,subprocess,os
root=Path.cwd()
base=root.parent/'chain-local-m2ind-20261212'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
f=base/'FROZEN_M2IND.json'
assert sha(f)=='8b66a31b3c40323284c0476bdb89be7fde6b173d58c7cc52a335f7109e29fb20'
seal=json.loads(f.read_text())
for n,h in seal['files'].items(): assert sha(base/n)==h,n
print('base match',len(seal['files']))
sys.path.insert(0,str(base))
import m2ind as M
specs=M.all_specs(base/'inputs',base/'NEEDS_REF',['pass1','pass2'])
assert specs==[json.loads(s) for s in (base/'JOBS.jsonl').read_text().splitlines()]
assert len(specs)==1384 and sum(not j['skip'] for j in specs)==1374
prompt=(root/'PROMPT_M2FULL_N.md').read_text()
full=[]
checks={}
for tid in M.CASES:
    tr=M.load_traj(base/'inputs',tid)
    needs=M.load_needs(base/'NEEDS_REF',tid)
    seg=M.N.segments(tr)
    blocks=['## 原始问题',tr['question'],'## 冻结的信息需求清单',M.N.needs_text(needs),'## 完整原始轨迹','## T0',seg['T0']]
    n=len(tr['stages'])
    kind=M.last_kind(tr)
    for k in range(1,n+1):
        q=M.fragment(tr,2,k)[0]
        o=M.fragment(tr,3,k)[0]
        assert all(x in q for x in tr['stages'][k-1]['queries'])
        blocks.extend([f'## Q{k}',q or '',f'## O{k}',o,f'## T{k}'+('（Partial，末尾未完成生成）' if k==n and kind=='tail' else ''),seg[f'T{k}']])
    if kind=='final': blocks.extend(['## Final',tr['final']['text']])
    user='\n\n'.join(blocks)
    for k in range(n+1):assert seg[f'T{k}'] in user
    checks[tid]=dict(stages=n,end=kind,all_thoughts_intact=True,all_queries_intact=True)
    for ps in ['pass1','pass2']:
        full.append(dict(config='M2FULL-N',tid=tid,job_id=tid,rows=list(range(1,n+1)),skip=False,salt=f'ledger-m2full-n-20261212-{ps}-{tid}',messages=[dict(role='system',content=prompt),dict(role='user',content=user)],**{'pass':ps}))
assert len(full)==len({j['salt'] for j in full})==40
for arm in 'AB':
    d=root/arm
    d.mkdir(exist_ok=True)
    assert not (d/'RAW_M2IND').exists()
    for n in 'm2ind.py narr44.py stage_chain.py run_m2ind.py test_m2ind.py service_backend_m2ind.py PROMPT_M2IND_USER.md'.split():
        shutil.copyfile(base/n,d/n)
    shutil.copytree(base/'NEEDS_REF',d/'NEEDS_REF',dirs_exist_ok=True)
    if not (d/'inputs').exists():(d/'inputs').symlink_to(base/'inputs')
    if arm=='A':shutil.copyfile(base/'JOBS.jsonl',d/'JOBS.jsonl')
    else:
        shutil.copyfile(root/'PROMPT_M2FULL_N.md',d/'PROMPT_M2FULL_N.md')
        (d/'JOBS.jsonl').write_text(''.join(json.dumps(j,ensure_ascii=False)+'\n' for j in full))
    s=(base/'request_m2ind.py').read_text().replace("'enable_thinking': True","'enable_thinking': False")
    s=s[:s.index('        if valid and not')] + s[s.index('        end = time()'):]
    s=s.replace("            row.update(summarize_response(response))","            row['raw_response']=response\n            row.update(summarize_response(response))").replace("stage='c%d' % job.spec['column']","request=payload, stage=('c%d' % job.spec['column'] if 'column' in job.spec else 'full')")
    if arm=='B':s=s.replace('range(1, 5)','range(1, 2)').replace('attempt == 4','attempt == 1')
    (d/'request_m2ind.py').write_text(s)
    with (d/'TESTS.log').open('w') as out:subprocess.run([sys.executable,'-B','test_m2ind.py','inputs','NEEDS_REF'],cwd=d,stdout=out,check=True)
    assert 'ALL TESTS PASSED' in (d/'TESTS.log').read_text()
    cfg=dict(arm=arm,base_commit='9309ae3046bd79bfaa4293211eebf1056277d351',base_sha256=sha(f),baseline_files_checked=len(seal['files']),baseline_specs_matched=len(specs),inputs=checks,input_sha={n:h for n,h in seal['files'].items() if n.startswith('inputs/')},service=dict(seal['service'],thinking=False,enable_thinking=False,per_replica=16),files={str(p.relative_to(d)):sha(p) for p in d.rglob('*') if p.is_file()})
    (d/'CONFIG.json').write_text(json.dumps(cfg,indent=2))
    print(arm,'OK',sha(d/'JOBS.jsonl'))
shutil.copyfile(base/'serve_m2ind.sh',root/'serve_m2ind.sh')
(root/'smoke_m2ind.py').write_text((base/'smoke_m2ind.py').read_text().replace('enable_thinking=True','enable_thinking=False'))

