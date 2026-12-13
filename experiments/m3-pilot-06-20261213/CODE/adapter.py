"""Syntax-only input adapter for the sealed converter. Never edits original rows."""
from convert import *
from convert import convert as project
from copy import deepcopy
def normalize(p,log):
    text=clean(p)
    m=re.fullmatch(r'(?i)(?:S|Stage)\s*(\d+)\s*[:.-]\s*([1-4])',text)
    if m:return f'S{m[1]}第{m[2]}列'
    m=re.fullmatch(r'(?i)S(\d+)[:.-]4\(实际归属(S\d+:1|F|Final|Partial)\)',text)
    if m:
        main='S'+m[1]+'第四列'
        target=normalize(m[2],log)
        if place(main,log)['unit'] and place(main,log)['unit']==place(target,log)['unit']:return main
    return p

def convert(parsed,log):
    declared={key(r['cells'][0]):clean(r['cells'][0]) for r in parsed['records'] if r['table']==1 and known(r['cells'][0])}
    x=deepcopy(parsed);x['records']=[]
    formatted=[]; originals={}
    for row in parsed['records']:
        n,t,c=row['line'],row['table'],row['cells']
        if t==1:
            x['records'].append(row)
            continue
        if not any(c):
            x['issues'].append(dict(kind='blank_table_row',table=t,line=n))
            continue
        col=3 if t==4 else 2
        originals[n]=c[col]
        y=deepcopy(row)
        y['cells'][col]=normalize(c[col],log)
        if c[col]!=y['cells'][col]:
            formatted.append(dict(line=n,table=t,field='location',raw=c[col],syntax=y['cells'][col]))
        if t==2 and key(c[0]) not in declared:
            parts=re.split(r'[/、,;和&+]',clean(c[0]))
            if len(parts)>1 and all(key(t) in declared for t in parts):
                parts=list(dict.fromkeys(declared[key(t)] for t in parts))
                formatted.append(dict(line=n,table=t,field='requirement_list',raw=c[0],syntax=parts))
                for req in parts:
                    sub=deepcopy(y)
                    sub['cells'][0]=req
                    x['records'].append(sub)
                continue
        x['records'].append(y)
    ev,st,mp,notes=project(x,log)
    maps={}
    for item in mp:
        item['location']['raw']=originals[item['line']]
        maps[item['line']]=item
    for item in ev+st:
        item['position']=originals[item['lines'][0]]
        for q in item.get('support',[]):q['position']=originals[q['line']]
    for step in notes['trace']:step['position']=originals[step['line']]
    notes['format_adapter']=formatted
    return ev,st,list(maps.values()),notes

from convert import compatible as render
def compatible(events,states):
    # Project one mapped coordinate per row. Preserve original strings in JSON.
    def one(row):
        out=deepcopy(row)
        src=out['position']
        p=clean(src)
        p=re.sub(r'(?i)^S(\d+)[:.-](\d)(?:\(实际归属(?:S\d+:1|F|Final|Partial)\))?$',r'S\1第\2列',p)
        p=re.sub(r'(?i)\b(S|stage)\s*(\d+)\s*[-.:/·,、_ ]*\s*(?:C(?:ol(?:umn)?)?\.?|列)\s*([1-4])\b',r'S\2第\3列',p)
        out['position']=p
        return out
    return render([one(e) for e in events],[one(s) for s in states])

