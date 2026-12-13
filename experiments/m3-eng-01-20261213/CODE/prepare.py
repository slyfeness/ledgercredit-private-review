import json,hashlib,re,shutil
from pathlib import Path
P=Path('../m3-pilot-10-20261213')
def sha(v):return hashlib.sha256(v).hexdigest()
def load(p):return json.loads(p.read_bytes())
def fp(v):return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def check():
    assert sha((P/'SHA256SUMS').read_bytes())=='7c6164f68f93d75640d1873b71476d6ebd31be8ba061f06c9c7fb1768a4ec777'
    for l in (P/'SHA256SUMS').read_text().splitlines():
        h,n=l.split('  ')
        f=P/n.removeprefix('CODE/')
        assert sha(f.read_bytes())==h,n
    logs=load(P/'LOCATIONS.json')
    assert len(logs)==20 and sum(v['steps'] for v in logs.values())==173
    req=load(P/'REQUEST_SEAL.json')['sha256']['10']
    cfg=load(P/'CONFIG.json')
    for k in logs:
        r=load(P/'RAW'/(k+'.json'))
        q=r['request']
        assert q['messages']==[dict(role=role,content=f.read_bytes().decode()) for role,f in [('system',P/'PROMPT_M3.md'),('user',P/'INPUTS'/(k+'.md'))]]
        assert fp(q)==req[k] and r['replica']==cfg['requests'][k]['replica']
        assert not re.search(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer',json.dumps(q).encode()),k
    for g in ['B','A']:
        f=Path(g)
        f.mkdir(exist_ok=True)
        assert not (f/'runtime').exists()
        for n in ['service_backend_m2ind.py','serve_sep.sh','smoke_m2ind.py','mapping.py','split.py']:
            shutil.copyfile(P/n,f/n)
        shutil.copyfile('driver.py',f/'driver.py')
    print('baseline hashes and preflight 20/20')
if __name__=='__main__':check()
