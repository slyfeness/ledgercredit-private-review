from prepare import *
d=read(R/'review.local.json')
res={}
for v in ['A2-C3','Low','Greedy','A4']:
    pairs={}
    for k,y in d.items():
        pp=[]
        for n in (1,2):
            t=y['outputs'][v+str(n)]
            items=t['items']
            lines=[x.strip() for x in t['text'].splitlines() if x.strip()]
            neg=[re.fullmatch(r'(?:[-*•]\s*)?(?:\[文档\s*(?:[\w:@.-]+\]\s*)?)?[“"]?无相关信息[”"。]*',x) is not None for x in lines]
            empty=bool(neg) and all(neg)
            if not (items or empty):print('not captured',k,n)
            pp.append(dict(raw_empty=empty,parser_empty=not items,lines=len(items),negative_lines=sum(neg),docs=sorted({it['doc_id'] for it in items if it['doc_id'] in y['docs']})))
        pairs[k]=pp
    extra=[(k,n+1) for k,p in pairs.items() for n,y in enumerate(p) if y['raw_empty']!=y['parser_empty']]
    mismatches=[k for k,(a,b) in pairs.items() if a['raw_empty']!=b['raw_empty']]
    count=sum(y['raw_empty'] for p in pairs.values() for y in p)
    print(v,count,extra,mismatches)
    res[v]=dict(no_info=count,additional=extra,asymmetric=mismatches,details=pairs)
write(R/'EMPTY_CHECK.json',res)
