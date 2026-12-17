from pathlib import Path
import os,json
p=Path(os.environ['OUT'])
def js(n):return json.loads((p/(n+'.json')).read_bytes())
z=js('RUN_9B')
a=z['steps']; b=[js('CHECK_B_'+str(i)) for i in (1,2)]
s=[]
w=s.append
w('GiGPO 迁移后已对 9B 的两个真实批次复算，4B 旧 V1 检出的 13 个占位位置单列。')
w('')
w('## 掩码')
w('计数范围为 response_mask = 1。pad 指 ID 248044，−1 按等值比较。采样和训练重算分列。')
w('')
w('| 批次 | 行 | 有效位置 | pad | 采样 −1 | 两者并集 | 重算 −1 | im_end 后紧邻 |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
for name,file in [('GRPO 4B','GRPO'),('CW-GRPO 4B D','CW'),('EG 4B 占位','EG'),('GiGPO 4B 旧 V1','GiV1')]:
 c=js(file)['counts']
 w(f"| {name} | {c['rows']} | {c['targets']} | {c['pad']} | {c['sample_minus1']} | {c['either']} | {c['old_minus1']} | {c['after_im_end']} |")
for r in js('GI4_RECEIPTS'):
 w(f"| GiGPO 4B 迁移后第 {r['step']} 步 | {r['real']+r['copies']} | {r['targets']} | 0¹ | 未存 | 未存 | 未存 | 0¹ |")
for r in b:
 c=r['mask_counts']
 w(f"| GiGPO 9B 第 {r['step']} 步 | {r['rows']} | {c['mask']} | {c['pad']} | {c['minus1']} | {c['either']} | {c['old_minus1']} | {c['after_eos']} |")
w("""
¹ [4B 运行凭据](GI4_RECEIPTS.json)及[原报告](../GI_55536/REPORT.md)支持推断。当前 code/gi_adapter.py generate_fields 排除生成序列内部 248044 和 248046，675 条原始行动末尾没有 248044，复制行同源。code/go2_measure.py:111–116 逐位断言掩码等于采样长度，并核实真实 ID。两步都未存逐 token 概率，不能还原其中有几次真实概率恰好等于 −1，亦不能为这两步补做检查 B。

[旧 V1 重放](OLD_REPLAY.json)用当时的 verl-agent 树。verl/workers/fsdp_workers.py:656 优先传模型配置 EOS 248044，tokenizer EOS 为 248046。verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py:343–344 补 248044 和 −1，370 行用 get_response_mask。verl/utils/torch_functional.py:209–210 包含首个 EOS。模型在 248046 后停止，掩码却继续包含第一个 248044。用 248044 复现全部 63,009 个目标，换 248046 或双 EOS 均只减少这 13 个位置。13 行涉及 12 个不同的轨迹轮次，13 个占位均有非零优势，3 个承载非零 token 奖励。[逐行位置](GiV1.json)。没有改旧数据。当前 SGLang 路径按真实生成长度重建掩码并把掩码外 logprob 填 0。

## 检查 B 覆盖范围

前次 [4B 四方法复算](../BATCH_CHECK_4B/REPORT.md)中的 GiGPO 只覆盖 WIRING_DUMP_V1。下表仅用这次 9B 的两个批次，均在优势计算后、更新前导出。第一步训练后先核对再进入第二步。使用所给 v2 的 gigpo_code，文件哈希见 [REF_HASHES](../BATCH_CHECK_4B/REF_HASHES.txt)。

| 步 | 真实＋复制 | 无效含复制 | 无效复制 | 锚点错配对 | 折扣扣罚后最大差 | 结局扣罚后最大差 | 优势最大差 | 回报最大差 | 掩码外优势最大值 |
|---|---|---|---|---|---|---|---|---|---|""")
for r in b:
 w(f"| {r['step']} | {r['real']}＋{r['copies']} | {r['invalid']} | {r['invalid_copies']} | {r['anchor_pair_mismatches']} | {r['discounted_step']:.5g} | {r['reward']:.5g} | {r['advantages']['max']:.5g} | {r['returns']['max']:.5g} | {r['advantages']['outside']:.5g} |")
w("""
[复算脚本](check_b9.py)从均衡重排序记录定位复制行。每条轨迹按唯一环境轮次以 0.95 折扣，再恢复复制行并对无效行动扣 0.01。组内统计包含复制行，使用实际训练顺序、cross_steps=True、相似度 0.9 和权重 1。逐位置比较优势与回报，验证末位计分、掩码外、无效行动、复制行及原行的一致性。详细值见 [第一步](CHECK_B_1.json) 和 [第二步](CHECK_B_2.json)。本项从实际保存的环境奖励和动作有效标志开始，未重新判 EM 或独立评价动作。检查 B 本身不能证明优化器更新相等。

## 9B 运行

parse=native、stop=fixed、setting=per_method。16 题 × 8，4 卡，提示 55,536 超限即停，单步生成 10,000，原生 GiGPO 4 步。SGLang TP1，显存比例 0.38，输出层 4,096 行分块。仅运行两个训练步。""")
w("作业步 "+z['slurm']+"。首次尝试 227951.2410 在 JSON 导出时因对象数组中的 NumPy 布尔值报错，尚未更新。只改导出序列化兼容并重试一次，首次尝试不计入表内。")
w("""
| 步 | 位置错位 | 生成匹配 | Δlogp 均值/P95/最大 | 提示 中位/P95/最大 | 超 4096 | 每卡虚拟组 | 各卡缩放 |
|---|---|---|---|---|---|---|---|""")
for r in a:
 x=r['checkA'];q=r['metrics']['logprob'];h=r['prompt']
 w(f"| {r['step']} | {x['position']['misaligned_tokens']} | {x['matched_ids']}/{x['native_ids']} | {q['mean']:.6f}/{q['p95']:.6f}/{q['max']:.6f} | {h['median']}/{h['p95']:.1f}/{h['maximum']} | {h['long']} | {r['accumulation'][0]['group_sizes']} | "+' / '.join(f"{v['actual_scale']:.4f}" for v in r['accumulation'])+' |')
w("""
| 步 | 采样 | 旧策略 | ref | 优势 | 导出 | 更新 | 整步 s | GPU 1/2/3/7 峰值 MiB |
|---|---|---|---|---|---|---|---|---|""")
for r in a:
 t=r['metrics']['timings']
 w(f"| {r['step']} | "+' | '.join(f'{t[k]:.2f}' for k in ('gen','old_log_prob','ref','adv','export_probe','update_actor','step'))+' | '+' / '.join(str(r['peak_MiB'][k]) for k in ['1','2','3','7'])+' |')
w('')
w("整步包含导出及索引换入换出，首步后复算等待在整步计时之外。显存为每 2 秒采样最大值。原始 token 张量及参考脚本保留在集群私有目录。[运行统计与张量哈希](RUN_9B.json) · [第一步 Top 20](TOP20_1.json) · [第二步 Top 20](TOP20_2.json) · [18 项哈希](HASHES.json)。Top 20 使用训练行号与响应内下标从 0 计，轨迹序号和环境轮次从 1 计。")
(p/'REPORT.md').write_text('\n'.join(s)+'\n')
w('')
w('## 误差位置与复算精度')
w('')
w('独立参考实现以 Python 双精度从唯一环境奖励起算。另以实际保存的折扣后步分和逐 token 奖励为输入，用独立重建的分组在 CPU 上按 float32 重新归一化，以区分分组差异和浮点累积。该诊断与从头复算分别报告。')
w('')
for x,r in zip(a,b):
    f=r['float32_normalize']
    worst=r['ref_worst']
    top=js("TOP20_"+str(x['step']))[0]
    w(f"第 {r['step']} 步参考优势最大差在训练行 {worst['row']}、第 {worst['turn']} 轮，覆盖该行 {worst['response_length']} 个生成位置。参考值 {worst['ref']:.10g}，实测 {worst['actual']:.10g}。按训练精度重算归一化，优势和回报最大差为 {f['advantages']:.4g} 和 {f['returns']:.4g}。复制行与来源行的 token、掩码、步分、结局分、优势与回报逐项相等检查为 {r['duplicates_exact']}。")
    w('')
    w(f"第 {r['step']} 步最大 Δlogp 在轨迹 {top['trajectory']} 第 {top['turn']} 轮、生成下标 {top['response_index']}，token ID {top['token_id']}。前 20 项分布在 {x['top20_distinct_traj']} 条轨迹，四轮各有 "+' / '.join(str(x['top20_turns'].get(str(i),0)) for i in range(1,5))+" 项。")
    w('')
w('第一步核验等待约 70 秒，期间对保存的更新前张量再次复算，结果逐字节相同。首次导出错误详见 [重试说明](README_RETRY.md)。')
(p/'REPORT.md').write_text('\n'.join(s)+'\n')
