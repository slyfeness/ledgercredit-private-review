"""Mechanical projection of the designated location field. No inference from event type."""
from pathlib import Path
import re,unicodedata,json
from service_backend_m2ind import read,write,digest

D='一二三四1234'
COL=re.compile(r'(?:第)?(['+D+r'](?:列?(?:、|,|/|及|和|与|\+|或)第?['+D+r'])*)列|列([1-4])')
POINT=re.compile(r'(?<![A-Za-z])(?:Stage|S|第(?=\d+(?:步|行|个Stage)))(\d+)(?:步|行|个Stage)?(?!\d)|(?:\bFinal\b|(?<![A-Za-z])F(?![A-Za-z0-9])|Final|正式交卷|正式提交|终局提交)|(?:Partial|末尾未完成|末尾纯生成|末尾未交卷生成)',re.I)
# Compact column aliases are valid only next to an explicit stage.
# A1/B2/D4 use matching letter and digit. C1..C4 is also the column prefix.
_ALIAS = r'(?:col[1-4]|c[1-4]|a1|b2|d4)'
_COORD = re.compile(
    r'(?<![A-Za-z])((?:Stage|S)\d+(?:步|行)?|第\d+(?:步|行|个Stage))'
    r'[-.:·–—]?(' + _ALIAS + r'(?:[-~–—至到、,/+及和与或]' + _ALIAS + r')*)'
    r'(?![A-Za-z0-9])', re.I)
def _expand_aliases(match):
    return match[1] + re.sub(_ALIAS,lambda col:'第'+col[0][-1]+'列',match[2],flags=re.I)

def locate(raw,log):
    s=re.sub(r'[\s*_\x60]','',unicodedata.normalize('NFKC',raw))
    # Normalize a single stage-column shorthand before expanding column ranges.
    # In S1-第三列 the first digit belongs to the stage, not to a column range.
    dash=re.fullmatch(r'(?:Stage|S)(\d+)[-–—](?:([1-4])|第?([一二三四1-4])列)',s,re.I)
    if dash:
        s='S'+dash[1]+'第'+(dash[2] or dash[3])+'列'
    # The stage prefix for a submission is only redundant at a verified final row.
    end=re.fullmatch(r'(?:Stage|S)(\d+)(正式交卷|正式提交|终局提交|Final)',s,re.I)
    if end and int(end[1])==log['steps'] and log['tail']=='Final':
        row=log['rows'].get('S'+str(log['steps']),{})
        if row.get('c4')=='Final':
            s=end[2]
    s=_COORD.sub(_expand_aliases,s)
    def expand_cols(m):
        left,right=(int(t.translate(str.maketrans('一二三四','1234'))) for t in m.groups())
        return '第'+'、'.join(str(i) for i in range(min(left,right),max(left,right)+1))+'列'
    s=re.sub(r'第?([一二三四1-4])列?[-~–—至到]第?([一二三四1-4])列',expand_cols,s)
    def expand_range(m):
        left,right=map(int,m.groups()[:2])
        if 0<left<=right<=log['steps']:
            return ';'.join('S'+str(i)+m[3] for i in range(left,right+1))
        return m[0]
    s=re.sub(r'S(\d+)[-~–—至到]S(\d+)(第?[一二三四1-4]列)',expand_range,s,flags=re.I)
    if '终局' in s and '终局提交' not in s:
        s=s.replace('终局','Final' if log['tail']=='Final' else 'Partial')
    # Repeated coordinates sharing an explicit column suffix.
    def split_list(m):
        return ';'.join(x+m[2] for x in re.split('[、,]',m[1]))
    s=re.sub(r'(S\d+(?:[、,]S\d+)+)(第?[一二三四1-4]列(?:[/、,]第?[一二三四1-4]列)*)',split_list,s,flags=re.I)
    marks=list(POINT.finditer(s))
    links=[];issues=[]
    def add(token,unit,why=None):
        links.append(dict(anchor=token,unit=unit))
        if why:issues.append(why)
    if not marks:issues.append('no_explicit_unit')
    for ix,pt in enumerate(marks):
        part=s[pt.end():marks[ix+1].start() if ix+1<len(marks) else None]
        if not pt[1]:
            z=log['tail']
            if re.match('Partial|末尾',pt[0],re.I):
                ok=z and z!='Final'
            else:ok=z=='Final'
            add(pt[0],z if ok else None,None if ok else 'terminal_not_present')
            continue
        name='S'+str(int(pt[1]))
        if name==log['tail'] and name not in log['rows']:
            add(name,name)
            continue
        if name not in log['rows']:
            add(name,None,'no_such_stage')
            continue
        cols=[int(x.translate(str.maketrans('一二三四','1234'))) for hit in COL.finditer(part) for x in re.findall('['+D+']',hit[0])]
        if not cols:
            if re.search(r'(?:实际|归属|生成|发生|认知单元)(?:于|在|为|是|:)?$',s[:pt.start()]) or (ix and re.search(r'[四4]列\($',s[:pt.start()]) and part.startswith(')')) or part.startswith(('生成单元','实际生成')):
                add(name,name)
            else:add(name,None,'stage_without_column')
        for col in cols:
            v=log['rows'][name]['c'+str(col)]
            add(name+'.c'+str(col),v,None if v else 'no_following_generation')
    units=sorted({v['unit'] for v in links if v['unit']})
    if len(units)>1:issues.append('multiple_units')
    return dict(raw=raw,anchors=links,candidates=units,issues=sorted(set(issues)),unit=units[0] if not issues and len(units)==1 else None)
def tables(body,log):
    out=dict(events=[],states=[],headers=[],unparsed=[],outside=[])
    section=None
    for j,line in enumerate(body.splitlines(),1):
        s=line.strip()
        if not s:continue
        if '|' not in s:
            if not s.startswith(('#','---')):out['outside'].append(dict(line=j,raw=line))
            continue
        cells=[t.strip() for t in re.split(r'(?<!\\)\|',s.removeprefix('|').removesuffix('|'))]
        if all(re.fullmatch(r':?-+:?',x) for x in cells):continue
        if '标签' in cells[0] or ('需求' in cells[0] and any('确认' in x for x in cells)):
            section='events' if '标签' in cells[0] else 'states'
            out['headers'].append(dict(line=j,section=section,cells=cells))
            continue
        if not section or len(cells)!=(7 if section=='events' else 6):
            out['unparsed'].append(dict(line=j,raw=line,section=section))
            continue
        item=dict(line=j,raw=line,cells=cells,location=locate(cells[4 if section=='events' else 2],log))
        if section=='events':item.update(source_raw=cells[5])
        out[section].append(item)
    return out
if __name__=='__main__':
    logs=read(Path('LOCATIONS.json'))
    for g in 'AB':
        for k,log in logs.items():
            path=Path('OUTPUTS',g,k+'.md')
            if not path.exists():continue
            obj=tables(path.read_text(),log)
            obj.update(arm=g,key=k,output_sha256=digest(path),log_sha256=log['log_sha'])
            dst=Path('MAPPED_OUTPUTS',g,k+'.json')
            dst.parent.mkdir(parents=True,exist_ok=True)
            write(dst,obj)
            print(g,k,len(obj['headers']),len(obj['unparsed']),len(obj['outside']),[x['location']['raw'][:75] for st in ('events','states') for x in obj[st] if x['location']['issues']])

