"""U2 wrapper for quick.run. Same two 10-worker queues and key order as V4."""
import concurrent.futures as futures, fcntl, hashlib, os, json
from pathlib import Path
from types import SimpleNamespace as NS
import quick as q
from pipeline import save
root=q.ROOT
v4=root.parent/'needs-v4-20261215'
name='needs-u2-20261215'
out=root/'runs'/name
groups=['U2-1','U2-2']
sha=lambda b:hashlib.sha256(b).hexdigest()
p=root/'u2/PROMPT_NEEDS_U2.md'
keys=['new20c_%02d'%i for i in range(1,21)]
prev=root/'runs/needs-u1-20261215'
def previous(n):
    manifest=(prev/'SHA256SUMS').read_bytes()
    assert sha(manifest)=='79d0e5ca480d9e0bd761a77e3eea4ca9aada45b6040a6c325269227c95f938d4'
    h={f:x for x,f in (s.split('  ',1) for s in manifest.decode().splitlines())}
    data=(prev/n).read_bytes()
    assert sha(data)==h[n]
    return json.loads(data)
def preflight():
    assert sha(p.read_bytes())=='e84cfab2e2167ce7d4126d8afa902710605e3e72a7bc27ee9f4cca12244a5e33'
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
            item=get('RAW/'+g.replace('U2','V4')+'/'+k+'.json')
            assert item['replica']==i%2 and item['request']['messages'][1]==dict(role='user',content=question)
            old[g,k]=item['request']
            last=previous('REQUESTS/'+g.replace('U2','U1')+'/'+k+'.json')
            assert last['messages'][1]==item['request']['messages'][1]
            assert last==dict(old[g,k],messages=last['messages'],max_tokens=last['max_tokens'],cache_salt=last['cache_salt'])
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
    print('U2, V1 questions and V4-1/2 payloads verified',flush=True)
    args=NS(name=name,stage='needs',groups=groups,thinking='off',budget=None,inputs='inputs',
            system='u2/PROMPT_NEEDS_U2.md',compare=None,column=None,width=None)
    q.cf=NS(ThreadPoolExecutor=pool)
    with (root/'quick.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        q.run(args,out,root/'resident')
    save(out/'RUN_META.json',dict(job=os.environ['SLURM_JOB_ID'],step=os.environ['SLURM_STEP_ID'],limit=10))
