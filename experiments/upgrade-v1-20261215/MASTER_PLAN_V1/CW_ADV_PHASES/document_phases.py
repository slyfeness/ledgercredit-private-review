from pathlib import Path
import os,json,hashlib
p=Path(os.environ['OUT'])
read=lambda name:json.loads((p/name).read_bytes())
runs=read('../CW_D_COMPAT/BENCHMARK.json')['runs']
proof=read('CHECKS.json')
lines=[];rate=[];notes=[]
for i in [1,2]:
 o,a=read(f'ORIGINAL_{i}.json'),read(f'ADAPTER_{i}.json')
 assert o['hashes']==a['hashes'] and all(o['original_vs_fast']) and a['archive_contribution']
 x=o['seconds'];y=a['timing']
 rate.append(x['build']/y['contribution_build_s'])
 proof['steps'][str(i)]['build_speedup']=rate[-1]
 lines.append(f"""| {i} | {o['mask_positions']} | {x['retrieval_reward']:.3f} | {x['thinking_reward']:.3f} | {x['build']:.3f} | {y['contribution_build_s']:.3f} | {rate[-1]:.1f}× | {x['original_fn']:.3f} | {y['estimator_s']:.3f} |""")
 notes.append(f"""| {i} | {y['gpu_to_cpu_bytes']} | {y['retrieval_reward_s']:.4f} | {y['thinking_reward_s']:.4f} | {y['writeback_s']*1000:.3f} | {y['archive_s']:.3f} | {y['total_s']:.3f} | {runs['legacy']['steps'][i-1]['timings']['adv']:.3f} | {runs['D']['steps'][i-1]['timings']['adv']:.3f} |""")
for name,u in proof['glue'].items():
 assert hashlib.sha256((Path('code')/name).read_bytes()).hexdigest()==u['after']
proof.update(cpu_worker_control_calls=3,torch_threads=2)
(p/'CHECKS.json').write_text(json.dumps(proof,indent=2)+'\n')
x=read('ORIGINAL_2.json')['seconds'];y=read('ADAPTER_2.json')['timing']
text=f"""用 D 第二步的真实输入做 CPU 回放，两次逐 token 查轮末共用 {x['retrieval_reward']+x['thinking_reward']:.2f} 秒。改为只按轮末坐标写分，贡献构造从 {x['build']:.3f} 秒降到 {y['contribution_build_s']:.3f} 秒，两步共十组张量逐字节一致。

# CW-GRPO 4B 优势阶段拆计时

## 先核对时间口径

此前 66.17 秒是[旧第一步单线程离线函数时间](../CW_ADV_FAST/REPORT.md)，122.25 秒是旧第二步在线 adv 阶段，两者不能直接相减。原先已跑完的 [D 两步](../CW_D_COMPAT/REPORT.md) 启用了快速优势函数，当时没有逐段计时。本次只回放实际输入，没有重新采样、调用 Judge 或更新模型。单位为秒，测量在作业 227951 的 CPU 作业步，PyTorch 两线程。各路径每批一次，包含张量分配，排除读取档案与比对哈希。

| 步 | 轮末数 | 原检索分扫描 | 原思考分扫描 | 原贡献构造合计 | 新贡献构造合计 | 构造加速 | 上游优势函数 | 已加速优势函数 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(lines)}

贡献构造含两次提取、前缀轮末掩码、乘积与归一化及调度。上游优势函数单独计时，未计入新路径总耗时。第二步原构造加上上游函数为 {x['build']+x['original_fn']:.2f} 秒，和旧线上整段同量级，两次采样的输入不同。

| 步 | 回放 GPU 回传字节 | 新检索分提取 | 新思考分提取 | 写回 batch 毫秒 | 输入存档秒 | 新路径回放总秒 | 旧版线上 adv 秒 | D 原线上 adv 秒 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(notes)}

新路径回放含真实 TensorDict 写回、第一步 JSON / 第二步 PT 临时存档，未包含线上调用 compute_advantage 之前的奖励整理等。新路径回放总秒不能当作线上耗时。CPU 回放无 GPU 传输，历史在线回传耗时未单独记录。

## 代码定位与部署

- 实际 CW 路径 verl/trainer/ppo/ray_trainer.py 第 183–195、264–309 行。原函数两次扫描 128 × 65,536 个元素，共 16,777,216 次标量条件判断。Judge 分只写在轮末，并未广播给每个 token。新实现使用 torch.nonzero 按行、列的相同顺序枚举非零坐标，沿用原标量赋值、索引、dtype、乘法和归一化。CPU 掩码以外走原实现。
- 独立[适配层](cw_adv_phases.py)和[部署差异](ADAPTER.patch)只对 master-v1/bench/ 的 CW-GRPO 启用。下次在 cw-adv-phases.jsonl 记录设备、显式回传、两项提取、贡献构造、函数、写回、存档和外层剩余时间。提取两项已包含在构造里，不能重复加。写回计到 compute_advantage 返回。
- 实际 fsdp_workers.py 第 970、1008、1045 行先将 rollout、old、ref 输出转到 CPU，早于 ray_trainer.py 第 1264 行的 adv。额外在 cw-worker-transfers-排名-进程号.jsonl 分阶段记每个 rank 原有 .to("cpu") 的墙钟、调用序号与 CUDA 张量字节数，不插入额外同步。该墙钟可能包含等待，不等于纯 DMA，不能把各卡时间累加为训练墙钟。当前只验证了 CPU 记录通路，线上数值待下次 D 测速。
- 旧 24 组注册与算法回归首次遇到模拟模块缺少 get_reward_manager_cls。改为仅挂接已加载的训练器，复跑全过。另有 12 个稀疏提取用例和 3 个回传路径 CPU 用例。18 项算法哈希一致。此轮没有新的 GPU 检查 A，历史实测见 [D 报告](../CW_D_COMPAT/REPORT.md)。

## 证据

第一步由导出重读实际评分、掩码、组别及训练的优势和回报。第二步使用新留存的 cw-advantage-step2.pt、原始 Judge 事件和上游 get_round_last_token_mask 重建，按 reward_manager 的原逻辑对未评分行填零。两步贡献都与训练存档逐字节一致。检索分、思考分、贡献、优势、回报五项分别按连续张量原始字节计算 SHA-256，比对[第 1 步原路径](ORIGINAL_1.json)、[适配路径](ADAPTER_1.json)、[第 2 步原路径](ORIGINAL_2.json)、[适配路径](ADAPTER_2.json)。另对上游与已加速优势函数核对 torch.equal 和逐字节相等。第二步无在线输出快照，输出侧用同一输入调用上游作对照。

复核脚本在集群项目根目录与 CW 环境中运行，依赖 [CW_ADV_FAST](../CW_ADV_FAST/) 的 bench_cw 与 [CW_D_COMPAT](../CW_D_COMPAT/) 的 judge_counts，以及集群私有记录。先运行 cw_phases_input.py，再运行 test_cw_phases.py。只发布计时、哈希和代码。
"""
(p/'REPORT.md').write_text(text)
print(*lines,*notes,sep='\n')
