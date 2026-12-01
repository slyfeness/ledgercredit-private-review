from collections import Counter
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import json

from run_narr42 import PASSES, verify
from request_narr42 import ROOT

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


def main():
    sealed = verify()
    cases = sealed["cases"]
    rows = [read(ROOT/'RAW'/'narr'/p/f'{case}.json') for case in cases for p in PASSES]
    done = read(ROOT/'RUN_DONE.json')
    assert len(rows)==done['formal_calls']==40 and done['render_exit']==0
    assert all(r['needs_sha256'] == sealed['needs'][f"RAW/needs/{r['trajectory']}.json"] for r in rows)
    tokens = {(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/'REASONING_TOKENS.json')}
    result = summarize(rows,tokens)
    checks = read(ROOT/'OUT/NARR42_CHECKS.json')
    server = read(ROOT/'SERVER_METRICS.json')['summary']
    gpu = read(ROOT/'GPU_IDLE_AFTER_NARR42.json')
    assert gpu['model_stopped'] and gpu['matches_idle_baseline']

    by_pass = {p:duration([a['reasoning_chars'] for r in rows if r['pass_id']==p for a in r['attempts']
                          if a['finish_reason'] is not None]) for p in PASSES}
    by_case = {}
    for case in cases:
        by_case[case] = {}
        for row in (r for r in rows if r['trajectory']==case):
            p = row['pass_id']
            by_case[case][p] = dict(valid=row['valid'],input_chars=row['input_chars'],retries=row['retries'],
                                   final_reasoning_chars=row['reasoning_chars'] if row['finish_reason'] is not None else None,
                                   attempt_reasoning_chars=[a['reasoning_chars'] if a['finish_reason'] is not None else None for a in row['attempts']],
                                   problems=len(checks['per_trajectory'][p][case]['problems']))
    claim_checks_missing = [r['call_id'] for r in rows if isinstance(r['parsed'],dict) and 'claim_checks' not in r['parsed']]
    invalid_kind = sum(e.get('kind') not in ('本次新内容','旧证据') for r in rows
        for st in (r.get('parsed') or {}).get('steps',[]) if isinstance(st,dict)
        for e in st.get('evidence',[]) if isinstance(e,dict))
    fragment_audit=read(ROOT/'INPUT_FRAGMENT_AUDIT.json')
    normalized = checks['normalized_totals']
    normalized_problems = {p:{a:len(v['problems']) for a,v in rs.items()}
                           for p,rs in checks['per_trajectory_normalized'].items()}
    write(ROOT/'REPORT_NARR42.json',dict(run=done,results=result,hashes_ok=dict(plan=34,inputs=20,needs=20),
        claim_checks_missing=claim_checks_missing,invalid_evidence_kind=invalid_kind,input_fragment_audit=fragment_audit,reasoning_chars=by_pass,cases=by_case,
        per_pass_totals=checks['per_pass_totals'],normalized_totals=normalized,normalized_problems=normalized_problems,
        gpu=gpu,server_metrics=server,service=dict(model='Qwen3.8-27B',replicas=2,tp=2,mtp=2,cuda_graph_cap=512,
              context=98304,max_tokens='min(49152,98304-prompt_tokens-512)',thinking=True,temperature=.6,top_p=.95)))

    pct = lambda v: f'{v:.2%}' if v is not None else '—'
    number = lambda v: f'{v:,.2f}' if v is not None else '—'
    lines = [INTRO,'','# narr v4.2 运行回执','',
             '20 条轨迹各跑两遍，40 个新请求。34 个封存文件、20 条输入和 20 份需求副本的哈希均已逐个核对。Qwen3.8-27B 双 TP2，MTP=2，CUDA 图捕获上限 512。','']
    lines += table(['调用','首次有效','靠修复才有效','最终有效','重试','截断'],[(40,
        f"{result['first_valid']}/40（{result['first_valid']/40:.1%}）",result['repaired_valid'],
        f"{result['final_valid']}/40",result['retries'],result['truncations'])])
    lines += table(['重试原因','次数'],(result['retry_reasons'] or {'无':0}).items())
    lines += table(['最终失败调用','原因'],[(r['id'],' / '.join(r['reasons'])) for r in result['final_failures']] or [('无','—')])
    lines += [f'有效 JSON 中缺 claim_checks 的份数为 {len(claim_checks_missing)}。','']
    lines += [f'证据 kind 不合法 {invalid_kind} 条。', '',
              '## 原始返回片段核实', '',
              '20 条原始日志均已找到且通过来源哈希核验。全文逐字比较，按工具返回的每次出现计数。该统计描述日志返回，不代表语义进展或实际采用。', '',
              '完整文档编号相同的重复返回 374 次，与首次正文不同为 0 次；去除末尾数字 @offset 后，同一文档重复返回 384 次，其中与首次片段不同为 10 次。输入保持封存版本，详见 INPUT_FRAGMENT_AUDIT.json。','']
    if claim_checks_missing:
        lines += ['缺字段调用：'+'、'.join(claim_checks_missing),'']
    lines += ['## 思考长度',''] + table(['遍','返回尝试数','字符中位数（最小–最大）'],
                                         [(p,v['count'],stats_text(v)) for p,v in by_pass.items()])
    lines += table(['轨迹','调用次数','第一遍输入字符','第二遍输入字符','第一遍思考字符','第二遍思考字符'],
                   [(case,len(v),*[v[p][k] for k in ('input_chars','final_reasoning_chars') for p in PASSES]) for case,v in by_case.items()])
    lines += ['每次尝试的思考字符数见 JSON 报告。','','## 程序核对','',
              '以下为 `NARR42_CHECKS.json` 的全部 `per_pass_totals` 和 `normalized_totals`。','','```json',
              json.dumps({k:checks[k] for k in ('per_pass_totals','normalized_totals')},ensure_ascii=False,indent=2),'```','']
    lines += table(['轨迹','原样第一遍','原样第二遍','规整第一遍','规整第二遍'],[(case,*[v[p]['problems'] for p in PASSES],*[normalized_problems[p][case] for p in PASSES]) for case,v in by_case.items()])
    lines += ['## 成本',''] + table(['墙钟秒','单次中位秒','单次最长秒','输入 token','输出 token','思考 token','思考占比','输出 token/秒'],
        [(number(result['wall_seconds']),number(result['latency']['median']),number(result['latency']['maximum']),
          result['input_tokens'],result['output_tokens'],result['reasoning_tokens'],pct(result['reasoning_share']),
          number(result['output_tokens_per_second']))])
    lines += [f"MTP 接受率 {pct(server['mtp_acceptance_rate'])}。两副本 KV 峰值分别为 " + '、'.join(pct(v) for v in server['peak_kv_fraction']) + '。',
              '墙钟从首个正式请求发出算到最后完成。token 计入所有返回的尝试。服务未给出思考 token 时，用同模型 tokenizer 估算。','']
    lines += ['## GPU','',f"模型服务步骤 {done['service_step']} 已停，原四卡作业仍在。四卡空闲显存分别为 " +
              '、'.join(str(v) for v in gpu['after_mib'].values())+' MiB，与加载前一致。GPU 计算进程为 0。','']
    (ROOT/'REPORT_NARR42.md').write_text('\n'.join(lines),encoding='utf-8')


def package():
    desktop = Path('C:/Users/24413/OneDrive/Desktop').resolve(strict=True)
    target = desktop/'LedgerCredit_NARR42_FOR_CLAUDE.zip'
    pending = target.with_suffix('.zip.part')
    assert desktop.is_dir() and not target.exists() and not pending.exists()
    files = {p.relative_to(ROOT).as_posix():p for p in ROOT.rglob('*')
             if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts}
    hashes = {name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in files.items()}
    def listing(selected):
        return ''.join(f'{hashes[n]}  {n}\n' for n in sorted(selected))
    (ROOT/'SHA256SUMS').write_text(listing(files),encoding='utf-8',newline='\n')
    exclude = {'serve_r46.sh','smoke_r46.py','relay_r46.py','client_relay_r46.py','service_backend.py','stop_narr42.py',
               'upload.sftp','IDLE_PREFLIGHT.json','IDLE_AFTER_RUN.json','IDLE_BEFORE_STOP.json','LIVE_METRICS.json',
               'RUN.log','RESIDENT_READY_NARR42.json'}
    contents = set(files) - exclude
    with ZipFile(pending,'x',ZIP_DEFLATED,compresslevel=5) as archive:
        for name in sorted(contents):
            archive.write(files[name],name)
        archive.writestr('SHA256SUMS',listing(contents))
    with TemporaryDirectory(dir=ROOT,prefix='zip-verify-') as tmp, ZipFile(pending) as archive:
        root = Path(tmp).resolve()
        assert set(archive.namelist()) == contents | {'SHA256SUMS'}
        assert all((root/n).resolve().is_relative_to(root) for n in archive.namelist())
        archive.extractall(root)
        assert (root/'SHA256SUMS').read_text(encoding='utf-8') == listing(contents)
        assert all(hashlib.sha256((root/n).read_bytes()).hexdigest()==hashes[n] for n in contents)
    pending.replace(target)
    print(f'Run checksum: {len(files)} files. ZIP extracted and verified: {len(contents)} files at {target}')


if __name__=='__main__':
    main()
    package()

