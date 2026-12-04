from collections import Counter
from statistics import mean, median
import hashlib
import json

from run_narr47 import INPUTS, PASSES, verify, planned_jobs
from request_narr47 import ROOT
import narr47 as n

INTRO = '链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式、记录规模、引用核对和开销，程序疑点不等于错误。'


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')


def show(value):
    if value is None:
        return '未记录'
    return f'{value:.2f}' if isinstance(value,float) else str(value)


def table(head, rows):
    def line(cells):
        return '| '+' | '.join(show(v) for v in cells)+' |'
    return [line(head),line(['---']*len(head)),*(line(row) for row in rows),'']


def required_sum(values):
    values=list(values)
    return sum(values) if values and all(v is not None for v in values) else None



def load_tokens(path):
    return {(r['call_id'],r['attempt']):r for r in read(path)}


def dict_rows(paths):
    return {p.relative_to(p.parents[1]).as_posix():read(p) for p in paths}


def point(r):
    return r['pass_id'],r['trajectory']


def subset(rows, pairs):
    return {k:r for k,r in rows.items() if point(r) in pairs}


def stats_for(rows,tokens,c, pairs):
    selected=subset(rows,pairs)
    result=summarize(selected,tokens)
    result['missing_rows']=sum(c['per_trajectory'][case][ps]['totals']['rows_missing'] for ps,case in pairs)
    result['calls_per_pass']={p:sum(r['pass_id']==p for r in selected.values()) for p in PASSES}
    return result


def details(rows,tokens):
    trace={}
    out=[]
    for r in rows.values():
        attempts=r['attempts']
        parts=[]
        for a in attempts:
            fields=tokens.get((r['call_id'],a['attempt']),{})
            parts.append(dict(attempt=a['attempt'],usage=a['usage'],reasoning_tokens=fields.get('reasoning_tokens'),
                              reasoning_tokens_source=fields.get('reasoning_tokens_source'),
                              json_text_tokens=fields.get('json_text_tokens'),json_text_tokens_source=fields.get('json_text_tokens_source'),
                              finish_reason=a['finish_reason'], elapsed=a['elapsed'],reasons=a['reasons'],
                              repaired=a['repaired']))
        a=parts[-1]
        out.append(dict(call_id=r['call_id'],trajectory=r['trajectory'],pass_id=r['pass_id'],rows=r['rows'],
                        input_tokens=r['input_tokens'],max_tokens=r['max_tokens'],elapsed=r['elapsed'],
                        reasoning_tokens=a['reasoning_tokens'],final_json_tokens=a['json_text_tokens'],
                        total_output_tokens=required_sum(x['usage'].get('completion_tokens') for x in parts if x['finish_reason'] is not None),
                        valid=r['valid'],attempts=parts))
        trace.setdefault(point(r),[]).append(r)
    return out, {f'{p}/{case}':summarize({r['call_id']:r for r in group},tokens) for (p,case),group in trace.items()}




VERSIONS=('v45','v46','v47')
FIELDS=('uses','located_source','candidates','not_found','candidate_links')
QFIELDS=('understanding_without_quote','plan_quotes_not_found','evidence_quotes_not_found',
         'understanding_quotes_not_found','evidence_quotes_near_only','understanding_quotes_near_only')


def record_counts(parsed):
    stages=parsed['steps']
    ev=[e for s in stages for e in n.N.items(s,'evidence')]
    judgments=[j for s in stages for j in n.N.items(s,'understanding')]
    filled={row['call'] for row in stages if n.N.items(row,'evidence')}
    return dict(evidence=len(ev),cognition=len(judgments),needs_empty=sum(not n.strs(e.get('needs')) for e in ev),
                present_evidence_empty_rows=sum(not n.N.items(row,'evidence') for row in stages),
                rows_with_evidence=len(filled))


def normalize_for_quotes(parsed):
    # A v4.5 singular quote is one stored excerpt. Give rows without a J id an audit-only id.
    converted=[]
    for s in parsed['steps']:
        row=dict(s)
        row['plan_quote']=n.strs(s.get('plan_quote'))
        row['targets']=[dict(t,needs=n.strs(t.get('needs',t.get('need')))) for t in n.N.items(s,'targets')]
        row['evidence']=[dict(e,quotes=n.strs(e.get('quotes',e.get('quote')))) for e in n.N.items(s,'evidence')]
        row['understanding']=[dict(u,id=u.get('id',f"J{s['call']}.{i}"),quotes=n.strs(u.get('quotes',u.get('quote'))))
                              for i,u in enumerate(n.N.items(s,'understanding'),1)]
        converted.append(row)
    return {'steps':converted}


def association_entries(parsed):
    return [link for row in parsed['steps'] for u in n.N.items(row,'understanding') for link in u.get('uses') or []]


def assoc_counts(parsed):
    entries=association_entries(parsed)
    assert all(isinstance(x,dict) and x['status'] in FIELDS[1:4] for x in entries)
    statuses=Counter(x['status'] for x in entries)
    return dict(uses=len(entries),located_source=statuses['located_source'],candidates=statuses['candidates'],
                not_found=statuses['not_found'],candidate_links=sum(len(x.get('candidates',[])) for x in entries))


def association_core(parsed):
    rows=[]
    for row in parsed['steps']:
        judgments=[]
        for u in row['understanding']:
            uses=[{key:v for key,v in x.items() if key not in {'located','candidates','status'}} for x in u.get('uses') or []]
            judgments.append(dict(u,uses=uses))
        rows.append(dict(row,understanding=judgments))
    return {'steps':rows}


def combine_counts(records, keys):
    return {k:sum(row[k] for row in records) for k in keys}


def baselines(sealed, jobs):
    from hashlib import sha256
    roots={'v45':ROOT.parent/'chain-local-narr45-20261204','v46':ROOT.parent/'chain-local-narr46-20261204','v47':ROOT}
    checks={v:read(p/'OUT'/f'NARR{v[1:]}_CHECKS.json') for v,p in roots.items() if v!='v47'}
    all_rows={v:{} for v in ('v45','v46')}
    keyed={}
    for spec in jobs:
        key=f"{spec['pass']}/{spec['job_id']}.json"
        for v in ('v45','v46'):
            payload=read(roots[v]/f'RAW{v[1:]}'/key)
            assert payload['tid']==spec['tid'] and payload['rows']==spec['rows'] and payload['config']==sealed['selection']
            all_rows[v][key]=payload
        keyed.setdefault((spec['pass'],spec['tid']),[]).append(spec)
    reread={}
    grouped={}
    for (ps,tid), windows in sorted(keyed.items()):
        paired={v:read(roots[v]/'OUT/NORMALISED'/ps/f'{tid}.json') for v in ('v45','v46')}
        traj=n.load_traj(INPUTS,tid)
        needs=n.N.load_needs(ROOT/'NEEDS_REF'/f'{tid}.json')
        previous=assoc_counts(paired['v46'])
        recorded=checks['v46']['per_trajectory'][tid][ps]['association']
        assert {k:previous[k] for k in FIELDS[:-1]}==recorded
        raw={j['job_id']:all_rows['v46'][f"{ps}/{j['job_id']}.json"]['parsed'] for j in windows}
        remerged,_=n.merge_trajectory(traj,windows,raw)
        assert remerged==association_core(paired['v46']),f'Non-association fields differ for {ps}/{tid}'
        fresh=n.associate(traj,remerged)
        new=assoc_counts(remerged)
        assert {k:new[k] for k in FIELDS[:-1]}==fresh and previous['uses']==new['uses']
        delta=Counter(f"{o['status']}→{a['status']}" for o,a in zip(association_entries(paired['v46']),association_entries(remerged)))
        reread[f'{ps}/{tid}']=dict(v46_original=previous,v46_with_v47_program=new,transitions=dict(delta))
        grouped[(ps,tid)]={v:dict(record_counts(paired[v]),quote=n.quote_report(n.check(traj,needs,normalize_for_quotes(paired[v]))['totals']))
                            for v in ('v45','v46')}
        for v in ('v45','v46'):
            record=checks[v]['per_trajectory'][tid][ps]
            assert grouped[(ps,tid)][v]['evidence']==record['n_evidence']
            assert grouped[(ps,tid)][v]['cognition']==record['n_cognition']
    return roots,checks,all_rows,reread,grouped


def report_data():
    sealed=verify()
    jobs=planned_jobs(sealed)
    done=read(ROOT/'RUN_DONE.json')
    gpu=read(ROOT/'GPU_IDLE_AFTER_NARR47.json')
    assert done['render_exit']==0 and done['formal_calls']==22
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']
    roots,checks,rows,reassociation,records=baselines(sealed,jobs)
    rows['v47']=dict_rows(sorted((ROOT/'RAW47').glob('*/*.json')))
    assert set(rows['v47'])==set(rows['v46'])==set(rows['v45'])
    for j in jobs:
        r=rows['v47'][f"{j['pass']}/{j['job_id']}.json"]
        assert r['rows']==j['rows'] and r['cache_salt']==j['salt']
        assert r['input_tokens']+r['max_tokens']==98304
    checks['v47']=read(ROOT/'OUT/NARR47_CHECKS.json')
    tokens={v:load_tokens(roots[v]/'REASONING_TOKENS.json') for v in VERSIONS}
    pairs=set(records)
    assert len(pairs)==6
    current_calls,_=details(rows['v47'],tokens['v47'])
    compare={v:stats_for(rows[v],tokens[v],checks[v],pairs) for v in VERSIONS}
    compare['v47']['wall_seconds']=done['formal_wall_seconds']
    per={}
    diff={}
    aggregate={'v46_original':combine_counts([r['v46_original'] for r in reassociation.values()],FIELDS),
               'v46_with_v47_program':combine_counts([r['v46_with_v47_program'] for r in reassociation.values()],FIELDS)}
    for ps,tid in sorted(pairs):
        by=records[(ps,tid)]
        current=read(ROOT/'OUT/NORMALISED'/ps/f'{tid}.json')
        c=checks['v47']['per_trajectory'][tid][ps]
        by['v47']=dict(record_counts(current),quote=n.quote_report(c['totals']))
        for v in VERSIONS:
            trace={key:r for key,r in rows[v].items() if point(r)==(ps,tid)}
            by[v].update(summarize(trace,tokens[v]))
        assoc=assoc_counts(current)
        assert {k:assoc[k] for k in FIELDS[:-1]}==c['association']
        per.setdefault(tid,{})[ps]=dict(by,association=assoc,checks=len(c['problems']),merge_notes=len(c['merge_problems']))
    aggregate['v47']=combine_counts([x['association'] for d in per.values() for x in d.values()],FIELDS)
    metrics=('evidence','cognition','input_tokens','reasoning_tokens','all_output_tokens','wall_seconds')
    for tid,ps in per.items():
        a,b=(ps[p]['v47'] for p in PASSES)
        diff[tid]={k:b[k]-a[k] if a[k] is not None and b[k] is not None else None for k in metrics}
    return dict(
        frozen=sealed,run=done,gpu=gpu,server_metrics=read(ROOT/'SERVER_METRICS.json')['summary'],
        compare=compare,per_call=current_calls,per_trajectory=per,pass_differences=diff,
        quotes=checks['v47']['per_pass_quote_report'],checks=checks['v47']['per_pass_totals'],merge=checks['v47']['per_pass_merge'],
        reassociation_v46=reassociation,association_totals=aggregate,association_semantics=n.ASSOC_SEMANTICS)


def main():
    x=report_data()
    write(ROOT/'REPORT_NARR47.json',x)
    write(ROOT/'REASSOCIATION_V46.json',dict(per_trajectory_pass=x['reassociation_v46'],totals=x['association_totals']))
    s=x['compare']['v47']
    md=[INTRO,'','# Narr v4.7 三条双遍效率报告','',
        '冻结文件、三条输入及离线测试均通过。沿用 v4.6 的六行窗口。每遍 11 个窗口。','',
        '## 冻结记录','','```json',json.dumps(x['frozen'],ensure_ascii=False,indent=2),'```','',
        '## 三版同窗口对照','',
        '基线墙钟取对应 22 个窗口的首发到末收跨度，包含旧试验与其他窗口共享队列的影响。当前墙钟从本轮正式派发起算。思考和正文取服务字段或同一模型分词器分开计数，总输出含重试。','']
    metrics=('calls','input_tokens','reasoning_tokens','final_json_text_tokens','all_output_tokens','wall_seconds',
             'mean_trace_seconds','median_trace_seconds','first_valid','repaired_attempts','retries','truncations','missing_rows')
    md+=table(['指标',*VERSIONS],[(m,*[x['compare'][v][m] for v in VERSIONS]) for m in metrics])
    md+=table(['版本','思考占输出','思考 token 最小','中位','最大','最终失败窗口'],
        [(v,c['reasoning_tokens']/c['all_output_tokens'] if c['all_output_tokens'] else None,*c['thinking_distribution'].values(),len(c['failures']))
         for v,c in x['compare'].items()])
    md+=table(['重试原因','次数'],list(s['retry_reasons'].items()) or [('无',0)])
    md+=table(['失败窗口','涉及行','原因'],[(q['call_id'],q['rows'],s['failures'][q['call_id']]) for q in x['per_call'] if not q['valid']] or [('无','—','—')])
    md+=['## 记录规模与引用回查','',
         'v4.5 和 v4.6 的引用从各自的 NORMALISED 回查，v4.5 的单字段引用按一段原文计。同一口径统计已出现行内的空 evidence 和空 needs。','']
    items=[(t,p,z) for t,by in x['per_trajectory'].items() for p,z in by.items()]
    md+=table(['版本','证据数','认知数','空 needs 证据','空 evidence 行',*QFIELDS],[
       (v,*[sum(z[v][k] for _,_,z in items) for k in ('evidence','cognition','needs_empty','present_evidence_empty_rows')],
        *[sum(z[v]['quote'][k] for _,_,z in items) for k in QFIELDS]) for v in VERSIONS])
    md+=table(['轨迹','遍','版本','调用','证据','认知','空 needs','空 evidence 行','输入','思考','末次有效正文','总输出','轨迹秒',*QFIELDS],[
       (t,p,v,z[v]['calls'],z[v]['evidence'],z[v]['cognition'],z[v]['needs_empty'],z[v]['present_evidence_empty_rows'],
        z[v]['input_tokens'],z[v]['reasoning_tokens'],z[v]['final_json_text_tokens'],z[v]['all_output_tokens'],z[v]['wall_seconds'],
        *[z[v]['quote'][k] for k in QFIELDS]) for t,p,z in items for v in VERSIONS])
    md+=['## 两遍差异，第二遍减第一遍','']
    md+=table(['轨迹','证据差','认知差','输入差','思考差','总输出差','秒差'],
       [(t,*r.values()) for t,r in x['pass_differences'].items()])
    md+=['## 关联对照','',
         '对每个 v4.6 窗口只读现存 RAW46，在内存重建并核对关联以外的字段一致，再运行 v4.7 associate()。候选链接按每条采用条目携带的候选数组计数。','']
    md+=table(['口径',*FIELDS],[(v,*[r[k] for k in FIELDS]) for v,r in x['association_totals'].items()])
    md+=table(['轨迹','遍','口径',*FIELDS,'核对疑点','合并疑点'],[
       (t,p,v,*[r[k] for k in FIELDS],z['checks'] if v=='v47' else '—',z['merge_notes'] if v=='v47' else '—')
       for t,p,z in items for v,r in [*[(i,j) for i,j in x['reassociation_v46'][f'{p}/{t}'].items() if i!='transitions'],('v47',z['association'])]])
    md+=table(['遍',*FIELDS],[(p,*[sum(z['association'][k] for t,ps,z in items if ps==p) for k in FIELDS]) for p in PASSES])
    md+=['这些是程序回查状态，文档定位不等于语义支持核验。','','## 引用与程序核对原表','','```json',
         json.dumps(dict(per_pass_quote_report=x['quotes'],per_pass_totals=x['checks'],per_pass_merge=x['merge']),ensure_ascii=False,indent=2),'```','',
         '## 逐调用开销','']
    md+=table(['调用','输入','末次思考','末次正文','含重试输出','秒'],[
        (r['call_id'],r['input_tokens'],r['reasoning_tokens'],r['final_json_tokens'],r['total_output_tokens'],r['elapsed'])
        for r in x['per_call']])
    t=x['server_metrics']
    md+=table(['MTP 接受率','双副本 KV 峰值','双副本 KV 均值'],[(t['mtp_acceptance_rate'],t['peak_kv_fraction'],t['mean_kv_fraction'])])
    md+=['## 停服','','四卡空闲读数 '+ ' / '.join(map(str,x['gpu']['after_mib'].values()))+' MiB，和加载前一致。原四卡作业保留。','']
    (ROOT/'REPORT_NARR47.md').write_text('\n'.join(md),encoding='utf-8')
    print(json.dumps(dict(compare=x['compare'],association=x['association_totals'],quote=x['quotes']),ensure_ascii=False))


if __name__=='__main__':
    main()
