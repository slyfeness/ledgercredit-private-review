from collections import Counter
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import json

from run_narr4s20 import PASSES, verify
from request_s20 import ROOT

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


def stats_text(stats):
    return f"{stats['median']:.0f}（{stats['minimum']}–{stats['maximum']}）" if stats['count'] else '—'


ARMS = ('v2','v4s')
LABEL = {'v2':'narr v2','v4s':'narr v4 自拆','mixed':'两版同跑','total':'全程'}


def arm_metrics(telemetry, rows):
    """Counters are replica-wide. Assign intervals only when the active versions are known."""
    intervals = [(arm,row['replica'],a['generation_sent_at'],a['completed_at'])
                 for arm,recs in rows.items() for row in recs for a in row['attempts']
                 if a['generation_sent_at'] is not None]
    out = {k:dict(accepted=0,drafted=0,kv=[None,None]) for k in (*ARMS,'mixed')}
    keys = ('spec_decode_num_accepted_tokens_total','spec_decode_num_draft_tokens_total')
    for first,last in zip(telemetry['snapshots'],telemetry['snapshots'][1:]):
        for replica,(old,new) in enumerate(zip(first['replicas'],last['replicas'])):
            active = {arm for arm,r,start,end in intervals if r==replica and start<last['at'] and end>first['at']}
            if not active:
                continue
            bucket = out[next(iter(active)) if len(active)==1 else 'mixed']
            bucket['accepted'] += new.get(keys[0],0) - old.get(keys[0],0)
            bucket['drafted'] += new.get(keys[1],0) - old.get(keys[1],0)
            kv = new.get('kv_cache_usage_perc',new.get('gpu_cache_usage_perc'))
            if kv is not None:
                bucket['kv'][replica] = max(bucket['kv'][replica] or 0,kv)
    return out


def main():
    cases,reused = verify()
    reused_paths = {r['destination'] for r in reused}
    done = read(ROOT/'RUN_DONE.json')
    assert done['formal_calls']==52 and done['render_exit']==dict(v4s=0,v2=0)
    gpu = read(ROOT/'GPU_IDLE_AFTER_NARR4S20.json')
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']
    all_rows,new_rows,details = {},{},{}
    for arm in ARMS:
        all_rows[arm],new_rows[arm],details[arm] = [],[],{}
        for alias in cases:
            details[arm][alias] = {}
            for p in PASSES:
                path=f'RAW/{arm}/narr/{p}/{alias}.json'
                r=read(ROOT/path)
                assert (r['trajectory'],r['pass_id'])==(alias,p)
                seed=path in reused_paths
                all_rows[arm].append(r)
                if not seed:
                    new_rows[arm].append(r)
                details[arm][alias][p] = dict(source='复用' if seed else '新跑',valid=r['valid'],
                    input_chars=r['input_chars'],thinking_chars=r['reasoning_chars'] if r['finish_reason'] is not None else None,
                    attempts_chars=[a['reasoning_chars'] if a['finish_reason'] is not None else None for a in r['attempts']])
    assert [len(all_rows[a]) for a in ARMS]==[40,40] and [len(new_rows[a]) for a in ARMS]==[20,32]
    token_counts={(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/'REASONING_TOKENS.json')}
    result={arm:summarize(rows,token_counts) for arm,rows in new_rows.items()}
    coverage={arm:sum(r['valid'] for r in rows) for arm,rows in all_rows.items()}
    thinking={arm:{p:duration([a['reasoning_chars'] for row in rows if row['pass_id']==p for a in row['attempts']
                               if a['finish_reason'] is not None]) for p in PASSES} for arm,rows in all_rows.items()}
    v2=read(ROOT/'V2_OUT/NARR2_CHECKS.json')
    v4=read(ROOT/'V4S_OUT/NARR4S_CHECKS.json')
    checks={'v2':v2['per_pass_totals'],'v4s_raw':v4['per_pass_totals'],'v4s_normalized':v4['normalized_totals']}
    problems={a:{alias:{p:len(view['per_trajectory'][p][alias].get('problems',[])) for p in PASSES}
                  for alias in cases} for a,view in [('v2',v2),('v4s_raw',v4),
                     ('v4s_normalized',dict(per_trajectory=v4['per_trajectory_normalized']))]}
    server=read(ROOT/'SERVER_METRICS.json')
    by_interval=arm_metrics(server,new_rows)
    started=min(r['sent_at'] for rows in new_rows.values() for r in rows)
    ended=max(r['completed_at'] for rows in new_rows.values() for r in rows)
    combined=ended-started
    selections={arm:{'reused':[r['trajectory'] for r in reused if r['version']==arm and r['pass_id']=='pass1'],
                     'new':sorted({r['trajectory'] for r in new_rows[arm]})} for arm in ARMS}
    write(ROOT/'REPORT_NARR4S20.json',dict(selection=selections,reused_hashes_ok=True,run=done,
          new_calls=result,valid_with_reuse=coverage,thinking=thinking,details=details,counts=checks,problems=problems,
          gpu=gpu,server=server['summary'],replica_intervals=by_interval,formal_wall_seconds=combined,
          service=dict(model='Qwen3.8-27B',tp=2,replicas=2,mtp=2,cuda_graph_cap=512,context=98304,
                       cap='min(49152,98304-input_tokens-512)',temperature=.6,top_p=.95)))

    pct=lambda x: f'{x:.2%}' if x is not None else '—'
    num=lambda x: f'{x:,.2f}' if x is not None else '—'
    lines=[INTRO,'','# narr v2 与 narr v4 自拆需求版 · NEW20C 对照','',
           '两份冻结提示词各覆盖 20 条轨迹、两遍。新跑 52 个请求，复用 28 份原始输出。'
           '复用文件、编排使用的消息和所有输入哈希均已逐个匹配。配置为 Qwen3.8-27B 双 TP2、MTP=2、CUDA 图捕获上限 512。','']
    lines += table(['版本','复用编号（各两遍）','新跑编号（各两遍）','合计有效'],[(LABEL[a],
        '、'.join(x[-2:] for x in selections[a]['reused']),'、'.join(x[-2:] for x in selections[a]['new']),f'{coverage[a]}/40') for a in ARMS])
    lines += table(['新跑组','首答有效','修复后有效','最终有效','重试','截断'],[
        (LABEL[a],f"{r['first_valid']}/{r['calls']}（{r['first_valid']/r['calls']:.1%}）",r['repaired_valid'],
         f"{r['final_valid']}/{r['calls']}",r['retries'],r['truncations']) for a,r in result.items()])
    lines += table(['新跑组','重试原因','次数'],[(LABEL[a],reason,n) for a,r in result.items() for reason,n in
                                                          (r['retry_reasons'] or {'无':0}).items()])
    lines += table(['新跑最终失败调用','原因'],[(f['id'],' / '.join(f['reasons'])) for r in result.values() for f in r['final_failures']]
                  or [('无','—')])
    lines += ['## 思考长度','']+table(['版本','遍','返回尝试数（含复用）','字符中位数（最小–最大）'],
        [(LABEL[a],p,n['count'],stats_text(n)) for a,s in thinking.items() for p,n in s.items()])
    lines += table(['版本','轨迹','调用数','第一遍来源','第一遍输入字符','第一遍思考字符','第二遍来源','第二遍输入字符','第二遍思考字符'],
        [(LABEL[a],alias,2,*[row[p][key] for p in PASSES for key in ('source','input_chars','thinking_chars')])
         for a,c in details.items() for alias,row in c.items()])
    lines += ['每次尝试的思考字符数记在 JSON 报告。','','## 程序核对','',
              '以下为冻结核对程序的合计。规整视图来自封存的程序规则，原始回执保持原样。','',
              '```json',json.dumps(checks,ensure_ascii=False,indent=2),'```','']
    lines += table(['轨迹','v2 第一遍','v2 第二遍','v4 原样第一遍','v4 原样第二遍','v4 规整第一遍','v4 规整第二遍'],
        [(a,*[problems[v][a][p] for v in ('v2','v4s_raw','v4s_normalized') for p in PASSES]) for a in cases])
    lines += ['表中为各条 `problems` 的条数。','','## 成本（新跑）','']
    lines += table(['版本','墙钟秒','单次中位秒','单次最长秒','输入 token','输出 token','思考 token','思考占比'],
        [(LABEL[a],num(r['wall_seconds']),num(r['latency']['median']),num(r['latency']['maximum']),r['input_tokens'],
          r['output_tokens'],r['reasoning_tokens'],pct(r['reasoning_share'])) for a,r in result.items()])
    lines += [f'整个新跑窗口 {combined:.2f} 秒。两组墙钟窗口重叠。输出 token 包含所有返回的尝试，思考 token 缺少服务用量时使用同模型 tokenizer 估算。','']
    metric_rows = [(LABEL[a],pct(r['accepted']/r['drafted'] if r['drafted'] else None),*[pct(x) for x in r['kv']]) for a,r in by_interval.items()]
    metric_rows += [('全程',pct(server['summary']['mtp_acceptance_rate']),*[pct(x) for x in server['summary']['peak_kv_fraction']])]
    lines += table(['同一副本采样区间','MTP 接受率','副本 1 KV 峰值','副本 2 KV 峰值'],metric_rows)
    lines += ['副本级指标按采样区间归类。两版同时运行的区间单列，不能归给某一个版本。','',
              '## GPU','',f"服务步骤 {done['service_step']} 已停。四卡停服后显存分别为 "
              +'、'.join(str(v) for v in gpu['after_mib'].values())+' MiB，与加载前一致，计算进程为 0。原作业 205054 保留。','']
    (ROOT/'REPORT_NARR4S20.md').write_text('\n'.join(lines),encoding='utf-8')


def package():
    desktop = Path('C:/Users/24413/OneDrive/Desktop').resolve(strict=True)
    target = desktop/'LedgerCredit_NARR4S20_FOR_CLAUDE.zip'
    pending = target.with_suffix('.zip.part')
    assert desktop.is_dir() and not target.exists() and not pending.exists()
    files = {p.relative_to(ROOT).as_posix():p for p in ROOT.rglob('*')
             if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts}
    hashes = {name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in files.items()}
    def listing(selected):
        return ''.join(f'{hashes[n]}  {n}\n' for n in sorted(selected))
    (ROOT/'SHA256SUMS').write_text(listing(files),encoding='utf-8',newline='\n')
    excluded = {'client_relay_r46.py','service_backend.py','stop_narr4s20.py','IDLE_PREFLIGHT.json','IDLE_AFTER_RUN.json',
                'IDLE_BEFORE_STOP.json','LIVE_METRICS.json','RUN.log','RESIDENT_READY_NARR4S20.json'}
    contents=set(files)-excluded
    with ZipFile(pending,'x',ZIP_DEFLATED,compresslevel=5) as archive:
        for name in sorted(contents):
            archive.write(files[name],name)
        archive.writestr('SHA256SUMS',listing(contents))
    with TemporaryDirectory(dir=ROOT,prefix='zip-verify-') as tmp, ZipFile(pending) as archive:
        root=Path(tmp).resolve()
        assert set(archive.namelist())==contents|{'SHA256SUMS'}
        assert all((root/n).resolve().is_relative_to(root) for n in archive.namelist())
        archive.extractall(root)
        assert (root/'SHA256SUMS').read_text(encoding='utf-8')==listing(contents)
        assert all(hashlib.sha256((root/n).read_bytes()).hexdigest()==hashes[n] for n in contents)
    pending.replace(target)
    print(f'Run checksum verified for {len(files)} files; extracted and verified ZIP ({len(contents)} files).')


if __name__=='__main__':
    main()
    package()

