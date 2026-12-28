# Direct-40-P1 工程报告

**完成 40/40 条独立请求，覆盖 321/329 个原始 Stage 的可解析行。** 本报告只核验结构，不评价语义。

[审查索引](INDEX.md) · [逐行异常](EXCEPTIONS.md) · [运行统计](COST/SUMMARY.json) · [实验配置](CONFIG.json)

## 范围与配置

两份固定提交分别为 5691e5b265e6b0d49d5f58370465f67ce890b96f、088ea64e878df9e87f031a7a35a61e063d351501。原始轨迹和 10 份清单均使用服务器副本。40 个 SHA-256 对应固定提交清单，需求清单按 Git 文件对象逐份比对，仅取 60 条原始编号和正文。原始策略为 Qwen3.5-9B。329 个阶段含 300 个工具阶段、25 个回答、4 个未完成阶段，37 个阶段有并行查询。358 次请求中 343 次返回可见，展示 1,715 个文档位置。未展示 15 次不可见返回。原始终止分布见 [shape](VERIFY/shape.json)。

使用 Qwen3.8-27B，bf16，A800，vLLM 0.19.1，TP2 双副本，MTP 2，原生思考，温度 0.6，top_p 0.95，n=1，无 seed。复用 131,072 的服务，每次仅开放 98,304 减去完整模板输入的输出空间。没有独立思考上限。无正式题试跑。两次分词的输入 ID 逐条一致。系统提示 SHA-256 为 675bf8cf8247374ecc85446ddd8aa3a73bd89cb2cb2872fce4b8abb227ec0e9e。

原有服务加载到就绪用时 268 秒，本轮额外加载 0 秒。准备及等候合计 273.0 秒。正式推理 1899.1 秒。从建目录到工程报告生成 2221.3 秒，归档与回读另计。每份最多 10 条，在原有任务释放相应副本后加入。第一份副本就绪即开始，第二份晚 1,050.6 秒加入，等待与推理重叠。副本分布 {1: 17, 0: 23}。请求失败 0，工程恢复 0，结束原因 {'stop': 40}。

## 词元

类型 | 总量 | 均值 | 中位数 | P95 | 最大
---|---:|---:|---:|---:|---:
输入 | 1,127,749 | 28193.72 | 23571.0 | 52936 | 53041
生成 | 529,711 | 13242.77 | 12823.5 | 26251 | 29086

P95 取升序第 38 条。服务未逐条提供分项用量。 按返回 ID，39 条有唯一结束思考标记，标记之前 466,010 词元，之后 37,411 词元（含可能的停止符），标记本身不计入这两项。 另 1 条无唯一的分隔位置，共 26,251 词元，未按渠道分摊。

## 结构统计

类别 | 原始行 | 去重 Stage
---|---:|---:
P-ret | 84 | 71
P-use | 66 | 66
E | 38 | 32
W | 141 | 132

明确无事件 84，有事件 237，漏阶段 8，其余不确定 0。多类别共 58 个 Stage。

组合 | 数量
---|---:
P-ret + P-use | 24
P-use + E | 7
P-ret + P-use + E | 3
P-use + W | 8
P-ret + W | 8
P-ret + E | 2
P-use + E + W | 3
E + W | 3

## 工程异常

项目 | 数量
---|---:
empty | 1
truncated | 0
abnormal_stop | 0
think_marker_count | 1
token_id_count | 0
missing_stage | 8
unparsed | 0
illegal_label | 0
invalid_stage | 0
unnumbered_final | 2
unresolved_responsibility | 1
nonlocal_or_missing_position | 0
invalid_need | 0
invalid_query | 0
invalid_doc | 0
invalid_thought | 1
invalid_stage_reference | 0
invalid_content | 0
invalid_final | 0
future_reference | 0
repeated_exact_row | 0
repeated_header | 0
repeated_tail | 1
conflicting_none | 0
stage_order | 0
stage_format | 0
no_header | 1
only_illegal | 0

按行或引用出现次数统计，可能重叠。重复按同条正文内完全相同的数据行及重复表头检查。另查思考或正文尾部同一词元序列连续至少 4 次、共至少 128 词元，分别保留和去掉末词元检查。明确责任位置限定为本阶段可回指的 T、Q、X 或 F，未写 F 但写明“最终回答”时单列，并在本阶段 F 中逐字查找引文，未逐字匹配的另记为无法定位，不能据此推定语义错误。未来位置仅查需求、责任和依据栏明确给出的显示编号与阶段顺序。

## 资源

卡 | 型号 | 显存观测峰值 MiB | 平均 GPU 利用率 | 采样点
---|---|---:|---:|---:
1 | NVIDIA A800-SXM4-80GB | 76493 | 97.6% | 863
2 | NVIDIA A800-SXM4-80GB | 76493 | 98.0% | 863
3 | NVIDIA A800-SXM4-80GB | 76223 | 96.3% | 335
4 | NVIDIA A800-SXM4-80GB | 76223 | 96.7% | 335

按副本实际服务区间，每约 2 秒用 nvidia-smi 采样整卡。短时尖峰可能未被采到。详见 COST/resources.jsonl。

编号歧义提示：B15_1 正文第 5 行中，T20 形似不存在的思考编号。该字面串也在本条原始思考中出现 21 次。保留机器告警，不直接判作错引。
