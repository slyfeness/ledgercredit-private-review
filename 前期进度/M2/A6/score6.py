from read6 import *
from collections import Counter
data=read(R/'COST.json')
labels=read(R/'LABELS.json')
def export(n,rows):
    with open(R/n,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
scores={}
for c in [3,4]:
    out=[]
    for arm,L in labels.items():
        if int(arm[1])!=c:continue
        old=[x for x in csv.DictReader(open(R/'FROZEN_C4/C14_REVIEW.tsv'),delimiter='\t') if x['model']=='C4-Think' and x['run']=='1']
        hist={x['id']:x for x in data[arm]['requests']}
        assert len(old)==20
        z=Counter(); conditional={}
        for i,x in enumerate(c3() if c==3 else c4(),1):
            s=L.get(str(i),'11' if c==3 else '11/11').split(' ',1)
            note=s[1] if len(s)>1 else ('原结果未见所列风险' if c==3 and i>44 else '两遍均表达所列要点')
            loc=x['位置'] if c==3 else x['key']
            codes=list(s[0]) if c==3 else s[0].split('/')
            assert len(codes)==2
            if c==4:
                a=old[i-1]
                assert a['step']==loc
            for p,label in enumerate(codes,1):
                call=key(loc,c,p)
                bucket=hist[call]['budget_class']
                cc=conditional.setdefault(bucket,Counter())
                if c==3:
                    assert label in '1pmx'
                    if i<45:
                        z.update(label);cc.update(label);cc['total']+=1
                        for kind,hit in [('bridge',x['类型']=='桥接'),('qual',x['类型'] in ['限定','反证'])]:
                            if hit:z[kind]+=label=='1';z[kind+'_n']+=1
                    else:
                        cat='distort' if i<54 else 'noise'
                        z[cat]+=label=='x';cc[cat]+=label=='x';cc[cat+'_n']+=1
                    out.append(dict(arm=arm,call=call,index=i,doc=x['文档'],kind=x['类型'],claim=x['命题'],score=label,A4=x['A4-C3-Think'][p-1],budget_class=bucket,reason=note))
                else:
                    assert re.fullmatch('[1pmx]{2}[aeusfon]*',label)
                    fl=label[2:]
                    z.update(label);cc.update(label[:2]);cc['total']+=2
                    change=a['change']=='True';source=a['source']=='True'
                    z.update(faithful=int(not set(fl)&set('aeus') and not hist[call]['empty']),nature=int(not set(fl)&set('un')),source=int(source and not set(fl)&set('so')),final=int(x['final'] and 'f' not in fl),submit=int(x['final']),change=int(change and label.startswith('11')),changes=int(change))
                    out.append(dict(arm=arm,call=call,q1=x['claims'][0],score1=label[0],q2=x['claims'][1],score2=label[1],flags=fl,change=change,source=source,final=x['final'],budget_class=bucket,reason=note))
            if c==4 or i<=44:
                for a,b in zip(codes[0][:2],codes[1][:2]):
                    z.update(both=int(a==b=='1'),miss=int(a==b=='m'),same=int(a==b))
        z['conditional']=conditional
        scores[arm]=z
        print(arm,dict(z))
    if out:export('C%d_REVIEW.tsv'%c,out)
write(R/'SCORES.json',scores)
spots=[]
for arm,st in read(R/'SPOT_LABELS.json').items():
    assert len(st)==20
    for x,t in zip(spot(arm),st):
        src=x.pop('source')
        if x['info']:
            assert x['doc'] and src
            ok='N' if arm=='C3-2K' and x['id']==7 else '?' if arm=='C3-2K' and x['id']==13 else 'Y'
            x.update(arm=arm,faithful=ok,relevant=t,supported=ok,source_sha256=hashlib.sha256(src.encode()).hexdigest())
        else:x.update(arm=arm,faithful='?',relevant='?',supported='?',source_sha256='')
        spots.append(x)
export('SPOT_REVIEW.tsv',spots)

