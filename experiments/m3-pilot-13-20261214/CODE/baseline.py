from parse_simple import *
import parse_revised as revised
def display(k,sets):
    parts=['# '+k+' · 按真实发生位置并排','','各组均展示原始表行，包括 A0 的 O。空白表示没有定位到该单元的记录。横向滚动可看全文。','']
    units=list(logs[k]['rows'])
    if logs[k]['tail']:units.append(logs[k]['tail'])
    units.append(None)
    for unit in units:
        parts+=['## '+(unit or '无法唯一映射'),'','| T06-1 | T06-2 | T03-1 | T03-2 | P12-1 | A0 |','| --- | --- | --- | --- | --- | --- |']
        columns=[]
        for g in (*groups,'P12-1','A0'):
            a=sets[g]
            rows=[(e['original_line'],e['original_raw']) for e in a['events'] if e['location']['unit']==unit]
            if unit is None:rows+= [(e['line'],e['raw']) for e in a.get('invalid_labels',[])+a['unparsed']]
            def esc(s):
                import html
                return html.escape(s,quote=False).replace('|','&#124;').replace('*','&#42;').replace('_','&#95;').replace(chr(96),'&#96;')
            path=f'../../OUTPUTS/{g}/{k}.md' if g!='A0' else f'https://github.com/slyfeness/ledgercredit-private-review/blob/{COMMIT}/experiments/m3-pilot-11-20261213/OUTPUTS/{k}.md'
            if g=='P12-1':path=f'https://github.com/slyfeness/ledgercredit-private-review/blob/{src12}/experiments/m3-pilot-12-20261214/OUTPUTS/{g}/{k}.md'
            columns.append('<br><br>'.join(f'[L{i}]({path}#L{i}) '+esc(r) for i,r in sorted(rows)))
        parts.extend([render(columns),''])
    write('OUT/SIDE_BY_SIDE/'+k+'.md','\n'.join(parts)+'\n')


ALL=(*groups,*prev,'A0')
u,v,w,z=groups
COMPS=[(u,v),(w,z),(u,w),(u,prev[0]),(u,'A0'),(w,'A0'),prev]
def old(k,g):
    text=orig12(f'OUTPUTS/{g}/{k}.md').decode()
    m,_=parse(text,logs[k],k)
    assert m==json.loads(orig12(f'MAPPED_OUTPUTS/{g}/{k}.json'))
    return m
def measures(d):
    return dict(events={g:events(d,g) for g in ALL},jaccard={a+' vs '+b:compare(d,a,b) for a,b in COMPS})
def assemble_all():
    data={};supp={}
    assert sha(P('parse_simple.py').read_bytes())==h12['CODE/parse_simple.py']
    assert sha(P('parse_revised.py').read_bytes())=='7f4d843607c924232221346647accd21cd838ef660fd9cc15f7b0ce0602999cd'
    for k in sorted(logs):
        a={g:get(k,g) for g in (*groups,'A0')}
        for g in prev:a[g]=old(k,g)
        data[k]=a
        display(k,a)
        supp[k]={'A0':a['A0']}
        for g in (*groups,*prev):
            raw=orig12(f'OUTPUTS/{g}/{k}.md') if g in prev else P('OUTPUTS',g,k+'.md').read_bytes()
            m,_=revised.parse(raw.decode(),logs[k],k)
            assert m['output_sha256']==a[g]['output_sha256'] and m['compatible_sha256']==a[g]['compatible_sha256']
            supp[k][g]=m
    main=measures(data);more=measures(supp)
    for q,expected in [(main,[21,9]),(more,[10,3])]:
        assert [q['events'][g]['unmapped'] for g in prev]==expected
        assert [q['events'][g]['total'] for g in (*prev,'A0')]==[152,141,131]
    assert main['jaccard']['P12-1 vs P12-2']['overall']==json.loads(orig12('STATS.json'))['jaccard']['P12-1 vs P12-2']['overall']
    assert more['jaccard']['P12-1 vs P12-2']['overall']['n']==98 and more['jaccard']['P12-1 vs P12-2']['overall']['d']==182
    return dict(**main,revised=more,parser_commit=src12,supplement_commit='d80a764225f2d5e4ab53577c44db88cac2d0fef0')

