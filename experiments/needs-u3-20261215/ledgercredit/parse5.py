import re
def align(qs,text):
    blocks=[]
    issues=[]
    for n,s in enumerate(text.splitlines(),1):
        if not s.strip():continue
        m=re.match(r'^\s*(?:[-*•]\s*)?\[调用\s*(\d+)\]\s*(.*)$',s)
        if not m:issues.append(('unparsed',n,s));continue
        i=int(m[1])
        blocks.append(dict(call=i,line=n,text=m[2],raw=s))
        if not m[2].strip():issues.append(('blank',i))
        if i<1 or i>len(qs):issues.append(('extra',i))
    out=[]
    for i,q in enumerate(qs,1):
        match=[x for x in blocks if x['call']==i]
        if len(match)!=1:issues.append(('duplicate' if match else 'missing',i))
        out.append(dict(call=i,query=q,match=match))
    if [x['call'] for x in blocks]!=sorted(x['call'] for x in blocks):issues.append(('order',))
    return out,issues
def cog(s,k,pos,src):
    final='＋正式作答' in pos
    phase='未分区' if final else '思考'
    headings=[]
    items=[]
    issues=[]
    for n,line in enumerate(s.splitlines(),1):
        if not line.strip():continue
        header=line.strip().strip(' #*【】[]：:').strip()
        if header in ('思考','正式作答'):
            phase=header
            headings.append(header)
            if not final and header=='正式作答':issues.append(('unexpected_answer',n))
            continue
        if phase=='未分区':issues.append(('unassigned',n))
        items.append(dict(id=f'K{k}.{len(items)+1}',position=pos,phase=phase,content=line,source=f'{src}#content:L{n}'))
    if final and headings!=['思考','正式作答']:issues.append(('headings',headings))
    if not items:issues.append(('empty',))
    return items,issues
