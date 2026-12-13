from rd import *
from collections import Counter
import csv
def export(name,rows):
    with (R/(name+'.tsv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t')
        w.writeheader()
        w.writerows(rows)
stat={}
rr=[]
for c,names in [(1,['b1','C1']),(4,['b4','C4','C4-Think'])]:
    verdicts=[line.split() for line in (R/f'labels{c}.txt').read_text().splitlines()]
    probes=[x for x in d['probes'] if x['column']==c]
    assert len(verdicts)==len(probes)==20
    for i,name in enumerate(names):
        z=Counter()
        for x,label in zip(probes,verdicts):
            key=x['key']
            assert key==label[0]
            t=int(key[:2])
            change=t in ([5,6,7,8,13,18] if c==1 else [1,4,5,7,8,10,13,14,15,18])
            source=c==4 and t in [2,3,4,5,6,9,10,11,12,13,14,17,18,19]
            pair=label[1+i].split('/')
            for p,item in enumerate(pair,1):
                assert re.fullmatch('[1pmx]{2}[aeusfon]*',item)
                fl=item[2:]
                z.update(item)
                z.update(faithful=int(not set(fl)&set('aeus')),nature=int(not set(fl)&set('un')),source=int(source and not set(fl)&set('so')),final=int(x['final'] and 'f' not in fl),submit=int(x['final']),change=int(change and item.startswith('11')),changes=int(change))
                rr.append(dict(column=c,model=name,step=key,run=p,q1=x['claims'][0],score1=item[0],q2=x['claims'][1],score2=item[1],flags=fl,change=change,source=source,final=x['final'],review=label[-1]))
            for a,b in zip(pair[0][:2],pair[1][:2]):
                z.update(both=int(a==b=='1'),miss=int(a==b=='m'),same=int(a==b))
        stat[name]=z
export('C14_REVIEW',rr)
rr=[]
readmap={}
for a in read(R/'CALL_MAP.json'):
    _,_,p,t,s=a['src'].split('/')
    readmap[int(p[-1]),t[-2:]+'.'+str(int(s[1:3]))]=[' '.join(x['raw'] for x in j['match']) or read(R/a['src'])['content'] for j in a['items']]
for name in ['b2','C2']:
    codes={int(x.split(':')[0]):x.split(':')[1].split('/') for x in (R/(name+'.txt')).read_text().split()}
    z=Counter()
    for i,q in enumerate(d['calls'],1):
        k,j,text=q.values()
        flags=codes.get(i,['.','.'])
        many=sum(a['key']==k for a in d['calls'])>1
        op=text.startswith('open ')
        z.update(both=int(flags==['.','.']),same=int(set(flags[0])==set(flags[1])))
        for p,fl in enumerate(flags,1):
            assert re.fullmatch('[aeilm]+|[.]',fl)
            z.update(fl)
            z.update(full=int(not set(fl)&set('aeml')),accurate=int(not set(fl)&set('ae')),condition=int(not set(fl)&set('al')),aligned=int('i' not in fl),parallel=int(many),parok=int(many and 'i' not in fl),opens=int(op),opok=int(op and fl=='.'))
            raw=result(name,k,p)
            if name=='b2':
                part=re.split('工具调用编号\\s*[:：]',raw.replace('*',''))[j]
                part=re.split('可明确关联|无法确定',part)[0]
            else:
                part=readmap[(p,k)][j-1]
            rr.append(dict(model=name,idx=i,step=k,call=j,run=p,parallel=many,query=text,description=part.strip().replace('\n',' ⏎ '),flags=fl))
    stat[name]=z
export('C2_REVIEW',rr)
write(R/'SCORES.json',stat)
print(stat)
cost=read(R/'COST.json')
for n,v in cost.items():
    r=v['requests']
    print(n, len(r),v['failed'],v['duplicate_lines'],sum(x['repeat80'] for x in r),sum(x['chars'] for x in r),sorted([(round(x['elapsed'],1),x['id'],x['content'],x['reasoning']) for x in r])[-2:])
print('last',cost['C4-Think'].get('end_gap'))

