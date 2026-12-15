"""Table extraction only. Preserve row text and cell contents. No location mapping."""
import re
from collections import Counter
TYPES=('P-ret','P-use','E','O','W')
def split_line(line):
    s=line.strip()
    parts=re.split(r'(?<!\\)\|',s)
    if parts and parts[0]=='':parts.pop(0)
    if parts and parts[-1]=='':parts.pop()
    return parts
def parse(text,width):
    if width not in (6,9):raise ValueError(width)
    ret={k:[] for k in ['events','states','invalid','failed','placeholders','headers','separators','other_table']}
    ret['width']=width
    lines=text.splitlines()
    extra_width=None
    for no,line in enumerate(lines,1):
        s=line.strip()
        if not (s.startswith('|') or s.count('|')>=width-1 or re.match(r'^(?:P-ret|P-use|E|O|W|STATE)\s*\|',s)):
            extra_width=None
            continue
        cells=split_line(line)
        vals=[v.strip() for v in cells]
        item=dict(line=no,raw=line,cells=cells)
        if len(vals)>=4:item.update(label=vals[0],need_id=vals[1],position=vals[3])
        # Track non-event Markdown tables by header + separator. Never hide a known event label.
        if len(vals)!=extra_width:extra_width=None
        if 1<len(vals)<width and no<len(lines) and not any('标签' in v or '记录类型' in v or '需求ID' in v for v in vals):
            following=split_line(lines[no])
            if len(following)==len(vals) and all(re.fullmatch(r':?-+:?',v.strip()) for v in following) and vals[0] not in (*TYPES,'STATE'):
                extra_width=len(vals)
        if vals and all(re.fullmatch(r':?-+:?',x) for x in vals):
            bucket='separators'
        elif len(vals)>=4 and vals[0].strip('*') in ('标签','记录类型','事件类型','类型') and '位置' in vals[3]:
            bucket='headers'
        elif (width==9 and vals and vals[0]=='无') or all(v in ('','-','—','无') for v in vals):
            bucket='placeholders'
        elif len(vals)==extra_width and vals[0] not in (*TYPES,'STATE'):
            bucket='other_table'
        elif len(cells)!=width:
            bucket='failed'
        else:
            bucket=('events' if vals[0] in TYPES else 'states' if vals[0]=='STATE' and width==9 else 'invalid')
        ret[bucket].append(item)
    return ret

def eventkey(row):
    return (row['label'],row['need_id'],re.sub(r'\s+','',row['position']))

def scope(parsed,keys,groups):
    out={'trajectories':len(keys),'counts':{},'jaccard':{}}
    for g in groups:
        docs=[parsed[g,k] for k in keys]
        counts=Counter(e['label'] for d in docs for e in d['events'])
        out['counts'][g]={**{t:counts[t] for t in TYPES},'total':sum(counts.values()),
          **{f:sum(len(d[f]) for d in docs) for f in ('states','invalid','failed','placeholders','other_table')}}
    for a,b in (groups[:2],groups[2:]):
        data={}
        for k in keys:
            x,y=({eventkey(e) for e in parsed[g,k]['events']} for g in (a,b))
            data[k]=dict(n=len(x&y),d=len(x|y))
        n,d=[sum(row[z] for row in data.values()) for z in ('n','d')]
        out['jaccard'][a+' vs '+b]=dict(n=n,d=d,ratio=n/d if d else None,trajectories=data)
    return out
