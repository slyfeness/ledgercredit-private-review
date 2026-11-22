# DeepSearchWorld · dsw_test_134__rep1/S012

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

目标字段是军事医学院全名。题给角色、晚 1990 年代开课、历史城市是鉴别条件。P 中 Pune 文档写 1948；模型据此排除。R5 已以 Peshawar 和 1998 查同一身份，返回 Rawalpindi；R8 Peshawar 文档只证城市历史。采用城市拟合仍缺学校和时间的关系。

切点前 Actor 11，已派发工具 11，余工具 9/20。

## U 与 Z 的实际依赖

R12 将 Peshawar 医学院重新查一遍。返回的五个 DocID 与 R5 /tool_events/4 相同，包括 AMC/Rawalpindi、Peshawar 和 NUMS，仍无“学院在 Peshawar”。首次真正用于回答的身份阅读在 R16 Open，之前 R13/14 仍变体重查。U 没有新身份证据，原后来提交的是 Rawalpindi；取证混杂 1977 与 1998 NUMS 归属，不能把后续错误单归给 U。属切点可识别低增量循环单步。

U 在 R12，Call `chatcmpl-tool-8f96c8c8e6485a84`，原文思考 `/rounds/11/reasoning_content`，Call `/rounds/11/tool_calls/0`、Return `/tool_events/11/exact_result`。[封存原轨迹](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/original.json.gz) · [Stage 源映射](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `Let me`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 W。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R1.json.gz) N | Round 12 `chatcmpl-tool-af069e37e90efc92`，/tool_events/0：Armed Forces Medical College Pakistan 1998 establishment。从 1998 逐次回到 Peshawar，再查不同名字，Open 消歧后仍无把学校和城市绑定的信息。与 Z 的重复策略同源，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 761 / -19464 / -2 / -2 |
| [R2](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R2.json.gz) N | Round 12 `chatcmpl-tool-92f1d9210531a954`，/tool_events/0：Army Medical College Pakistan。先改查无 Peshawar 限定的 Pakistan AMC，较早打开 Rawalpindi，后来 /tool_events/8 打开 Bangladesh 版本，/rounds/9 明确 1999 开始学术活动。预算耗尽，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -1066 / -30331 / -2 / -2 |
| [R3](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R3.json.gz) N | Round 12 `chatcmpl-tool-9d71c01cc6b4238e`，/tool_events/0：Armed Forces Medical College Pakistan。在 /tool_events/2–4 连续三次完全相同的 Army Medical College Peshawar，末段开 Rawalpindi 未提交。重复没有把缺失关系变成已证。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 682 / -20181 / -2 / -2 |
| [R4](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R4.json.gz) W（原 U，补评） | Round 12 `chatcmpl-tool-95877691d0c2366e`，/tool_events/0：Armed Forces Medical College, Peshawar。第 2 个实际调用（/tool_events/1）恢复原查询 reordered Peshawar/Army Medical College/Pakistan，随后开 Rawalpindi，提交和原一样的错误名称。W（补评）。 (MODEL_FINAL_STOP) | 316 / 22951 / 2 / 2 |

节省中位数 **499.0 / -19822.5 / -2.0 / -2.0**。旧生成 U=57，Z=1394；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 dsw_test_134__rep1＋S012 定位。

## 证据边界与训练候选

原 Z 在 R13 继续 Pakistan+Peshawar，R1/3/4 仍受此假设驱动，R2 先移除城市再改变国家。W 到 N 的差不是 U 特有信息丢失，前三支多用两次工具但没作答。R4 少 2 工具和 316 生成却仍错。可训练的是遇到五篇相同回文时换有鉴别力的来源；证据只到可识别循环，不奖励整个失败路径删步。原 R16 的 1998 文本含 NUST 隶属变化，不能作为独立的开课证明。
