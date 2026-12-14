"""Python 3.11+ standard library. Rebuild in memory without network, model or device access."""
import sys,os
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import frozen as f
from frozen import read,digest,load,HOME,FIX
import hashlib,json,re
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def scan():
    words=set('Montale Fellini Sacrofanite Mancera Zulfikar Chalmers Bernini'.casefold().split())
    for tid in f.m.CASES:
        t=(FIX/'inputs'/(tid+'.md')).read_bytes().decode()
        words.update(w.casefold() for w in re.findall(r"[^\W\d_]+",t) if len(w)>=2 and w[0].isupper())
    hits=[];latin={}
    for c,p in {**f.systems(),'user':(HOME/'PROMPTS/USER_TEMPLATE.txt').read_bytes().decode()+f.m.ASK[3]}.items():
        latin[c]=sorted(set(re.findall(r'[A-Za-z]+',p)))
        for j,line in enumerate(p.splitlines(),1):
            for m in re.finditer(r'[^\W\d_]+',line):
                w=m.group()
                if w.casefold() in words:hits.append((c,j,m.start()+1,w))
    return dict(candidate_terms=len(words),latin_tokens=latin,hits=hits)
def replay():
    assert __debug__
    all_jobs={};details={}
    for ps in ['pass1','pass2']:
        jobs,skips,tr=f.build(ps,'m2eng-'+ps+'-'+f.uuid.uuid4().hex+'-shared')
        counts=f.verify(ps,jobs)
        ids=f.order(jobs)
        assert ['pass1/'+key for key in ids]==load('E0/ORDER.json')
        for i,key in enumerate(ids):
            if ps=='pass1':
                row=read(FIX/'E0'/'RAW_M2IND'/ps/(key+'.json'))
                assert row['replica']==i%2
        details[ps]=dict(messages=len(jobs),fields=len(jobs),counts=counts,skipped=sorted(skips),ordered=len(ids))
        all_jobs[ps]=jobs
        if ps=='pass1':skip1=skips
    for key,a in all_jobs['pass1'].items():
        p=a['request'];q=all_jobs['pass2'][key]['request']
        assert p['cache_salt']!=q['cache_salt']
        assert f.no_salt(p)==f.no_salt(q),key
    skip1.update({'pass1/'+key:{'skip':False} for key in all_jobs['pass1'] if key.endswith('_c4')})
    z,chains,ledgers=f.assemble(FIX,skip1,'pass1')
    assert z['stage']==173 and z['skip']==5 and len(chains)==len(ledgers)==20
    check=f.structure_all(FIX,tr,all_jobs['pass1'])
    assert check==load('E0/EXPECTED.json'),'E0 counts or issue details differ'
    material={}
    for tid in f.m.CASES:
        material['CHAINS/'+tid+'.md']=chains[tid].encode('utf8')
        material['LEDGERS/'+tid+'.json']=encode(ledgers[tid])
    summary=dict(passes=details,identical_except_salt_vs_E0=1374,assembly=z,structure=check['counts'],prompt_scan=scan(),artifacts={n:hashlib.sha256(v).hexdigest() for n,v in material.items()})
    return summary,material
def main():
    if not __debug__:raise RuntimeError('Do not disable assertions')
    for line in (HOME/'SHA256SUMS').read_bytes().decode().splitlines():
        h,n=line.split('  ',1)
        assert digest(HOME/n)==h,n
    summary,material=replay()
    assert json.loads(encode(summary))==read(HOME/'SELF_CHECK.json')
    for n,v in material.items():assert (HOME/'REPLAY'/n).read_bytes()==v,n
    print(json.dumps(summary['passes'],ensure_ascii=False))
    print(summary['structure'])
    print('PASS | 1374 messages, fields, 20 chains, 20 ledgers and E0 issue details')
if __name__=='__main__':main()
