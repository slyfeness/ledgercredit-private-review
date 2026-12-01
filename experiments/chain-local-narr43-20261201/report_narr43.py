from collections import Counter
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import json

from run_narr43 import PASSES, verify
from request_narr43 import ROOT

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
    sealed=verify()
    rows=[read(ROOT/'RAW/narr'/p/f'{c}.json') for c in sealed['cases'] for p in PASSES]
    done=read(ROOT/'RUN_DONE.json')
    assert done['formal_calls']==len(rows)==16 and done['render_exit']==done['reused_render_exit']==0
    assert all(r['needs_sha256']==sealed['needs'][f"RAW/needs/{r['trajectory']}.json"] for r in rows)
    tokens={(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/'REASONING_TOKENS.json')}
    stats=summarize(rows,tokens)
    reused_rows=[read(ROOT/'REUSED/v42/narr'/p/f'{c}.json') for c in sealed['cases'] for p in PASSES]
    baseline_outputs=sum(a['usage'].get('completion_tokens') or 0 for r in reused_rows for a in r['attempts'])
    cost_comparison=dict(v43_output_tokens=stats['output_tokens'],v42_same16_output_tokens=baseline_outputs,ratio=stats['output_tokens']/baseline_outputs if baseline_outputs else None)
    checks={version:read(ROOT/out/'NARR43_CHECKS.json') for version,out in [('v43','OUT'),('v42','OUT_V42')]}
    gpu=read(ROOT/'GPU_IDLE_AFTER_NARR43.json')
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']
    missing={'leads':0,'plan_quote':0,'read_quotes':0}
    missing_rows={'plan_quote':0,'read_quotes':0}
    details=[]
    for r in rows:
        parsed=r.get('parsed') or {}
        if 'leads' not in parsed: missing['leads']+=1
        for k in ('plan_quote','read_quotes'):
            n=sum(k not in step for step in parsed.get('steps',[]) if isinstance(step,dict))
            missing[k]+=int(n>0); missing_rows[k]+=n
        details.append(dict(id=r['call_id'],reasoning_chars=r['reasoning_chars'],elapsed=r['elapsed'],input_tokens=r['input_tokens'],usage=r['usage'],attempts=[{k:a.get(k) for k in ('attempt','elapsed','reasoning_chars','usage','finish_reason','reasons')} for a in r['attempts']]))
    mapping={}
    problems={}
    for version,ch in checks.items():
        mapping[version]={p:dict(Counter(m['how'] for ms in trajectories.values() for m in ms)) for p,trajectories in ch['doc_id_mapping'].items()}
        problems[version]={view:{p:{c:len(v['problems']) for c,v in trajectories.items()} for p,trajectories in ch['per_trajectory_'+view].items()} for view in ('raw','normalised')}
    server=read(ROOT/'SERVER_METRICS.json')['summary']
    result=dict(stage=1,stage2_started=False,run=done,hashes_ok=dict(plan=39,inputs=8,needs=8,reused=32),results=stats,missing_fields_calls=missing,missing_fields_rows=missing_rows,calls=details,cost_comparison=cost_comparison,
                checks={v:{k:c[k] for k in ('per_pass_totals_raw','per_pass_totals_normalised')} for v,c in checks.items()},problems=problems,doc_id_mapping=mapping,gpu=gpu,server_metrics=server,
                service=dict(allocation='207439',days=7,model='Qwen3.8-27B',replicas=2,tp=2,mtp=2,cuda_graph_cap=512,context=98304,thinking=True,temperature=.6,top_p=.95,max_tokens='min(49152,98304-input_tokens-512)'))
    write(ROOT/'REPORT_NARR43_STAGE1.json',result)
    lines=[INTRO,'','# narr v4.3 第一阶段回执','','8 条轨迹各独立生成两遍，共 16 次建链。仅执行第一阶段，第二阶段模型请求为 0。','',
           '39 份封存文件、8 条输入、8 份需求、32 份复用输出的哈希均通过。两个离线测试均输出 ALL TESTS PASSED。', '',
           '原作业 205054 到期；根据用户新增授权申请一周作业 207439，其余服务配置不变。','']
    lines+=table(['正式调用','首次有效','靠修复才有效','重试','截断','最终有效'],[(16,stats['first_valid'],stats['repaired_valid'],stats['retries'],stats['truncations'],stats['final_valid'])])
    lines+=table(['重试原因','次数'],(stats['retry_reasons'] or {'无':0}).items())
    lines+=table(['失败调用','原因'],[(r['id'],' / '.join(r['reasons'])) for r in stats['final_failures']] or [('无','—')])
    lines+=table(['缺字段','涉及调用数','缺字段行数'],[(k,v,missing_rows.get(k,'—')) for k,v in missing.items()])
    lines+=['按字段是否存在统计，不将空数组自动视为字段缺失，不据此重试。','','## 思考长度与耗时','']
    lines+=table(['调用','思考字符','耗时秒','输入 token','最终输出 token'],[(r['id'],r['reasoning_chars'],round(r['elapsed'],2),r['input_tokens'],r['usage'].get('completion_tokens')) for r in details])
    lines+=table(['正式墙钟秒','输入 token（全部尝试）','输出 token（全部尝试）','思考 token','MTP 接受率','两副本 KV 峰值'],[(round(stats['wall_seconds'],2),stats['input_tokens'],stats['output_tokens'],stats['reasoning_tokens'],f"{server['mtp_acceptance_rate']:.2%}",' / '.join(f'{v:.2%}' for v in server['peak_kv_fraction']))])
    lines+=table(['同样本16次输出 token','v4.2','v4.3','v4.3 / v4.2'],[('含全部尝试',baseline_outputs,stats['output_tokens'],round(cost_comparison['ratio'],4))])
    lines+=['思考 token 在服务未直接给出时用同一模型 tokenizer 估算；完整逐尝试用量与耗时见 JSON。','','## 程序核对','']
    for version in ('v43','v42'):
        lines += [f'### {version} 同口径统计','','```json',json.dumps(result['checks'][version],ensure_ascii=False,indent=2),'```','']
        lines += table(['轨迹','原样第一遍问题数','原样第二遍问题数','规整第一遍问题数','规整第二遍问题数'],[(c,*[problems[version][view][p][c] for view in ('raw','normalised') for p in PASSES]) for c in sealed['cases']])
    lines+=['## 文档号规整','']+table(['版本','遍','leading_id','title','ambiguous','unknown'],[(v,p,*[mapping[v][p].get(k,0) for k in ('leading_id','title','ambiguous','unknown')]) for v in ('v43','v42') for p in PASSES])
    lines+=['## GPU','',f"服务步骤 {done['service_step']} 已停止，四卡空闲读数："+' / '.join(str(n) for n in gpu['after_mib'].values())+' MiB；与加载前一致，无 GPU 计算进程。一周四卡分配保留。','',
            '第一阶段已完成，等待 Claude 复核和用户指示，未进入第二阶段。','']
    (ROOT/'REPORT_NARR43_STAGE1.md').write_text('\n'.join(lines),encoding='utf-8')
    write(ROOT/'STAGE1_STATUS.json',dict(stage=1,status='complete',formal_calls=16,stage2_started=False,allocation='207439',model_stopped=True))
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts)
    (ROOT/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files),encoding='utf-8')
    print(json.dumps(dict(calls=stats['calls'],valid=stats['final_valid'],retries=stats['retries'],truncations=stats['truncations'],checksummed_files=len(files))))

if __name__=='__main__':
    main()
