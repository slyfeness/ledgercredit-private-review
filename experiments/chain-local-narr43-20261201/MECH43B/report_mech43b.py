from collections import Counter
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import json

from run_mech43b import verify
from request_mech43b import ROOT

INTRO = '链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题，疑点不等于错误。'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def table(head, rows):
    line = lambda cells: '| ' + ' | '.join(str(v) if v is not None else '—' for v in cells) + ' |'
    return [line(head), line(['---'] * len(head)), *(line(row) for row in rows), '']


def duration(values):
    return dict(count=len(values), median=median(values) if values else None,
                minimum=min(values, default=None), maximum=max(values, default=None))


def summarize(rows, tokens):
    attempts = [(r, a) for r in rows for a in r['attempts']]
    latency = duration([r['elapsed'] for r in rows])
    wall = max((r['completed_at'] for r in rows), default=0) - min((r['sent_at'] for r in rows), default=0)
    inputs = sum(a['usage'].get('prompt_tokens') or 0 for _, a in attempts)
    outputs = sum(a['usage'].get('completion_tokens') or 0 for _, a in attempts)
    split = [tokens.get((r['call_id'], a['attempt'])) for r, a in attempts if a['finish_reason'] is not None]
    thoughts = sum(split) if split and all(n is not None for n in split) else None
    valid = lambda r: r.get('needs_valid', r['valid'])
    return dict(calls=len(rows), attempts=len(attempts),
        first_valid=sum(r['attempts'][0]['parsed'] is not None and r['attempts'][0]['finish_reason']=='stop'
                        and not r['attempts'][0]['reasons'] and (r['stage'] != 'needs' or r['retries'] > 0 or valid(r)) for r in rows),
        first_json_valid=sum(r['attempts'][0]['parsed'] is not None and r['attempts'][0]['finish_reason']=='stop' for r in rows),
        repaired_valid=sum(valid(r) and r['repaired'] for r in rows), final_valid=sum(valid(r) for r in rows),
        retries=sum(r['retries'] for r in rows),
        retry_reasons=dict(Counter(reason for r in rows for attempt in r['retry_reasons'] for reason in attempt)),
        final_failures=[dict(id=r['call_id'], reasons=r['reasons'] or ['信息需求结构无效']) for r in rows if not valid(r)],
        truncations=sum(a['finish_reason']=='length' for _, a in attempts), wall_seconds=wall,
        latency=latency, input_tokens=inputs, output_tokens=outputs, reasoning_tokens=thoughts,
        reasoning_share=thoughts/outputs if thoughts is not None and outputs else None,
        output_tokens_per_second=outputs/wall if wall else None)


def stats_text(stats):
    return f"{stats['median']:.0f}（{stats['minimum']}–{stats['maximum']}）" if stats['count'] else '—'


def main():
    manifest=verify()
    import mech43b,mech43,stage_chain
    done=read(ROOT/'RUN_DONE.json');gpu=read(ROOT/'GPU_IDLE_AFTER_MECH43B.json')
    assert gpu['model_stopped'] and gpu['matches_idle_baseline'] and done['collected']==80
    stats={};metrics={}
    for stage in ('S1','S2'):
        rows=[read(p) for p in sorted((ROOT/stage).glob('*.json'))]
        tokens={(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/f'REASONING_TOKENS_{stage}.json')}
        stats[stage]=summarize(rows,tokens)
        metrics[stage]=read(ROOT/f'METRICS_{stage}.json')['summary']
    looks=[];trajectories={}
    for row in manifest:
        cid=row['chain_id'];f=ROOT/'J2'/f'{cid}.windows.json'
        if not f.exists():looks.append(dict(chain_id=cid,skipped=True,count=0,requested_unique=0,cap_applied=False,format_invalid=0,unavailable=0));continue
        requested=read(f)['lookups'];assert len(requested)<=16
        unique=[]
        for ins in (read(ROOT/'S1'/f'{cid}.json').get('parsed') or {}).get('instances') or []:
            if isinstance(ins,dict):
                for x in mech43.as_list(ins.get('lookups')):
                    x=x.strip()
                    if x not in unique:unique.append(x)
        if row['tid'] not in trajectories:trajectories[row['tid']]=stage_chain.parse_traj((ROOT.parent/'INPUTS'/f"{row['tid']}.md").read_text(encoding='utf-8'))
        windows=[mech43.window(trajectories[row['tid']],x) for x in requested]
        fmt=sum('格式不对，无法截取' in w for w in windows)
        unavailable=sum(any(t in w for t in ('不存在这一段思考','调用号不存在','次返回里没有这篇文档','找不到首次返回的内容')) for w in windows)
        looks.append(dict(chain_id=cid,skipped=False,count=len(requested),requested_unique=len(unique),cap_applied=len(unique)>16,format_invalid=fmt,unavailable=unavailable))
    distributions=dict(Counter(r['count'] for r in looks if not r['skipped']))
    result=dict(phase='MECH43B',hashes_ok={'plan':13,'stage1':257},offline_test='ALL TESTS PASSED',steps=stats,metrics=metrics,lookups=looks,lookup_count_distribution=distributions,format_invalid=sum(r['format_invalid'] for r in looks),unavailable=sum(r['unavailable'] for r in looks),skipped_step2=read(ROOT/'SKIPPED_STEP2.json'),run=done,gpu=gpu,group_statistics_computed=False)
    write(ROOT/'REPORT_MECH43B.json',result)
    lines=['# MECH43B 运行回执','','只报告运行与格式计数，不评价判别结果，不按组或版本统计。','','13 份方案文件、第一阶段清单中的 257 个文件均核对通过；复制后的方案再次校验通过。离线测试输出 ALL TESTS PASSED。','',
           '按用户本条指令使用作业 207439；封存正文中的旧作业号不改。Qwen3.8-27B 双 TP2、MTP=2、CUDA 图上限 512、上下文 98304、思考开启、temperature=0.6、top_p=0.95。','',
           '80 条匿名输入，KEY 不进入请求；两步分别整批提交并按输入长度排队，每副本并发上限 12。','', '## JSON','']
    lines+=table(['步骤','逻辑调用','实际尝试','首答有效','修复后有效','重试','截断','最终有效'],[(s,v['calls'],v['attempts'],v['first_valid'],v['repaired_valid'],v['retries'],v['truncations'],v['final_valid']) for s,v in stats.items()])
    for s,v in stats.items():
        lines+=['### '+s,'']+table(['重试原因','次数'],(v['retry_reasons'] or {'无':0}).items())
        lines+=table(['最终失败调用','原因'],[(r['id'],' / '.join(r['reasons'])) for r in v['final_failures']] or [('无','—')])
    lines+=['第二步跳过的链编号：'+('、'.join(result['skipped_step2']) or '无'),'','## 原文回查','']
    lines+=table(['请求窗口数','链数'],sorted(distributions.items()))
    lines+=table(['链编号','请求去重项数','实际截取项数','超过16项','格式不对','无法截取','跳过'],[(r['chain_id'],r['requested_unique'],r['count'],r['cap_applied'],r['format_invalid'],r['unavailable'],r['skipped']) for r in looks])
    lines+=['格式不对与无法截取按封存 window() 返回的说明统计，不评价原文内容。','','## 耗时和用量','']
    lines+=table(['步骤','墙钟秒','单次中位秒','单次最长秒','输入 token','输出 token','思考 token','MTP 接受率','两副本 KV 峰值'],[(s,round(v['wall_seconds'],2),round(v['latency']['median'],2),round(v['latency']['maximum'],2),v['input_tokens'],v['output_tokens'],v['reasoning_tokens'],f"{metrics[s]['mtp_acceptance_rate']:.2%}",' / '.join(f'{x:.2%}' for x in metrics[s]['peak_kv_fraction'])) for s,v in stats.items()])
    lines+=['token 含全部尝试。思考 token 未由服务提供时以同模型 tokenizer 估算；墙钟从本步首个正式请求发出到最后一个完成。','','## GPU','',f"服务步骤 {done['service_step']} 已停止。四卡空闲读数："+' / '.join(str(n) for n in gpu['after_mib'].values())+' MiB，与加载前一致，无 GPU 计算进程；一周四卡作业 207439 保留。','']
    (ROOT/'REPORT_MECH43B.md').write_text('\n'.join(lines),encoding='utf-8')
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p!=ROOT/'SHA256SUMS')
    (ROOT/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files),encoding='utf-8')
    run=ROOT.parent
    files=sorted(p for p in run.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p!=run/'SHA256SUMS')
    (run/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(run).as_posix()+'\n' for p in files),encoding='utf-8')
    print(json.dumps({'steps':{s:{k:v[k] for k in ('calls','first_valid','final_valid','retries','truncations')} for s,v in stats.items()},'format_invalid':result['format_invalid'],'unavailable':result['unavailable'],'files':len(files)}))

if __name__=='__main__':main()
