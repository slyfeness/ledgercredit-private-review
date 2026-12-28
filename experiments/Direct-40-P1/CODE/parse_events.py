"""Mechanical structural checks only. Never change the original event rows."""
from prepare import *
import re,unicodedata
from collections import Counter,defaultdict
events=['P-ret','P-use','E','W']
head='| Stage编号 | 事件类型 | 需求编号 | 具体事实或行为 | 责任位置 | 证据及历史位置 | 判定理由 |'
sep='| --- | --- | --- | --- | --- | --- | --- |'
def bare(s):return s.strip().strip(' *' + chr(96)).strip()
def cells(s):
 t=s.strip()
 if t.startswith('|'):t=t[1:]
 if t.endswith('|') and not t.endswith('\\|'):t=t[:-1]
 return [x.strip() for x in re.split(r'(?<!\\)\|',t)]
def refs(s):
 # Extract explicit display ids, including ranges in a single family.
 s=unicodedata.normalize('NFKC',s)
 found=[]
 pattern=r'(?<![A-Za-z0-9])(?P<key>D\d+\.\d+|[CSTQX]\d+|F)(?![a-zA-Z0-9])'
 for m in re.finditer(pattern,s):
    key=m['key']
    if key[0]=='S':key='S'+key[1:].zfill(3)
    found.append(key)
    if key=='F':continue
    base='D'+key[1:].split('.')[0]+'.' if key.startswith('D') else key[0]
    left=int(key[len(base):])
    rng=re.match(r'\s*[-–—~至到]\s*('+re.escape(base)+r')?(\d+)(?![.\d])',s[m.end():])
    if rng:
        right=int(rng[2])
        for v in range(left+1,min(right+(0 if rng[1] else 1),left+101)):
            found.append(f'S{v:03}' if base=='S' else base+str(v))
 return found
def parse(nm):
 loc=read('LOCATIONS/'+nm+'.json')
 needs=read('NEEDS/'+nm[:3]+'.json')
 slots={r['display']:r for r in loc}
 link={i['id']:None for i in needs}
 for r in loc:
    link[r['display']]=r['display']
    for z in r['pieces']:link[z['display']]=r['display']
 rendered=P('RENDERED/'+nm+'.md').read_text()
 src=P('OUTPUTS/'+nm+'.md').read_text()
 cost=read('COST/'+nm+'.json')
 issues=[];rows=[];skip=[];unparsed=[];srcrows=Counter()
 tags=defaultdict(list)
 def err(ln,kind,detail=''):issues.append(dict(line=ln,code=kind,detail=detail))
 if not src.strip():err(0,'empty')
 if cost['finish']!='stop':err(0,'truncated' if cost['finish']=='length' else 'abnormal_stop',str(cost['finish']))
 if len(cost['end_marker'])!=1:err(0,'think_marker_count',str(len(cost['end_marker'])))
 if cost['output_ids']!=cost['output']:err(0,'token_id_count')
 ids=read('RAW/'+nm+'.json')['choices'][0]['token_ids']
 # Exact adjacent repetitions at the end of either channel, no inference about meaning.
 end=cost['end_marker']
 for channel,arr in ([('thinking',ids[:end[0]]),('body',ids[end[0]+1:])] if len(end)==1 else [('all',ids)]):
    for a in [arr,arr[:-1]]:
        if len(a)<128:continue
        period=next((k for k in range(1,len(a)//4+1) if a[-1-k]==a[-1] and a[-2-k]==a[-2] and a[-k*max(4,(127+k)//k):]==a[-k:]*max(4,(127+k)//k)),0)
        if period:
            err(0,'repeated_tail',channel+' period='+str(period))
            break
 headers=0;prev=''
 for ln,line in enumerate(src.splitlines(),1):
    if not line.strip():continue
    cols=cells(line)
    if len(cols)==7 and ('Stage' in cols[0] or '阶段' in cols[0]) and '类型' in cols[1]:
        headers+=1;skip.append(ln)
        if headers>1:err(ln,'repeated_header')
        continue
    if len(cols)==7 and all(re.fullmatch(':?-+:?',q.replace(' ','')) for q in cols):skip.append(ln);continue
    sid=bare(cols[0])
    match=re.fullmatch(r'S(\d+)',sid)
    norm='S'+match[1].zfill(3) if match else sid
    if len(cols)!=7:
        err(ln,'unparsed',str(len(cols))+' fields')
        unparsed.append(dict(line=ln,raw=line,stage=norm if norm in slots else None))
        continue
    typ=bare(cols[1])
    row=dict(line=ln,raw=line,stage=norm,kind=typ,fields=cols,refs={})
    rows.append(row)
    if srcrows[line]:err(ln,'repeated_exact_row',str(srcrows[line]))
    else:srcrows[line]=ln
    if typ not in events+['无']:err(ln,'illegal_label',typ)
    if norm not in slots:err(ln,'invalid_stage',sid)
    else:
        if sid!=norm:err(ln,'stage_format',sid)
        if prev and prev>norm:err(ln,'stage_order',prev+' > '+norm)
        prev=norm
        tags[norm].append(typ)
    for k in (2,4,5):
        ref=refs(cols[k]);row['refs'][str(k)]=ref
        for a in ref:
            if a not in link:
                err(ln,'invalid_'+dict(C='need',D='doc',T='thought',S='stage_reference',Q='query',X='content',F='final')[a[0]],f'col{k+1} {a}')
            elif norm in slots and link[a] and link[a]>norm:
                err(ln,'future_reference',f'col{k+1} {a} → {link[a]}')
    if typ in events:
        ids=[a for a in row['refs']['4'] if a[0] in 'TXFQD']
        here=[a for a in ids if a[0] in 'TXFQ' and link.get(a)==norm]
        if not here and norm in slots and link.get('F')==norm and cols[4].startswith('最终回答'):
            err(ln,'unnumbered_final',cols[4])
            q=re.fullmatch(r'最终回答\s*["“](.+)["”]',cols[4])
            z=next(z for z in slots[norm]['pieces'] if z['display']=='F')
            if q and q[1] in rendered[z['begin']:z['end']]:
                row['exact_quote_location']='F'
            else:err(ln,'unresolved_responsibility',cols[4])
        elif norm not in slots or not here:
            err(ln,'unresolved_responsibility',cols[4])
        bad=[a for a in ids if link.get(a)!=norm]
        if bad:err(ln,'nonlocal_or_missing_position',','.join(bad))
 if not headers:err(0,'no_header')
 per={}
 for sid in slots:
    group=tags.get(sid,[])
    if not group:err(0,'missing_stage',sid)
    elif not any(t in events+['无'] for t in group):err(0,'only_illegal',sid)
    if '无' in group and len(group)>1:err(0,'conflicting_none',sid)
    per[sid]=dict(types=[t for t in events if t in group],raw=group,none=group==['无'] and not any(u['stage']==sid for u in unparsed),missing=not group)
 return dict(alias=nm,events=rows,unparsed=unparsed,ignored_table_lines=skip,stages=per,exceptions=issues)

