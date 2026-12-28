# Direct-40-P4 公开归档

本次公开上传由用户指定。P3 固定父提交为 2b2fe3516629271c86c3fe3e9425687bbbf934a7。研究原文、需求、提示词、请求、原始响应、词元 ID、正式输出和正式解析均保持原样。VERIFY/FINAL.json 的 restricted 指内部封存状态。本公开副本增加总表、索引入口、发布说明和公开校验记录，另行生成逐文件清单与 ZIP。

[索引](INDEX.md) 的每条轨迹有 9 个入口。[事件记录](ALL_EVENTS.jsonl) 按名册、原始 Stage 和正文行号排列。行号从 1 起。原始阶段编号和显示编号共同定位。missing_stage 无正文行号，no_event 对应显式“无”。issues 保留解析器告警，文件级告警在多个缺失行出现时只需计一次。格式不完整的行保留在 PARSED 和 READ。独立诊断不改变事件和统计。

账号路径按 P3 规则以 ACCOUNT 替代，回环端口仅为服务配置。未包含认证配置。解压后在 Direct-40-P4 运行 sha256sum -c SHA256SUMS。为避免自引用，ZIP 摘要和远端回读结果见提交说明或交付回执。

| 替换文件 | 次数 |
|---|---:|
| CODE/prepare.py | 2 |
| CODE/run.py | 2 |
| CODE/weights.py | 2 |
| CONFIG.json | 5 |
| VERIFY/source.log | 1 |
| VERIFY/weights.json | 1 |
