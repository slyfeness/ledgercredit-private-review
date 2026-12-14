from parse_simple import *
def display(k,sets):
    parts=['# '+k+' · 按真实发生位置并排','','各组均展示原始表行，包括 A0 的 O。空白表示没有定位到该单元的记录。横向滚动可看全文。','']
    units=list(logs[k]['rows'])
    if logs[k]['tail']:units.append(logs[k]['tail'])
    units.append(None)
    for unit in units:
        parts+=['## '+(unit or '无法唯一映射'),'','| P14-1 | P14-2 | '+hist[0]+' | P12-1 | A0 |','| --- | --- | --- | --- | --- |']
        columns=[]
        for g in (*groups,hist[0],'P12-1','A0'):
            a=sets[g]
            rows=[(e['original_line'],e['original_raw']) for e in a['events'] if e['location']['unit']==unit]
            if unit is None:rows+= [(e['line'],e['raw']) for e in a.get('invalid_labels',[])+a['unparsed']]
            def esc(s):
                import html
                return html.escape(s,quote=False).replace('|','&#124;').replace('*','&#42;').replace('_','&#95;').replace(chr(96),'&#96;')
            path=f'../../OUTPUTS/{g}/{k}.md' if g!='A0' else f'https://github.com/slyfeness/ledgercredit-private-review/blob/{COMMIT}/experiments/m3-pilot-11-20261213/OUTPUTS/{k}.md'
            if g=='P12-1':path=f'https://github.com/slyfeness/ledgercredit-private-review/blob/{src12}/experiments/m3-pilot-12-20261214/OUTPUTS/{g}/{k}.md'
            if g==hist[0]:path=f'https://github.com/slyfeness/ledgercredit-private-review/blob/{src13}/experiments/m3-pilot-13-20261214/OUTPUTS/{g}/{k}.md'
            columns.append('<br><br>'.join(f'[L{i}]({path}#L{i}) '+esc(r) for i,r in sorted(rows)))
        parts.extend([render(columns),''])
    write('OUT/SIDE_BY_SIDE/'+k+'.md','\n'.join(parts)+'\n')


ALL=(*groups,*hist,*prev,'A0')
u,v=groups
COMPS=[(u,v),(u,hist[0]),(u,prev[0]),(u,'A0'),(v,'A0'),hist,prev]
def old(k,g):
    raw=(orig12 if g in prev else orig13)(f'OUTPUTS/{g}/{k}.md')
    m,_=parse(raw.decode(),logs[k],k)
    if g in prev:assert m==json.loads(orig12(f'MAPPED_OUTPUTS/{g}/{k}.json'))
    return m
def assemble_all():
    data={}
    assert sha(P('parse_simple.py').read_bytes())==h12['CODE/parse_simple.py']==h13['CODE/parse_revised.py']
    for k in sorted(logs):
        a={g:get(k,g) for g in (*groups,'A0')}
        for g in (*prev,*hist):a[g]=old(k,g)
        data[k]=a
        display(k,a)
    ev={g:events(data,g) for g in ALL}
    jac={a+' vs '+b:compare(data,a,b) for a,b in COMPS}
    for g in [*hist,*prev,'A0']:
        assert ev[g]==r13['revised']['events'][g],g
    for a,b in [hist,prev]:
        pair=a+' vs '+b
        assert jac[pair]==r13['revised']['jaccard'][pair]
    return dict(events=ev,jaccard=jac,parser_commit=src12)
