from build import *
import subprocess
from mapping import locate
subprocess.run(['bash','-n','batch.sh'],check=True)
for n in ['build.py','driver.py','mapping.py','service_backend_m2ind.py']:
    d=P(n).read_bytes()
    assert not pat.search(d)
    compile(d,n,'exec')
seal=read('MESSAGE_SEAL.json')
a=Counter()
for k,item in seal.items():
    assert item==audit(k)
    x,y=[payload(k,g,100) for g in groups]
    assert x.pop('cache_salt')!=y.pop('cache_salt') and x==y
    assert not pat.search(json.dumps(x,ensure_ascii=False).encode())
    a[item['replica']]+=1
    for s,row in logs[k]['rows'].items():
        assert locate(s+' 第四列',logs[k])['unit']==row['c4']
print('PASS: 40 request skeletons, 173 C4 maps, routing',a)
print('DIAG',read(DIAG/'STATS.json')['jaccard']['A1-A2']['overall'])
