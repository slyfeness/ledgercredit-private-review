from collections import Counter
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import json

from run_narr3 import FIRST, PASSES, verify
from request_narr3 import ROOT

INTRO = '链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。'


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


def average_columns(narr):
    output = {}
    for group in PASSES:
        steps = [step for r in narr if r['pass_id'] == group for step in ((r['parsed'] or {}).get('steps') or [])
                 if isinstance(step, dict) and isinstance(step.get('call'), int)]
        def lengths(field):
            return [len(str(step.get(field) or '')) for step in steps]
        targets = [len(' / '.join(str(gap.get('target') or '') for gap in (step.get('gaps') or []) if isinstance(gap, dict)))
                   for step in steps]
        output[group] = dict(rows=len(steps), **{key: mean(lengths(key)) if steps else None for key in ('why', 'got', 'read')},
                             target=mean(targets) if steps else None)
    return output


def stage_telemetry(telemetry, rows):
    intervals = [(r['stage'], r['replica'], a['generation_sent_at'], a['completed_at'])
                 for r in rows for a in r['attempts'] if a['generation_sent_at'] is not None]
    keys = ('spec_decode_num_draft_tokens_total','spec_decode_num_accepted_tokens_total')
    buckets = {key: dict(drafts=0, accepted=0, peak=[None, None]) for key in ('needs','narr','both')}
    for prev,cur in zip(telemetry['snapshots'], telemetry['snapshots'][1:]):
        for i,(p,c) in enumerate(zip(prev['replicas'], cur['replicas'])):
            stages = {kind for kind, replica, start, end in intervals if i == replica and start < cur['at'] and end > prev['at']}
            if not stages:
                continue
            bucket = buckets['both' if len(stages) > 1 else next(iter(stages))]
            drafts, accepted = (c.get(key, 0) - p.get(key, 0) for key in keys)
            bucket['drafts'] += drafts
            bucket['accepted'] += accepted
            kv = c.get('kv_cache_usage_perc', c.get('gpu_cache_usage_perc'))
            if kv is not None:
                bucket['peak'][i] = max(bucket['peak'][i] or 0, kv)
    return buckets


def main():
    cases = verify()
    done = read(ROOT/'RUN_DONE.json')
    gate = read(ROOT/'GATE_NARR3.json')
    assert done['gate_passed'] == gate['passed']
    active = cases if gate['passed'] else list(FIRST)
    paths = sorted((ROOT/'RAW').glob('needs/*.json')) + sorted((ROOT/'RAW').glob('narr/pass*/*.json'))
    rows = [read(p) for p in paths]
    assert len(rows) == done['formal_calls'] and {r['trajectory'] for r in rows} <= set(active)
    assert sum(r['stage'] == 'needs' for r in rows) == len(active)
    checks_path = ROOT / ('NARR3_CHECKS.json' if gate['passed'] else 'GATE_OUTPUT/NARR3_CHECKS.json')
    checks = read(checks_path) if checks_path.exists() else dict(per_pass_totals={},per_trajectory={})
    tokens = {(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/'REASONING_TOKENS.json')}
    stages = {kind: [r for r in rows if r['stage'] == kind] for kind in ('needs','narr')}
    summary = {kind: summarize(sample,tokens) for kind,sample in {**stages,'total':rows}.items()}
    server = read(ROOT/'SERVER_METRICS.json')
    server_by_active_stage = server['stage_buckets'] if 'stage_buckets' in server else stage_telemetry(server, rows)
    gpu = read(ROOT/'GPU_IDLE_AFTER_NARR3.json')
    ready = read(ROOT/'RESIDENT_READY_NARR3.json')
    service = dict(model='Qwen3.8-27B', replicas=len(ready['replicas']), tp=ready['tp'], mtp=2,
                   max_cudagraph_capture_size=512, max_model_len=98304, thinking=ready['enable_thinking'],
                   temperature=ready['temperature'], top_p=ready['top_p'],
                   max_tokens='min(49152, 98304 - prompt_tokens - 512)', step=f"{ready['job']}.{ready['step']}")
    averages = average_columns(stages['narr'])
    by_pass = {group: duration([a['reasoning_chars'] for r in rows if r['pass_id']==group for a in r['attempts']
                                if a['finish_reason'] is not None])
               for group in ('shared', *PASSES)}
    calls = [dict(id=r['call_id'], pass_id=r['pass_id'], input_chars=r['input_chars'],
                  reasoning_chars=r['reasoning_chars'] if r['finish_reason'] is not None else None,
                  attempts=[a['reasoning_chars'] if a['finish_reason'] is not None else None for a in r['attempts']]) for r in rows]
    per_case = {case: dict(calls=[c for c in calls if c['id'].split('/')[-1] == case],
                         problems={p: len(rs[case]['problems']) for p,rs in checks['per_trajectory'].items() if case in rs}) for case in active}
    write(ROOT/'REPORT_NARR3.json',dict(gate=gate,cost=summary,thought_chars=by_pass,per_case=per_case,
        all_check_counts=checks['per_pass_totals'],columns=averages,service_metrics=server['summary'],
        server_by_active_stage=server_by_active_stage,gpu=gpu,run=done,service=service,
        narr2_baseline=dict(wall_seconds=1103.2037417888641,output_tokens=380772)))
    labels = {'needs':'信息需求','narr':'建链','total':'合计','shared':'信息需求（两遍共用）','pass1':'第一遍','pass2':'第二遍','both':'两段重叠'}
    fmt = lambda x: f'{x:.2f}' if x is not None else '—'
    pct = lambda x: f'{x:.2%}' if x is not None else '—'
    yes = lambda ok: '通过' if ok else '未通过'
    lines = [INTRO,'','# narr v3 运行回执','',
             '在原作业 205054 的双 TP2 上运行 Qwen3.8-27B。MTP=2，CUDA 图上限 512，上下文 98,304。', '',
             f"第一批格式闸门{yes(gate['passed'])}。正式调用 {len(rows)} 次，另有一次连通性自检。",
             '第一批计入正式结果。' if gate['passed'] else '按闸门规则结束，第二批未发出。','']
    names = ['两条信息需求有效','四次建链返回有效 JSON','两遍行数各覆盖 2 条','两遍重复调用编号均为 0','程序核对成功退出']
    lines += table(['闸门项','结果'],zip(names,map(yes,gate['criteria'].values())))
    lines += table(['遍','覆盖轨迹数','重复调用编号数'],[(labels[p],c['coverage'],c['duplicates']) for p,c in gate['checks'].items()])
    lines += table(['段','首次有效','首次 JSON 可读','靠修复才有效','最终有效','重试','截断'],
        [(labels[k],f"{v['first_valid']}/{v['calls']}（{v['first_valid']/v['calls']:.1%}）" if v['calls'] else '无',
          v['first_json_valid'],v['repaired_valid'],f"{v['final_valid']}/{v['calls']}",v['retries'],v['truncations']) for k,v in summary.items() if k!='total'])
    lines += table(['段','重试原因','次数'],[(labels[k],why,n) for k,v in summary.items() if k!='total'
                                            for why,n in (v['retry_reasons'] or {'无':0}).items()])
    failed = [(labels[k],r['id'],' / '.join(r['reasons'])) for k,v in summary.items() if k!='total' for r in v['final_failures']]
    interrupted = done.get('interrupted')
    if interrupted:
        failed = [(stage,cid,'按用户要求取消重试' if cid==interrupted['call_id'] else reason) for stage,cid,reason in failed]
    lines += table(['段','最终失败调用','原因'],failed or [('—','无','—')])
    if gate['missing_narr']:
        lines += ['未发出的第一批建链调用：' + '、'.join(gate['missing_narr']),'']
    bad_steps = [(labels[p],case) for p in PASSES for case,data in checks['per_trajectory'].get(p,{}).items()
                 if not data['coverage_ok'] or data['duplicate_calls']]
    if bad_steps:
        lines += table(['遍','行号覆盖或去重未通过'],bad_steps)
    lines += ['## 思考长度',''] + table(['段或遍','回复数（含重试）','中位字符','最小','最大'],
             [(labels[k],v['count'],v['median'],v['minimum'],v['maximum']) for k,v in by_pass.items()])
    def per_group(entry, group, key):
        return next((c[key] for c in entry['calls'] if c['pass_id']==group), None)
    lines += table(['轨迹','调用次数','信息需求输入字符','第一遍输入字符','第二遍输入字符','信息需求思考字符','第一遍思考字符','第二遍思考字符'],
        [(case,len(v['calls']),*[per_group(v,p,k) for k in ('input_chars','reasoning_chars') for p in ('shared',*PASSES)]) for case,v in per_case.items()])
    lines += ['逐次重试的思考字符数见 `REPORT_NARR3.json`。','','## 程序核对','',
              '以下原样列出 `NARR3_CHECKS.json` 的全部 `per_pass_totals`。','','```json',
              json.dumps(checks['per_pass_totals'],ensure_ascii=False,indent=2),'```','']
    lines += table(['轨迹','信息需求问题数','第一遍问题数','第二遍问题数'],[(case,*[v['problems'].get(p) for p in ('needs',*PASSES)]) for case,v in per_case.items()])
    lines += table(['遍','行数','why 平均字数','got 平均字数','read 平均字数','每行 target 平均字数'],
        [(labels[p],v['rows'],*[fmt(v[k]) for k in ('why','got','read','target')]) for p,v in averages.items()])
    lines += ['target 多项按显示时的分隔符连接，字数按字符计。','','## 成本','']
    lines += table(['段','墙钟秒','单次中位秒','单次最长秒','输入 token','输出 token','思考 token','思考占比','输出 token/秒'],
        [(labels[k],fmt(v['wall_seconds']),fmt(v['latency']['median']),fmt(v['latency']['maximum']),v['input_tokens'],v['output_tokens'],
          v['reasoning_tokens'],pct(v['reasoning_share']),fmt(v['output_tokens_per_second'])) for k,v in summary.items()])
    lines += ['墙钟按各段首个正式请求到该段最后回复计算，含两批之间的间隔；两段时间有重叠。思考 token 优先使用服务回执，缺少时用同模型 tokenizer 估算。','']
    if interrupted:
        lines += [f"最后一条两次触及上限，第三次按用户要求取消。服务计数估计取消前已生成约 {interrupted['aborted_output_token_estimate']:,} token，该次没有返回用量，未计入上表。",'']
    lines += table(['副本采样区间','MTP 接受率','副本 1 KV 峰值','副本 2 KV 峰值'],[
        (labels[k],pct(v['accepted']/v['drafts'] if v['drafts'] else None),*[pct(x) for x in v['peak']]) for k,v in server_by_active_stage.items()] +
        [('全程',pct(server['summary']['mtp_acceptance_rate']),*[pct(x) for x in server['summary']['peak_kv_fraction']])])
    lines += ['服务计数按副本采样，两段同时活跃的区间合并统计。','',
        f"narr v2 写链 20 次，18 分 23 秒，输出 380,772 token；本轮建链 {summary['narr']['calls']} 次，{summary['narr']['wall_seconds']/60:.2f} 分钟，输出 {summary['narr']['output_tokens']:,} token。" +
        ('' if gate['passed'] else '本轮只有第一批，样本数和计时口径不同。'),'','## GPU','',
        f"本轮模型服务已停止，作业 {gpu['allocation']} 仍运行。四卡显存读数为 {', '.join(str(r['used_mib']) for r in gpu['cards'])} MiB，GPU 计算进程 {gpu['gpu_compute_processes']} 个。四卡 0 MiB：{'是' if gpu['four_zero_mib'] else '否'}。",
        '停服后的显存读数与本次服务加载前的空闲读数一致。' if gpu.get('matches_previous_idle') else '', '']
    if server.get('source') == 'server_log_10s':
        lines += ['MTP 和 KV 取自服务每约 10 秒的日志。最后一条取消后，以日志补记被中断的客户端采样。','']
    (ROOT/'REPORT_NARR3.md').write_text('\n'.join(lines), encoding='utf-8')


def package():
    desktop = Path('C:/Users/24413/OneDrive/Desktop').resolve(strict=True)
    assert desktop.is_dir()
    destination = desktop/'LedgerCredit_NARR3_FOR_CLAUDE.zip'
    files = {p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob('*') if p.is_file()
             and p.name != 'SHA256SUMS' and '__pycache__' not in p.parts}
    sha = {name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in sorted(files.items())}
    def listing(names):
        return ''.join(f'{sha[name]}  {name}\n' for name in sorted(names))
    (ROOT/'SHA256SUMS').write_text(listing(files),encoding='utf-8',newline='\n')
    excluded = {'serve_r46.sh','relay_r46.py','client_relay_r46.py','service_backend.py','stop_narr3_service.py','upload.sftp',
                'RESIDENT_READY_NARR3.json','IDLE_PREFLIGHT.json','IDLE_AFTER_RUN.json','IDLE_BEFORE_STOP.json','LIVE_METRICS.json',
                'fetch_metrics.sftp','runtime_replica_0.log','runtime_replica_1.log','RUN.log'}
    contents = set(files) - excluded
    pending = destination.with_suffix('.zip.part')
    assert not pending.exists()
    with ZipFile(pending, 'x', ZIP_DEFLATED, compresslevel=5) as archive:
        for name in sorted(contents):
            archive.write(files[name], name)
        archive.writestr('SHA256SUMS', listing(contents))
    with TemporaryDirectory(dir=ROOT, prefix='zip-check-') as tmp, ZipFile(pending) as archive:
        temp = Path(tmp).resolve()
        assert set(archive.namelist()) == contents | {'SHA256SUMS'}
        assert all((temp / name).resolve().is_relative_to(temp) for name in archive.namelist())
        archive.extractall(temp)
        assert (temp/'SHA256SUMS').read_text(encoding='utf-8') == listing(contents)
        assert all(hashlib.sha256((temp/name).read_bytes()).hexdigest() == sha[name] for name in contents)
    pending.replace(destination)
    print(f'Verified {len(files)} run files, extracted and verified {len(contents)} ZIP files: {destination}')


if __name__ == '__main__':
    main()
    package()
