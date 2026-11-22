# DeepSearchWorld · dsw_test_186__rep1/S010

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

所问是树种特有的地区，种及其分布关系是核心。P R6 /tool_events/5 已返回 Artocarpus montanus，“confirmed as a new species in 2020”，地区还未证。R9 /tool_events/8 泛查 Philippines+Moraceae，只回分类通用资料。模型提出具体候选和菲律宾，尚未执行一次对 montanus 的 Open。

切点前 Actor 9，已派发工具 9，余工具 11/20。

## U 与 Z 的实际依赖

R10 仍查 Philippines+Moraceae 特有树，新增文档是蛾类的泛条目，不能关闭地理缺口。原 /rounds/10 写 “Let me search for "Artocarpus"”，实际 R11 调用 chatcmpl-tool-b174e16066c12962，重见 montanus；R12 打开才取得越南中南部，R13 采纳并再查，最后提交。R9–10 是低增量重试；R11 范围收窄到属，走出那个连续重试。P 只能证明具体物种已返回，不能从 P 就答越南。

U 在 R10，Call `chatcmpl-tool-8f8e3803fd7683d8`，原文思考 `/rounds/9/reasoning_content`，Call `/rounds/9/tool_calls/0`、Return `/tool_events/9/exact_result`。[封存原轨迹](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/original.json.gz) · [Stage 源映射](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `Let me`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 C。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R1.json.gz) N | Round 10 `chatcmpl-tool-b32f409400a1f0f1`，/tool_events/0：endemic tree species Southeast Asia island。原 Z 改为属级检索，该支先扩大到东南亚，再回菲律宾。/tool_events/4–6 含 montanus，实际 Open 为 sericicarpus。没完成原候选转取证，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -69 / -22811 / -3 / -3 |
| [R2](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R2.json.gz) N | Round 10 `chatcmpl-tool-ab7d9575b164eded`，/tool_events/0：Artocarpus altilis endemic Philippines。先选 altilis，第一次返回也含 montanus，但改 Borneo 及几个其他种。后来 Open sericicarpus、靠拢 Luzon，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -75 / -21743 / -3 / -3 |
| [R3](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R3.json.gz) N | Round 10 `chatcmpl-tool-84bc9f56ff0ef391`，/tool_events/0：Philippines endemic plant species。先泛查菲律宾植物，随后 Open 两次印尼多样性。/tool_events/6 见 montanus，下一实际动作打开 Philippines，走另一条未闭合身份链，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 308 / -49436 / -3 / -3 |
| [R4](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R4.json.gz) N | Round 10 `chatcmpl-tool-ac27bba012315025`，/tool_events/0：Philippines endemic species tree。先沿原 U 地域筛选，返回普通物种。/tool_events/4 与 5 的‘Philippines endemic tree species endemic’和‘Philippine endemic tree species tree’检验对象、约束和证据渠道没变，反复到上限，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | 154 / -21905 / -3 / -3 |

节省中位数 **42.5 / -22358.0 / -3.0 / -3.0**。旧生成 U=158，Z=1226；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 dsw_test_186__rep1＋S010 定位。

## 证据边界与训练候选

四条共缺的是把已返回的可核候选落实到 Open 的行动，未缺原 U 的越南材料，因为 U 没给过。工具均多 3 次且 Prompt 均增加，后两支省生成仅表示表述短。能够事前标出 R9–10 噪声反馈下的改写，不能把四支答错式退化都当此单步有用，也不能声称删除整步保题。
