from prepare import *
import re,random
data=read(R/'review.local.json')
mode=sys.argv[1]
lo,hi=map(int,sys.argv[2:4])
for l in (A1/'AUDIT_ANCHORS.tsv').read_text().splitlines():
    if not l.strip():continue
    n,k,c,d,words,prop=l.split('|')
    if c!='3' or not lo<=int(n)<=hi:continue
    row=data[f'new20c_{n}/S{int(k):02d}_c3']
    def short(text):
        return ' '.join(text.split())
    doc=next(key for key in row['docs'] if key.endswith(d))
    if mode=='anchors':
        print(n,prop)
        for name,x in row['outputs'].items():
            if n in '01 02 03 04 05 06 07 09 13 15 18 20'.split() and not name.startswith('A2'):continue
            print(name,' / '.join(short(i['information']) for i in x['items'] if i['doc_id']==doc)[:470] or '---')
    if mode=='samples':
        # Draw one record per version, in the same stage, alternating passes, no selection based on labels.
        passid=1+(int(n)%2)
        possible=[(key,y) for key,y in data.items() if key.startswith(f'new20c_{n}/') and all(z['items'] for v,z in y['outputs'].items() if v.endswith(str(passid)))]
        rng=random.Random(20261212+int(n))
        if not possible:print(n,'empty');continue
        key,row=rng.choice(possible)
        print(n,key,passid,short(row['question']))
        for v,x in row['outputs'].items():
            if not v.endswith(str(passid)):continue
            pick=rng.randrange(len(x['items']))
            it=x['items'][pick]
            txt=short(it['information'])
            ident=it['doc_id']
            source=short(row['docs'].get(ident,''))
            spans=re.split(r'(?<=[.!?])\s+|\n',source)
            def score(s):
                tokens=lambda a:set(re.findall('[a-z]{3,}|[0-9]+',a.lower()))
                return len(tokens(s)&tokens(txt))+2*len(set(re.findall(r'\d+',s))&set(re.findall(r'\d+',txt)))
            best=max(spans,key=score)
            pos=source.find(best)
            print(v,pick+1,ident,txt[:240])
            print(source[max(0,pos-25):pos+230])
    if mode=='view':
        step=int(sys.argv[4])
        r=data[f'new20c_{n}/S{step:02d}_c3']
        for name in sys.argv[5:]:
            if name=='ref':print(r['ref'])
            elif name in r['outputs']:print(name,r['outputs'][name]['text'])
            else:print(name,r['docs'][name])
    if mode=='sources':
        print(n,doc,short(row['docs'][doc])[:570])
