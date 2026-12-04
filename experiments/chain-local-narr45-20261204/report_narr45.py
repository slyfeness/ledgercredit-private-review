from collections import Counter
from statistics import mean, median
import hashlib
import json

from run_narr45 import PASSES, verify, planned_jobs
from request_narr45 import ROOT

INTRO = '链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式和开销，程序疑点不等于错误。'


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
        attempts=[dict(r['attempts'][i], **{}) for i in range(len(r['attempts']))]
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


def main():
    seal=verify()
    n45=planned_jobs(seal)
    done=read(ROOT/'RUN_DONE.json')
    assert done['formal_calls']==len(n45)==102 and done['render_exit']==0
    gpu=read(ROOT/'GPU_IDLE_AFTER_NARR45.json')
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']
    rows45=dict_rows(sorted((ROOT/'RAW45').glob('*/*.json')))
    assert len(rows45)==len(n45)
    for job in n45:
        r=rows45[job.id+'.json']
        assert r['rows']==job.spec['rows'] and r['cache_salt']==job.spec['salt']
        assert r['input_tokens']+r['max_tokens']==98304
    previous=ROOT.parent/'chain-local-narr44-20261204'
    dates44=dict_rows(sorted((previous/'RAW/narr').glob('*/*.json')))
    t45=load_tokens(ROOT/'REASONING_TOKENS.json')
    t44=load_tokens(previous/'REASONING_TOKENS.json')
    c45=read(ROOT/'OUT/NARR45_CHECKS.json')
    c44=read(previous/'OUT/NARR44_CHECKS.json')
    r44=read(previous/'REPORT_NARR44.json')
    full={point(r) for r in rows45.values()}
    assert len(full)==40 and full=={point(r) for r in dates44.values()}
    successful44={point(r) for r in dates44.values() if r['valid']}
    widths=read(ROOT/'PLAN_NARR45.json')['configs'][seal['selection']]['per_trajectory']
    short={k for k in full if widths[k[1]]['rows']<=4}
    parts={'全部 40 组':full,'1–4 个工具 Stage':short,'至少 5 个工具 Stage':full-short,'排除 v4.4 两个最终失败位置':successful44}
    compare={}
    for label,subset_pairs in parts.items():
        c4=stats_for(dates44,t44,c44,subset_pairs)
        c5=stats_for(rows45,t45,c45,subset_pairs)
        if subset_pairs==full:
            c4['wall_seconds']=r44['run']['formal_wall_seconds']
            c5['wall_seconds']=done['formal_wall_seconds']
        compare[label]=dict(pairs=len(subset_pairs),v44=c4,v45=c5)
    failed_r=[dict(call_id=r['call_id'],rows=r['rows'],reason=r['reasons']) for r in rows45.values() if not r['valid']]
    counts={t:{p:dict(check=len(x['problems']),merge=len(x['merge_problems'])) for p,x in d.items()} for t,d in c45['per_trajectory'].items()}
    cur_calls,cur_by_trace=details(rows45,t45)
    trace44={f'{r["pass_id"]}/{r["trajectory"]}':1 for r in dates44.values()}
    current=compare['全部 40 组']['v45']
    service=read(ROOT/'SERVER_METRICS.json')['summary']
    result=dict(frozen=seal,run=done,compares=compare,system_chars=dict(v44=r44['system_chars'],
        v45=read(ROOT/'PLAN_NARR45.json')['system_chars']),window_by_trace=widths,
        per_call=cur_calls,per_trajectory=cur_by_trace,calls_per_trajectory_v44=trace44,
        checks=c45['per_pass_totals'],merge=c45['per_pass_merge'],per_trajectory_problem_counts=counts,
        final_failures=failed_r,server_metrics=service, gpu=dict(gpu,status='idle_after_test'))
    write(ROOT/'REPORT_NARR45.json',result)
    md=[INTRO,'','# Narr v4.5 运行与效率','',
        '冻结方案、副本、输入、驱动及离线测试通过。复用相同的 Qwen3.8 服务，正式运行前只生成一次短自检。','',
        f"窗口选择为 {seal['selection']}。{seal['selection_reason']}",'',
        '## 预演与封存','']
    md+=table(['方式','每遍调用','输入 token 合计','最大输入 token','最小输出空间'],
        [(key,d['calls_per_pass'],d['input_tokens_total'],d['input_tokens_max'],d['min_output_space'])
         for key,d in seal['candidate_scores'].items()])
    md+=table(['轨迹','Stage','每遍调用','窗口'],[(case,row['rows'],row['calls'],', '.join(row['windows'])) for case,row in widths.items()])
    md+=['```json',json.dumps(seal,ensure_ascii=False,indent=2),'```','',
         '## 格式、开销与同样本对照','',
         'v4.4 使用原版 40 个位置的统计，去掉固定上限的两次补跑另列于 v4.4 报告。两版的思考与正文按相同服务端字段或同模型分词口径计数。总输出包含重试。','',
         f"系统提示字符数 v4.4 {result['system_chars']['v44']}，v4.5 {result['system_chars']['v45']}。每个窗口重复送入系统提示。",'',
         '整批时间用从提交到完成的墙钟。分组的墙钟是同批请求首发至末收的跨度，受其他组并行任务影响。轨迹用时按每遍该轨迹首发至末收。','']
    for label,group in compare.items():
        md+=['### '+label,'']
        md+=table(['版本','每遍调用','总输入','总思考','末次有效正文','含重试总输出','思考占比','墙钟秒','轨迹平均秒','轨迹中位秒'],
             [(v,str(z['calls_per_pass']),z['input_tokens'],z['reasoning_tokens'],z['final_json_text_tokens'],z['all_output_tokens'],
               100*z['reasoning_tokens']/z['all_output_tokens'] if z['reasoning_tokens'] is not None and z['all_output_tokens'] else None,
               z['wall_seconds'],z['mean_trace_seconds'],z['median_trace_seconds'])
              for v,z in (('v44',group['v44']),('v45',group['v45']))])
        md+=table(['版本','首次有效','首次有效率 %','修复通过尝试','重试','截断','最终失败','缺行','思考最小/中位/最大 token'],
             [(v,z['first_valid'],100*z['first_valid']/z['calls'],z['repaired_attempts'],z['retries'],z['truncations'],len(z['failures']),
               z['missing_rows'],' / '.join(show(q) for q in z['thinking_distribution'].values()))
              for v,z in (('v44',group['v44']),('v45',group['v45']))])
    md+=table(['v4.5 重试原因','次数'],(current['retry_reasons'] or {'无':0}).items())
    md+=table(['最终失败的窗口','行','原因'],[(x['call_id'],','.join(map(str,x['rows'])),', '.join(x['reason'])) for x in failed_r] or [('无','—','—')])
    md+=['## 逐调用与逐轨迹开销','']
    md+=table(['调用','输入 token','末次思考 token','末次正文 token','含重试总输出','秒'],
         [(r['call_id'],r['input_tokens'],r['reasoning_tokens'],r['final_json_tokens'],r['total_output_tokens'],r['elapsed']) for r in cur_calls])
    md+=table(['轨迹和遍次','v4.4 调用数','v4.5 调用数','输入 token','思考 token','总输出 token','轨迹墙钟秒'],
        [(key,trace44[key],z['calls'],z['input_tokens'],z['reasoning_tokens'],z['all_output_tokens'],z['wall_seconds']) for key,z in sorted(cur_by_trace.items())])
    md+=['## 服务端','']+table(['MTP 接受率','两副本 KV 峰值','两副本 KV 均值'],
         [(service['mtp_acceptance_rate'],service['peak_kv_fraction'],service['mean_kv_fraction'])])
    md+=['## 程序核对与合并','','```json',json.dumps(dict(per_pass_totals=c45['per_pass_totals'],per_pass_merge=c45['per_pass_merge']),ensure_ascii=False,indent=2),'```','']
    md+=table(['轨迹','第一遍核对疑点','第一遍合并疑点','第二遍核对疑点','第二遍合并疑点'],
         [(case,row['pass1']['check'],row['pass1']['merge'],row['pass2']['check'],row['pass2']['merge']) for case,row in sorted(counts.items())])
    md+=['## 停服','','服务已停，四卡空闲读数 '+ ' / '.join(map(str,gpu['after_mib'].values()))+' MiB，与加载前相同。四卡分配保留。','']
    (ROOT/'REPORT_NARR45.md').write_text('\n'.join(md),encoding='utf-8')
    print(json.dumps(dict(stats=current,wall_seconds=done['formal_wall_seconds']),ensure_ascii=False))


if __name__=='__main__':
    main()
