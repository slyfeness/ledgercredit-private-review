"""Reconcile the measured step timings for the shared four-rank schedule."""
import json,os,hashlib
from pathlib import Path
from collections import Counter
y=Path(os.environ['OUT'])
d=Path(os.environ['DATA'])
exec((y/'stats9.py').read_text().split("allstats={}")[0])
doc=read(y/'STATS.json')
info={}
def from_case(trial,key,at):
    path=d/trial/(key+'-4B')/f'attempt-{at}'
    assert read(path/'STATUS.json')['status']=='completed'
    cfg=read(path/'LAUNCH.json')['overrides']
    vals=lines(path/'metrics.jsonl')
    data=lines(path/'rollout-receipts.jsonl')
    assert len(vals)==len(data)==2
    base={k:v for k,v in cfg.items() if k in ('trainer.n_gpus_per_node','actor_rollout_ref.rollout.gpu_memory_utilization','actor_rollout_ref.actor.fsdp_config.param_offload','actor_rollout_ref.actor.fsdp_config.optimizer_offload')}
    out=dict(method=key,config=base,source=trial,metrics_sha256=sha(path/'metrics.jsonl'),steps=[])
    for m,r in zip(vals,data):
        assert m['matched_ids']==m['total_ids']==r['matched_ids']==r['native_ids'] and r['position']['misaligned_tokens']==0
        assert m['logprob']['mean']<=.03 and m['logprob']['p95']<=.15
        out['steps'].append(dict(measured=m,peak_mib=peak(path,m),rollout=r))
    return out
rows=['## 四卡训练对照','','每步 16×8。下表以第 2 步为主，含等待、显存切换和导出。评分列为实际请求时间，已计入整步。EG 证据仅为占位，另行重放的耗时不计入训练。','','| 模型 | 方法 | 训练卡 | 第 1 步 s | 第 2 步 s | 采样 | 旧策略 | 参考 | 更新 | Judge | 切换等待 | 第 2 步峰值 MiB，卡 1/2/3/7 |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|']
for size in ['9B','4B']:
 for method in ('GRPO','CW-GRPO','EG-GRPO','GiGPO'):
    if method in ('GRPO','GiGPO'):
        if size=='9B':s=doc[method]
        elif method=='GRPO':s=from_case('01-projection',method,1)
        else:s=from_case('gi-55536',method,2)
    else:
        key=('cw' if method=='CW-GRPO' else 'eg')+size[0]
        f=y/('cycle-'+key+('r' if key=='eg9' else '')+'-'+size)/'RUNTIME.json'
        if not f.exists():continue
        s=read(f)
    assert int(s['config']['trainer.n_gpus_per_node'])==4
    steps=s['steps']; z=steps[1]
    j=z['cw']['judge_span_s'] if 'cw' in z else z['eg']['seconds'] if 'eg' in z else None
    v=z['measured']['timings']
    nums=[steps[0]['measured']['timings']['step']]+[v.get(k) for k in ('step','gen','old_log_prob','ref','update_actor')]+[j,z.get('controller_wait_s')]
    rows.append(f'| {size} | {method} | 4 | '+' | '.join('—' if x is None else f'{x:.2f}' for x in nums)+' | '+'/'.join(map(str,z['peak_mib'].values()))+' |')
    info[method+' '+size]=dict(step1=nums[0],step2=nums[1],training_gpus=4,judge_tp=2 if j else None,judge=j,switch=nums[-1],step2_peaks=z['peak_mib'])
    if size=='4B' and not j: info[method+' '+size]['reused']=s
rows+=['','GRPO 和 GiGPO 沿用同设置的四卡批次。4B GRPO 有首步逐 token 核验，4B GiGPO 的本次迁移历史批次只有检查 A，旧 V1 的复算不能代替它。9B 四种方法使用迁移后的批次。原始汇总见 [FOUR_GPU.json](FOUR_GPU.json)。']
if 'CW-GRPO 9B' in info:
    old=read(y/'four/RUNTIME.json')['steps'][1]
    new=read(y/'cycle-cw9-9B/RUNTIME.json')['steps'][1]
    a,b=(s['measured']['timings']['step'] for s in (old,new))
    diff=old['controller_wait_s']-new['controller_wait_s']
    rows+=['',f"CW 9B 第 2 步从 {a:.2f} 秒降至 {b:.2f} 秒（{a/b:.2f} 倍）。总差 {a-b:.2f} 秒，其中等待服务少 {diff:.2f} 秒。两次评分任务分别为 {old['cw']['tasks']} 和 {new['cw']['tasks']} 项，评分本身相差 {old['cw']['judge_span_s']-new['cw']['judge_span_s']:.2f} 秒。控制信号也从共享文件轮询改为节点就地通知，无法将全部时间差归因于休眠。"]
rows+=['','### 4B 旧两卡运行的计算阶段','','| 方法 | 训练卡 | 旧策略 s | 参考 s | 更新 s | 整步 s |','|---|---:|---:|---:|---:|---:|']
for key,method in [('cw-judge-d','CW-GRPO'),('eg-d','EG-GRPO')]:
    prev=from_case(key,method,1)
    info[method+' 4B prior']=prev
    a=prev['steps'][1]['measured']['timings']
    rows.append('| '+method+' | 2 | '+' | '.join(f'{a[f]:.2f}' if f in a else '—' for f in ['old_log_prob','ref','update_actor','step'])+' |')
rows+=['','旧 CW 4B 尚未使用本次优势加速，旧 EG 4B 结局 Judge 开思考。两卡运行只作历史背景，不能作为单独改变卡数的对照。']
save(y/'FOUR_GPU.json',info)
(y/'summary.md').write_text('\n'.join(rows)+'\n')
with (y/'additions.txt').open('a') as f:f.write('summary.md\nFOUR_GPU.json\ncombined.py\n')
