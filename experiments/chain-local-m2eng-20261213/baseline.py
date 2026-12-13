from pathlib import Path
import json,hashlib
from collections import Counter
from service_backend_m2ind import write,read,digest
R=Path(__file__).resolve().parent
A5=R.parent/'chain-m2ind-n-a5-20261212'
A6=R.parent/'chain-m2ind-n-a6-20261212'
sha5='4906ea83f2e4c72690d8ac02a2aefe4ec39ea1605d87c5b1789ea8d29d7dcda7'
sha6='d4337d76389bd5862a642d58721ead9abb2e1406faa85554d013d43c0eaf51e4'
def manifest(base,sha):
    f=base/'SHA256SUMS'
    assert digest(f)==sha
    return {n:h for h,n in (s.split('  ',1) for s in f.read_text().splitlines())}
def mh(msg):
    return hashlib.sha256(json.dumps(msg,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def frozen():
    paths={}
    hashes={A5:manifest(A5,sha5),A6:manifest(A6,sha6)}
    for c,(base,arm) in enumerate([(A5,'C1'),(A5,'C2'),(A6,'C3-4K'),(A6,'C4-1K')],1):
        n=0
        for path in sorted((base/arm/'RAW_M2IND/pass1').glob('*/*.json')):
            h=digest(path)
            assert h==hashes[base][str(path.relative_to(base))],path.name
            a=read(path)
            msg=a['request']['messages']
            assert mh(msg)==a['messages_sha256'],a['job_id']
            assert a['job_id'] not in paths and a['job_id'].endswith(f'_c{c}')
            assert a['request']['max_tokens']==98304-a['input_tokens']
            assert a['request']['temperature']==.6 and a['request']['top_p']==.95
            assert a['request']['chat_template_kwargs']=={'enable_thinking':c>2}
            assert a['request'].get('thinking_token_budget')==[None,None,4096,1024][c-1]
            if not n:print(c,list(a['request']),a['messages_sha256'][:8],a['request']['cache_salt'][:50],flush=True)
            paths[a['job_id']]=a
            n+=1
        assert n==(168 if c==4 else 173)
    assert len(paths)==687 and len({a['request']['cache_salt'] for a in paths.values()})==687
    return paths
if __name__=='__main__':
    x=frozen()
    print('verified',len(x))

