# DeepSearchWorld · dsw_test_265__rep1/S015

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

目标字段是同一虚构 DJ 电影的发行年份，必须先有角色及游戏/影片实体映射。P R4 和 R9 已原样查 Gran Turismo DJ character；R6/R11 读电影或系列内容后都提无指定 DJ。R14 搜 PS5 与 DJ，只回主机变体。仍没有证据锁定虚构角色。

切点前 Actor 14，已派发工具 14，余工具 6/20。

## U 与 Z 的实际依赖

R15 提出直接搜 DJ，相对 P 查询实际取消游戏与角色限定，返回 DJ Mag 与设备；Z/R16 反馈不能找到 “fictional DJ character”，再用 Gran Turismo 6 DJ，返回的前五个条目与 R4/R9 相同。一次去限定的试查不等于同对象同约束重复。反馈未关闭缺口后恢复早先 Gran Turismo 的同一工作才是可见的空转。原最后只有 Burnout 未派发的 Open。

U 在 R15，Call `chatcmpl-tool-ada8ab94ffed5828`，原文思考 `/rounds/14/reasoning_content`，Call `/rounds/14/tool_calls/0`、Return `/tool_events/14/exact_result`。[封存原轨迹](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/original.json.gz) · [Stage 源映射](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `The search`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 N。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R1.json.gz) N | Round 15 `chatcmpl-tool-a97bb181ba03c903`，/tool_events/0：PlayStation controller interactive features。从控制器验证开场，不用 DJ 排行。随后交替 Gran Turismo、角色及电影，仍耗满工具，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -49 / 7820 / 0 / 0 |
| [R2](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R2.json.gz) N | Round 15 `chatcmpl-tool-a18c5e2712fadadc`，/tool_events/0：DJ。符合被删 U 的裸词 Search，返回仍是 DJ Mag。真正不同的变化是更换作品过滤为 PS4 重制版，查到 Burnout 后明确还没找到虚构 DJ，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -156 / -1303 / 0 / 0 |
| [R3](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R3.json.gz) N | Round 15 `chatcmpl-tool-88378854409bf603`，/tool_events/0：PlayStation Pro console high-end variant。从 PS Pro 找高配机型，随后又查 Gran Turismo 6。末个已派发 Search 才回到完全相同的 DJ。后续寻找角色中断，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -483 / 2024 / 0 / 0 |
| [R4](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R4.json.gz) N | Round 15 `chatcmpl-tool-a24fc1e09bbf3df1`，/tool_events/0：film DJ character video game。从电影与电玩关联开始，取回 Burnout 名称后仍去 Gran Turismo Prologue。未完成角色、影片、年份三层绑定，N。 (UNEXECUTED_TOOL_PROTOCOL_STOP) | -20 / 5121 / 0 / 0 |

节省中位数 **-102.5 / 3572.5 / 0.0 / 0.0**。旧生成 U=90，Z=643；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 dsw_test_265__rep1＋S015 定位。

## 证据边界与训练候选

R2/R3 在不同位置重复裸词，表示原方向的空转未消失。R4 的不同目标是真搜索决策而非缺失旧 DJ 排行。每支工具 6、Actor 7 等于旧，与另一路线并行比较，生成四条都增加；没有净节省或保持正确的证据。候选训练信号为遇无关结果后不要用一贯未证假设去循环，但首次测试较宽的可靠入口仍可保留。
