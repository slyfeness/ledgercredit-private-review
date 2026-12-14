from parse_simple import *
from statistics import median
def simple_costs():
    import tokenizers
    os.environ['TOKENIZERS_PARALLELISM']='false'
    tkpath=P(os.environ.get('LOCAL_QWEN_DIR',P.cwd().parents[2]/'models'/'Qwen3.8-27B'))/'tokenizer.json'
    tok=tokenizers.Tokenizer.from_file(str(tkpath))
    def count(t):return len(tok.encode(t,add_special_tokens=False).ids)
    audit=read('SIMPLE_AUDIT.json')
    a=read(SIMPLE/'METRICS/S1/COST.json')
    s1={x['key']:x for x in a['attempts']}
    src=read(SIMPLE/'METRICS/S1/TELEMETRY.json')
    def delta(k):return sum(y[k]-x[k] for x,y in zip(src['before'],src['after']))
    answer={};detail={}
    for g,items in audit['receipts'].items():
        stats=[]
        for k,v in items.items():
            p=SIMPLE/'RAW'/g/(k+'.json')
            assert sha(p.read_bytes())==v['raw']
            rec=read(p)
            o=rec['raw_response'];ch=o['choices'][0];m=ch['message']
            ids=ch['token_ids']
            body=m.get('content') or '';thought=m.get('reasoning') or m.get('reasoning_content') or ''
            assert sha(body.encode())==v['output'] and len(ids)==o['usage']['completion_tokens']
            assert rec['attempt']==1
            t=dict(input=o['usage']['prompt_tokens'],content=count(body),reasoning=count(thought),completion=len(ids),elapsed_s=rec['elapsed_s'],truncated=ch['finish_reason']=='length',empty=not body.strip(),marker_anomaly=bool(ids.count(248069)!=1 or re.search('</?think>',body)),context_limit=len(ids)>=rec['request']['max_tokens'])
            if g=='S1':assert all(s1[k][x]==y for x,y in t.items()),k
            stats.append(t);detail.setdefault(g,{})[k]=t
        z={key:sum(row[key] for row in stats) for key in stats[0] if key!='elapsed_s'}
        z.update(n=len(stats),median_s=median(row['elapsed_s'] for row in stats),mtp=True,resends=0,partial=g=='S2',wall=None,peak_kv=None,accept=None,preempt=None)
        if g=='S1':
            z.update(wall=a['judge_wall_s'],peak_kv=[max(f['rows'][i]['kv_cache_usage_perc'] for f in src['samples'] if 'rows' in f and f['t']<=a['end']) for i in range(2)],accept=delta('spec_decode_num_accepted_tokens_total')/delta('spec_decode_num_draft_tokens_total'),preempt=int(delta('num_preemptions_total')))
        else:z.update(timeout_seconds=read(SIMPLE/'TIMEOUT.json')['seconds'])
        answer[g]=z
    write('SIMPLE_COST.json',dict(tokenizer=sha(tkpath.read_bytes()),matched_S1=20,totals=answer,requests=detail))
    return answer
def old(k,g):
    p=SIMPLE/'OUTPUTS'/g/(k+'.md')
    text=p.read_bytes()
    assert sha(text)==read('SIMPLE_AUDIT.json')['receipts'][g][k]['output']
    result,_=parse(text.decode(),logs[k],k)
    return result
def display(k,sets):
    parts=['# '+k+' · 按真实发生位置并排','','各组均展示原始表行，包括 A0 的 O。空白表示没有定位到该单元的记录。横向滚动可看全文。','']
    units=list(logs[k]['rows'])
    if logs[k]['tail']:units.append(logs[k]['tail'])
    units.append(None)
    for unit in units:
        parts+=['## '+(unit or '无法唯一映射'),'','| P12-1 | P12-2 | S1 | A0 |','| --- | --- | --- | --- |']
        columns=[]
        for g in (*groups,'S1','A0'):
            a=sets[g]
            rows=[(e['original_line'],e['original_raw']) for e in a['events'] if e['location']['unit']==unit]
            if unit is None:rows+= [(e['line'],e['raw']) for e in a.get('invalid_labels',[])+a['unparsed']]
            def esc(s):
                import html
                return html.escape(s,quote=False).replace('|','&#124;').replace('*','&#42;').replace('_','&#95;').replace(chr(96),'&#96;')
            path=f'../../OUTPUTS/{g}/{k}.md' if g!='A0' else f'https://github.com/slyfeness/ledgercredit-private-review/blob/{COMMIT}/experiments/m3-pilot-11-20261213/OUTPUTS/{k}.md'
            if g=='S1':
                columns.append('<br><br>'.join(f'L{i} '+esc(r) for i,r in sorted(rows)))
                continue
            columns.append('<br><br>'.join(f'[L{i}]({path}#L{i}) '+esc(r) for i,r in sorted(rows)))
        parts.extend([render(columns),''])
    write('OUT/SIDE_BY_SIDE/'+k+'.md','\n'.join(parts)+'\n')

COMPS=[(*groups,),('P12-1','S1'),('P12-2','S2'),('P12-1','A0'),('P12-2','A0')]
ALL=(*groups,'S1','S2','A0')
def assemble_all():
    stored=read('SIMPLE_AUDIT.json')['receipts']
    all_rows={}
    for k in sorted(logs):
        q={g:get(k,g) for g in [*groups,'A0']}
        for g in ('S1','S2'):
            if k in stored[g]:q[g]=old(k,g)
        all_rows[k]=q
        display(k,q)
    def for_groups(*gs):
        return {k:q for k,q in all_rows.items() if all(g in q for g in gs)}
    e={g:dict(**events(for_groups(g),g),trajectories=len(for_groups(g))) for g in ALL}
    assert [e[g]['total'] for g in ['S1','S2','A0']]==[175,167,131]
    assert [e[g]['unmapped'] for g in ['S1','S2','A0']]==[19,33,0]
    def compare_on_intersection(a,b,**kwargs):
        picked=for_groups(a,b)
        return dict(**compare(picked,a,b,**kwargs),groups=[a,b],n=len(picked),excluded=sorted(set(logs)-set(picked)))
    return dict(events=e,jaccard={a+' vs '+b:compare_on_intersection(a,b) for a,b in COMPS},pilot11_literal={a+' vs '+b:compare_on_intersection(a,b,strict=True) for a,b in COMPS},
        coordinate_aliases={g:[dict(trajectory=k,line=x['original_line'],unit=x['location']['unit']) for k,v in for_groups(g).items() for x in v[g]['events'] if 'prior' in x['location']] for g in ALL})
if __name__=='__main__':
    print(simple_costs())
