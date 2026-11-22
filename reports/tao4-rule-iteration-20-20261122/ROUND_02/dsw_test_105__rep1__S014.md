# DeepSearchWorld · dsw_test_105__rep1/S014

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

目标字段是重新收购的月和年。身份需绑定同一家公司、早期上市和同一指数。公司是否为北欧公司不是题给条件。原 R6 有 THQ Nordic 或 Embracer 收购游戏公司的线索；R13 /tool_events/12 的 Spotify 文档给 NYSE 与瑞典公司。模型已试指数和多家公司，尚未有可交核心关系。没有外部持久工具状态需恢复。

切点前 Actor 13，已派发工具 13，余工具 7/20。

## U 与 Z 的实际依赖

R14 先按上市年份排除 Spotify，然后查 2014/15/16 北欧公司并购。原 /tool_events/13 返回 THQ Nordic、Arm 与其他并购事件。R15 的 chatcmpl-tool-9d3b10b1e7c97b5e 依返回改查 THQ，/rounds/14 提到 THQ Nordic and Embracer Group。说明返回推动导航，然而 THQ 的同一并购材料此前在 /tool_events/5 已可见。原 U 可分出可压缩的再次获取与仍可以合理探索的并购入口。原止于最后一个未派发查询，未交年月。

U 在 R14，Call `chatcmpl-tool-8653cfe35705de6e`，原文思考 `/rounds/13/reasoning_content`，Call `/rounds/13/tool_calls/0`、Return `/tool_events/13/exact_result`。[封存原轨迹](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/original.json.gz) · [Stage 源映射](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `The search`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 N。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R1.json.gz) N | Round 14 `chatcmpl-tool-a00b94ea39e83575`，/tool_events/0：King.com mobile games Copenhagen NASDAQ IPO。起步直查 King.com，随后转四次 Stardoll 和 MSCI。/rounds/0 已说 Spotify 年份不符，未失去该排除。N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 765 / 13768 / 0 / 0 |
| [R2](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R2.json.gz) N | Round 14 `chatcmpl-tool-9302e16a225be564`，/tool_events/0：OMX Copenhagen 25 index company acquisition。从指数打开 OMX Copenhagen 25，再定向查 Embracer/THQ。THQ 是再取得；最后 Nordica 尚待证，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 74 / 15997 / 0 / 0 |
| [R3](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R3.json.gz) N | Round 14 `chatcmpl-tool-a9eebc769401ef25`，/tool_events/0：Stardoll IPO acquisition。从 P 的 Spotify 条目提取 Daniel Ek→Stardoll 后试 IPO，直到 /tool_events/2 才转 THQ。新增候选来自同一 P，不依赖被删返回，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 458 / 8046 / 0 / 0 |
| [R4](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R4.json.gz) N | Round 14 `chatcmpl-tool-85491c04bd4cb00c`，/tool_events/0：Zynga Copenhagen IPO 2010。先提 Zynga，并先打开它，之后真正转换到 Rovio，再连试 King。回到共同的候选探索，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 463 / -2944 / 0 / 0 |

节省中位数 **460.5 / 10907.0 / 0.0 / 0.0**。旧生成 U=308，Z=1321；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 dsw_test_105__rep1＋S014 定位。

## 证据边界与训练候选

四条相对旧 Z 的首轮 THQ 路径都另起调查对象，未缺少 THQ 名称；R2/3 后来用不同入口取得。每条新工具数仍 7，Actor 仍 8，生成减少主要是短论证和预算停止，缺具体哪个 token 属 U 的分解。THQ 动作有实际用途，不能直接把原步整段省掉当高质量对照。可保留一个带条件的诊断：已返回 THQ 时宜优先核它能否满足 IPO 和指数关系，保留真正寻找新对象的探索。
