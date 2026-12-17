"""Render aggregate numbers from verified two-step receipts. Synthetic tests remain separate."""
import json, sys
from pathlib import Path
base=Path('staging/master_plan_v1')
origin=(base/'code/pad_report.md').read_text()
runs=[]
for f in sorted(base.glob('BENCH-*.json')):
    a=json.loads(f.read_text())
    if a['result']['status']!='completed' or len(a['stats'])!=2: continue
    runs.append((f,a))
order=['GRPO','CW-GRPO','EG-GRPO','GiGPO']
runs.sort(key=lambda x:(x[1]['profile'], x[1]['method'][-2:], order.index(x[1]['method'][:-3])))
def cell(x,d=2):
    return '—' if x is None else f'{x:.{d}f}'
def table(headers,rows):
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers),*rows])
speed=[]
shapes=[]
judge=[]
for f,a in runs:
    for t in a['stats']:
        name='[{} · {}]({})'.format(a['method'],a['profile'],f.name)
        if a['method'].startswith('EG-'): name+=' PLACEHOLDER'
        st=t['step']
        z=t['timings']
        p=t['position']
        q=t['logprob']
        nj=None
        if 'judge_counts' in t:
            m=t['judge_counts']
            nj=m.get('wall_seconds')
            judge.append([name,st,m['requests'],m['request_errors'],m['parse_failures'],m['fallback'],'—',cell(nj)])
        if 'outcome_judge' in t:
            m=t['outcome_judge']
            nj=m['seconds']
            judge.append([name,st,m['attempts'],m['errors'].get('request_or_schema',0),m['errors'].get('parse',0),'—',m['causes'] or 0,cell(nj)])
        speed.append([name,st,*[cell(z.get(k)) for k in ('step','gen','old_log_prob','ref','adv','update_actor')],cell(nj),
            '/'.join(str(t['peak_device_mib_sampled'].get(x,'—')) for x in ['1','2','3','7']),
            str(p['misaligned_tokens'])+'/'+str(p['valid_tokens']),f"{t['matched_ids']}/{t['total_ids']}",
            '/'.join(cell(q[x],5) for x in ('mean','p95','max'))])
        if 'shape' in t:
            v=t['shape']
            scales='/'.join(cell(a['actual_scale'],6) for a in t['accumulation'])
            shapes.append([name,st,v['real'],v['added'],v['padded'],cell(v['share']*100),v['per_rank'],str(t['accumulation'][0]['group_sizes']),scales,
                    v['upstream_added'],cell(v['upstream_share']*100),v['upstream_scale'][0]])
lines=['# 四种方法的复现与测速','',"""**EG-GRPO 4B 第 1 步在更新前停止。生成 ID 与位置全对，采样和训练重算的 |Δlogp| 均值 0.08099、P95 0.53996，均超过检查 A。GiGPO 的两项改动已做 CPU 验证，尚未进入正式两步。**

## EG 现场

[统计与最大 20 项](EG_STOP.json) · [只读汇总脚本](code/eg_stop.py) · [GiGPO 决策](DEVIATION_TABLE.md)

|项目|实测|
|---|---|
|作业步|227951.1503，静态配置 16×8、10 轮、10,000 token、上下文 65,536，parse=native，stop=fixed|
|轨迹|128 条，766 轮，0 轮触及单次上限，采样 204.18 秒，未知工具 1/671|
|结局|本地临时 Judge，128 次请求，44.14 秒，54 个 1、74 个 0，未剔除。证据仅为 PLACEHOLDER|
|位置与 ID|575,888 个有效位置错位 0，123,924 个生成 ID 全部相同|
|生成段 Δlogp 均值 / P95 / 最大|0.080994 / 0.539962 / 1.367173。门槛为均值 ≤ 0.03、P95 ≤ 0.15|
|峰值 MiB，卡 1 / 2 / 3 / 7|34,990 / 34,754 / 76,279 / 76,279。仅截至中断，含 Judge 与检索|
|停止点|旧策略重算后、优势计算前。没有反向传播、参数更新、检查 B 导出或可比较的整步用时|
|清理|2026-12-17 04:44:01 UTC 临时 Judge 227951.1472 关闭，04:44:04 检索关闭，四卡各 0 MiB。227951 保留，常驻 Judge 未启动|

**差异分布。** 只统计 response_mask=1 的生成目标，不含提示、工具返回与填充。最大项位于批内行 20（从 0 计），第 6 轮第 55 个生成 token，ID 16，距前一次工具段末尾 62 个 token，SGLang −2.3725，训练端 −1.0053。最大 20 项来自 19 行、覆盖第 1–9 轮，其中 4 项在首轮尚未取得工具返回。采样值高于重算 14 项、低于重算 6 项。这 20 项只占绝对差总和的 0.245%，少数极值无法解释整体差异。

**判断。** 同一引擎下 GRPO 与 CW-GRPO 4B 共四步的均值为 0.0110–0.0116、P95 为 0.0731–0.0764。EG 的两项统计约为对照的 7 倍。第 1 步尚未更新，排除了参数更新造成的策略漂移。现有证据优先指向检查双方使用了不同的概率分布。不能据此认定是 bf16 舍入，也不能仅凭最大差就认定是位置或优势算法错误。错误名 PADMASK_NUMERIC_STOP 是通用检查的历史名称。

**代码证据。** 下列行号对应 [停机时的 SHA-256](EG_STOP.json)。路径相对 upgrade-v1-20261215。

- GPU 作业的 RESOLVED_CONFIG.yaml 第 169–171、275 行，温度 1、top_k=20、top_p=0.95、presence_penalty=1.1。gpu-go2-fix2/work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py:524–537 先给默认值，再从配置复制 SGLang 支持的字段。945–949、1142–1155 发起生成并从引擎读取采样 logprob。
- cwsite/sglang/srt/sampling/penaltylib/presence_penalty.py:35–43 按已生成 token 设置惩罚。sampling/sampling_batch_info.py:235–263 应用偏置，model_executor/model_runner.py:2875、2905–2907 在 sampler 前调用。layers/sampler.py:103–121、154–178、208–226 表明即使取原始 logprob，也已经经过这项偏置。此次为 FlashInfer，不能直接把 top_k / top_p 的抽样过滤当成返回值的重新归一化。
- gpu-go2-fix2/work/CW-GRPO/verl/workers/actor/dp_actor.py:185–200 与 gpu-go2-fix2/code/head_adapter.py:22–30 对线性输出除温度后计算 logprob，没有按轮重放 presence penalty。若原分布对本轮已出现 token 集的总概率为 q，则该项引起的 logprob 变化为 −1.1 × 已出现指示量 − log(1−q+q·exp(−1.1))，可正可负，单独造成的绝对差最多 1.1。最大差 1.3672 超过这一上界，不能将全部误差归于该项。停机记录没有保存两侧全词表分布，无法对同一 token 直接消去这项残差。
- gpu-go2-fix2/code/gate.py:8–11、26、38 和 ray_trainer.py:1222–1227 在更新前执行检查 A。当前判据用于原始分布相同的路径是合理的，直接混比采样惩罚后和原始分布会引入系统差异。

**建议。** 保持 EG 的所有采样和训练参数不变，下一次只增设诊断，在 SGLang 应用偏置之前观测相同生成 ID 的原始 logprob，与原 actor 重算对照。同步保留实际采样值，分别量出惩罚与其余差异。先按原门槛复查同口径结果，不通过就继续排查。此次没有放宽阈值、关闭惩罚或修改训练损失。

## 执行边界

本次在 EG 首步按规定停止。GiGPO 的四卡补行及实际组数分母已写入 [合并补丁](GI_ENGINE.patch) 和 [CPU 用例](code/effect_cpu.py)。每步的行数、复制数、每卡虚拟组以及实际缩放由 [报告脚本](code/bench_report_v3.py) 读取。没有将历史样本或 CPU 用例写成 GiGPO 正式步记录。四套 9B、显存及 MTP 扫描、余下真实批次导出均未继续，不能宣布最快配置。

""",'## 已完成两步的实测','',f"截至本次提交，已有 {len(runs)} 组实测完成两步并通过检查 A。各用第 2 步计时，不据此比较独立算法优劣。",'',
'parse=native，stop=fixed，setting=per_method。16 题 × 8 条。时间单位为秒。四卡显存按物理卡 1、2、3、7 列出采样峰值，单位 MiB，含同时运行的临时 Judge 及检索。采样时间已含权重同步。第 1 步含首次编译及批次导出。','',
table(['配置','步','总计','采样','旧策略','ref','优势','更新','Judge','峰值','位置错位/有效','ID 匹配/总数','Δlogp 均值/P95/最大'],speed)]
if judge:
    lines+=['','## 临时 Judge','','CW 统计从首次请求发出到最后一次返回的墙钟，失败次数按尝试计，回落按评分计。EG 统计整个结局判定过程，失败样本按原因排除，不用 EM 代替。','',table(['配置','步','请求','请求异常','解析失败','回落 0','剔除','秒'],judge)]
if shapes:
    lines+=['','## GiGPO 每步行数与分母','','按卡数补齐后参与优势和更新。复制占比按复制数除以补齐后行数。后 3 列仅为同一批次恢复官方 128 倍数和固定分母 8 后的算术对照。','',
        table(['配置','步','原始行','复制','补后','复制 %','行/卡','虚拟组行数','四卡实际缩放','官方补行','官方复制 %','官方缩放'],shapes)]
tools=[]
for fn,f in runs:
    if 'call_totals' not in f:continue
    c=f['call_totals']
    tools.append([f['method'],f['profile'],c['recognized'],c['decode_failed'],c['named'],c['unregistered'],cell(100*c['unregistered_share'] if c['named'] else None,3)])
if tools:lines+=['','## 工具名统计','','两步合计。比例分母为参数解码成功的调用，未注册名由原兼容分支记录并跳过。','',table(['方法','配置','识别','解码失败','已解码','未注册','未注册 %'],tools)]
lines+=['',"""## CW-GRPO 4B 环境异常

- 作业步 227951.1244 初始化端口冲突，未产生样本。后续重试使用专用端口区段。
- 227951.1368 第一步生成 723 轮，116,493 个生成 ID 全部匹配，537,218 个有效位置错位 0，Δlogp 为 0.01100 / 0.07312 / 0.47492，未达 10,000 的轮次上限。检查 A 之后，优势计算前，NumPy 2.2.6 在 ray_trainer.py 原第 1267 行把各轨迹长度不同的 judge_results 解释为矩阵时抛出 ValueError。未更新，不纳入整步测速。临时 Judge 227951.1331 随后关闭，四卡 0 MiB。
- [兼容补丁](CW_METADATA.patch) 仅将该字段存成长度为轨迹数的一维对象数组，每个对象保留原列表，不填充也不重排。原版固定提交 7c149aef 的 ray_trainer.py:1226 同样直接使用 np.array(v)。[复现测试](CW_METADATA_CPU.json) 复用了 41 行的 199 份真实评分，另外 87 行用合成的零分占位。重新排列 128 行后用原函数提取两类分值，变长与等长用例逐值一致。18 项哈希未变。
""",'','## 运行记录','','CW-GRPO 4B 首次临时 Judge 预热超出启动等待时间，尚未训练。预热缓存复用后，227951.1244 在采样器初始化时报告 EADDRINUSE，端口 42617 落在节点临时端口区间 32768–60999。临时服务清理后四卡占用均为 0 MiB。一次服务重启后控制器未进入训练即退出，经只读检查确认重试分支可达后再次启动。[重试只改端口选取及重试入口](PORT.patch)。','','## CW-GRPO 4B 评分与计时','','两步 359 个评分，408 次请求均返回 stop。38 次正文为空，19 次原解析器拿到正文但未解析，8 个评分在原重试用尽后记 0，约占 2.23%。因此成功完成更新不表示每一个前缀都得到可解析判定。第 2 步 191.00 秒为直接观测到的 Judge 窗口，不能把与 GRPO 的整步差全归因于它。CW-GRPO 只用两张卡训练，GRPO 用四张，优势函数也不同。临时 Judge 227951.1407 于 04:30:58 UTC 关闭，随后四卡显存均为 0 MiB。首步 128 条更新前记录留在集群。','','## GiGPO 累积复核','','[CPU 训练入口复核](ACTOR_CPU.json) 用 [测试脚本](code/joint_actor.py) 在内存中叠加 EG 与 GiGPO 补丁，调用 update_policy 的实际函数体，替换设备和模型前向，用合成输入与同一批按 16 行计算的上游损失比较。33、58、66、67、128 行的分母依次为 3、4、5、5、8。含策略、KL 和非零熵项的梯度最大相对误差 1.43×10⁻¹⁵。该误差衡量同一个实际分母下两种实现的差异，不能用来说明改分母前后结果不变。','','## 预检与实现细节','',origin[origin.index('[实测及两次 mini 更新记录]'):]]
(base/'REPORT.md').write_text('\n'.join(lines)+'\n')
