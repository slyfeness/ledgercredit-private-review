"""Needs U3. Quick entry with per-group thinking, independent salts, one 80-worker batch."""
import fcntl,os,json,hashlib
from pathlib import Path
from types import SimpleNamespace as NS
import quick_u3 as q
from pipeline import save
root=q.ROOT
name='needs-u3-20261215'
out=root/'runs'/name
p=root/'u3/PROMPT_NEEDS_U3.md'
groups=['U3-1','U3-2','U3T-1','U3T-2']
modes={g:g.startswith('U3T') for g in groups}
keys=['new20c_%02d'%i for i in range(1,21)]
sha=lambda b:hashlib.sha256(b).hexdigest()
def fetch(ver,hashed):
    d=root/'runs'/('needs-'+ver+'-20261215')
    b=(d/'SHA256SUMS').read_bytes()
    assert sha(b)==hashed
    m={f:h for h,f in (s.split('  ',1) for s in b.decode().splitlines())}
    def get(n):
        data=(d/n).read_bytes()
        assert sha(data)==m[n],n
        return json.loads(data)
    return get
u2=fetch('u2','8481b75172deb1c13ec326d850b16ad4a744da4fb8dd3e4ecb2b1fa696963c1d')
u2t=fetch('u2t','89ddd80573d5a24710acd245191506787a73bb03f5ab4b76eb34624aea0f9303')
def preflight():
    assert sha(p.read_bytes())=='c905b06cbf8489dba9754453089f72d852f04d9bdbe56a5a3d0c1ddc2810c75d'
    assert sha((root/'audit.py').read_bytes())=='ce24cbdd61a02c1eac0216e4cf7250988a961c5a6315eee21cd141e51f63417c'
    assert sorted(f.stem for f in (root/'inputs').iterdir())==keys
    old={}
    for i,k in enumerate(keys):
        question=q.read(root/'inputs'/(k+'.json'))['question']
        for g in groups:
            get=u2t if modes[g] else u2
            rec=get('RAW/'+g.replace('U3','U2')+'/'+k+'.json')
            r=rec['request']
            assert rec['replica']==i%2 and r['messages'][1]==dict(role='user',content=question)
            assert r['chat_template_kwargs']==dict(enable_thinking=modes[g])
            assert 'seed' not in r and 'thinking_token_budget' not in r
            old[g,k]=r
    return old
def validate_batch(jobs,requests,salts):
    assert len(jobs)==len(requests)==80 and len(set(salts.values()))==4
    assert {(g,k) for g,k,i in jobs}==set(baseline)
    for (g,k,i),req in zip(jobs,requests):
        old=baseline[g,k]
        assert i==keys.index(k)%2
        assert req['cache_salt']!=old['cache_salt']
        assert req==dict(old,messages=[dict(role='system',content=p.read_bytes().decode()),old['messages'][1]],max_tokens=req['max_tokens'],cache_salt=salts[g])
    print('80 payloads verified with U2 and U2T',flush=True)
if __name__=='__main__':
    os.umask(0o077)
    assert not out.exists()
    baseline=preflight()
    args=NS(name=name,stage='needs',groups=groups,thinking='by_group',thinking_by_group=modes,budget=None,inputs='inputs',
            system='u3/PROMPT_NEEDS_U3.md',compare=None,column=None,width=None)
    q.validate_batch=validate_batch
    with (root/'quick.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        q.run(args,out,root/'resident')
    save(out/'RUN_META.json',dict(job=os.environ['SLURM_JOB_ID'],step=os.environ['SLURM_STEP_ID'],limit=40))
