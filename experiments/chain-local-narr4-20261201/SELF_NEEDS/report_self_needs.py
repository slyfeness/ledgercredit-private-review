from pathlib import Path
import hashlib
import json

from run_self_needs import ROOT, BASE, PASSES, b, idle_samples, verify_inputs
from report_narr4 import read, write, summarize, duration, stats_text, table


def main():
    plan = verify_inputs()
    cases = plan['cases']
    done = read(ROOT/'RUN_DONE.json')
    assert done['render_exit']==0 and done['formal_calls']==8 and done['external_needs_calls']==0
    rows = [read(ROOT/'RAW'/'narr'/p/f'{case}.json') for p in PASSES for case in cases]
    baseline_rows = [read(BASE/'RAW'/'narr'/p/f'{case}.json') for p in PASSES for case in cases]
    original = dict(done=sum(r['valid'] for r in baseline_rows),
                    cancelled=sum('transport:ConnectionError' in r['reasons'] for r in baseline_rows),
                    original_prompt_sha256=plan['plan']['PROMPT_NARR_V4.json'])
    assert original['done'] + original['cancelled']==8

    ready = b.wait_ready()
    with b.Relay('speed-mtp/runtime') as relay:
        idle = idle_samples(relay)
    service = dict(step=b.SERVICE_STEP, allocation='205054', active=b.SERVICE_STEP in b.active_steps(),
                   replicas=len(ready['replicas']), model='Qwen3.8-27B', tp=2, mtp=2, cuda_graph_cap=512,
                   context=98304, planned_end_chicago='2026-12-01 08:20:25', idle=idle[-1])
    assert service['active'] and service['replicas']==2
    write(ROOT/'RESIDENT_AFTER.json',service)

    token_counts = {(r['call_id'], r['attempt']):r['tokens'] for r in read(ROOT/'REASONING_TOKENS.json')}
    cost = summarize(rows,token_counts)
    checks = read(ROOT/'NARR4_CHECKS.json')
    totals = checks['per_pass_totals']
    metrics = read(ROOT/'SERVER_METRICS.json')['summary']
    summary = {p:duration([a['reasoning_chars'] for r in rows if r['pass_id']==p for a in r['attempts']
                          if a['finish_reason'] is not None]) for p in PASSES}
    per_call = []
    for r in rows:
        case,p = r['trajectory'],r['pass_id']
        per_call.append(dict(trajectory=case,pass_id=p,input_chars=r['input_chars'],
            last_reasoning_chars=r['reasoning_chars'] if r['finish_reason'] is not None else None,
            attempts_reasoning_chars=[a['reasoning_chars'] if a['finish_reason'] is not None else None for a in r['attempts']],
            valid=r['valid'],problems=len(checks['per_trajectory'][p][case]['problems'])))

    write(ROOT/'REPORT_NARR4_SELF_NEEDS.json',dict(original_partial=original, run=done, results=cost,
        service=service, telemetry=metrics, variant=read(ROOT/'SELF_NEEDS_CONFIG.json'),
        thinking_characters=summary, per_call=per_call, checks=totals,
        prior_same_cases={'narr_v3':dict(valid=7,output_tokens=376870),'narr_v3lite':dict(valid=8,output_tokens=224149)}))
    lines = ['链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。','',
        '# narr v4 自拆需求运行回执','',
        '四条轨迹各两遍，共 8 个请求。每次只给本轮提示词、题目和轨迹，由同一份 JSON 返回需求清单和链。独立的需求调用为 0。',
        f"封存 v4 文件保持原样。原版固定需求运行先发出 8 条，完成 {original['done']} 条，转为自拆版时取消 {original['cancelled']} 条。下方统计只算自拆版。",'']
    lines += table(['请求','首答有效','修复后有效','最终有效','重试','截断'],[(8,cost['first_valid'],cost['repaired_valid'],cost['final_valid'],cost['retries'],cost['truncations'])])
    lines += table(['重试原因','次数'],(cost['retry_reasons'] or {'无':0}).items())
    lines += table(['最终失败调用','理由'],[(r['id'],' / '.join(r['reasons'])) for r in cost['final_failures']] or [('无','—')])
    lines += table(['遍','思考字符中位数（最小–最大）'],[(p,stats_text(s)) for p,s in summary.items()])
    lines += table(['轨迹','遍','输入字符','最终思考字符','程序标记数'],[(r['trajectory'],r['pass_id'],r['input_chars'],r['last_reasoning_chars'],r['problems']) for r in per_call])
    lines += ['冻结核对规则的总计如下。每遍用该遍在同一次请求中返回的清单。','',
        '```json',json.dumps(totals,ensure_ascii=False,indent=2),'```','']
    lines += table(['墙钟秒','单次中位秒','单次最长秒','输入 token','输出 token','思考 token'],[
        (round(cost['wall_seconds'],2),round(cost['latency']['median'],2),round(cost['latency']['maximum'],2),
        cost['input_tokens'],cost['output_tokens'],cost['reasoning_tokens'])])
    lines += table(['同样本对照','最终有效','输出 token（所有已返回尝试）'],[
        ('narr v3','7/8',376870),('narr v3-lite','8/8',224149),('narr v4 自拆需求',f"{cost['final_valid']}/8",cost['output_tokens'])])
    lines += [f"MTP 接受率 {metrics['mtp_acceptance_rate']:.2%}，两副本 KV 峰值 "
              + '、'.join(f'{v:.2%}' for v in metrics['peak_kv_fraction'])+'。',
              f"双 TP2 服务步骤 {b.SERVICE_STEP} 保持常驻。结束时两个副本均无运行或排队请求。作业预计于芝加哥时间 08:20:25 到期。",'']
    (ROOT/'REPORT_NARR4_SELF_NEEDS.md').write_text('\n'.join(lines),encoding='utf-8')
    exclude = {'SHA256SUMS','RESULT_COMMIT.json'}
    leaves = sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name not in exclude and '__pycache__' not in p.parts)
    (ROOT/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n'
        for p in leaves),encoding='utf-8',newline='\n')
    print(f'Checked 8 formal receipts; wrote checksum manifest for {len(leaves)} files',flush=True)


if __name__=='__main__':
    main()
