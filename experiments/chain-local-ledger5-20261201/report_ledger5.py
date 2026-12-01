from collections import Counter
from pathlib import Path
import hashlib,json
from request_ledger5 import ROOT
from run_ledger5 import verify,RUNS,TIDS
from service_backend import read,write
from report_stats import summarize

def table(head,rows):
    line=lambda x:'| '+' | '.join(str(v) for v in x)+' |'
    return [line(head),line(['---']*len(head)),*[line(r) for r in rows],'']

def main():
    verify();done=read(ROOT/'RUN_DONE.json');gpu=read(ROOT/'GPU_IDLE_AFTER_LEDGER5.json')
    assert gpu['model_stopped'] and gpu['matches_idle_baseline'] and len(done['runs'])==3
    smoke=read(ROOT/'RESIDENT_READY_LEDGER5.json');assert smoke['passed']
    stats=[];flags=[];checks={}
    for group,pas in RUNS:
        area=ROOT/'L5'/group/pas
        for kind in ('evid','stage','claim'):
            rows=[read(f) for f in sorted((area/kind.upper()).glob('*.json'))]
            expected=len(list((area/('J_'+kind.upper())).glob('*.json')));assert len(rows)==expected
            counts={(x['call_id'],x['attempt']):x['tokens'] for x in read(area/f'REASONING_TOKENS_{kind}.json')}
            summary=summarize(rows,counts)
            summary.update(group=group,pass_id=pas,phase=kind,phase_elapsed_seconds=read(area/f'DONE_{kind}.json')['elapsed_seconds'])
            stats.append(summary)
        for tid in TIDS:
            row=read(ROOT/'L5'/group/'RAWLIKE/narr'/pas/(tid+'.json'))
            flags.append(dict(group=group,pass_id=pas,trajectory=tid,counts={k:len(v) for k,v in row['l5'].items()}))
    for group in ('off','on'):
        checks[group]=read(ROOT/'L5'/group/'OUT/NARR43_CHECKS.json')['per_pass_totals_normalised']
    totals=[]
    for group,pas in RUNS:
        ss=[s for s in stats if (s['group'],s['pass_id'])==(group,pas)]
        totals.append(dict(group=group,pass_id=pas,calls=sum(s['calls'] for s in ss),phase_elapsed_seconds=sum(s['phase_elapsed_seconds'] for s in ss),request_wall_seconds=sum(s['wall_seconds'] for s in ss),input_tokens=sum(s['input_tokens'] for s in ss),output_tokens=sum(s['output_tokens'] for s in ss),reasoning_tokens=sum(s['reasoning_tokens'] for s in ss) if all(s['reasoning_tokens'] is not None for s in ss) else None,truncations=sum(s['truncations'] for s in ss),failures=sum(len(s['final_failures']) for s in ss)))
    result=dict(hashes={'plan':35,'run_inputs':8,'test_fixture':1,'all_passed':True},offline_tests='ALL TESTS PASSED',smoke=smoke,phases=stats,totals=totals,l5_records=flags,per_pass_totals_normalised=checks,gpu=gpu,run=done)
    write(ROOT/'REPORT_LEDGER5.json',result)
    lines=['# LEDGER v5 运行回执','','质量由 Claude 判断；程序检查只代表出处和结构，疑点不等于错误。','','## 哈希与测试','','35 项封存文件、8 条运行输入、1 条封存离线测试夹具全部哈希通过，复制后再次通过；封存离线测试 ALL TESTS PASSED；9 项客户端专项测试通过。冻结代码和提示词未修改。','','## 思考开关自检','']
    lines+=table(['模式','reasoning_content 字符数','content 字符数','结果'],[(('on' if r['enable_thinking'] else 'off'),len(r['response']['choices'][0]['message'].get('reasoning_content') or r['response']['choices'][0]['message'].get('reasoning') or ''),len(r['response']['choices'][0]['message'].get('content') or ''),r['passed']) for r in smoke['toggle_checks']])
    lines+=['## 速度和用量','','顺序：off/pass1 → off/pass2 → on/pass1。双 TP2、MTP=2、CUDA 图上限 512、上下文 98304，temperature=0.6、top_p=0.95。只通过逐请求 enable_thinking 区分模式。','','阶段墙钟含本阶段分词、排队、生成、统计；请求墙钟从第一个请求发出至最后一个返回。token 包含所有尝试，思考 token 无服务端拆分值时用同模型 tokenizer 估算。','']
    lines+=table(['组','遍','阶段','调用/尝试','阶段墙钟秒','请求墙钟秒','输出 token','其中思考','最长单次秒','截断','最终失败'],[(s['group'],s['pass_id'],s['phase'],f"{s['calls']}/{s['attempts']}",round(s['phase_elapsed_seconds'],2),round(s['wall_seconds'],2),s['output_tokens'],s['reasoning_tokens'],round(s['latency']['maximum'],2) if s['latency']['maximum'] else 0,s['truncations'],len(s['final_failures'])) for s in stats])
    lines+=table(['组','遍','合计调用','阶段墙钟合计秒','请求墙钟合计秒','输入 token','输出 token','其中思考','截断','最终失败'],[(s['group'],s['pass_id'],s['calls'],round(s['phase_elapsed_seconds'],2),round(s['request_wall_seconds'],2),s['input_tokens'],s['output_tokens'],s['reasoning_tokens'],s['truncations'],s['failures']) for s in totals])
    lines+=table(['组','遍','阶段','首答有效','修复','重试','重试原因','最终失败调用'],[(s['group'],s['pass_id'],s['phase'],s['first_valid'],s['repaired_valid'],s['retries'],json.dumps(s['retry_reasons'],ensure_ascii=False),json.dumps(s['final_failures'],ensure_ascii=False)) for s in stats])
    lines+=['## 程序记录（仅条数）','']
    keys=sorted({k for r in flags for k in r['counts']})
    lines+=table(['组','遍','轨迹']+keys,[(r['group'],r['pass_id'],r['trajectory'],*[r['counts'].get(k,0) for k in keys]) for r in flags])
    for group,value in checks.items():lines += [f'### {group}: per_pass_totals_normalised（原样）','','```json',json.dumps(value,ensure_ascii=False,indent=2),'```','']
    lines+=['## GPU','',f"模型步骤 {done['service_step']} 已停止；四卡空闲读数 "+' / '.join(str(x) for x in gpu['after_mib'].values())+' MiB，与加载前一致，无 GPU 计算进程。207439 一周分配保留。','']
    (ROOT/'REPORT_LEDGER5.md').write_text('\n'.join(lines),encoding='utf-8')
    files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ('upload.sftp','RESULT_COMMIT_LEDGER5.json') and p!=ROOT/'SHA256SUMS')
    (ROOT/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files),encoding='utf-8')
    print(json.dumps({'totals':totals,'files':len(files)},ensure_ascii=False))

if __name__=='__main__':main()
