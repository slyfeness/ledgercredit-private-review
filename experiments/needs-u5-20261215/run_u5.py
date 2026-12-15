"""Needs U5. Quick entry with per-group thinking, independent salts, one 80-worker batch."""
import fcntl,os,json,hashlib
from pathlib import Path
from types import SimpleNamespace as NS
import quick_u5 as q
from pipeline import save
root=q.ROOT
name='needs-u5-20261215'
out=root/'runs'/name
p=root/'u5/PROMPT_NEEDS_U5.md'
groups=['U5-1','U5-2','U5T-1','U5T-2']
modes={g:g.startswith('U5T') for g in groups}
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
u3=fetch('u3','bb08f601449ac393b6a336611cd2a08801a5b75cf7799f85eb6393d546286eb9')
u4=fetch('u4','4987d2fd00dc4aa6a7c00568caedf0e358a8e8847d024577255ce973c5726906')
def preflight():
    assert sha(p.read_bytes())=='f415aa8c19aabec9c11b76065abe7032480367ddc58ec9d0a6449f8a4b7a82f4'
    assert sha((root/'audit.py').read_bytes())=='ce24cbdd61a02c1eac0216e4cf7250988a961c5a6315eee21cd141e51f63417c'
    assert sorted(f.stem for f in (root/'inputs').iterdir())==keys
    old={}
    for i,k in enumerate(keys):
        question=q.read(root/'inputs'/(k+'.json'))['question']
        for g in groups:
            get=u4
            rec=get('RAW/'+g.replace('U5','U4')+'/'+k+'.json')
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
    print('80 payloads verified with U4 and U4T',flush=True)
if __name__=='__main__':
    os.umask(0o077)
    assert not out.exists()
    baseline=preflight()
    args=NS(name=name,stage='needs',groups=groups,thinking='by_group',thinking_by_group=modes,budget=None,inputs='inputs',
            system='u5/PROMPT_NEEDS_U5.md',compare=None,column=None,width=None)
    q.validate_batch=validate_batch
    with (root/'quick.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        q.run(args,out,root/'resident')
    save(out/'RUN_META.json',dict(job=os.environ['SLURM_JOB_ID'],step=os.environ['SLURM_STEP_ID'],limit=40))
