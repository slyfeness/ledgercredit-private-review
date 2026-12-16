# FIX_CPU_V1

CW 工具返回的张量拼接错误已在 CPU 上复现并修补。Qwen3.5-4B 的真实分词器和模板在开启、关闭思考时各通过 40 次逐 token 核对，18 项算法哈希全部一致。

| 验证项 | 实测结果 |
|---|---|
| GRPO 第 2 次报错 | 旧 `AsyncRolloutRequest.add_assistant_message` 经 `_handle_apply_chat_template` 将 Pydantic `Message` 交给新版 Transformers Processor；它按字典取角色，报 `'Message' object has no attribute 'get'`。接口补丁仅序列化这些消息。 |
| CW-GRPO 第 1 次报错 | `add_tool_response_messages → _update_input_ids → _update_multi_modal_inputs` 把纯文本 processor 的 `mm_token_type_ids` 按多模态数据在第 0 维拼接。初始对话和后加工具模板的序列宽度不同。精确重现及比较见下方链接。 |
| 两种思考模式 | GRPO、CW-GRPO、EG-GRPO 经 Hydra 配置验证，数据入口和 SGLang rollout 收到同一个布尔值。GiGPO 的原生 observation 预处理与实际模板输出逐 token 一致。 |
| CW 隔离环境 `ninja` | `1.13.2.git.kitware.jobserver-pipe-1`。从已有本地环境核验并复制成隔离环境里的独立可执行文件。 |
| Judge 退出后重试 | `offline_retry.sh` 要求专用 Slurm 作业步从队列消失、账本确认为终态、两张卡无计算进程，且显存均回到启动前的空闲读数。任一条件未满足则阻塞重试。使用模拟 Slurm/NVIDIA 输出验证。 |
| 重试规则 | 环境错误且修复程序成功后最多重跑 3 次。算法、数值和无法可靠归类的错误直接结束并留下日志。 |
| 算法保护 | 18 项一致，GiGPO 原生搜索目录 17 个文件一致。再次核对 12 组固定样例的已保存结果，1,485 个数字一致。 |
| GPU | 本轮全程使用独立 CPU 作业，227951 和常驻 Judge 保持原样。 |

## 补丁和验证

- [逐 token 差异](TOKEN_DIFF.md) · [修前详细数据](EVIDENCE/before.json) · [修后详细数据](EVIDENCE/after.json)
- [算法哈希](EVIDENCE/HASHES.md) · [CPU 检查日志](EVIDENCE) · [Ninja 安装记录](EVIDENCE/NINJA.txt)
- [本轮补丁](PATCHES) · [执行脚本和测试](CODE) · [测速及导出的原始补丁说明](HISTORICAL_PATCHES/README.md)

补丁以 UPGRADE_V1 隔离源码树为起点，按编号应用。集群的修补后源码在 `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/fix-cpu-v1/work`；在相应隔离环境中先设置 `FIX_ROOT` 为上一层目录，再 source `select_overlay.sh cw` 或 `select_overlay.sh gi`。这个选择覆盖 rollout 入口，算法源码沿用原版本。

四套方法共用 `data.apply_chat_template_kwargs.enable_thinking`。Hydra 参数使用 `+data.apply_chat_template_kwargs.enable_thinking=true` 或 `+data.apply_chat_template_kwargs.enable_thinking=false`。开关由下一次实验显式选择。

下一次获批的 CW 离线回退使用 `bash CODE/offline_retry.sh JOB.STEP IDLE_CSV RELEASE_JSON CMD [ARGS…]`。先保存单副本 Judge 所占两张卡的 UUID 和启动前的空闲 MiB，按原授权停本次 Judge 专用作业步，再在持有共享锁的分配内调用脚本，脚本核对通过才启动下一次尝试。环境类自动重试入口是 `bash CODE/run_with_retries.sh LOG_PREFIX REPAIR_PROGRAM CMD [ARGS…]`，修复程序接收失败日志路径；离线 Judge 的修复程序需要先通过上述释放检查。

为了达到模板逐 token 一致，CW 的 Qwen3.5 纯文本路径每次用完整对话渲染及分词，保留相同前缀并替换变化后缀，同步重建位置与掩码。边界 token 如果跨进生成文本，按与生成区间相交计入。新增的 CPU 分词耗时、真实 GPU 多轮训练和实际显存交接仍待下次获批后实测。
