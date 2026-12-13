from prepare import *
import datetime
src=read(R/'SOURCE_INDEX.local.json')
out=[]
for i,line in enumerate((R/'targets.txt').read_text().splitlines(),1):
    key,suffix,kind,claim,needle=line.split('|')
    x=src[key]
    candidates=[d for d in x.split('### 文档 ')[1:] if d.split()[0].endswith(suffix) and needle.lower() in ' '.join(d.split()).lower()]
    if len(candidates)!=1:print('check',i,key,suffix,needle);continue
    d=candidates[0]
    mt=re.search(r'\s+'.join(map(re.escape,needle.split())),d,re.I)
    p=x.index(d)+mt.start()
    out.append(dict(id=i,key=key,type=kind,claim=claim,doc=d.split()[0],offset=p,user_sha=hashlib.sha256(x.encode()).hexdigest(),snippet=x[max(x.index(d),p-140):min(x.index(d)+len(d),p+len(needle)+170)]))
assert len(out)==59,len(out)
assert len({z['key'].split('.')[0] for z in out})==20
write(R/'PROPOSITIONS.json',out)
print(len(out),len({z['key'] for z in out}),sha(R/'PROPOSITIONS.json'))
