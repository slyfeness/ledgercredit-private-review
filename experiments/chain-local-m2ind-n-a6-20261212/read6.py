from prepare import *
import csv,random
from post import parse
import m2ind as m
def c3():return list(csv.DictReader(open(R/'FROZEN_C3/JUDGMENTS_A4.tsv'),delimiter='\t'))
def c4():return [x for x in read(R/'FROZEN_C4/PROBES.json')['probes'] if x['column']==4]
def key(loc,c,p):
    a,k=loc.split('.')
    return f'pass{p}/new20c_{a}/S{int(k):02d}_c{c}'
def raw(arm,id):return read(R/arm/'RAW_M2IND'/(id+'.json'))
def spot(arm):
    out=[]
    for i,(k,p) in enumerate(read(R/'FROZEN_C3/SPOT_PROTOCOL.json')['anchors'],1):
        row=raw(arm,f'pass{p}/'+k)
        tr=m.load_traj(A1/'inputs',row['tid'])
        s=row['rows'][0]
        ids=[d['id'] for d in tr['stages'][s-1]['docs']]
        items=parse(s,row['content'],ids)[0]
        index=random.Random(20261212+i).randrange(len(items)) if items else None
        it=items[index] if items else dict(doc_id=None,information=None)
        seg=m.render_docs(tr,s)[0]
        doc=seg.split('### 文档 '+it['doc_id'],1)[1].split('### 文档 ',1)[0] if it['doc_id'] in ids else ''
        out.append(dict(id=i,key=k,p=p,idx=index,info=it['information'],doc=it['doc_id'],source=doc))
    return out
if __name__=='__main__':
    arm,cmd=sys.argv[1:3]
    if cmd=='spot':
        for x in spot(arm):
            print(x['id'],x['doc'],x['info'])
            if str(x['id']) in sys.argv[3:]:print(x['source'])
    if cmd=='4':
        for x in c4():
            if len(sys.argv)>3 and x['key'][:2] not in sys.argv[3:]:continue
            for p in [1,2]:
                a=raw(arm,key(x['key'],4,p))
                print(x['key'],p,re.sub(r'[\n\- ]+',' ',a['content']))
    if cmd=='3':
        byloc={}
        for item in c3():
            byloc.setdefault(item['位置'],{}).setdefault(item['文档'],[]).append(item['ID'])
        for loc,docs in byloc.items():
            if len(sys.argv)>3 and loc[:2] not in sys.argv[3:]:continue
            for p in [1,2]:
                a=raw(arm,key(loc,3,p)); print(loc,p,end=' ')
                for doc,nums in docs.items():
                    lines=[l.split(']',1)[-1] for l in a['content'].splitlines() if doc in l]
                    print('/'.join(nums),' '.join(lines) or '—',end=' ')
                print()
    if cmd=='body':
        for loc in sys.argv[3:]:
            a=raw(arm,key(loc.split(':')[0],int(arm[1]),loc.split(':')[1]))
            print(loc,a['content'])
