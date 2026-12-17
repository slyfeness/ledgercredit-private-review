"""Materialize only aggregate timing, capacity and independent verification data."""
import os, json,statistics,hashlib
from pathlib import Path
from collections import Counter
y=Path(os.environ['OUT'])
def load(f):return json.loads((y/f).read_text())
def save(f,obj):(y/f).write_text(json.dumps(obj,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def sha(f):return hashlib.sha256((y/f).read_bytes()).hexdigest()
files=['cycle/'+f for f in ['cycle.py','cycle.patch','judge_sleep9.py','nodecpu.py','switch9.py']]
files+=['DEVIATION_TABLE.md','CYCLES.json','cyclepost.py']
summary={}
for f in sorted(y.glob('cycle-*/RUNTIME.json')):
    obj=load(f)
    if obj['method'] not in ('CW-GRPO','EG-GRPO'):continue
    name=obj['method']+' '+obj['size']
    es=obj['lifecycle']
    cold=es[0]
    assert cold['op']=='load'
    vals=[]
    for e in es:
        if e['op'] not in ('wake','sleep'):continue
        aa=[int(e['before'][i]) for i in ('3','7')]
        bb=[int(e['after'][i]) for i in ('3','7')]
        vals.append(dict(op=e['op'],step=e['step'],engine=e['seconds'],wall=e['wall'],
           delta_mib=[b-a for a,b in zip(aa,bb)],
           vs_preload_mib=[b-int(cold['before'][i]) for i,b in zip(('3','7'),bb)]))
    z=obj['steps'][-1]
    summary[obj['label']]=dict(method=name,events=vals,step2=z['measured']['timings']['step'],wait=z['controller_wait_s'],
        measured_without_switch=z['wall_minus_switch_s'],first_load_s=cold['seconds'])
save('CYCLES.json',summary)
rows=['# 四卡分时和方法差异','','| 对象 | 本轮做法 | 依据与限制 |','|---|---|---|',
'| GRPO、GiGPO | 四卡策略训练，无评分服务 | 复用相同配置的原始四卡批次，不人为加入空等时间。 |',
'| CW、EG | 与 GRPO、GiGPO 同为四卡策略训练。评分时临时使用其中两卡，评分后让出显存。 | 在同一个四进程组内切换，未增减样本或修改优化器。四卡与原来两卡的归约顺序可能有浮点差异，检查 A 和 B 分步列出。 |',
'| Judge | Qwen3.8-27B TP2，评分服务使用 vLLM 的一级休眠，下一次评分前才唤醒。SGLang 负责策略采样。 | 休眠卸载权重并丢弃 KV，保留进程。最后一步用完即关闭，若有额外离线重放则先休眠，重放后关闭。 |',
'| CW | 保持思考和 D 解析，取首个无歧义评分，失败才重试。 | 统计从第一次请求到最后一次回复的墙钟。 |',
'| EG | 结局评分关闭思考，32 并发，无读取超时，保留原生工具解析和惩罚参数。 | 证据为 PLACEHOLDER。另用首步检索结果和训练题支持段落计时，不写回奖励，不作正式算法成绩。 |',
'| 分卡取舍 | 两卡训练的 9B 已启用优化器卸载，仍在 AdamW 的开方临时分配时失败。三卡方案未跑。 | 128 条、64 条 mini 均不能三等分。补样本会改变组统计或训练权重，没有采用。 |',
'','## 服务切换实测','','| 运行 | 步 | 动作 | 引擎 s | 控制墙钟 s | 3/7 卡整卡占用变化 MiB | 操作后相对首次加载前 MiB |',
'|---|---:|---|---:|---:|---:|---:|']
def both(x):return '/'.join(f'{v:+d}' for v in x)
for k,s in summary.items():
    for e in s['events']:
        rows.append(f"| {k} | {e['step']} | {e['op']} | {e['engine']:.3f} | {e['wall']:.3f} | {both(e['delta_mib'])} | {both(e['vs_preload_mib'])} |")
rows+=['','显存用切换前后整卡快照相减。跨步时训练进程的缓存也会变化，不能把相对初始值的差额全部归给 Judge。第 3 次唤醒仅用于离线重放。进程内操作、调度调用和训练实际等待为三种口径，不能相加。']

rows+=['','EG 9B 初次运行中，独立调度目录缺少原始图 6 模板，采样后在加载模板时退出。未执行结局评分或参数更新。按原文件 SHA-256 核验恢复后重试，散列值为 `d06d1c34ae6ec8bcbd693420f951c4d9388d4cae0036b2a59fa8bfe5ffe858bf`。']
if (y/'ev/OFF.json').is_file():
    er=load('ev/OFF.json'); sr=load('ev/SOURCE.json')
    records=er['rows']
    assert len(records)==128
    statuses=Counter(r['status'] for r in records)
    adj=dict(verified_source=sr,wall=er['wall'],max_s=max(r['seconds'] for r in records),status=statuses,
             concurrency=er['concurrency'],digest=sha('ev/OFF.json'),enable_thinking=False,read_timeout=None)
    save('EG9_EVIDENCE.json',adj)
    files+=['EG9_EVIDENCE.json','ev/ev_off.py','ev/prepare_evidence.py']
    rows+=['','## EG 独立重放','',f"9B 首步 16 题共 128 条，独立证据匹配耗时 {adj['wall']:.2f} 秒，最长 {adj['max_s']:.2f} 秒，结构可解析 {statuses['ok']}/128。详见 [证据匹配汇总](EG9_EVIDENCE.json)。此项在两步结束后单独计时。"]
if (y.parent/'EG_JUDGE_OFF/OUTCOME_OFF.json').is_file():
    a=load('../EG_JUDGE_OFF/OUTCOME_OFF.json')
    a.pop('pairs',None)
    save('EG4_OUTCOME_REPLAY.json',a)
    files.append('EG4_OUTCOME_REPLAY.json')
    rows+=['',f"4B 原 128 条结局输入不开思考重放耗时 {a['wall']:.2f} 秒，最长 {a['longest']:.2f} 秒，可解析 {a['parsed']}/128，其中与开启思考相同 {a['matched']}/{a['parsed']}。[结局重放汇总](EG4_OUTCOME_REPLAY.json)。"]
(y/'DEVIATION_TABLE.md').write_text('\n'.join(rows)+'\n')
with (y/'notes.md').open('a') as f:
    f.write('\n\n见[四卡分时、Judge 休眠与唤醒、独立重放及偏离记录](DEVIATION_TABLE.md)。\n')
with (y/'additions.txt').open('a') as f:f.write('\n'.join(files)+'\n')
