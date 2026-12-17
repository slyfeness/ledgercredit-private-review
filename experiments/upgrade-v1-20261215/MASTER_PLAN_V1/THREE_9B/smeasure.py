"""Two controlled GRPO probes. Do not infer other methods' timings."""
from pathlib import Path
import os,json,re
p=Path(os.environ['OUT']);d=Path(os.environ['DATA'])
def load(k):return json.loads((p/k).read_text())
def line(m):return m['measured']['timings']
trials=[('9B','50','three9/GRPO-9B/attempt-1','策略显存比例从 0.38 调至 0.50'),('4B','30','01-projection/GRPO-4B/attempt-1','关闭 actor 参数、优化器与 ref 参数的手动卸载')]
res={};files=['SPEED.md','smeasure.py','sweep.py','SWEEP.json']
lines=['# 逐项速度测试','','四卡 GRPO 作为共用引擎的探针。两步，按第二步报告，独立生成的数据长度不固定。采样吞吐包含工具调用等等待。对没有实测的组合不给出加速倍数。']
for size,mem,base,op in trials:
    t=f'cycle-speed{size}-{mem}-0'
    sub=t+'-'+size
    f=p/sub/'RUNTIME.json'
    if not f.exists():continue
    data=load(sub+'/RUNTIME.json')
    for st in data['steps']:st.pop('proc_mib',None)
    f.write_text(json.dumps(data,indent=1)+'\n')
    files.extend(sub+'/'+k for k in ('GRPO-1-B.json','GRPO-2-B.json','RUNTIME.json'))
    before=load('STATS.json')['GRPO'] if size=='9B' else load('FOUR_GPU.json')['GRPO 4B']['reused']
    case=d/t/('GRPO-'+size)/'attempt-1'
    def caps(k):
        log=(k/'train.raw').read_text(errors='replace')
        return sorted([list(map(int,x)) for x in re.findall('max_total_num_tokens=([0-9]+), [^\\n]*?max_running_requests=([0-9]+)',log)])
    main=before['steps'][1];z=data['steps'][1]
    dt=line(main)['step']-line(z)['step'];orig=line(main)['step']
    res[t]=dict(base=caps(d/base),trial=caps(case),seconds_saved=dt,ratio=dt/orig)
    lines+=['',f'## {size} {op}','','| 组别 | 步 | 采样 | 旧策略 | 参考 | 更新 | 整步 s | 生成数 | token/s | Δlogp 均值/P95/最大 | ID 匹配 | 位置错位 | 卡 1/2/3/7 峰值 MiB |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---|']
    for name,stats in [('原设置',before),('试验',data)]:
        for el in stats['steps']:
            v=el['measured'];tt=v['timings'];l=v['logprob'];r=el['rollout']
            assert v['total_ids']==v['matched_ids']==r['native_ids']==r['matched_ids'] and not r['position']['misaligned_tokens']
            assert l['mean']<=0.03 and l['p95']<=0.15
            lines.append(f"| {name} | {v['step']} | "+' | '.join(f"{tt[h]:.2f}" for h in ('gen','old_log_prob','ref','update_actor','step'))+f" | {v['total_ids']} | {v['total_ids']/tt['gen']:.1f} | "+'/'.join(f"{l[b]:.5f}" for b in ('mean','p95','max'))+f" | {v['matched_ids']}/{v['total_ids']} | 0 | "+'/'.join(map(str,el['peak_mib'].values()))+' |')
    lines+=['',f"相对原设置，整步增加 {-dt:.2f} 秒（{-dt/orig:.2%}），采样增加 {line(z)['gen']-line(main)['gen']:.2f} 秒。检查 B 见[首步]({sub}/GRPO-1-B.json)与[第二步]({sub}/GRPO-2-B.json)，[配置与计时]({sub}/RUNTIME.json)。"]
(p/'SWEEP.json').write_text(json.dumps(res,indent=1)+'\n')
(p/'SPEED.md').write_text('\n'.join(lines)+'\n')
with (p/'notes.md').open('a') as f:f.write('\n[共用引擎小测](SPEED.md)\n')
with (p/'additions.txt').open('a') as f:f.write('\n'.join(files)+'\n')
