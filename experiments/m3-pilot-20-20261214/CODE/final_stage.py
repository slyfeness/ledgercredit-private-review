"""Segment headings and retain exact slices. Pass only table material to Pilot-10."""
import re
from collections import Counter
from split import convert,HEADER,EVENTS,STATES,render
def plain(s):
    return s.strip().strip('#* \t').replace('**','').strip()
def title(s):
    a=plain(s)
    heading=s.lstrip().startswith(('#','**'))
    if not heading and ('|' in s or len(a)>42):return None
    t=re.match(r'^(?:第\s*)?(?:Stage\s*(?:编号)?\s*[:：]?\s*S?|S|第\s*)(\d+)(?:\s*(?:阶段|步|个\s*Stage))?(?=$|[\s.。:：、（(\-–—])',a,re.I)
    if t and (heading or t.end()==len(a) or re.match(r'^(Stage|第)',a,re.I)):return int(t[1])
    if re.match(r'^(?:(?:第?\s*(?:6|六)\s*[节部分.、:： ]*)?)(?:终局|最终核验|遗漏机会核验|终止核验|终末核验|结局核验|最终遗漏)',a) and (heading or len(a)<24):return 'end'
    return None
labels=['当前信息需求','相关历史经历','实际行动分析','客观信息获取分析','实际认知与利用分析','信用事件与状态变化']
def field(line):
    a=plain(line)
    m=re.match(r'^([①②③④⑤⑥])',a)
    if m:return '①②③④⑤⑥'.index(m[1])+1,m.end()
    m=re.match(r'^(?:[（(]?[1-6一二三四五六][）).、:：\s]+\s*)?('+'|'.join(labels)+')',a)
    if m:return labels.index(m[1])+1,m.end()
def extract(body,log):
    src=body.splitlines(keepends=True)
    starts=[(i,t) for i,line in enumerate(src) if (t:=title(line)) is not None]
    def depth(i):
        h=re.match(r'^\s*(#+)',src[i])
        return len(h[1]) if h else 0
    roots=[]
    for i,t in starts:
        if t=='end' and roots and roots[-1][1]=='end' and (depth(i)>depth(roots[-1][0]) or re.match(r'^终局事件',plain(src[i]))):
            continue
        roots.append((i,t))
    starts=roots
    sections=[];owner={};alerts=[]
    for j,(i,t) in enumerate(starts):
        end=starts[j+1][0] if j+1<len(starts) else len(src)
        for z in range(i,end):owner[z+1]=j
        obj=dict(stage=t,first_line=i+1,last_line=end,raw=''.join(src[i:end]),fields=[],table_lines=[])
        sections.append(obj)
        if t=='end':
            obj['nonempty']=bool(''.join(src[i+1:end]).strip())
            continue
        heads=[(z,f[0],f[1]) for z in range(i+1,end) if (f:=field(src[z]))]
        for l,(z,n,p) in enumerate(heads):
            last=heads[l+1][0] if l+1<len(heads) else end
            value=plain(src[z])[p:].strip('：: *')
            if value.startswith(labels[n-1]):value=value[len(labels[n-1]):].strip('：: *')
            nonempty=bool(value or ''.join(src[z+1:last]).strip())
            obj['fields'].append(dict(index=n,line=z+1,last_line=last,nonempty=nonempty))
        indices=[f['index'] for f in obj['fields'] if f['nonempty']]
        obj['missing_analysis']=[x for x in range(1,6) if x not in indices]
        obj['duplicate_fields']=[x for x,c in Counter(f['index'] for f in obj['fields']).items() if c>1]
        obj['sixth']=6 in indices
        if obj['missing_analysis'] or obj['duplicate_fields'] or not obj['sixth']:
            alerts.append(dict(stage=t,line=i+1,code='field_check',missing=obj['missing_analysis'],duplicates=obj['duplicate_fields'],sixth=obj['sixth']))
    merged=[];origin=[];headers=[];empty=[];aux=[];aux_width=0
    for i,line in enumerate(src,1):
        s=line.strip()
        j=owner.get(i)
        if not s:continue
        if '|' not in s:
            aux_width=0
            if re.match(r'^(?:P-ret|P-use|E|W|O|STATE)(?:\s+|[：:])',s):
                alerts.append(dict(code='possible_non_table_record',line=i))
            continue
        cells=[x.strip() for x in re.split(r'(?<!\\)\|',s.removeprefix('|').removesuffix('|'))]
        # Auxiliary opportunity tables may be keyed by source instead of ID.
        opportunity_id=re.fullmatch(r'(?:待定|待核验)?机会\s*ID',cells[0],re.I)
        opportunity_source=(re.fullmatch(r'(?:待定|待核验)?机会\s*来源',cells[0])
            and any(re.search(r'后续处理|核验结果|是否成立\s*O',v) for v in cells[1:]))
        if (opportunity_id or opportunity_source) and '真实发生位置' not in cells:
            aux_width=len(cells)
        if aux_width and len(cells)==aux_width and cells[0] not in STATES|EVENTS|{'记录类型'}:
            aux.append(dict(line=i,raw=line.rstrip('\r\n')));continue
        aux_width=0
        if cells[0]=='记录类型':
            headers.append(i)
            if cells!=HEADER:alerts.append(dict(code='header_mismatch',line=i))
            if not merged:merged.append(line.rstrip('\r\n'));origin.append(i)
            continue
        if all(re.fullmatch(r':?-+:?',x) for x in cells):
            if len(cells)!=9:alerts.append(dict(code='separator_width',line=i))
            continue
        if cells[0] in ('无','无。') and all(x in ('','-','—','无') for x in cells[1:6]):
            empty.append(i);continue
        if j is None:alerts.append(dict(code='outside_section',line=i))
        else:sections[j]['table_lines'].append(i)
        merged.append(line.rstrip('\r\n'));origin.append(i)
    combined='\n'.join(merged)
    text,mapped,conv=convert(combined,log)
    for r in conv['rows']:
        r['original_line']=origin[r['line']-1]
        assert src[r['original_line']-1].rstrip('\r\n')==r['raw']
    for a in conv['issues']:
        if a.get('line'):a['original_line']=origin[a['line']-1]
    for row in conv['history']:row['original_line']=origin[row['line']-1]
    for section in ('events','states'):
        for r in mapped[section]:r['original_line']=origin[r['source_line']-1]
    bad=[r['original_line'] for r in conv['rows'] if r['original_line'] not in headers and ('location' not in r or r['cells'][0] not in STATES|EVENTS)]
    order=[t for _,t in starts if t!='end']
    seen=Counter(order)
    expected=list(range(1,log['steps']+1))
    ends=[s for s in sections if s['stage']=='end']
    summary=dict(expected=len(expected),found=len(order),covered=len(set(order)&set(expected)),
        missing=sorted(set(expected)-set(order)),duplicate=[x for x,c in seen.items() if c>1],
        nonexistent=sorted(set(order)-set(expected)),ordered=order==expected,
        complete_five=sum(not s['missing_analysis'] for s in sections if s['stage']!='end'),
        sixth=sum(s.get('sixth',False) for s in sections),
        terminal_count=len(ends),terminal_last=bool(ends and sections[-1] is ends[-1]),
        terminal_body=bool(len(ends)==1 and ends[0]['nonempty']),unparsed=bad,
        possible_non_table=[r['line'] for r in alerts if r['code']=='possible_non_table_record'],
        alerts=alerts,headers=headers,explicit_empty_rows=empty,opportunity_table=aux,
        empty_with_explanation=[i for i in empty if re.search(r'[\u4e00-\u9fff]',src[i-1].replace('无',''))])
    analysis=dict(summary=summary,sections=sections,preamble=''.join(src[:starts[0][0]]) if starts else body)
    assert analysis['preamble']+''.join(z['raw'] for z in sections)==body
    conv.update(merged=combined,source_lines=origin,analysis_check=summary)
    return analysis,text,mapped,conv
