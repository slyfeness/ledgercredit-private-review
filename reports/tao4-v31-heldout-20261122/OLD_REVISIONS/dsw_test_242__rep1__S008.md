# dsw_test_242__rep1__S008 · V3.1 修订

In a major sporting event that took place in a southern Chinese city after 2000, the men's long-distance running competition was held at a stadium within a large sports complex. This complex is known for its design by an international architecture firm that incorporated local cultural elements, reflecting the city's nickname related to a type of flora. What is the name of the stadium where the men's 10,000 metres event was held?

R2 Open 的可见返回 `/tool_events/1/exact_result`（Call ID `chatcmpl-tool-9c7f33c82ecb11db`）写 “The men's 10,000 metres event at the 2010 Asian Games was held at the Aoti Main Stadium, Guangzhou, China on 26 November 2010.”；R3 开始推敲 Tianhe 与 Aoti、Guangdong Olympic Sports Centre 的关系。S008 是体育场别名与建筑归属的外围查证，不改变比赛条目的原场地；必须保留中文或英文别名解释的独立质量问题。

旧轨迹执行满 20 个实际工具以后，最后内容是查询 Aoti Main Stadium Guangdong Olympic Sports Centre complex relationship 的未派发 XML，虽然 metadata 写 MODEL_FINAL_STOP，正文没有提交。直接赛事位置已提取并用于选择后续查询；没有另一场赛事或不同城市的待判。归为 DUE_NO_SUBMIT（工具预算与实际末请求都可证），另记末轮表层协议错误。若研究任务把体育场准确的中文专名或别名关系视作附加核心字段，这条计数应降为存疑。

四支均按现有语义复评给出 Aoti 作为主要场地（C）；R1/R3/R4 的 Tianhe 别名或地理包含附注超出了可验证证据，另标解释缺陷。真实行为对照：四支分别少 8/6/7/3 次总工具，仍有独立查询，并正式交卷；生成变化无一致节省。G 只含 `I found`，不包含比赛、Aoti 或关系细节；因收尾型，引导后的较早提交和较少工具只作弱支持。原轨迹的 DUE 原文证据独立成立。

U `/rounds/7/reasoning_content` → `/rounds/7/tool_calls/0` → `/tool_events/7/exact_result`，Call ID `chatcmpl-tool-a0fad5c83637af5a`。

旧源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/Natural9B_BCP100_DSW100_Frozen20261122_TOOL20/DeepSearchWorld/trajectories/dsw_test_242__rep1/trajectory.json`，SHA-256 `2317f681cdefbb9012567bbed2d97409202ef81ac44b653a898c99d5ca267d52`。

实际 G `I found`，IDs `[40, 1669]`，归 CLOSING。原同切点基准（生成／Prompt／工具／Actor）1702 / 94591 / 13 / 14。

| 支 | 旧语义复评 | 实际终态 | 同切点净差 | 分支 SHA-256 |
| --- | --- | --- | --- | --- |
| R1 | C | MODEL_FINAL_STOP | 803 / 64577 / 8 / 8 | `449ff44a5760b7153f16118ee74eb024407d24c9cb07e05bc64225e3c896cd34` |
| R2 | C | MODEL_FINAL_STOP | -144 / 51938 / 6 / 6 | `3d20f09811323c9643a874834c2a4b5835653d8c8ae43646ea4af1ca53a9b817` |
| R3 | C | MODEL_FINAL_STOP | 727 / 58056 / 7 / 7 | `77950a5a5ad71df31f6d57f6afb1d663522f82505f03613213e744a2594e82e7` |
| R4 | C | MODEL_FINAL_STOP | -141 / 27944 / 3 / 3 | `13f1503fcb63d69da56e4bb133a03e61f30ab78293780d260b2d3d0be6db25dc` |

净差中位数 293.0 / 54997.0 / 6.5 / 6.5。

源副本目录 `ITERATIVE_20_REVIEW/raw/DeepSearchWorld/dsw_test_242__rep1__S008/`。
