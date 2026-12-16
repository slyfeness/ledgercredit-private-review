# THINK10K_CPU

四个入口已开思考，单次模型调用上限 10,000 个生成 token，上下文 65,536。Hydra、真实分词器和 CPU 预算检查均已通过，本轮只做 CPU 验证。

## 配置原值和新值

表中的 `rollout.*` 是 `actor_rollout_ref.rollout.*`。上限 10,000 计入思考和正文。

| 配置键 | 入口 | 原值 → 新值 |
|---|---|---|
| `data.apply_chat_template_kwargs.enable_thinking` | 全部 | 未显式设置 → `true` |
| `rollout.multi_turn.enable_thinking` | CW 三个入口 | `null` → `true`，跟随数据模板配置 |
| `rollout.multi_turn.max_assistant_new_tokens` | CW 三个入口 | 原键不存在，调用沿用 `response_length=8192` → `10000` |
| `data.max_response_length` → `rollout.response_length` | CW 三个入口 | 8192 → 65,536，这是整条响应的张量容量 |
| `rollout.max_model_len` | GRPO / CW-GRPO | 10,240 → 65,536 |
| `rollout.max_model_len` | EG-GRPO | 65,536 → 65,536 |
| SGLang 实例参数 `context_length` | CW 三个入口 | 未显式传入 → 65,536 |
| `data.max_response_length` → `rollout.response_length` | GiGPO | 512 → 10,000 |
| `data.max_prompt_length` → `rollout.prompt_length` | GiGPO | 4,096 → 55,536 |
| `rollout.max_model_len` | GiGPO | `null`，实际按两项求和为 4,608 → 65,536 |
| `data.truncation` | GiGPO | `left` → `error` |
| `rollout.enable_chunked_prefill` | GiGPO | `false` → `true`，沿用历史 Qwen3.5/vLLM 混合缓存兼容做法 |
| `rollout.max_num_batched_tokens` | GiGPO | 8,192 → 65,536，当前框架要求开启分块预填充时至少等于上下文长度 |

CW 每轮按 `min(10000, 65536 − 当前实际已有 token − 1)` 请求。最后 1 个位置留给 SGLang 的 EOS 余量，工具返回和轮次边界一起计入上下文。初始 prompt 的数据容量仍是 1,024。训练批次的 prompt 和 response 分开补齐，张量宽度可到 66,560，实际参与模型上下文的 token 和位置仍受 65,536 限制。真实 GPU 内存待下次验证。引擎返回长度结束时仍走原来的终止分支。

## 轮数和采样

| 入口 | 原轮数上限，沿用 | 训练 temperature | 训练 top_p | 训练 top_k |
|---|---:|---:|---:|---:|
| GRPO | 10 个 assistant 轮 | 1.0 | 1.0 | -1 |
| CW-GRPO | 10 个 assistant 轮 | 1.0 | 1.0 | -1 |
| EG-GRPO | 10 个 assistant 轮 | 1.0 | 0.95 | 20 |
| GiGPO | 4 步 | 1.0 | 1.0 | -1 |
| 我们自己的轨迹 | 20 次调用 | 1.0 | 0.8 | 本次未核定 |

四个入口的训练 `do_sample=true`、`ignore_eos=false` 均保持原值。EG-GRPO 显式 `presence_penalty=1.1`，三个 CW 入口其余沿用原引擎默认，`repetition_penalty=1.0`、`frequency_penalty=0.0`，非 EG 的 `presence_penalty=0.0`。验证采样也未改，CW 三个入口原值为 temperature 1.0、top_p 1.0、top_k -1、n=4、采样开启。GiGPO 验证原值为 temperature 0、top_p 1.0、top_k -1、n=1、采样关闭。本轮没有把 10 轮或 4 步改到 20 次。

## GiGPO 四步长度

每步预算为 **55,536 prompt + 10,000 response = 65,536**。四步合计最多采样 **40,000** token。第 4 步的 prompt 含之前三个投影后的搜索动作与三份工具返回，历史环节存的是搜索标签和查询、返回，原始思考不逐步写回。开启思考的模板以 `<think>\n` 结束，关闭时模板额外填入空思考结束标记。

CPU 读取了此前测速所用 32 道训练题的 `env_kwargs.question` 列，最长 23 token。用该题及三个各 10,000 token 的有效合成查询，通过原始搜索投影、历史和 observation 模板测得：

| 每份合成工具返回 token | 第 1 步 prompt | 第 2 步 prompt | 第 3 步 prompt | 第 4 步 prompt | 第 4 步加满 10,000 | 距窗口 |
|---:|---:|---:|---:|---:|---:|---:|
| 256 | 181 | 10,494 | 20,754 | 31,014 | 41,014 | 余 24,522 |
| 8,000 | 181 | 18,238 | 36,242 | 54,246 | 64,246 | 余 1,290 |
| 9,000 | 181 | 19,238 | 38,242 | 57,246 | 67,246 | **超 1,710**，原生入口报错 |

在该满长查询用例里，题面、模板及历史包装共占 246 token，给三份工具返回合计留 25,290 token。固定检索返回 top-3，检索服务没有按 token 截断历史。额外扫描 28 个 Wiki-18 Arrow 分片的字符串偏移，共 21,015,324 个文档。最大三篇文档的全文连同包装合计至多 12,636 字节。按每字节最多一个 token 的保守折算，将同一用例的三份工具返回上界代入，得到总长 78,154、比窗口高 12,618。这是字节折算的保守估算，工具返回的实际 token 数仍由原分词器决定。由上述实测可确认一旦第 4 步的 prompt 超过 55,536，入口会报告真实所需长度并保留历史，真实 GPU 轨迹中的超限频率待测。这里的 1,710 是合成压力用例的缺口。

## 核验

- [合并配置](CONFIG)含四个入口各自的完整 Hydra YAML、逐键差异和启动参数。参数文件内是 CPU 验证占位路径，后续使用 `launch_config.py` 传入已获批的真实路径。
- [CPU 检查](EVIDENCE)确认 4B/9B 的真实模板，验证 CW 发送到引擎的单轮预算及剩余空间处理。FIX_CPU_V2 的 8 个分词用例、开关两种模式均重跑。只用于测试的关闭模式不改变正式入口配置。
- [接口补丁](PATCHES/THINK10K_ON_FIX_CPU_V2.patch)从已验证的 FIX_CPU_V2 独立重放。18 项算法哈希一致。GiGPO 的原生搜索目录 17 个文件一致。
- [GPU_GO2 方案](GPU_GO2_PLAN.md)包含五项测试、重试顺序、节点本地 Triton 缓存和一次停机预算。待 GPU_GO2 后执行。
