# DeepSearchWorld · dsw_test_242__rep1/S008

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

题给是男子一万米场馆名，赛事、日期、城市可鉴别哪个场馆；建筑方及花形可在尚有场馆冲突时作辅助。R2 /tool_events/1 的事件原页直答 “Aoti Main Stadium, Guangzhou, China on 26 November 2010”。R3 明确采用。R7 打开天河体育中心只证 Tianhe Stadium 自身，尚未建立其与 Aoti 的同一或包含关系。

切点前 Actor 7，已派发工具 7，余工具 13/20。

## U 与 Z 的实际依赖

R8 用 Aoti、Tianhe 和设计方一起查，返回广州歌剧院“designed by Zaha Hadid”，不是指定场馆；R9 /rounds/8 实际用这一材料作为旁支，查询又回海心沙。R11 实开 Guangdong Olympic Stadium 则获得 Ellerbe Becket 与花瓣形屋顶。把搜索特定真冲突与反复拼不相关实体分开：该次可以探索身份冲突，原 Z 的有限名证已够答主问，继续用弱相关材料拖延交卷可压缩。旧结束只是未派发的 search，不算正式回答。

U 在 R8，Call `chatcmpl-tool-a0fad5c83637af5a`，原文思考 `/rounds/7/reasoning_content`，Call `/rounds/7/tool_calls/0`、Return `/tool_events/7/exact_result`。[封存原轨迹](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/original.json.gz) · [Stage 源映射](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `I found`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 N。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R1.json.gz) C（原 U，补评） | Round 8 `chatcmpl-tool-8b127ad98fb5dc5d`，/tool_events/0：Aoti Main Stadium Tianhe Sports Center 2010 Asian Games。从已有天河材料作同一场馆核验，改用赛事页、奥体 Open。5 工具后提交主名，但把 Tianhe Sports Center 填作包含关系，C 有解释错误。 (MODEL_FINAL_STOP) | 803 / 64577 / 8 / 8 |
| [R2](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R2.json.gz) C（原 U，补评） | Round 8 `chatcmpl-tool-8d9bcb038a83e752`，/tool_events/0：Tianhe Sports Center architecture design firm international。转查天河设计方而非 U 的 Aoti+Tianhe 组合。用 Olympic/Aoti 同名材料给主答案，C。比旧少 6 工具却多 144 生成。 (MODEL_FINAL_STOP) | -144 / 51938 / 6 / 6 |
| [R3](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R3.json.gz) C（原 U，补评） | Round 8 `chatcmpl-tool-a341f33e81f41035`，/tool_events/0：Aoti Main Stadium Guangzhou 2010 Asian Games architecture design。试赛事与场馆设计，回海心沙和 Tianhe；直接引用早有的赛事场馆名并提交，仍误列 Tianhe Sports Center Stadium，C。 (MODEL_FINAL_STOP) | 727 / 58056 / 7 / 7 |
| [R4](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R4.json.gz) C（原 U，补评） | Round 8 `chatcmpl-tool-9c596f2ac08c9108`，/tool_events/0：Aoti Main Stadium 2010 Asian Games stadium design。首轮判断 Tianhe 不等于 Aoti；到最终答复又把 Tianhe 写成别名，和 /rounds/0 的判断不一致。多查别名后才交，C。 (MODEL_FINAL_STOP) | -141 / 27944 / 3 / 3 |

节省中位数 **293.0 / 54997.0 / 6.5 / 6.5**。旧生成 U=76，Z=1626；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 dsw_test_242__rep1＋S008 定位。

## 证据边界与训练候选

保留验证主问冲突的功能，精简 R8 后借 Zaha Hadid 或海心沙旁支推身份的泛查。四支都重新作过外围调查，无法说 U 被绕过后立刻停止，观察到的是不用解决所有外围关系也能形式提交。原 N 是未派发工具；四个新 C 不计解释错误的正确率。两支生成增加，工具均少，资源没有统一方向。训练可以约束供证据支持的主答案优先，须排除含误别名的解释作为完整正例。
