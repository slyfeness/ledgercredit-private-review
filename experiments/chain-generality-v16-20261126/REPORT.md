# SAGE 通用性试验与已有数据整理

7 条训练来源轨迹、59 步。完成 14 遍，跳过 0 条。Slurm `201443.13` 正常退出。采集和写出用时 269.71 秒，共 843 次请求。

| kind | 实际调用 | 未判 | 截断 |
|---|---:|---:|---:|
| Q0 | 7 | 0 | 0 |
| T | 118 | 0 | 0 |
| D | 600 | 0 | 0 |
| Q | 118 | 0 | 0 |
| V | 0 | 0 | 0 |

Q0 每条共用一份条件。逐步回放通过，显式参考答案字段为零。

## 已有数据


- **SAGE** — 已找到 100 个标准答案映射，覆盖本轮 7 条。桌面 zip 中冻结的 100 个样本由 2,000 条已有 SAGE 轨迹的三批构成。已导出样本的原始题源均为 `fangyuan/sage-data` 的 second-round feedback 20k train parquet。保留的 `long_pilot/sage` 目录按文件名区分训练和独立评测文件，本次只使用训练来源。用批次、pilot_id、源题号及题面哈希核对答案。 [答案](found/GOLD_SAGE.internal.json) · [逐题来源](found/SAGE_SOURCES.json)
- **DeepSearch-World** — 从训练去重池的 16 题 × 8 遍中复制 7 条 Qwen3.5-9B 原轨迹、终态和标准答案，其中 4 条交卷。原目录 `/file_storage01/home/weiyu/lanyi/projects/deepsearch-world-pilot/pilot-184534/trajectories`。顶层字段为 metadata, rounds, tool_events, unsent_guard_attempts。训练池从 train.jsonl 和 train_v1.jsonl 去重并排除 11 个与评测重叠的问题，评测清单有 377 题。同一训练题和种子的 11 月 18 日 Qwen3.5-4B 配对运行也保存了 128 条，见 `deepsearch-world-pilot/pilot-4b-190085/trajectories`。 [路径与分层](found/DSW/SOURCES.json)
- **V31** — 检索到的 FINAL_ANNOTATIONS 源文件覆盖 52 条轨迹、268 个 Stage。与冻结的 44 条训练轨迹交集为 26 条、162 个 Stage，已逐行复制。其余 18 条在查验位置缺少对应 FINAL_ANNOTATIONS。 [标注](found/V31/FINAL_ANNOTATIONS.jsonl) · [格式、位置及缺失清单](found/V31/SOURCES.json)

数据整理使用已有文件和历史清单，处理过程为本地读取及集群 CPU Slurm 复制。
