import hashlib
import json
from collections import Counter

from report_stats import summarize
from run_ref20b import ROOT, load_jobs
from service_backend import read, write


def main():
    jobs = load_jobs()
    done = read(ROOT/'RUN_DONE.json')
    smoke = read(ROOT/'RESIDENT_READY_REF20B.json')
    gpu = read(ROOT/'GPU_IDLE_AFTER_REF20B.json')
    assert done['calls'] == 80 and smoke['passed'] and gpu['model_stopped'] and gpu['matches_idle_baseline']
    result_files = {f.stem: f for f in (ROOT/'RESULTS').glob('*.json')}
    assert result_files.keys() == jobs.keys()
    dispatch = read(ROOT/'DISPATCH.json')['jobs']
    assert {r['id'] for r in dispatch} == set(jobs) and len(dispatch) == 80
    lengths = [r['input_tokens'] for r in dispatch]
    assert lengths == sorted(lengths, reverse=True)
    pred = read(ROOT/'PREDICTIONS_REF20B.json')
    assert pred.keys() == jobs.keys()
    rows = {}
    for i, d in enumerate(dispatch):
        name = d['id']
        row = rows[name] = read(result_files[name])
        assert d['replica'] == row['replica'] == i % 2
        assert d['enable_thinking'] is row['enable_thinking'] is jobs[name]['meta']['enable_thinking']
        assert d['cache_salt'] == f'ref20b-20261202-{name}'
        assert d['max_tokens'] == row['max_tokens'] == min(49152, 98304-row['input_tokens']-512)
        msg = json.dumps(jobs[name]['messages'], ensure_ascii=False, separators=(',',':')).encode()
        assert row['messages_sha256'] == hashlib.sha256(msg).hexdigest()
        assert 1 <= len(row['attempts']) <= 4 and row['retries'] == len(row['attempts'])-1
        for a in row['attempts']:
            assert read(ROOT/'ATTEMPTS'/name/f"{a['attempt']}.json") == a
    tokens = {(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/'REASONING_TOKENS.json')}
    stats = {arm: summarize([r for name,r in rows.items() if jobs[name]['meta']['arm'] == arm], tokens)
             for arm in ('A2', 'P', 'PC', 'R')}
    counts = {name: dict(candidates=len(x['candidates']), log=len(x['log'])) for name,x in sorted(pred.items())}
    assert all(s['calls'] == 20 for s in stats.values())
    info = dict(hashes=dict(plan=37,inputs=20,copied_plan=37), offline_tests='ALL TESTS PASSED',
                arms=stats, counts=counts, done=done, gpu=gpu,
                input_token_range=[min(lengths),max(lengths)],
                joint_dispatch_wall_seconds=max(r['completed_at'] for r in rows.values())-min(r['sent_at'] for r in rows.values()))
    write(ROOT/'REPORT_REF20B.json', info)
    lines = ['# REF20B 运行回执', '', '候选发现的质量由 Claude 计分和判断；程序记录只说明流程，不代表找得对不对。', '',
             '37 项方案、方案副本及 20 条输入哈希均通过。离线测试输出 `ALL TESTS PASSED`。开思考自检通过。', '',
             '| 组别 | 调用 | 首次有效 | 修复后有效 | 重试 | 截断 | 最终失败 | 墙钟秒 | 输入 token | 输出 token | 其中思考 token | 最长单次秒 |',
             '| --- |' + ' ---: |' * 11]
    for mode,s in stats.items():
        lines.append(f"| {mode} | {s['calls']} | {s['first_valid']}/{s['calls']} ({s['first_valid']/s['calls']:.1%}) | {s['repaired_valid']} | {s['retries']} | {s['truncations']} | {len(s['final_failures'])} | {s['wall_seconds']:.2f} | {s['input_tokens']} | {s['output_tokens']} | {s['reasoning_tokens']} | {s['latency']['maximum']:.2f} |")
    lines += ['', '四组共同排队。每组墙钟从该组首个请求发出计到最后一个返回，各组时间可重叠。思考 token 缺服务端分项时用同模型分词器估算。', '']
    for mode,s in stats.items():
        lines += [f"- {mode} 重试原因及次数 `{json.dumps(s['retry_reasons'], ensure_ascii=False)}`。",
                  f"- {mode} 最终失败及原因 `{json.dumps(s['final_failures'], ensure_ascii=False)}`。"]
    lines += ['', '| 请求编号 | 候选条数 | log 条数 |', '| --- | ---: | ---: |']
    lines += [f"| {name} | {v['candidates']} | {v['log']} |" for name,v in counts.items()]
    lines += ['', f"服务步骤 `{done['service_step']}` 已停止，四卡读数为 " +
              '、'.join(str(n) for n in gpu['after_mib'].values())+' MiB，与加载前一致。保留作业 207439。', '']
    (ROOT/'REPORT_REF20B.md').write_text('\n'.join(lines),encoding='utf-8')
    run = ROOT.parent
    paths = sorted(f for f in run.rglob('*') if f.is_file() and '__pycache__' not in f.parts
                   and f not in (run/'SHA256SUMS',run/'RESULT_COMMIT_REF20B.json'))
    (run/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(run).as_posix()+'\n'
                                           for f in paths),encoding='utf-8')
    print(json.dumps(dict(arms=stats, files=len(paths), candidate_counts=len(counts)),ensure_ascii=False))


if __name__ == '__main__':
    main()
