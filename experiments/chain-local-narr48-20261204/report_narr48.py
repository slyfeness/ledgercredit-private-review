from collections import Counter
from statistics import mean, median
import hashlib
import json

from run_narr48 import BASELINE, PASSES, verify, planned_jobs
from request_narr48 import ROOT
import narr48 as n

INTRO = '链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式、记录规模、引用核对、回查统计和开销，程序疑点不等于错误。'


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
    return {p.relative_to(p.parents[2]).as_posix():read(p) for p in paths}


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





VARIANTS=('A_V47','A_V47_RAW','B','C')
STATUS=('located_source','candidates','not_found')
LOOKUP=('raw_candidates','raw_not_found','raw_no_terms')
EVIDENCE=('evidence','evidence_needs_empty','rows_with_empty_evidence','evidence_doc_count',
          'quotes','quote_exact','quote_near','quote_missing','evidence_on_old_doc','evidence_doc_not_returned_here')
FORMATS=('extra_fields','field_order_as_spec','evidence_items')
DROP=('uses','raw_hits','raw_hits_without_ledger_evidence','ledger_not_found_but_raw_found','located_source_but_raw_top_elsewhere')


def missing_rows(spec, response):
    observed=set()
    item=response.get('parsed')
    if isinstance(item,dict):
        for row in n.N.items(item,'rows'):
            k=row.get('call')
            if isinstance(k,str) and k.strip().isdigit():
                k=int(k.strip())
            if isinstance(k,int) and k in spec['rows']:
                observed.add(k)
    return sorted(set(spec['rows'])-observed)


def total(records, group=None):
    values=Counter()
    for r in records:
        for k,v in (r[group] if group else r).items():
            if isinstance(v,int) and not isinstance(v,bool):
                values[k]+=v
    return dict(values)


def report_data():
    sealed=verify()
    jobs=planned_jobs(sealed)
    done=read(ROOT/'RUN_DONE.json')
    gpu=read(ROOT/'GPU_IDLE_AFTER_NARR48.json')
    assert done['render_exit']==0 and done['formal_calls']==44
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']
    c=read(ROOT/'OUT/NARR48_CHECKS.json')
    assert set(c['variants'])==set(VARIANTS)
    raw=dict_rows(sorted((ROOT/'RAW48').glob('*/*/*.json')))
    expected={f"{j['config']}/{j['pass']}/{j['job_id']}.json":j for j in jobs}
    assert set(raw)==set(expected)
    missing={}
    for key,spec in expected.items():
        r=raw[key]
        assert r['config']==spec['config'] and r['rows']==spec['rows'] and r['cache_salt']==spec['salt']
        assert r['input_tokens']+r['max_tokens']==98304
        absent=missing_rows(spec,r)
        if absent:
            missing[r['call_id']]=absent

    a47=read(BASELINE/'REPORT_NARR47.json')
    stats={'A':a47['compare']['v47']}
    tokens=load_tokens(ROOT/'REASONING_TOKENS.json')
    by_trace={'A':{f"{ps}/{tid}":z['v47'] for tid,d in a47['per_trajectory'].items() for ps,z in d.items()}}
    calls={}
    pairs={(j['pass'],j['tid']) for j in jobs}
    assert len(pairs)==6
    for cfg in ('B','C'):
        selected={key:r for key,r in raw.items() if r['config']==cfg}
        assert len(selected)==22
        per_cfg=summarize(selected,tokens)
        per_cfg['missing_rows']=sum(len(lines) for key,lines in missing.items() if key.startswith(cfg+'/'))
        records=[c['per_variant'][cfg][tid][ps] for ps,tid in pairs]
        per_cfg['format']=total(records,'format')
        stats[cfg]=per_cfg
        calls[cfg], by_trace[cfg]=details(selected,tokens)
    aggregates={}
    for variant in VARIANTS:
        items=[c['per_variant'][variant][tid][ps] for ps,tid in sorted(pairs)]
        assert len(items)==6
        a=dict(evidence=total(items,'evidence_summary'),association=total(items,'association'))
        if variant!='A_V47':
            a['raw_lookup']=total(items,'raw_lookup')
        a['cognition']=sum(r['n_cognition'] for r in items)
        aggregates[variant]=a
    match_cols=all(c['per_variant'][v][t][p]['columns_124_identical_to_v47'] is True for v in VARIANTS for p,t in pairs)
    match_a=all(c['per_variant']['A_V47'][t][p]['identical_to_v47_out_ledger'] is True for p,t in pairs)
    diffs={}
    for cfg,variant in (('A','A_V47'),('B','B'),('C','C')):
        diffs[cfg]={}
        for tid in sorted({t for _,t in pairs}):
            a,b=(c['per_variant'][variant][tid][ps]['evidence_summary'] for ps in PASSES)
            x,y=(by_trace[cfg][f'{ps}/{tid}'] for ps in PASSES)
            diffs[cfg][tid]={'evidence':b['evidence']-a['evidence'],'evidence_docs':b['evidence_doc_count']-a['evidence_doc_count'],
                             **{k:y[k]-x[k] if x[k] is not None and y[k] is not None else None
                                for k in ('input_tokens','reasoning_tokens','all_output_tokens','wall_seconds')}}
    return dict(frozen=sealed,run=done,gpu=gpu,server_metrics=read(ROOT/'SERVER_METRICS.json')['summary'],
        statistics=stats,per_call=calls,per_trajectory=by_trace,missing_rows_by_call=missing,
        variants=c['per_variant'],variant_totals=aggregates,variant_pass_totals=c['per_variant_pass_totals'],
        consistency=dict(columns_124_all=match_cols,identical_a_ledger_all=match_a),
        pass_differences=diffs,semantics=c['semantics'])


def main():
    x=report_data()
    write(ROOT/'REPORT_NARR48.json',x)
    stats=x['statistics']
    agg=x['variant_totals']
    md=[INTRO,'','# Narr v4.8 B/C 独立证据提取效率报告','',
        f"第一、二、四列一致性 {x['consistency']['columns_124_all']}。A 原账本重算一致性 {x['consistency']['identical_a_ledger_all']}。",'',
        '冻结文件、三条输入、A 回执和离线测试均已核对。B/C 各 22 次，A 复用 v4.7 的 22 次历史调用。','',
        '## 冻结记录','','```json',json.dumps(x['frozen'],ensure_ascii=False,indent=2),'```','',
        '## A / B / C 开销与格式','',
        'A 每次产出四列，B 和 C 每次只产出第三列。此表不能用于判断完整 M2 的端到端成本。B/C 共用本轮队列，每组墙钟是最早发出至最后结束的跨度。','',
        '思考与正文分别取服务字段或同模型分词结果。总输出含重试，A 取 v4.7 报告。','']
    cfgs=('A','B','C')
    fields=('calls','input_tokens','reasoning_tokens','final_json_text_tokens','all_output_tokens','wall_seconds','mean_trace_seconds',
            'median_trace_seconds','first_valid','repaired_attempts','retries','truncations','missing_rows')
    md+=table(['指标',*cfgs],[(m,*[stats[k][m] for k in cfgs]) for m in fields])
    md+=table(['配置','思考占总输出','单次思考最小','中位','最大','最终失败','多出字段','字段顺序一致／证据条数'],[
        (k,s['reasoning_tokens']/s['all_output_tokens'] if s['all_output_tokens'] else None,*s['thinking_distribution'].values(),
         len(s['failures']),s.get('format',{}).get('extra_fields'),'—' if 'format' not in s else
         f"{s['format'].get('field_order_as_spec',0)} / {s['format'].get('evidence_items',0)}") for k,s in stats.items()])
    md+=table(['配置','重试原因','次数'],[(k,c,n) for k in ('B','C') for c,n in (stats[k]['retry_reasons'] or {'无':0}).items()])
    md+=table(['配置','最终失败窗口','涉及缺失行','原因'],[
       (cfg,k,x['missing_rows_by_call'].get(k,[]),r) for cfg in ('B','C') for k,r in stats[cfg]['failures'].items()] or [('B、C','无','—','—')])
    md+=table(['缺行窗口','行号'],list(x['missing_rows_by_call'].items()) or [('无','—')])
    md+=['## 四套账本的证据、引用、关联和回查','']
    md+=table(['版本',*EVIDENCE],[(v,*[agg[v]['evidence'].get(k,0) for k in EVIDENCE]) for v in VARIANTS])
    md+=table(['版本',*STATUS,*LOOKUP],[(v,*[agg[v]['association'].get(k,0) for k in STATUS],
                      *[agg[v].get('raw_lookup',{}).get(k) for k in LOOKUP]) for v in VARIANTS])
    md+=['原始材料回查是字符串检索，供回查使用。','','## 逐轨迹、逐遍计数','']
    md+=table(['版本','轨迹','遍',*EVIDENCE,*STATUS,*LOOKUP,'疑点按类型'],
        [(v,t,p,*[z['evidence_summary'].get(k,0) for k in EVIDENCE],*[z['association'].get(k,0) for k in STATUS],
          *[z.get('raw_lookup',{}).get(k) for k in LOOKUP],z['problems_by_kind'])
         for v,by in x['variants'].items() for t,phases in by.items() for p,z in phases.items()])
    md+=table(['版本','轨迹和遍次','输入','思考','末次有效正文','总输出','用时秒'],
       [(cfg,key,*[z[k] for k in ('input_tokens','reasoning_tokens','final_json_text_tokens','all_output_tokens','wall_seconds')])
         for cfg,by in x['per_trajectory'].items() for key,z in sorted(by.items())])
    md+=['## 两遍差异，第二遍减第一遍','']
    md+=table(['配置','轨迹','证据差','文档差','输入差','思考差','输出差','秒差'],
        [(cfg,t,*r.values()) for cfg,d in x['pass_differences'].items() for t,r in d.items()])
    md+=['## B/C 逐调用开销','']
    md+=table(['配置','调用','输入','末次思考','末次正文','含重试输出','秒'],[
        (cfg,r['call_id'],r['input_tokens'],r['reasoning_tokens'],r['final_json_tokens'],r['total_output_tokens'],r['elapsed'])
        for cfg,results in x['per_call'].items() for r in results])
    m=x['server_metrics']
    md+=table(['B/C 整体墙钟秒','MTP 接受率','双副本 KV 峰值','双副本 KV 均值'],
        [(x['run']['formal_wall_seconds'],m['mtp_acceptance_rate'],m['peak_kv_fraction'],m['mean_kv_fraction'])])
    md+=['## 停服','','四卡空闲读数 '+ ' / '.join(map(str,x['gpu']['after_mib'].values()))+' MiB，与启动前相同。原作业保留。','']
    (ROOT/'REPORT_NARR48.md').write_text('\n'.join(md),encoding='utf-8')
    print(json.dumps(dict(statistics=stats,variant_totals=agg,consistency=x['consistency']),ensure_ascii=False))


if __name__=='__main__':
    main()
