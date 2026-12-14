from parse_simple import *
def display(k,sets):
    parts=['# '+k+' · 按真实发生位置并排','','各组均展示原始表行，不修正或合并。空白表示没有定位到该单元的记录。横向滚动可看全文。','']
    units=list(logs[k]['rows'])
    if logs[k]['tail']:units.append(logs[k]['tail'])
    units.append(None)
    for unit in units:
        parts+=['## '+(unit or '无法唯一映射'),'','| P15-1 | P15-2 | P14-1 | P14-2 |','| --- | --- | --- | --- |']
        columns=[]
        for g in ALL:
            a=sets[g]
            rows=[(e['original_line'],e['original_raw']) for e in a['events'] if e['location']['unit']==unit]
            if unit is None:rows+= [(e['line'],e['raw']) for e in a.get('invalid_labels',[])+a['unparsed']]
            def esc(s):
                import html
                return html.escape(s,quote=False).replace('|','&#124;').replace('*','&#42;').replace('_','&#95;').replace(chr(96),'&#96;')
            path=f'../../OUTPUTS/{g}/{k}.md' if g in groups else f'https://github.com/slyfeness/ledgercredit-private-review/blob/{src14}/experiments/m3-pilot-14-20261214/OUTPUTS/{g}/{k}.md'
            columns.append('<br><br>'.join(f'[L{i}]({path}#L{i}) '+esc(r) for i,r in sorted(rows)))
        parts.extend([render(columns),''])
    write('OUT/SIDE_BY_SIDE/'+k+'.md','\n'.join(parts)+'\n')


ALL=(*groups,*prev)
COMPS=[groups,(groups[0],prev[0]),(groups[1],prev[1])]
def old(k,g):
    raw=orig14(f'OUTPUTS/{g}/{k}.md')
    m,_=parse(raw.decode(),logs[k],k)
    assert m==json.loads(orig14(f'MAPPED_OUTPUTS/{g}/{k}.json'))
    return m
def assemble_all():
    data={}
    assert sha(P('parse_simple.py').read_bytes())==h14['CODE/parse_simple.py']
    for k in sorted(logs):
        a={g:get(k,g) for g in groups}
        for g in prev:a[g]=old(k,g)
        data[k]=a
        display(k,a)
    ev={g:events(data,g) for g in ALL}
    jac={a+' vs '+b:compare(data,a,b) for a,b in COMPS}
    for g in prev:
        assert ev[g]==r14['events'][g],g
    assert compare(data,*prev)==r14['jaccard']['P14-1 vs P14-2']
    return dict(events=ev,jaccard=jac,parser_commit=src14)
