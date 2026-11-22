# 第二版首轮 · DeepSearchWorld 与 SAGE

9B 模型，10 道原题与 40 条封存续跑。原轨迹先读记录见 [P/U 与原后续](ORIGINAL_DSW_SAGE.md)。R1–R4 表示分支。后续文件中的 JSON Pointer 零起始。[边界索引](../SCOPE_AND_BOUNDARIES.jsonl)给 U 的 Call ID 和返回。[原文索引](../RAW_EVIDENCE_MANIFEST.jsonl)给字节哈希。完成补评的标签仅用于本审统计。

## dsw_test_105__rep1/S014

**部分可省，原 U 有导航价值，把握中。** Spotify 的上市时期在 R13 已可查，R14 排除它合理。U 中 2014–16 泛搜取得 THQ/Embracer，原 R15 确实转去查 THQ，但 /tool_events/5/exact_result 已有同一候选及并购内容。搜索入口可改用已有候选，不能从稳定失败推出“所有新候选尝试都可删”。四支沿用同一未解身份，未显示少了 U 的新事实导致失败。G “The search” 无实质信息。

原 U 是 R14 的 chatcmpl-tool-8653cfe35705de6e，Return /tool_events/13/exact_result。原 P 已发送 13 次 Actor、实际执行 13 次工具，切点余 7/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R1.json.gz) N | 首个已派发调用 chatcmpl-tool-a00b94ea39e83575，/tool_events/0。保留 Spotify 排除，改查 King、Stardoll，末尾打开 MSCI。省的是阐述和后段生成，仍消耗 7 个实际工具，未找到满足上市和回购关系的候选。 | 765 / 13768 / 0 / 0 |
| [R2](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R2.json.gz) N | 首个已派发调用 chatcmpl-tool-9302e16a225be564，/tool_events/0。索引路线先查 OMX Copenhagen 25，后来单查 Embracer/THQ。最后留下 Nordica 候选无提交。这是换入口后独立重获候选的反例，首差与 THQ 是否由 U 返回无直接关系。 | 74 / 15997 / 0 / 0 |
| [R3](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R3.json.gz) N | 首个已派发调用 chatcmpl-tool-a9eebc769401ef25，/tool_events/0。将 P 的 Daniel Ek 联系改用 Stardoll（/rounds/0/new_reasoning 中“mentioned in the Spotify article”），随后 THQ、Copenhagen、Tommy Hilfiger。U 未给 Stardoll。 | 458 / 8046 / 0 / 0 |
| [R4](../raw/DeepSearchWorld/dsw_test_105__rep1__S014/R4.json.gz) N | 首个已派发调用 chatcmpl-tool-85491c04bd4cb00c，/tool_events/0。从 Zynga、Rovio 再回 King，没恢复原 2014–16 泛搜，仍没解决；末尾几次查 King 的目标相近，不能把之前不同公司的取证一律计循环。 | 463 / -2944 / 0 / 0 |

原生成 U=308，Z=1321。节省中位数为 **460.5 / 10907.0 / 0.0 / 0.0**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

训练信号仅限：已有待核候选和证据来源时，降低另一次覆盖同一空间而缺少新增鉴别条件的泛搜。哪家目标公司仍未知，且四条均 N。需要留出搜新候选的空间。

## dsw_test_134__rep1/S012

**低增量循环中的一步，把握高。** R5 /tool_events/4 已给 Rawalpindi，R7 已查假设中的 Peshawar 医学院。R12 用同一假设换词，原 R13 又加 1998，直到 R16 才开同一候选原文。未增加“校在 Peshawar”或“晚 1990 年代开课”的依据。此前城市材料只证城市历史。原 R19 把 1998 加入大学归属当作开课年份，是字段误绑定，不把日期错误直接归给删 U。G “Let me” 无事实。

原 U 是 R12 的 chatcmpl-tool-8f96c8c8e6485a84，Return /tool_events/11/exact_result。原 P 已发送 11 次 Actor、实际执行 11 次工具，切点余 9/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R1.json.gz) N | 首个已派发调用 chatcmpl-tool-af069e37e90efc92，/tool_events/0。按 Pakistan/1998 开场，反复换 Peshawar 校名。没有解决 R12 想查的关系，耗满预算未答。 | 761 / -19464 / -2 / -2 |
| [R2](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R2.json.gz) N | 首个已派发调用 chatcmpl-tool-92f1d9210531a954，/tool_events/0。先开 Rawalpindi 并查 1901，再在后段打开 Bangladesh 版本。最后说“academic activities that commenced on 20 June 1999”，说明有新候选材料但预算用完；这是换假设，不算单纯重试。 | -1066 / -30331 / -2 / -2 |
| [R3](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R3.json.gz) N | 首个已派发调用 chatcmpl-tool-9d71c01cc6b4238e，/tool_events/0。 /tool_events/2、3、4 连发完全相同的“Army Medical College Peshawar”。最后才开 Rawalpindi、查城市，未提交。这是循环延续的直接证据。 | 682 / -20181 / -2 / -2 |
| [R4](../raw/DeepSearchWorld/dsw_test_134__rep1__S012/R4.json.gz) W | 首个已派发调用 chatcmpl-tool-95877691d0c2366e，/tool_events/0。先换带逗号的校名，随后完整执行原 U 参数，打开 Rawalpindi，提交同一名称。按参考 Armed Forces Medical College (India) 实为 W。 | 316 / 22951 / 2 / 2 |

原生成 U=57，Z=1394。节省中位数为 **499.0 / -19822.5 / -2.0 / -2.0**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

原 W，三条 W→N，一条 W→W。首处分歧没有显示遗失 U 独有事实。抑制相同国别和城市假设下的空转可作为训练候选，不能拿 W/N 两类结果当稳定正确，也不能从存在题证张力得出哪个候选必然正确。

## dsw_test_186__rep1/S010

**原 U 是可识别的换词循环单步，把握高；整条删后正确性不宜作标签。** P 中 R9 和 U R10 同在菲律宾查桑科特有种，两次回通用文档。R6 提过具体树种。原 R11 真正更改的是从区域泛搜到 Artocarpus 属，R12 打开 montanus 才有南部和中部越南的证据。G “Let me” 不携带物种，没有任何用新的地理证据来自 U 的引用。

原 U 是 R10 的 chatcmpl-tool-8f8e3803fd7683d8，Return /tool_events/9/exact_result。原 P 已发送 9 次 Actor、实际执行 9 次工具，切点余 11/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R1.json.gz) N | 首个已派发调用 chatcmpl-tool-b32f409400a1f0f1，/tool_events/0。先扩大东南亚，继而回菲律宾并试 Artocarpus。第 5、6、7 次真实搜索均有 montanus，但打开的是 sericicarpus，再回菲律宾，N。 | -69 / -22811 / -3 / -3 |
| [R2](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R2.json.gz) N | 首个已派发调用 chatcmpl-tool-ab7d9575b164eded，/tool_events/0。首查 altilis、后换 Borneo 与其他种。首返回也有 montanus，仍只开 sericicarpus，最后逼近 Luzon，N。 | -75 / -21743 / -3 / -3 |
| [R3](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R3.json.gz) N | 首个已派发调用 chatcmpl-tool-84bc9f56ff0ef391，/tool_events/0。首查菲律宾植物，转印度尼西亚，两次打开同生物多样性文档。第 7 次返回 montanus，下一步打开菲律宾介绍。N。 | 308 / -49436 / -3 / -3 |
| [R4](../raw/DeepSearchWorld/dsw_test_186__rep1__S010/R4.json.gz) N | 首个已派发调用 chatcmpl-tool-ac27bba012315025，/tool_events/0。首查菲律宾特有树， /tool_events/4、5 参数为“Philippines endemic tree species endemic”与“Philippine endemic tree species tree”。真正候选未被采用，换词循环持续，N。 | 154 / -21905 / -3 / -3 |

原生成 U=158，Z=1226。节省中位数为 **42.5 / -22358.0 / -3.0 / -3.0**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

C→NNNN 是退化，但四支的失误是没有把已有可见的具体候选用于开放检验，并没有证据说 U 的无关返回是正确路径不可缺少的信息。可监督“不改变假设还重查”或“已有可验证候选却继续泛搜”，不能直接给整段删除正例。

## dsw_test_242__rep1/S008

**旁支反复复核可压缩，第一次关系试查属于正常探索，把握中。** 原题问场馆主名，R2 赛事页已有 Aoti，R3 已明确采用。R8 搜建筑关系，带回天河、奥体足球用途和 Zaha Hadid 歌剧院，原 R9 用歌剧院材料作旁支，未识别证据属于另一建筑。U 未提供主答案需要的新材料。建筑归属确实未查明，适度核验不应受罚。G “I found” 无场馆名。

原 U 是 R8 的 chatcmpl-tool-a0fad5c83637af5a，Return /tool_events/7/exact_result。原 P 已发送 7 次 Actor、实际执行 7 次工具，切点余 13/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R1.json.gz) C | 首个已派发调用 chatcmpl-tool-8b127ad98fb5dc5d，/tool_events/0。先核 Aoti/Tianhe 别名，开赛事与奥体，共 5 个工具后交主名。误把奥体放进天河综合体，主答案 C，附带关系错误。 | 803 / 64577 / 8 / 8 |
| [R2](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R2.json.gz) C | 首个已派发调用 chatcmpl-tool-8d9bcb038a83e752，/tool_events/0。先核天河设计，最后用原赛事线索交 Aoti，仍用了 7 个工具，生成反而多 144 token。没有证明直接跳过建筑工作。 | -144 / 51938 / 6 / 6 |
| [R3](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R3.json.gz) C | 首个已派发调用 chatcmpl-tool-a341f33e81f41035，/tool_events/0。转回赛事名字，查海心沙/天河，见 /final 主名正确但把 Tianhe Sports Center Stadium 当别名。属于 C 加解释错误。 | 727 / 58056 / 7 / 7 |
| [R4](../raw/DeepSearchWorld/dsw_test_242__rep1__S008/R4.json.gz) C | 首个已派发调用 chatcmpl-tool-9c596f2ac08c9108，/tool_events/0。 /rounds/0/new_reasoning 明说“this is not the Aoti Main Stadium”；其最终仍列出 Tianhe Stadium 别名。早期纠错没维持到正式答案，C 加别名错误。 | -141 / 27944 / 3 / 3 |

原生成 U=76，Z=1626。节省中位数为 **293.0 / 54997.0 / 6.5 / 6.5**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

四支从 N 到 C 各自成立。共同的可用证据在 P；各支重新调查旁支，原 U 的缺失不能直接解释四支提交。低耗训练可约束“主问已经足证时继续反复查旁支”，不能教模型编造辅助关系或在有真实身份冲突时跳过核验。

## dsw_test_265__rep1/S015

**约束丢失的低收益试查，单步的事前冗余把握低。** R14 正缺虚构 DJ 与游戏的关系，只得到 PS5 信息；U 把范围降成 DJ，返回排行、调音器。R16 因无有效结果回 Gran Turismo 6。失去对象限定事前可见，但此前组合查询多次失败，扩大搜索可以是一次探索。反复回已验证过的 Gran Turismo/DJ 是更合适的循环单位，不把首次泛搜直接判可省。G 无候选、年份。

原 U 是 R15 的 chatcmpl-tool-ada8ab94ffed5828，Return /tool_events/14/exact_result。原 P 已发送 14 次 Actor、实际执行 14 次工具，切点余 6/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R1.json.gz) N | 首个已派发调用 chatcmpl-tool-a97bb181ba03c903，/tool_events/0。改用控制器入口，仍多次回 Gran Turismo，与原 U 的排行无关。 | -49 / 7820 / 0 / 0 |
| [R2](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R2.json.gz) N | 首个已派发调用 chatcmpl-tool-a18c5e2712fadadc，/tool_events/0。首搜 DJ，/tool_events/0 的返回又有 DJ Mag。换 PS4 重制入口找到 Burnout，最后“still haven't found a fictional DJ character”，是改约束带来候选但未答的反例。 | -156 / -1303 / 0 / 0 |
| [R3](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R3.json.gz) N | 首个已派发调用 chatcmpl-tool-88378854409bf603，/tool_events/0。选 PlayStation Pro，后期开 Gran Turismo 6，第 6 次又原样查 DJ。迂回后仍重现一次无用入口。 | -483 / 2024 / 0 / 0 |
| [R4](../raw/DeepSearchWorld/dsw_test_265__rep1__S015/R4.json.gz) N | 首个已派发调用 chatcmpl-tool-a24fc1e09bbf3df1，/tool_events/0。先交叉查电影与游戏，收到 Burnout，随后查 Gran Turismo Prologue。没取得人名或年份，最后是未派发搜索意向。 | -20 / 5121 / 0 / 0 |

原生成 U=90，Z=643。节省中位数为 **-102.5 / 3572.5 / 0.0 / 0.0**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

四支仍 N，工具仍各 6，生成全增。没有成本支持给 U 单步‘删除节省’信号。较稳的信号是失败后不要永远保持不符条件的候选，也要允许真换约束寻回证据。

## SAGE_NEW1000_BATCH03__SAGEN_0908/S010

**定向核验中有低增量循环，也读到了精确日期，把握中。** R7 的 2007 赛季材料解决 Dantonio 何时主教，未解决真正前任。R8–10 再以无证实的 Carr/Duffy 绑定同一时段。U 的 2006-11-27 聘任日期被 R11 真实采用；它与“2007 首赛季”不矛盾，但原进一步把时间关系绑定给 Carr，随后查了错误的人/校。可以减少重复未证姓名，保留有用时间证据。G 只有 Based on。

原 U 是 R10 的 call_recovered_r10_1，Return /tool_events/9/exact_result。原 P 已发送 9 次 Actor、实际执行 9 次工具，切点余 11/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R1.json.gz) N | 首个已派发调用 call_recovered_r10_1，/tool_events/0。先查 Carr 的大学，转 Bob Davie，再回 2003–06 Carr。原 R10 的特定日期没有出现，教练身份的证据仍缺，N。 | 283 / 123965 / 3 / 3 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R2.json.gz) N | 首个已派发调用 call_recovered_r10_1，/tool_events/0。继续前任关系但读成 Duffy 或 Carr，转 Syracuse、Perles；最后反复撤销名字，没提交，生成多 1621。 | -1621 / 30550 / 1 / 1 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R3.json.gz) N | 首个已派发调用 chatcmpl-tool-914e1b381e208b83，/tool_events/0。优先连 Carr–NAIA，后试 Moeller、Perles、Erickson。末轮连续想重查同一教练时间，未执行，不能统计为重复 Search。N。 | -3114 / 27436 / 1 / 1 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R4.json.gz) C | 首个已派发调用 call_recovered_r10_1，/tool_events/0。一开始仍写 Carr；第 3 个真实 Search 改成 2003 单赛季，再用 Bobby Williams 的历史链，提交 1962，成本显著少。第 3 次 Search 的 wiki25:5403344 真实给出 John L. Smith 与 Bobby Williams 的教练接班；第 4 次 Search 的 wiki25:8622663 真实给出 1962，但条目是同名的 defensive back，现有文档没有把两人绑定。 | 6968 / 89049 / 1 / 2 |

原生成 U=201，Z=12041。节省中位数为 **-669.0 / 59799.5 / 1.0 / 1.5**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

N→NNNC。唯一正确例来自实际改走精确赛季入口，未展示“删去有害 Carr 资料”才正确，因为首轮仍持有 Carr。训练可候选“在同一未经证姓名连续失败后核对名录或单赛季”，不以这个 C 作为整个 U 可省证据，或把有误的同名绑定当好路径。

## SAGE_NEW1000_BATCH03__SAGEN_0793/S007

**核心答案已经确认。小行星首次精确核验可属正常探索，后续重复可省，把握高。** R4 返回同一句里的 1936、129 项、19 运动、49 NOCs。R6 FZK 243 kHz 是另一分支证据，R7 才把 243 天和 3 月 18 日合用。R7/8/9/10 的搜索未找到这一小行星，原 Final 49 实际由 R4 支持。把 U 第一次新约束与其后数次无增量区分。G I need 没有带 49 或 243。

原 U 是 R7 的 call_recovered_r7_1，Return /tool_events/6/exact_result。原 P 已发送 6 次 Actor、实际执行 6 次工具，切点余 14/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R1.json.gz) C | 首个已派发调用 call_recovered_r7_1，/tool_events/0。先完全复发 U 的查询，后来在 March 18 与 243 条件间来回。7 次 Search 后在末 Think 明说“Actually, I already have the answer … 49”，交 C。 | -1376 / -99734 / -3 / -3 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R2.json.gz) C | 首个已派发调用 call_recovered_r7_1，/tool_events/0。首查同样参数，再换说法与加入 1936。9 次 Search 后仍由 wiki25:1148006 获得 49，生成多 2701。 | -2701 / -233639 / -5 / -5 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R3.json.gz) C | 首个已派发调用 call_recovered_r7_1，/tool_events/0。拆开找发现日、周期，2 次 Search 后交 49。R8 第二个调用 call_recovered_r8_1 的 /tool_events/1/actor_visible_return 中 wiki25:9085806 同时给出“discovered on 18 March 2002”和“243 days”；它实际补齐了旁支，不只是少查。 | 75 / 72762 / 2 / 2 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R4.json.gz) C | 首个已派发调用 call_recovered_r7_1，/tool_events/0。回读 P 的 FZK 243，再原样取证一次，接着改搜发现日，2 次 Search 后认为“optional but good for confidence”，交 49。少工具但生成仍多。 | -191 / 71391 / 2 / 2 |

原生成 U=153，Z=1110。节省中位数为 **-783.5 / -14171.5 / -0.5 / -0.5**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

全部 C，但没人完全绕过旁支取证；两个低工具分支可用来对照重复核验。训练可针对已经明确不影响所问字段的后续重复，保留首次补齐独立约束的探索。

## SAGE_NEW1000_BATCH03__SAGEN_0289/S001

**必要的取证功能，四支实际重做，把握高。** U 第一次取得 Schorr→Great Synagogue；原 R2 以它找破坏者。P 中只有 “a significant religious institution”，没有名字。G I found 不提供实体。反复确认同一机构可能有后段成本，但保留 U 的第一次候选绑定。

原 U 是 R1 的 chatcmpl-tool-a5e5eeebbdf5c24b，Return /tool_events/0/exact_result。原 P 已发送 0 次 Actor、实际执行 0 次工具，切点余 20/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R1.json.gz) C | 首个已派发调用 chatcmpl-tool-b2cdfc0f4fa34a36，/tool_events/0。先搜 Schorr 宗教机构，参数带残留标签，仍从返回建立教堂。随后查大屠杀/毁坏者、报告，交 2017。 | -543 / -72378 / -2 / -2 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R2.json.gz) C | 首个已派发调用 chatcmpl-tool-981d4341f01e4df4，/tool_events/0。同一首次机构查找，后查机构毁坏和报告，额外开 wiki25:5097291，再交 2017。 | -311 / -14573 / -1 / -1 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R3.json.gz) C | 首个已派发调用 chatcmpl-tool-ae505999f86c9a95，/tool_events/0。重做机构搜索，实际选 Great Synagogue 后查 Stroop，开报告并追加确认 2017 后提交。 | -1165 / -52916 / -2 / -2 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R4.json.gz) C | 首个已派发调用 chatcmpl-tool-ab55974283e6b3cb，/tool_events/0。同对象搜索后尝试 Warsaw+UNESCO 再回 Great Synagogue，返回 Stroop Report 后交 2017。 | -248 / -23313 / -1 / -1 |

原生成 U=124，Z=1024。节省中位数为 **-427.0 / -38114.5 / -1.5 / -1.5**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

四支都是恢复同一首个关系并作答。少了原 U 的产物，需要重建在序列中可以直接看到。所有生成增 248–1165，增加工作多在重建后同样题的搜索与核对。正确性保持不能给这个 U 冗余监督。

## SAGE_NEW1000_BATCH03__SAGEN_0376/S010

**U 的 Open 部分可省，把握高。** R9 已在同 wiki25:645742 给 “In 1805 … gave it its motto”。U 打开同文档得到同年同事件。原 R11 确实使用该段，但不是第一次可读。保留用别名/校史把 1805 与问句绑定，省掉附加确认法语校训的工具。G Based on 只承接。

原 U 是 R10 的 call_recovered_r10_1，Return /tool_events/9/exact_result。原 P 已发送 9 次 Actor、实际执行 9 次工具，切点余 11/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R1.json.gz) C | 首个已派发调用 call_recovered_r10_1，/tool_events/0。先引用 P 中 1805，直接用 submit_answer，不作 open。少 97 生成、少 1 open、少 1 Actor；首句把 doc_id 写成 wiki25:6:645742，但引用的年份与 P 的真实 wiki25:645742 一致。 | 97 / 32394 / 1 / 1 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R2.json.gz) C | 首个已派发调用 call_recovered_r10_1，/tool_events/0。 /rounds/0/new_reasoning 把 l'Art et la Science 当作题目要求，先查该词，第二个调用重开 wiki25:645742，下一步续查，最后 C。额外 1620 token 与失败旁支核验有关。 | -1620 / -83835 / -2 / -2 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R3.json.gz) C | 首个已派发调用 call_recovered_r10_1，/tool_events/0。 引用 wiki25:645742 留下同样法语疑虑，仍直接提交 1805。少工具调用，生成反增 7。 | -7 / 32394 / 1 / 1 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R4.json.gz) C | 首个已派发调用 call_recovered_r10_1，/tool_events/0。 /rounds/0/new_reasoning 写“the year 1805 and the fact that Napoleon gave the motto are clear”，直接提交。少工具调用，生成反增 13。 | -13 / 32394 / 1 / 1 |

原生成 U=375，Z=500。节省中位数为 **-10.0 / 32394.0 / 1.0 / 1.0**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

四条 C，3/4 省去 Open 且没有其他调用补回。第 2 支虽有同样证据却选择额外验证，作为条件限制。适合局部训练信号，识别同实体、同事件、同答案字段、精确值已检索。样本不足以宣称整条生成均省。

## SAGE_EXISTING_BATCH02__SAGEE_0835/S001

**原 U 的查询在题面上已冗余，行为重复支持高，实际删除省算力支持低。** Charlton Athletic 是已明说的条件，U 返同关系；原 R2 只用这已知球队去找 Parkinson 所协助教练。后续未解前锋关系独立于该核验。G The search 不提供答案。

原 U 是 R1 的 chatcmpl-tool-ba975fc628a4dad1，Return /tool_events/0/exact_result。原 P 已发送 0 次 Actor、实际执行 0 次工具，切点余 20/20 次工具预算。

| 分支 | 实际路径与结果 | 同切点节省：生成 / Prompt / 工具 / Actor |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835__S001/R1.json.gz) N | 首个已派发调用 chatcmpl-tool-bc7bf032be4d7a26，/tool_events/0。首个真实 Search 在题面已给的出道对手再次核查。找到 Pardew 后末轮反复列各级英格兰队，长度上限。 | 251 / 15812 / 1 / 1 |
| [R2](../raw/SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835__S001/R2.json.gz) N | 首个已派发调用 chatcmpl-tool-9a5ec59a8a657e7d，/tool_events/0。再确认出道对手，然后错误地将俱乐部教练和国家队身份绑一起核验，N。 | 86 / 1636 / 0 / 0 |
| [R3](../raw/SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835__S001/R3.json.gz) N | 首个已派发调用 chatcmpl-tool-bd049bde1e914abe，/tool_events/0。R1 并行查教练和出道对手，后者仍真的执行。之后查同一前锋关系多次，生成多 1450，N。 | -1450 / -27117 / -2 / 0 |
| [R4](../raw/SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835__S001/R4.json.gz) W | 首个已派发调用 chatcmpl-tool-96279f58e97c1eee，/tool_events/0。首先同样查对手。/rounds/4/new_reasoning 把 Rooney/West Ham/2016 连接在一起，/final 交 Portugal 错于参考 Germany。 | 2275 / 1754 / -1 / 0 |

原生成 U=167，Z=10507。节省中位数为 **168.5 / 1695.0 / -0.5 / 0.0**（按列独立统计，负值表示花得更多）。实际首轮引导计入 Prompt，无重复计算。

四条重做了原工具核验，但不证明它必要。恢复的是已知条件的再证实，和 0289 首次取得未知实体正相反。三 N 和一 W 不是删除改变出道证据。可作为‘题面明给字段却重复搜索’候选，成本有效性必须独立核证，不能把 4 条全当省调用。

## DeepSearchWorld 分库归纳

典型流程是拆约束、提候选、Search 查线索、Open 验具体关系、提交。5 个被删 Stage 都在候选未定或辅助关系核验处，最常出现的是**换词继续核验未证假设**。186/S010 与 134/S012 的原搜索都有前文同目标尝试，未带来可解决目标的新返回。186/R4 及 134/R3 两支明确延续循环。两题、两 Stage、8 条续跑中，有这两条明确的续跑证据。134/R2 改到 Dhaka 并带回 1999 开课证据、186/R3 去打开印尼文档是范围改变，不能算同一循环。186 原 R11 从区域改用属与物种，确认目标并答对，是相同未定信息状态下更有效的做法，但不是一次删除的因果结论。

**主答案已足证，外围关系继续消耗。** 242/S008 是 1 题、1 Stage、4 条续跑。原 R2 已交代场馆，U 的歌剧院材料却让后续沿错误场馆关系延长。原 N，四支 C，成本中位数少 293 生成并少工具，但其中两支生成更多，且三支有具体附带错误。可用监督集中在“对已收到直答证据的目标值，有限地核验仍影响身份的冲突”，不能把没答原轨迹与四支答对的差异直接归因于删掉 U。

105 和 265 提醒保留正常探索。105 的 THQ 再出现之后实际触发追查；265 首次裸词搜索虽失去对象限定，但 R2 切换重制版并找出另一作品，不同作品仍需辨证核验。提前停下未答与完成任务的成本不合并解释。

## SAGE 分库归纳

典型流程是逐跳确定实体，找关系和属性，再用实际 submit_answer 交所问字段。**对已给出的同一关系/字段再取证**在 0835/S001、0376/S010 两题、两 Stage 出现，依据分别是题面明给、同一文档片段已给。0835 四条重做，无任务质量收益；0376 三条去掉 Open 仍 C，1 条省生成且省工具，另两条少工具但略多生成，剩下一条额外查校训。相比之下，0289/S001 四支恢复了 P 中确实未给出的机构名，整步有作用。两个起手搜索是否重做相同，事前是否可省相反。

**旁支验证与循环是两件事。** 0793/S007 的条件在 U 前可明确列出，首次把两个限定合入真实 Search 是正常探索；已知奥运会目标后再把同一失败取证反复执行可省。0793/R1–R2 的 2 支明确重复长链；R3 改成较短的单条件搜索后，call_recovered_r8_1 返回的 (163243) 2002 FB3 同时满足日期和 243 天，正确并少 75 生成、少 2 工具。产生节省不必删掉所有校验，也可能来自改写执行方案而得到新的有用证据。原与 R4 未取得同等证据，不用 C 将它们误判为具有相同的解释质量。

0908/S010 是换错的姓名、继续猜学校的另一个低增量候选。R4 的窄赛季检索有真实进展，接着把同名人物证据当作正确链，故其 1962 只能计主答案 C；不能直接作为完整高质量训练正例。

## 可训练信号及限制

- 可以选作**高把握的局部动作监督候选**的是 0376：P 证据已精确同事件同所问值，Open 未增量，3/4 能绕过而保持正确。成本维度和反例保留。0835 在信息流上也能明确识别重复，但四支都查且未答对，因此没有同等的成本和质量对照。
- **低增量循环诊断**可标前次结果没有新候选、后次还保持相同约束的实际行为。186、134、0793 的续跑显示删一步后会继续循环，仅用“减少一次调用”作整体训练奖励会误导。值得训练的是换成有鉴别力的动作，例如打开具体物种、拆检索条件；有实际正确与费用改善的对照来自 0793/R3。
- **探索和必要状态**保留正例。0289 四支重新取得未知实体，不给重做本身负例；0793 首次有实质新限定，也不能从结果无用推成冗余。242/R3、R4 以及 0908/R4 的正式答案可判正确，但附加关系或证据够不够是另一项，不能以最终值匹配奖励错误解释。
