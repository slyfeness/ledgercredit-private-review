from collections import Counter
from statistics import mean, median
import hashlib
import json

from run_narr46 import PASSES, verify, planned_jobs
from request_narr46 import ROOT

INTRO = '链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式、记录规模和开销，程序疑点不等于错误。'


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



def report_data():
    seal=verify()
    jobs=planned_jobs(seal)
    done=read(ROOT/'RUN_DONE.json')
    gpu=read(ROOT/'GPU_IDLE_AFTER_NARR46.json')
    assert done['render_exit']==0 and done['formal_calls']==36
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']
    ids={f"{j['pass']}/{j['job_id']}.json" for j in jobs}
    a=dict_rows(sorted((ROOT/'RAW46').glob('*/*.json')))
    assert set(a)==ids
    prev=ROOT.parent/'chain-local-narr45-20261204'
    old={i:read(prev/'RAW45'/i) for i in sorted(ids)}
    for job in jobs:
        k=f"{job['pass']}/{job['job_id']}.json"
        r=a[k]
        assert r['rows']==old[k]['rows']==job['rows']
        assert r['cache_salt']==job['salt'] and r['input_tokens']+r['max_tokens']==98304
        assert r['tid']==old[k]['tid']==job['tid'] and r['config']==old[k]['config']==seal['selection']
    r46=read(ROOT/'OUT/NARR46_CHECKS.json')
    r45=read(prev/'OUT/NARR45_CHECKS.json')
    tok46=load_tokens(ROOT/'REASONING_TOKENS.json')
    tok45=load_tokens(prev/'REASONING_TOKENS.json')
    pairs={point(r) for r in a.values()}
    assert len(pairs)==12 and pairs=={point(r) for r in old.values()}
    after=stats_for(a,tok46,r46,pairs)
    before=stats_for(old,tok45,r45,pairs)
    after['wall_seconds']=done['formal_wall_seconds']
    calls,trace=details(a,tok46)
    by={}
    diff={}
    for tid in sorted({case for _,case in pairs}):
        by[tid]={}
        for phase in PASSES:
            k=f'{phase}/{tid}'
            selected={key:v for key,v in old.items() if point(v)==(phase,tid)}
            newer=r46['per_trajectory'][tid][phase]
            older=r45['per_trajectory'][tid][phase]
            by[tid][phase]=dict(
                v45=dict(summarize(selected,tok45),evidence=older['n_evidence'],cognition=older['n_cognition']),
                v46=dict(trace[k],evidence=newer['n_evidence'],cognition=newer['n_cognition']),
                association=newer['association'],checks=len(newer['problems']),merge_problems=len(newer['merge_problems']))
        first,second=(by[tid][ps]['v46'] for ps in PASSES)
        metrics=('evidence','cognition','input_tokens','reasoning_tokens','all_output_tokens','wall_seconds')
        diff[tid]={m:(second[m]-first[m] if first[m] is not None and second[m] is not None else None) for m in metrics}
    return dict(frozen=seal,run=done,gpu=gpu,server_metrics=read(ROOT/'SERVER_METRICS.json')['summary'],
                compare=dict(v45=before,v46=after),per_call=calls,per_trajectory=by,pass_differences=diff,
                checks=r46['per_pass_totals'],merge=r46['per_pass_merge'],
                v45_same_subset_scope='36 corresponding windows from the original 102-call run')


def main():
    result=report_data()
    write(ROOT/'REPORT_NARR46.json',result)
    cur=result['compare']['v46']
    prev=result['compare']['v45']
    fail=[(r['call_id'],','.join(map(str,r['rows'])),', '.join(cur['failures'][r['call_id']]))
          for r in result['per_call'] if not r['valid']]
    md=[INTRO,'','# Narr v4.6 六条双遍效率报告','',
        '冻结文件、六条输入、驱动指纹和两项离线测试通过。窗口沿用 v4.5，12 个遍次组合的窗口行范围逐项一致。','',
        '## 冻结记录','','```json',json.dumps(result['frozen'],ensure_ascii=False,indent=2),'```','',
        '## 同六条、同窗口的效率对照','',
        'v4.5 墙钟为同一批 36 个窗口从最早发出到最晚结束的跨度，包含原试验其余窗口共享队列的影响。v4.6 墙钟为本轮 36 个窗口的正式派发跨度。思考与正文分别用服务端字段或同模型分词器回查，总输出含重试。','']
    values=[
        ('每遍调用',prev['calls_per_pass'],cur['calls_per_pass'],False),
        ('输入 token',prev['input_tokens'],cur['input_tokens'],True),
        ('思考 token',prev['reasoning_tokens'],cur['reasoning_tokens'],True),
        ('末次有效正文 token',prev['final_json_text_tokens'],cur['final_json_text_tokens'],True),
        ('含重试总输出 token',prev['all_output_tokens'],cur['all_output_tokens'],True),
        ('思考占总输出',prev['reasoning_tokens']/prev['all_output_tokens'],cur['reasoning_tokens']/cur['all_output_tokens'],True),
        ('墙钟秒',prev['wall_seconds'],cur['wall_seconds'],True),
        ('单轨迹单遍平均秒',prev['mean_trace_seconds'],cur['mean_trace_seconds'],True),
        ('单轨迹单遍中位秒',prev['median_trace_seconds'],cur['median_trace_seconds'],True),
        ('首答有效数',prev['first_valid'],cur['first_valid'],True),
        ('靠修复通过的尝试',prev['repaired_attempts'],cur['repaired_attempts'],True),
        ('重试次数',prev['retries'],cur['retries'],True),
        ('截断次数',prev['truncations'],cur['truncations'],True),
        ('最终失败窗口',len(prev['failures']),len(cur['failures']),True),
        ('缺失行',prev['missing_rows'],cur['missing_rows'],True),
        ('单次思考 token 最小/中位/最大',prev['thinking_distribution'],cur['thinking_distribution'],False)]
    md+=table(['指标','v4.5','v4.6','差值'],[(k,a,b,b-a if n and a is not None and b is not None else '—') for k,a,b,n in values])
    md+=table(['重试原因','次数'],cur['retry_reasons'].items() or [('无',0)])
    md+=table(['最终失败窗口','涉及行','原因'],fail or [('无','—','—')])
    md+=['## 每条轨迹、每遍的开销和记录计数','']
    trace_rows=[]
    for tid,d in result['per_trajectory'].items():
        for ps,z in d.items():
            for v in ('v45','v46'):
                c=z[v]
                trace_rows.append((tid,ps,v,c['calls'],c['input_tokens'],c['reasoning_tokens'],c['final_json_text_tokens'],c['all_output_tokens'],c['wall_seconds'],c['evidence'],c['cognition']))
    md+=table(['轨迹','遍','版本','调用','输入','思考','末次有效正文','总输出','墙钟秒','证据','认知'],trace_rows)
    count=lambda v,ps,k:sum(x[ps][v][k] for x in result['per_trajectory'].values())
    md+=table(['遍','v4.5 证据','v4.6 证据','v4.5 认知','v4.6 认知'],
        [(ps,count('v45',ps,'evidence'),count('v46',ps,'evidence'),count('v45',ps,'cognition'),count('v46',ps,'cognition')) for ps in PASSES])
    md+=['## 两遍差异，第二遍减第一遍','']
    k=list(next(iter(result['pass_differences'].values())))
    md+=table(['轨迹','证据数差','认知数差','输入 token 差','思考 token 差','总输出 token 差','用时秒差'],
       [(key,*[z[i] for i in k]) for key,z in result['pass_differences'].items()])
    md+=['## 关联与程序核对','',
        '```json',json.dumps(dict(per_pass_totals=result['checks'],per_pass_merge=result['merge']),ensure_ascii=False,indent=2),'```','']
    md+=table(['轨迹','遍','located_source','candidates','not_found','程序疑点','合并疑点'],
        [(tid,ps,*[z['association'][k] for k in ('located_source','candidates','not_found')],z['checks'],z['merge_problems'])
           for tid,d in result['per_trajectory'].items() for ps,z in d.items()])
    md+=['候选关联留在账本中，等待另行核验。','','## 逐调用开销','']
    md+=table(['调用','输入','末次思考','末次正文','含重试总输出','耗时秒'],
        [(r['call_id'],r['input_tokens'],r['reasoning_tokens'],r['final_json_tokens'],r['total_output_tokens'],r['elapsed']) for r in result['per_call']])
    m=result['server_metrics']
    md+=table(['MTP 接受率','KV 峰值（双副本）','KV 均值（双副本）'],
        [(m['mtp_acceptance_rate'],m['peak_kv_fraction'],m['mean_kv_fraction'])])
    md+=['## 停服','','四卡空闲读数 '+ ' / '.join(map(str,result['gpu']['after_mib'].values()))+' MiB，和加载前相同。原四卡分配保留。','']
    (ROOT/'REPORT_NARR46.md').write_text('\n'.join(md),encoding='utf-8')
    print(json.dumps(dict(compare=result['compare'],association=result['merge'],pass_differences=result['pass_differences']),ensure_ascii=False))


if __name__=='__main__':
    main()
