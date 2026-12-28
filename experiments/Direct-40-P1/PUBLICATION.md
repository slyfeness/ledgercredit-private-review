# Direct-40-P1 公开归档

本次发布已获追加授权。上传前 GitHub 返回仓库可见性为 public。原始封存包保存在集群，SHA-256 为 `c0f9c9acad6ca690f62d67afcd174a5d9f6ce74d6b558a1587d27d22a0a0d2ae`。VERIFY/FINAL.json 中 restricted 记录的是首次封存时的状态。未重新推理或修改原始响应、提示词、标注、需求或轨迹。

## 使用方法

[索引](INDEX.md) 每行包含九个入口。B13_4 的 OUTPUTS 是真实零字节文件，完整服务响应在 RAW。请从 [异常清单](EXCEPTIONS.md) 核对缺失和定位警告。

[事件表](ALL_EVENTS.jsonl) 按名册、原始 Stage 和正文行顺序排列，共 421 行。329 行四类事件，84 行模型明确输出“无”，8 行为缺失占位，不能当成无事件。stage_id 为源编号，stage_order 从 1 起。need_ids 使用解析器第 3 列提取的 C 编号，同时保存原栏。raw_output_reference 行号从 1 起，缺失阶段无行号。parse_status 取 parsed、parsed_with_warning、unresolved_responsibility、no_event 或 missing_stage。issues 保留结构告警，缺失条目的文件级告警不能重复计数。事件记录没有语义校订。

## 安全与复现

公开副本将服务器路径中账号一段替换为 ACCOUNT。下表记录文件和替换次数。回环端点是历史配置，不含认证。检索原文的公开联络信息属于固定数据，原样保留。未加入环境变量转储、认证文件或其他实验产物。代码说明中的历史发布限制已按授权更新。INDEX 增补直接链接，新增事件表和本说明，重建 SHA256SUMS 和 ZIP。实验代码中的 seal.py 对应原始封存流程。公开包可在展开目录执行 `sha256sum -c SHA256SUMS` 核验。

文件 | 次数
---|---:
CODE/README.md | 1
CODE/prepare.py | 1
CODE/weights.py | 2
CONFIG.json | 5
VERIFY/prepare.log | 2
VERIFY/weights.json | 1
