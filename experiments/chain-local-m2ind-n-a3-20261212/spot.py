from prepare import *
import random
if len(sys.argv)==1:
    ref=read(A2/'SPOT_CHECKS.json')
    anchors=[(a['job_id'],a['pass_id']) for a in ref if a['arm']=='A2-C3']
    assert len(anchors)==20
    spec=dict(anchors=anchors,rule='复用 A2 的20个位置×遍及旧四版首项判读。新增两版各取 random.Random(20261212+轨迹号).randrange(记录数)，相同位置两版用相同种子。空记录排除该位置全部六版，报告交集分母。按忠实、相关、对应来源支持三项判 Y/N/?。',old={n:sha(A2/n) for n in ['SPOT_CHECKS.json','RECORD_AUDIT.tsv']})
    write(R/'SPOT_PROTOCOL.json',spec)
    print(sha(R/'SPOT_PROTOCOL.json'))
else:
    spec=read(R/'SPOT_PROTOCOL.json')
    assert all(sha(A2/n)==h for n,h in spec['old'].items())
    d=read(R/'review.local.json')
    rows=[]
    for num,(k,ps) in enumerate(spec['anchors'],1):
        row=d[k]
        for arm in ['Low','Greedy']:
            items=row['outputs'][arm+str(ps)]['items']
            pick=random.Random(20261212+num).randrange(len(items)) if items else None
            it=items[pick] if items else {'doc_id':None,'information':None}
            rows.append(dict(job_id=k,pass_id=ps,arm=arm,index=pick+1 if items else None,doc_id=it['doc_id'],item=it['information']))
            print(num,arm,it['doc_id'],it['information'])
    write(R/'SPOTS.json',rows)
