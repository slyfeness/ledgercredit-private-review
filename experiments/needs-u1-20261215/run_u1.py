"""U1 wrapper for quick.run. Same two 10-worker queues and key order as V4."""
import concurrent.futures as futures, fcntl, hashlib, os, json
from pathlib import Path
from types import SimpleNamespace as NS
import quick as q
from pipeline import save
root=q.ROOT
v4=root.parent/'needs-v4-20261215'
name='needs-u1-20261215'
out=root/'runs'/name
groups=['U1-1','U1-2']
sha=lambda b:hashlib.sha256(b).hexdigest()
p=root/'u1/PROMPT_NEEDS_U1.md'
keys=['new20c_%02d'%i for i in range(1,21)]
def preflight():
    assert sha(p.read_bytes())=='3f9905ea1822e7266fec9d27d73a4bbdd1f705be141d8dd0e6cb1bed2a47d892'
    assert sha((v4/'SHA256SUMS').read_bytes())=='4fdaf92e643a6691d29af71ef6b395d10ee1d5f9403c1a0657ee3b28d8550ea6'
    m={f:h for h,f in (s.split('  ',1) for s in (v4/'SHA256SUMS').read_text().splitlines())}
    def get(n):
        b=(v4/n).read_bytes()
        assert sha(b)==m[n]
        return json.loads(b)
    assert sha((root/'audit.py').read_bytes())==m['audit.py']
    check=get('V1_AUDIT.json')
    assert check['commit']=='7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169'
    assert sorted(f.stem for f in (root/'inputs').iterdir())==keys
    old={}
    for i,k in enumerate(keys):
        question=q.read(root/'inputs'/(k+'.json'))['question']
        assert sha(question.encode())==check['inputs'][k]['sha256']
        for g in groups:
            item=get('RAW/'+g.replace('U1','V4')+'/'+k+'.json')
            assert item['replica']==i%2 and item['request']['messages'][1]==dict(role='user',content=question)
            old[g,k]=item['request']
    return old,get('STATS.json')
class TwoQueues:
    def __enter__(self):
        self.pools=[futures.ThreadPoolExecutor(10) for _ in range(2)]
        return self
    def __exit__(self,*args):
        for x in self.pools:x.shutdown()
    def map(self,send,pairs):
        jobs=list(pairs)
        assert len(jobs)==40
        for (g,k,i),req in jobs:
            old=baseline[g,k]
            assert req['messages'][0]==dict(role='system',content=p.read_bytes().decode())
            assert req['cache_salt']!=old['cache_salt']
            assert req==dict(old,messages=[req['messages'][0],old['messages'][1]],max_tokens=req['max_tokens'],cache_salt=req['cache_salt'])
        assert len({r['cache_salt'] for j,r in jobs})==2
        queue={}
        for j,r in sorted(jobs,key=lambda z:z[0][1]):
            queue[j]=self.pools[j[2]].submit(send,(j,r))
        return [queue[j].result() for j,r in jobs]
def pool(max_workers):
    return TwoQueues() if max_workers==40 else futures.ThreadPoolExecutor(max_workers)
if __name__=='__main__':
    os.umask(0o077)
    assert not out.exists()
    baseline,_=preflight()
    print('U1, V1 questions and V4-1/2 payloads verified',flush=True)
    args=NS(name=name,stage='needs',groups=groups,thinking='off',budget=None,inputs='inputs',
            system='u1/PROMPT_NEEDS_U1.md',compare=None,column=None,width=None)
    q.cf=NS(ThreadPoolExecutor=pool)
    with (root/'quick.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        q.run(args,out,root/'resident')
    save(out/'RUN_META.json',dict(job=os.environ['SLURM_JOB_ID'],step=os.environ['SLURM_STEP_ID'],limit=10))
