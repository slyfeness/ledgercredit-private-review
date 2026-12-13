from prepare import *
import random
if True:
    spec=read(R/'SPOT_PROTOCOL.json')
    assert all(sha(A2/n)==h for n,h in spec['old'].items())
    d=read(R/'review.local.json')
    rows=[]
    for num,(k,ps) in enumerate(spec['anchors'],1):
        row=d[k]
        for arm in ['A4']:
            items=row['outputs'][arm+str(ps)]['items']
            pick=random.Random(20261212+num).randrange(len(items)) if items else None
            it=items[pick] if items else {'doc_id':None,'information':None}
            rows.append(dict(job_id=k,pass_id=ps,arm=arm,index=pick+1 if items else None,doc_id=it['doc_id'],item=it['information']))
            print(num,k,it['doc_id'],str(it['information'])[:175])
    write(R/'SPOTS.json',rows)
