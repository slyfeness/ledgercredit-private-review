# 旧策略读取核对

**保留 GiGPO 的批内 old_log_probs。** 两个框架在目前配置下都让 actor 在 rollout 后重新打分，分歧发生在优化器更新前选择 PPO 分母时。直接搬 CW 的单 mini 快捷路径会把比值强制设为 1。

## 源码定位

固定 [CW-GRPO](https://github.com/zsxmwjz/CW-GRPO/tree/7c149aefbec844f5a374f6d0b3a0e09ac6b92994) 和 [verl-agent](https://github.com/langfengQ/verl-agent/tree/20bd331bdbc9026a5668e11362178e10ab7400c8)。下表“运行”相对于 gpu-go2-fix2/work 下各仓库。行号为双停止符预检版本。

| 环节 | GiGPO 上游 → 运行 | CW 上游 → 运行 |
|---|---|---|
| 采样及补行 | agent_system/multi_turn_rollout/rollout_loop.py 在每次生成时临时 pad 至 DP 数的倍数，生成后先撤掉。有效步展开后，verl/trainer/ppo/ray_trainer.py 1118 调 adjust_batch。utils.py 86–126 按 actor、old、ref 的分片要求补复制行，后面仍参与优势与梯度。 | verl/trainer/ppo/ray_trainer.py 1144（运行）按 n 重复题目，合并同一轨迹的多轮结果，无 Gi 的步行补齐。序列内 padding 和补样本是两件事。 |
| 重排 | ray_trainer.py 1125、1003，补行后 balance_batch=true，同一 permutation 移动整行。 | ray_trainer.py 1150、1014 → 1154、1017。开启顺序均衡后才打分。 |
| 写入 old | ray_trainer.py 1143–1151 → 1148–1157。verl/workers/fsdp_workers.py 694–696 → 706–708。采样端的 rollout_log_probs 另存，供偏差统计。 | ray_trainer.py 1174–1194 → 1194–1220。bypass_mode=false。fsdp_workers.py 978–980 → 995–997。sampled_inference_log_probs 只用于核验。 |
| 更新读取 | [dp_actor.py 374、399](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/verl/workers/actor/dp_actor.py#L374) → 393、418（加无梯度观察器后顺延 3 行）。始终用 data["old_log_probs"]。 | [dp_actor.py 404–453](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/workers/actor/dp_actor.py#L404) → 418–467。use_rollout_log_probs 默认 false，只有一个 mini 且 ppo_epochs=1 时覆盖为当前 log_prob.detach()，其他情况用已存列。该开关本身不决定已存列是否由采样器提供。 |

## 数值影响

- CW 的 16 题 × 8 轨迹，mini 8 题 × 8，四卡每卡 32 行分两次各 16。第二次更新前策略已经变化，必须保留本步开始时重算的 old。单 mini 快捷路径并未用于此设置。
- GiGPO 是 env.rollout.n=8，actor_rollout_ref.rollout.n=1。fsdp_workers.py 150–151 将 512 除以 4，每卡最多 128 步行。历史两步实际 268 和 232 行，即每卡 67 和 58，均只有一个 mini。若错误套用 CW 单 mini 分支，策略比就恒为 1，近似 KL 和裁剪率恒为 0，但当前 log_prob 仍有梯度。
- 令 d = 更新前向 logp − 旧策略重算 logp。GiGPO core_algos.py 472–483 实际比值 exp(d)，替换后的绝对变化为 |expm1(d)|。若 d=0.001，则约 0.10%，若 d=0.01，则约 1.005%。此为敏感度示例，不是实测。会影响 PPO 的比值、裁剪、策略损失和梯度，不会直接改奖励、优势、掩码或 ref KL 的定义。
- 旧记录 cases/fast/rmpad-now/GiGPO-4B/attempt-2 的两步 actor/ppo_kl 和 pg_clipfrac 都只显示 0.000。带符号均值可以抵消，无法给绝对误差定上界。旧记录中 0.01239 和 0.01256 比的是采样端与 actor，不能拿来估算这个差值。该批 stop=eos_only，仅作接线证据。

- 另有实现差异。CW 的 core_algos.py 1069–1073 在 exp 前对差值做 [−20,20] 截断，Gi 的 472–474 没有。即便正确读出 old，也不能直接把 CW 的整个策略损失当作 Gi 的官方损失。
- Gi 的固定梯度累积除数见上游 dp_actor.py 354、356、432。micro 16 和四卡下为 8。原八卡脚本实际为 4。把物理 micro 1 的每行 loss 直接除以行数，无法还原逻辑 micro 16 内对 token 求均值。保留完整组和尾组原本各自的有效 token 分母。
