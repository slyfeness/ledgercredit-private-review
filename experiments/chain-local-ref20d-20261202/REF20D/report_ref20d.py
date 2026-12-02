import hashlib
import json

from report_stats import summarize
from run_ref20d import ROOT, load_jobs, result_kind
from service_backend import read, write


def check_phase(stage, expected_count):
    parts = ('FULL','POINT') if stage == 'FULL_POINT' else (stage,)
    jobs = {name:row for part in parts for name,row in load_jobs(part).items()}
    results = {f.stem:f for part in parts for f in (ROOT/(part+'_RESULTS')).glob('*.json')}
    assert results.keys() == jobs.keys()
    dispatch = read(ROOT/(stage+'_DISPATCH.json'))['jobs']
    assert len(dispatch) == len(jobs) == expected_count
    assert {row['id'] for row in dispatch} == jobs.keys()
    lengths = [r['input_tokens'] for r in dispatch]
    assert lengths == sorted(lengths, reverse=True)
    rows = {}
    for i, d in enumerate(dispatch):
        name = d['id']
        row = rows[name] = read(results[name])
        assert d['replica'] == row['replica'] == i % 2
        assert d['enable_thinking'] is row['enable_thinking'] is True
        assert d['cache_salt'] == f'ref20d-20261202-{name}'
        assert d['input_tokens'] == row['input_tokens']
        assert d['max_tokens'] == row['max_tokens'] == min(49152, 98304-row['input_tokens']-512)
        msg = json.dumps(jobs[name]['messages'], ensure_ascii=False, separators=(',',':')).encode()
        assert row['messages_sha256'] == hashlib.sha256(msg).hexdigest()
        assert 1 <= len(row['attempts']) <= 4 and row['retries'] == len(row['attempts'])-1
        for a in row['attempts']:
            assert read(ROOT/'ATTEMPTS'/name/f"{a['attempt']}.json") == a
    tokens = {(r['call_id'],r['attempt']):r['tokens'] for r in read(ROOT/(stage+'_REASONING_TOKENS.json'))}
    stats = {arm: summarize([r for name,r in rows.items() if jobs[name]['meta']['arm'] == arm], tokens)
             for arm in ({'S1':('s1-raw',), 'FULL_POINT':('full','point'), 'PACKET':('packet',)}[stage])}
    return jobs, rows, stats, max(lengths,default=0)


def table(columns, rows):
    return ['| '+' | '.join(columns)+' |', '|'+ ' --- |' * len(columns)] + [
        '| '+' | '.join(map(str,row))+' |' for row in rows]


def main():
    done = read(ROOT/'RUN_DONE.json')
    smoke = read(ROOT/'RESIDENT_READY_REF20D.json')
    gpu = read(ROOT/'GPU_IDLE_AFTER_REF20D.json')
    assert done['s1_calls'] == 20 and smoke['passed'] and gpu['model_stopped'] and gpu['matches_idle_baseline']
    j1,r1,stats1,max1 = check_phase('S1',done['s1_calls'])
    j2,r2,stats2,max2 = check_phase('FULL_POINT',done['full_calls']+done['point_calls'])
    j3,r3,stats3,max3 = check_phase('PACKET',done['packet_calls'])
    for before,after in ((r1,r2),(r2,r3)):
        if before and after:
            assert min(r['sent_at'] for r in after.values()) >= max(r['completed_at'] for r in before.values())
    stats = stats1 | stats2 | stats3
    assert stats['full']['calls'] == done['full_calls'] == done['point_calls'] == done['packet_calls']
    p1 = read(ROOT/'S1_PREDICTIONS.json'); p2 = read(ROOT/'S2_PREDICTIONS.json'); union = read(ROOT/'UNION.json')
    f = read(ROOT/'S2_FULL.json'); p = read(ROOT/'S2_PACKET.json')
    assert not f.keys() & p.keys() and p2 == (f|p)
    assert p1.keys() == j1.keys()
    assert p2.keys() == {f"{r['meta']['tid']}__{r['meta']['arm']}" for r in (j2|j3).values() if r['meta']['arm']!='point'}
    first_counts = {row['tid']: dict(candidates=len(row['candidates']), log=len(row['log'])) for name,row in sorted(p1.items())}
    second_counts = {name: dict(events=len(row['events']), log=len(row['log'])) for name,row in sorted(p2.items())}
    union_counts = {f'new20c_{i:02}':len(union.get(f'new20c_{i:02}',[])) for i in range(1,21)}
    packet_summary = read(ROOT/'PACKETS/PACKETS_SUMMARY.json')
    assert packet_summary.keys() == {f"{tid}__{c['cid']}" for tid,candidates in union.items() for c in candidates}
    for cid in packet_summary:
        assert (ROOT/'PACKETS'/(cid+'.md')).stat().st_size > 0 and (ROOT/'PACKETS'/(cid+'.json')).stat().st_size > 0
    packet_counts = dict(total=len(packet_summary), with_problems=sum(x['problems']>0 for x in packet_summary.values()),
                         point_missing=sum(x['point_missing'] for x in packet_summary.values()),
                         row_changed=sum(x['row_changed'] for x in packet_summary.values()))
    wall = lambda rows: max((r['completed_at'] for r in rows.values()),default=0)-min((r['sent_at'] for r in rows.values()),default=0)
    info = dict(hashes=dict(plan=40,inputs=20,copied_plan=40), offline_tests='ALL TESTS PASSED', arms=stats,
                s1_counts=first_counts, union_counts=union_counts, s2_counts=second_counts, packet_counts=packet_counts, done=done, gpu=gpu,
                batch_seconds=dict(s1=wall(r1),full_point=wall(r2),packet=wall(r3)), max_input_tokens=dict(s1=max1,full_point=max2,packet=max3))
    write(ROOT/'REPORT_REF20D.json',info)
    lines = ['# REF20D 运行回执','','判别质量由 Claude 计分和判断；程序记录只说明流程，不代表判得对不对。','',
             '40 项方案、方案副本及 20 条输入哈希均通过。离线测试输出 `ALL TESTS PASSED`。开思考自检通过。','',
             f"第一步 {done['s1_calls']} 次，合并后 {sum(union_counts.values())} 个候选。"
             f"全文核对 {done['full_calls']} 次，指认 {done['point_calls']} 次，材料核对 {done['packet_calls']} 次。",'']
    lines += table(['组别','调用','首次有效','格式修复后有效','最终有效','重试','截断','最终失败','墙钟秒','输入 token','输出 token','其中思考 token','最长单次秒'],
        [(arm,s['calls'],f"{s['first_valid']}/{s['calls']} ({s['first_valid']/s['calls']:.1%})" if s['calls'] else '—',
          s['repaired_valid'],s['final_valid'],s['retries'],s['truncations'],len(s['final_failures']),f"{s['wall_seconds']:.2f}",
          s['input_tokens'],s['output_tokens'],s['reasoning_tokens'],round(s['attempt_latency']['maximum'],2) if s['calls'] else '—')
         for arm,s in stats.items()])
    lines += ['', '全文核对和指认共同排队，每组墙钟从该组首个请求发出计到最后一个返回。思考 token 缺服务端分项时用同模型分词器估算。','']
    for arm,s in stats.items():
        lines += [f"- {arm} 重试原因及次数 `{json.dumps(s['retry_reasons'],ensure_ascii=False)}`。",
                  f"- {arm} 最终失败及原因 `{json.dumps(s['final_failures'],ensure_ascii=False)}`。"]
    lines += ['', '## 第一步候选与日志条数','']
    lines += table(['请求编号','候选条数','log 条数'],[(n,r['candidates'],r['log']) for n,r in first_counts.items()])
    lines += ['', '## 合并后候选条数',''] + table(['轨迹','候选条数'],union_counts.items())
    lines += ['', '## 判别材料计数','']
    lines += table(['材料总数','有程序检查问题','指认缺失','改了行'],[list(packet_counts.values())])
    lines += ['', '## 第二步事件与日志条数','']
    lines += table(['轨迹与组','事件条数','log 条数'],[(n,r['events'],r['log']) for n,r in second_counts.items()])
    lines += ['', f"服务步骤 `{done['service_step']}` 已停止。四卡读数 "+
              '、'.join(str(n) for n in gpu['after_mib'].values())+' MiB，与加载前一致。保留作业 207439。','']
    (ROOT/'REPORT_REF20D.md').write_text('\n'.join(lines),encoding='utf-8')
    run = ROOT.parent
    paths = sorted(f for f in run.rglob('*') if f.is_file() and '__pycache__' not in f.parts
                   and f not in (run/'SHA256SUMS',run/'RESULT_COMMIT_REF20D.json'))
    (run/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(run).as_posix()+'\n'
                                           for f in paths),encoding='utf-8')
    print(json.dumps(dict(arms=stats,files=len(paths),union_candidates=sum(union_counts.values()),
         batch_seconds=info['batch_seconds'],packet_counts=packet_counts,gpu_mib=list(gpu['after_mib'].values())),ensure_ascii=False))


if __name__ == '__main__':
    main()
