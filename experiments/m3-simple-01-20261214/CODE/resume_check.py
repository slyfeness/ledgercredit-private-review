from build import *
import sys
k04='new20c_04'
def confirm():
    assert read('MESSAGE_SEAL.json')=={k:audit(k) for k in logs}
    assert read('TIMEOUT.json')['seconds']==1500 and read('TIMEOUT.json')['group']=='S2'
    assert read('runtime/GPU_IDLE_M2IND_SERVICE.json')['four_idle']
    files={}
    for g in groups:
        pre=read('METRICS/'+g+'/PRE.json')
        assert set(pre)==set(logs)
        for k,r in pre.items():
            src=P('REQUESTS',g,k+'.json')
            q=read(src)
            assert q==payload(k,g,r['tokens']) and r['request']==sig(q) and r['messages']==sig(q['messages']) and r['replica']==audit(k)['replica']
            files[str(src)]=sha(src.read_bytes())
            rec=P('RAW',g,k+'.json')
            body=P('OUTPUTS',g,k+'.md')
            if (g,k)==('S2',k04):
                assert not rec.exists() and not body.exists()
                print('S2 replay only',k,r,sha(src.read_bytes()),q['max_tokens'])
            else:
                a=read(rec)
                assert a['request']==q and a['replica']==r['replica'] and a['attempt']==1
                assert body.read_bytes()==a['raw_response']['choices'][0]['message']['content'].encode()
                for f in (rec,body):files[str(f)]=sha(f.read_bytes())
    for n in ['serve_sep.sh','smoke_m2ind.py','service_backend_m2ind.py','mapping.py']:
        assert sha(P(n).read_bytes())==hs.get('CODE/'+n,ref('SEAL.json')['ops'].get(n))
    assert len(files)==118 and not P('RESUME/DISPATCH.json').exists()
    assert all(not pat.search(P(n).read_bytes()) for n in files)
    return files
if __name__=='__main__':
    doc=confirm()
    for n in ('resume.py','resume_check.py'):
        compile(P(n).read_text(),n,'exec')
        assert not pat.search(P(n).read_bytes())
    assert not P('RESUME').exists()
    P('RESUME').mkdir()
    for n in ['serve_sep.sh','smoke_m2ind.py','service_backend_m2ind.py']:shutil.copyfile(n,P('RESUME',n))
    dump(P('RESUME/FROZEN.json'),doc)
    print('40 exact requests and 39 raw/body pairs sealed')
