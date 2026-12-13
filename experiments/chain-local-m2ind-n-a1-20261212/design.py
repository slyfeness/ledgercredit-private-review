from pathlib import Path
import collections, hashlib, json, re, shutil, sys
BASELINE='9309ae3046bd79bfaa4293211eebf1056277d351'
BASELINE_N='2c54d6477eb563ffa7bde5d6211e3684055af842'
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'chain-local-m2ind-20261212'
A0=ROOT.parent/'chain-nothink-20261212'/'A'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def write(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def extract(source):
    block=source.split('## 三、新版 Judge Prompt\n',1)[1].split('## 四、本轮实验安排',1)[0]
    heads=list(re.finditer(r'^### ([0-4])\. .*$',block,re.M))
    assert [int(h[1]) for h in heads]==list(range(5))
    return [block[h.start():heads[i+1].start() if i+1<len(heads) else len(block)].strip() for i,h in enumerate(heads)]

def replace_prompt(spec, shared, section):
    content=shared+'\n\n'+section+'\n'
    return dict(spec,salt='m2ind-n-a1-'+spec['salt'],messages=[dict(spec['messages'][0],content=content),*spec['messages'][1:]])

def prepare():
    sys.path.insert(0,str(A0))
    import m2ind as m
    expected='7da2ad164fb67a878e21928ae32007f97d3a943c168576412cbe2bb230d319c3'
    assert sha(A0/'SHA256SUMS')==expected
    names={}
    for line in (A0/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1)
        assert sha(A0/n)==h,n
        names[n]=h
    check_old=read(OLD/'FROZEN_M2IND.json')
    assert sha(OLD/'FROZEN_M2IND.json')=='8b66a31b3c40323284c0476bdb89be7fde6b173d58c7cc52a335f7109e29fb20'
    for n,h in check_old['files'].items():assert sha(OLD/n)==h,n
    design=extract((ROOT/'INSTRUCTION.md').read_text())
    for i,s in enumerate(design):(ROOT/f'PROMPT_NEW_{i}.md').write_text(s+'\n')
    shared=m.load_sections()[0]
    (ROOT/'PROMPT_SHARED_A0.md').write_text(shared+'\n')
    base=list(map(json.loads,(A0/'JOBS.jsonl').read_text().splitlines()))
    assert base==m.all_specs(OLD/'inputs',A0/'NEEDS_REF',['pass1','pass2'])
    index=[]
    for j in base:
        if j['skip']:continue
        r=read(A0/'RAW_M2IND'/j['pass']/(j['job_id']+'.json'))
        assert r['valid'] and r['request']['messages']==j['messages'] and r['request']['chat_template_kwargs']=={'enable_thinking':False}
        assert r['messages_sha256']==m.messages_sha(j['messages'])
        n=f"RAW_M2IND/{j['pass']}/{j['job_id']}.json"
        index.append(dict(call_id=r['call_id'],sha256=names[n]))
    a1=[]
    for j in base:
        c=j['column']
        k=j['stage_n']
        if not j['skip'] and c in (3,4):
            s=replace_prompt(j,shared,design[c])
            assert s['messages'][1]==j['messages'][1]
            assert {a:b for a,b in s.items() if a not in ('messages','salt')}=={a:b for a,b in j.items() if a not in ('messages','salt')}
            a1.append(s)
    count=collections.Counter(j['column'] for j in a1)
    assert count=={3:346,4:336}
    assert len({j['salt'] for j in a1})==len(a1)
    for n in ('m2ind.py','narr44.py','stage_chain.py','test_m2ind.py','request_m2ind.py','run_m2ind.py','service_backend_m2ind.py','PROMPT_M2IND_USER.md'):
        shutil.copyfile(A0/n,ROOT/n)
    if not (ROOT/'inputs').exists():(ROOT/'inputs').symlink_to(OLD/'inputs')
    if not (ROOT/'NEEDS_REF').exists():(ROOT/'NEEDS_REF').symlink_to(A0/'NEEDS_REF')
    shutil.copyfile(A0.parent/'serve_m2ind.sh',ROOT/'serve_m2ind.sh')
    shutil.copyfile(A0.parent/'smoke_m2ind.py',ROOT/'smoke_m2ind.py')
    (ROOT/'JOBS.jsonl').write_text(''.join(json.dumps(j,ensure_ascii=False)+'\n' for j in a1))
    write(ROOT/'PREPARED.json',dict(old_commit=BASELINE,a0_commit=BASELINE_N,a0_files_verified=len(names),a0_receipts=index,old_files_verified=len(check_old['files']),calls=count,model=read(A0/'CONFIG.json')['service'],changes=['C3 or C4 dedicated prompt only','new cache salt for independent requests']))
    print('verified A0 and original files',len(names),len(check_old['files']),'new calls',count)
if __name__=='__main__':prepare()

