"""Lossless six-cell reader; keep source, project fields and use the unchanged Pilot-11 resolver."""
from build import *
from mapping import locate,tables
from collections import defaultdict
TYPES=['P-ret','P-use','E','O','W']
OLDHEAD='标签 需求ID 候选或关系 具体行为 行为所在行及列 相关证据或历史行动位置 成立理由'.split()
HEADER='标签 信息需求ID 候选或关系 发生位置 具体行为 判定依据'.split()
def render(c):
    return '| '+' | '.join(c)+' |'
TITLES=['为什么准备这样搜','实际搜了什么 → 在追什么','搜索得到了什么','怎样理解这次返回']
# The visible header has a row index ("次") preceding the four content columns.
# Decode only coordinates, never use the event type or narrative to choose a unit.
import unicodedata
_CNUM = str.maketrans('一二三四五','12345')
_TITLE = {re.sub(r'\s+', '',s):i+1 for i,s in enumerate(TITLES)}
_SIMPLE = re.compile(r'(S\d+)(?:行)?[·,:\-]?(?:第?([1-5])列|列([1-5]))(?:\(([^()]*)\))?',re.I)
def _clean(s):
    return re.sub(r'[\s*_\x60]', '',unicodedata.normalize('NFKC',s))
def _main(s):
    # An explicitly introduced supporting reference is not a second event site.
    return re.sub(r'\((?:结合|(?:具体)?(?:日期|证据|材料|依据)?(?:参见|见))[^()]*S\d+[^()]*\)$','',s,flags=re.I)

def _physical(places):
    # Use the five-column convention only when the same answer uses both 4
    # and 5, and every numbered coordinate admits the index-inclusive reading.
    cols=set()
    for raw in places:
        s=_main(_clean(raw)).translate(_CNUM)
        if not re.search(r'(?i)(?:S|Stage)\d+',s):continue
        if re.search(r'(?i)(?:C|col)\d+|S\d+[:(]\d|S\d+-\d',s):return False
        m=_SIMPLE.fullmatch(s)
        if m:
            x=int(m[2] or m[3])
            if m[4] in _TITLE and _TITLE[m[4]]!=x-1:return False
            cols.add(x)
        elif re.fullmatch(r'S\d+(?:[-–—]S\d+)?第?[2-5][-–—/][2-5]列',s,re.I):
            continue
        else:return False
    return {4,5}<=cols and 1 not in cols

def map_position(place,log,physical=False):
    s=_main(_clean(place))
    rules=[]
    if s!=_clean(place):rules.append('supporting_reference')
    compact=s.translate(_CNUM)
    m=_SIMPLE.fullmatch(compact)
    if m:
        col=int(m[2] or m[3])
        if m[4] in _TITLE and col==_TITLE[m[4]]+1:
            s=m[1]+'第'+str(col-1)+'列'
            rules.append('explicit_header')
        elif physical and 2<=col<=5:
            s=m[1]+'第'+str(col-1)+'列'
            rules.append('index_included')
    elif physical:
        def shift(m):
            rules.append('index_included')
            return '第'+str(int(m[1])-1)+m[2]+str(int(m[3])-1)+'列'
        s=re.sub(r'第?([2-5])([-–—/])([2-5])列',shift,compact)
    end=re.fullmatch(r'(?:真实)?终局(?:位置)?(?:/|\()S(\d+)后\)?',s,re.I)
    if end and int(end[1])==log['steps']:
        s='终局';rules.append('terminal_after_last')
    def short(m):
        rules.append('compact')
        return m[1]+'第'+(m[2] or m[3])+'列'
    s=re.sub(r'(?<![a-zA-Z])((?:S|Stage)\d+)(?:\(([1-4])\)|:([1-4]))(?=$|[,，、;及和/](?![0-9]))',short,s,flags=re.I)
    # Keep every anchor of a stage range even if its suffix lists several columns.
    def stage_range(m):
        a,b=int(m[1]),int(m[2])
        if not (0<a<b<=log['steps']):return m[0]
        rules.append('stage_range')
        return ';'.join(f'S{i}'+m[3] for i in range(a,b+1))
    s=re.sub(r'S(\d+)[-~–—至到]S(\d+)(第?[1-4一二三四](?:列?[-–—/、]第?[1-4一二三四])*列)',stage_range,s,flags=re.I)
    def stage_list(m):
        rules.append('shared_columns')
        return ';'.join(row+m[2] for row in re.split('[、,]',m[1]))
    s=re.sub(r'(S\d+(?:[、,]S\d+)+)(第?[1-4一二三四](?:[/、]第?[1-4一二三四])+列)',stage_list,s,flags=re.I)
    if not rules:return _legacy(place,log)
    answer=_legacy(s,log)
    return dict(answer,raw=place,prior=locate(place,log),coordinate_read_as=s,position_rules=rules)


def _legacy(place,log):
    prior=locate(place,log)
    if prior['unit'] or 'stage_without_column' not in prior['issues']:return prior
    expanded=re.sub(r'(?i)\bS(\d+)\s*[（(]\s*第?\s*\1\s*行\s*[,，]\s*第?\s*([1-4一二三四])\s*列\s*[)）]',r'S\1第\2列',place)
    for i,t in enumerate(TITLES,1):
        if '→' in t:
            short=t.split('→')[0].strip()
            expanded=re.sub(r'((?:Stage|S)\s*\d+\s*(?:行)?[·.:：\-、，, ]*)'+re.escape(short)+r'列',lambda m:m[1]+'第'+str(i)+'列',expanded,flags=re.I)
    for i,t in enumerate(TITLES,1):
        expanded=re.sub(r'((?:Stage|S)\s*\d+\s*(?:行)?[·.:：\-、，, ]*)'+r'\s*'.join(map(re.escape,t.split())),lambda m:m[1]+'第'+str(i)+'列',expanded,flags=re.I)
    # Sx-3 is the compact row-column coordinate. Do not collapse Sx-Sy intervals.
    def coord(m):
        return m[1]+''.join('第'+x+'列' for x in re.findall('[1-4]',m[2]))
    expanded=re.sub(r'(?<![A-Za-z])((?:Stage|S)\s*\d+)\s*-\s*([1-4](?:\s*[/、]\s*[1-4])*)(?=\s*(?:$|[，,;；、/（(]|和|及))',coord,expanded,flags=re.I)
    if expanded==place:return prior
    resolved=locate(expanded,log)
    return dict(resolved,raw=place,coordinate_read_as=expanded,prior=prior)
def parse(text,log,k):
    dst=['## 信用事件表','',render(OLDHEAD),render(['---']*7)]
    original={};issues=[];unused=[];headers=[];unparsed=[];unknown=[];notes=[]
    for i,raw in enumerate(text.splitlines(),1):
        s=raw.strip()
        if not s:continue
        if '|' not in s:
            notes.append(dict(line=i,raw=raw))
            continue
        c=[z.strip() for z in re.split(r'(?<!\\)\|',s.removeprefix('|').removesuffix('|'))]
        if all(re.fullmatch(':?-+:?',z) for z in c):continue
        item=dict(line=i,raw=raw,cells=c)
        if c[0].strip('*')=='标签':
            headers.append(item)
            if c!=HEADER:issues.append(dict(line=i,code='header_mismatch'))
            continue
        if len(c)!=6:
            unparsed.append(dict(**item,section='events'))
            continue
        if c[0] not in TYPES:
            unknown.append(item)
            continue
        typ,need,candidate,place,act,why=c
        dst.append(render([typ,need,candidate,act,place,'',why]))
        original[len(dst)]=item
    compatible='\n'.join(dst)+'\n'
    m=tables(compatible,log)
    assert not m['unparsed'] and not m['outside'] and not m['states']
    assert len(m['events'])==len(original)
    physical=_physical(item['cells'][3] for item in original.values())
    for e in m['events']:
        v=original[e['line']]
        e.update(source_line=v['line'],original_line=v['line'],original_cells=v['cells'],original_raw=v['raw'])
        assert e['location']==locate(v['cells'][3],log)
        e['location']=map_position(v['cells'][3],log,physical)
        assert e['source_raw']=='' and [e['cells'][i] for i in [0,1,2,4,3,6]]==v['cells']
        for code in e['location']['issues']:issues.append(dict(line=v['line'],code=code))
    m.update(unparsed=unparsed,outside=notes,invalid_labels=unknown,source_headers=headers,issues=issues,key=k,
             output_sha256=sha(text.encode()),log_sha256=log['log_sha'],compatible_sha256=sha(compatible.encode()))
    return m,compatible
def write(path,body):
    path=P(path);path.parent.mkdir(exist_ok=True,parents=True)
    if isinstance(body,str):path.write_bytes(body.encode())
    else:dump(path,body)
def get(k,g):
    if g=='A0':
        m=ref(f'MAPPED_OUTPUTS/{k}.json')
        assert m['log_sha256']==logs[k]['log_sha']
        text=verified(f'OUTPUTS/{k}.md')
    else:
        text=P('OUTPUTS',g,k+'.md').read_bytes().decode()
        m,comp=parse(text,logs[k],k)
        write(f'OUT/COMPATIBLE/{g}/{k}.md',comp)
        write(f'MAPPED_OUTPUTS/{g}/{k}.json',m)
    assert sha(text.encode())==m['output_sha256']
    for e in m['events']:
        raw=text.splitlines()[e['original_line']-1]
        if g!='A0':assert e['original_raw']==raw
        e['original_raw']=raw
    return m
def side(k,sets):
    parts=['# '+k+' · 按真实发生位置并排','','各组均展示原始表行，包括 A0 的 O。空白表示没有定位到该单元的记录。横向滚动可看全文。','']
    units=list(logs[k]['rows'])
    if logs[k]['tail']:units.append(logs[k]['tail'])
    units.append(None)
    for unit in units:
        parts+=['## '+(unit or '无法唯一映射'),'','| S1 | S2 | A0 |','| --- | --- | --- |']
        columns=[]
        for g in ('S1','S2','A0'):
            a=sets[g]
            rows=[(e['original_line'],e['original_raw']) for e in a['events'] if e['location']['unit']==unit]
            if unit is None:rows+= [(e['line'],e['raw']) for e in a.get('invalid_labels',[])+a['unparsed']]
            def esc(s):
                import html
                return html.escape(s,quote=False).replace('|','&#124;').replace('*','&#42;').replace('_','&#95;').replace(chr(96),'&#96;')
            path=f'../../OUTPUTS/{g}/{k}.md' if g!='A0' else f'https://github.com/slyfeness/ledgercredit-private-review/blob/{COMMIT}/experiments/m3-pilot-11-20261213/OUTPUTS/{k}.md'
            columns.append('<br><br>'.join(f'[L{i}]({path}#L{i}) '+esc(r) for i,r in sorted(rows)))
        parts.extend([render(columns),''])
    write('OUT/SIDE_BY_SIDE/'+k+'.md','\n'.join(parts)+'\n')
def events(d,g):
    counts=Counter();extra=Counter();trouble=Counter();reps=[];issues=[]
    for k,a in d.items():
        v=a[g];seen=defaultdict(list)
        for row in v['events']:
            kind,need,obj=row['cells'][:3];counts[kind]+=1
            if not row['location']['unit']:
                trouble['unmapped']+=1
                issues.append(dict(key=k,problem='unmapped',line=row['original_line'],place=row['location']['raw'],reason=row['location']['issues']))
            if kind in TYPES[:2]:seen[kind,need,obj].append(row['original_line'])
        for (typ,need,obj),lst in seen.items():
            if len(lst)>1:
                reps.append(dict(trajectory=k,kind=typ,need=need,candidate=obj,lines=lst))
                extra[typ]+=len(lst)-1
        for f in ('invalid_labels','unparsed','outside'):
            trouble[f]+=len(v.get(f,[]))
            issues+=[dict(key=k,problem=f,line=e['line']) for e in v.get(f,[])]
    return dict(counts={t:counts[t] for t in TYPES},total=sum(counts.values()),repeated_keys=len(reps),extra=sum(extra.values()),extra_by_type=dict(extra),repeats=reps,unmapped=trouble['unmapped'],invalid=trouble['invalid_labels'],failed=trouble['unparsed'],outside=trouble['outside'],issues=issues)
def compare(d,a,b,omit_o=False,strict=False):
    kinds=[z for z in TYPES if not (z=='O' and (omit_o or 'A0' in (a,b)))]
    def ratio(n,t):return dict(n=n,d=t,p=n/t if t else None)
    by={}
    for key,v in d.items():
        def keys(g):
            def pos(e):
                loc=e['location']
                return (loc.get('prior',loc) if strict else loc)['unit']
            return {(e['cells'][0],e['cells'][1],pos(e)) for e in v[g]['events'] if pos(e) and e['cells'][0] in kinds}
        x,y=keys(a),keys(b)
        by[key]={}
        for t in ['overall',*kinds]:
            def num(z):return sum(t=='overall' or e[0]==t for e in z)
            by[key][t]=ratio(num(x&y),num(x|y))
    return dict(by_trajectory=by,**{t:ratio(sum(i[t]['n'] for i in by.values()),sum(i[t]['d'] for i in by.values())) for t in ['overall',*kinds]})
def pairs():
    d={}
    for k in sorted(logs):
        d[k]={g:get(k,g) for g in (*groups,'A0')}
        side(k,d[k])
    e={g:events(d,g) for g in (*groups,'A0')}
    headers=[s for s in verified('INPUTS/'+sorted(logs)[0]+'.md').splitlines() if s.startswith('| 次 |')]
    assert len(headers)==1 and [x.strip() for x in headers[0].strip('|').split('|')][1:]==TITLES
    assert all(headers[0] in verified('INPUTS/'+k+'.md').splitlines() for k in logs)
    assert e['A0']['total']==131 and e['A0']['counts']['O']==1
    coords={g:[dict(trajectory=k,line=item['original_line'],mapped=item['location']['unit']) for k in d for item in d[k][g]['events'] if 'prior' in item['location']] for g in groups}
    strict={a+"-"+b:compare(d,a,b,strict=True) for a,b in [("S1","S2"),("S1","A0"),("S2","A0")]}
    return dict(coordinate_aliases=coords,pilot11_literal=strict,events=e,jaccard={a+'-'+b:compare(d,a,b) for a,b in [('S1','S2'),('S1','A0'),('S2','A0')]},paired_without_o=compare(d,*groups,omit_o=True))
