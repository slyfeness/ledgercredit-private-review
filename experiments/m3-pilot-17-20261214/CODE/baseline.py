from build import *
from final_stage import extract
from split import render,EVENTS
import html
TYPES=['P-ret','P-use','E','O','W']
launched_groups=groups
groups=launched_groups[:2]
ALL=(*groups,'A0')
COMPS=[groups,(groups[0],'A0'),(groups[1],'A0')]
def write(path,obj):
    path=P(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(obj,str):path.write_bytes(obj.encode())
    else:dump(path,obj)
def process(k,g):
    body=verified(f'OUTPUTS/{k}.md') if g=='A0' else P('OUTPUTS',g,k+'.md').read_bytes().decode()
    log=logs[k]
    analysis,text,m,conv=extract(body,log)
    m.update(key=k,output_sha256=sha(body.encode()),log_sha256=log['log_sha'],compatible_sha256=sha(text.encode()))
    if g=='A0':
        assert m==ref(f'MAPPED_OUTPUTS/{k}.json'),k
    else:
        write(f'MAPPED_OUTPUTS/{g}/{k}.json',m)
    lines=body.splitlines()
    summary=analysis['summary']
    bad=set(summary['unparsed'])
    invalid={i['original_line'] for i in conv['issues'] if i['code']=='invalid_type'}
    assert invalid<=bad
    rows=[(e['original_line'],lines[e['original_line']-1],e['location']['unit']) for e in m['events']]
    issues=[]
    for n in sorted(bad):
        rows.append((n,lines[n-1],None))
        issues.append(dict(key=k,line=n,problem='invalid' if n in invalid else 'failed',raw=lines[n-1]))
    for row in conv['rows']:
        loc=row.get('location')
        if not loc or row['cells'][0] not in EVENTS|{'STATE'}:continue
        if not loc['unit']:
            issues.append(dict(key=k,line=row['original_line'],problem='unmapped_state' if row['cells'][0]=='STATE' else 'unmapped',place=loc['raw'],raw=row['raw'],reason=loc['issues']))
    state_count=sum(x['original_cells'][0]=='STATE' for x in m['states'])
    assert state_count==sum(r.get('cells',[''])[0]=='STATE' and 'location' in r for r in conv['rows'])
    assert len(m['events'])==sum(r.get('cells',[''])[0] in EVENTS and 'location' in r for r in conv['rows'])
    return dict(events=m['events'],rows=rows,issues=issues,states=state_count,
                structure={n:summary[n] for n in ('expected','covered','missing','duplicate','nonexistent','possible_non_table','terminal_count','unparsed')})
def display(k,sets):
    parts=['# '+k+' · 按真实发生位置并排','','按原行展示信用事件，保留重复行。STATE 另计。空白表示该单元没有对应事件。','']
    units=list(logs[k]['rows'])
    if logs[k]['tail'] and logs[k]['tail'] not in units:units.append(logs[k]['tail'])
    for unit in [*units,None]:
        parts+=['## '+(unit or '未映射或未解析'),'',render(ALL),render(['---']*len(ALL))]
        cells=[]
        for g in ALL:
            rows=[(i,s) for i,s,u in sets[g]['rows'] if u==unit]
            def esc(s):
                return html.escape(s,quote=False).replace('|','&#124;').replace('*','&#42;').replace('_','&#95;').replace(chr(96),'&#96;')
            path=f'../../OUTPUTS/{g}/{k}.md' if g!='A0' else f'https://github.com/slyfeness/ledgercredit-private-review/blob/{COMMIT}/experiments/m3-pilot-11-20261213/OUTPUTS/{k}.md'
            cells.append('<br><br>'.join(f'[L{i}]({path}#L{i}) '+esc(s) for i,s in sorted(rows)))
        parts.extend([render(cells),''])
    write('OUT/SIDE_BY_SIDE/'+k+'.md','\n'.join(parts)+'\n')
def events(data,g):
    counts=Counter();issues=[];reps=[];structure={};states=0
    for k,lst in data.items():
        v=lst[g]
        seen={}
        for e in v['events']:
            t,n,c=e['cells'][:3]
            assert t in TYPES
            counts[t]+=1
            if t in TYPES[:2]:seen.setdefault((t,n,c),[]).append(e['original_line'])
        for (t,n,c),nums in seen.items():
            if len(nums)>1:reps.append(dict(key=k,kind=t,need=n,candidate=c,lines=nums))
        issues.extend(v['issues']);states+=v['states'];structure[k]=v['structure']
    trouble=Counter(x['problem'] for x in issues)
    return dict(counts={t:counts[t] for t in TYPES},total=sum(counts.values()),states=states,
        extra=sum(len(x['lines'])-1 for x in reps),repeats=reps,issues=issues,structure=structure,
        **{n:trouble[n] for n in ('unmapped','unmapped_state','failed','invalid')})
def compare(data,a,b):
    def keys(k,g):
        return {(e['cells'][0],e['cells'][1],e['location']['unit']) for e in data[k][g]['events'] if e['location']['unit']}
    def rate(n,d):return dict(n=n,d=d,p=n/d if d else None)
    by={}
    types=['overall',*TYPES]
    for k in data:
        x,y=keys(k,a),keys(k,b)
        by[k]={}
        for t in types:
            def num(z):return sum(t=='overall' or e[0]==t for e in z)
            by[k][t]=rate(num(x&y),num(x|y))
    return dict(by_trajectory=by,**{t:rate(sum(x[t]['n'] for x in by.values()),sum(x[t]['d'] for x in by.values())) for t in types})
def assemble_all():
    data={}
    for k in sorted(logs):
        data[k]={g:process(k,g) for g in ALL}
        display(k,data[k])
    return dict(events={g:events(data,g) for g in ALL},jaccard={a+' vs '+b:compare(data,a,b) for a,b in COMPS},parser_commit=COMMIT)
