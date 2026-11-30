# Judge 部署记录

- 仓库 `Qwen/Qwen3.5-397B-A17B-GPTQ-Int4`，ModelScope revision `ff0ea7b12c6367b392e3a963ac8ba7b1071e82fc`。
- 109 个文件共 235,776,371,793 字节，全部通过官方清单 SHA-256。
- Hugging Face revision `df333de344e06b492063d1ca04e2d4ee878f7595`，分片与 Qwen 官方 ModelScope 清单一致 94/94。
- 其余文件有 13/15 与 Hugging Face 一致。差异限于仓库元数据 `.gitattributes` 和 ModelScope 专用的 `.mv`。
- 权重盘预检剩余约 7.05 TiB。
- vLLM 0.19.1，Q2 冒烟 5/5，Q4 冒烟 5/5。
- gpt-oss 四个 TP1 副本恢复后，实际生成请求通过 4/4。

| GPU | 型号 | 总量 MiB | 采样峰值 MiB |
|---|---|---:|---:|
| 1 | NVIDIA A800-SXM4-80GB | 81920 | 78035 |
| 2 | NVIDIA A800-SXM4-80GB | 81920 | 78033 |
| 3 | NVIDIA A800-SXM4-80GB | 81920 | 78051 |
| 4 | NVIDIA A800-SXM4-80GB | 81920 | 78051 |

## 生成配置

| 调用 | temperature | seed |
|---|---:|---:|
| Q1 第 1 票、Q2–Q5、R_stage、R_whole | 0 | 2026112004 |
| Q1 第 2 票 | 0.7 | 2026112005 |
| Q1 第 3 票 | 0.7 | 2026112006 |

- 各请求均使用 `max_tokens=16384`、`response_format=json_object`，并发送 `reasoning_effort=medium`。Qwen 模板默认开启思考，冒烟回执有思考输出。
- `trust_remote_code=False`。截断按相同请求重试一次，仍截断记为未判。

```sh
/file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python -m vllm.entrypoints.openai.api_server --model /file_storage01/home/weiyu/lanyi/models/Qwen3.5-397B-A17B-GPTQ-Int4--modelscope-ff0ea7b12c6367b392e3a963ac8ba7b1071e82fc --served-model-name Qwen3.5-397B-A17B-GPTQ-Int4 --host 127.0.0.1 --port 51595 --tensor-parallel-size 4 --language-model-only --enable-prefix-caching --max-model-len 65536 --reasoning-parser qwen3 --quantization moe_wna16 --safetensors-load-strategy eager --generation-config vllm --gpu-memory-utilization 0.92 --max-num-seqs 128 --max-num-batched-tokens 8192
```
