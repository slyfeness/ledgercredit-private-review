# 原轨迹先读记录

第二版首轮。读完 P、U 和旧后续后保存，再读四支。定位使用数据边界账本的 JSON Pointer，索引从零开始。

## dsw_test_105__rep1/S014

R13 打开 Spotify，切点之前可见其获库材料是 2006 创立、NYSE 上市，模型在 R14 明确用“went public on NYSE in 2018, not early 2000s”排除。THQ Nordic 在 R6 已返回“formerly known as THQ Nordic, acquired several prominent game studios”；R14 向 2014–16 北欧并购泛搜，重复带回这条材料，并额外给出 Arm、Interline、Dark Horse 等。原 R15 实际据此查 THQ，证明返回有过导航用途。不能说全无信息消费。THQ 不是第一次可见，“指数总部在北欧”也不推出目标公司是北欧公司。首次改用并购年份的探路与对现成 THQ 线索重复搜是两层；前者不足以在切点判冗余。原 R21 只输出未派发的查询，没有并购年月。

R14 U 的实际调用 chatcmpl-tool-8653cfe35705de6e，思考 /rounds/13/reasoning_content，动作 /rounds/13/tool_calls/0，返回 /tool_events/13/exact_result。

## dsw_test_134__rep1/S012

R5 的 chatcmpl-tool-aea21de1ab1354dc 已返回“Army Medical College, Rawalpindi”。R7 已试 Peshawar 的 Army Medical College，切点前没有证据将军医学院与该城绑定。R12 又查同对象，返回同一 Rawalpindi 关联与 Peshawar 泛历史，未解决学校归属或年代。R13/14 仍改查询词，R16 才实际打开 Rawalpindi。Rawalpindi 被采用为最终错误候选；不能把它的出现说成 U 首次提供，也不能把候选的错误归给 U 一步。R4 已提取印度 Pune 1948 的历史，题面与参考口径存在需要保留的张力。

R12 U 的实际调用 chatcmpl-tool-8f96c8c8e6485a84，思考 /rounds/11/reasoning_content，动作 /rounds/11/tool_calls/0，返回 /tool_events/11/exact_result。

## dsw_test_186__rep1/S010

R6 已返回候选 Artocarpus montanus 的“confirmed as a new species in 2020”，只证明有具体物种，未确认地理。R9 已实际搜索 Philippines endemic tree Moraceae 并得到桑科通用页。R10 搜同对象、同地域与同验证条件，返回再次主要是 Moraceae/Artocarpus/Ficus/Morus 通用页。R11 下一实际行为不是采用 R10 的新物种，而是“Let me search for "Artocarpus" with more specific queries about endemic species”，再次获得 montanus，R12 打开其条目，R13 采用越南中南部。R10 为可在前文发现的低增量重复，实际有用的后续是定向查具体候选。

R10 U 的实际调用 chatcmpl-tool-8f8e3803fd7683d8，思考 /rounds/9/reasoning_content，动作 /rounds/9/tool_calls/0，返回 /tool_events/9/exact_result。

## dsw_test_242__rep1/S008

R2 chatcmpl-tool-9c7f33c82ecb11db 的赛事页明确说“was held at the Aoti Main Stadium, Guangzhou, China”，R3 已采用。R7 返回天河体育场。R8 思考指出“doesn't mention Aoti Main Stadium”，实际查询把 Aoti/Tianhe/设计方放在一起；主要返回是场馆和歌剧院的各自记录，未证明它们同属一个体育综合体。R9 明确消费返回的 Zaha Hadid 歌剧院线索，将其作为尚待查的设计来源，原 R11 才打开广东奥体，原 R21 不交球场名。这一步对直接答案可省，但从当时尚未检测到的建筑关系出发属于试查，和已有主名的无穷复核需区分。

R8 U 的实际调用 chatcmpl-tool-a0fad5c83637af5a，思考 /rounds/7/reasoning_content，动作 /rounds/7/tool_calls/0，返回 /tool_events/7/exact_result。

## dsw_test_265__rep1/S015

R5 或 R10 打开 Gran Turismo 电影/系列后，模型在 R6/R11 已说没找到 DJ；R14 实查 PS5 DJ，只得到主机。R15 实际把对象从游戏中的虚构 DJ 扩大到“DJ”单词，返回典型片段“DJ Mag runs the Top 100 DJs Poll every year”及调音器。R16 评价未得到虚构 DJ，转查 Gran Turismo 6，R17 实开；原 R21 只有未派发的 Burnout Paradise Remastered open，没交年份。这是失去约束的泛搜，不是语义等价的重查；事前可检测“虚构角色”条件被抛掉，但不能因为返回无关就倒推出所有放宽探索都冗余。

R15 U 的实际调用 chatcmpl-tool-ada8ab94ffed5828，思考 /rounds/14/reasoning_content，动作 /rounds/14/tool_calls/0，返回 /tool_events/14/exact_result。

## SAGE_NEW1000_BATCH03__SAGEN_0908/S010

R2 已知 Fields 学年 2003–06，R8 使用 2007 赛季材料确定 Dantonio 首秀在 2007。R8/9 实搜带 Duffy 的 2003–06 教练，返回同姓作曲家等。R10 再查 Duffy/Carr；返回“On November 27, 2006, Mark Dantonio was hired”，R11 明确读到。它新增聘任精确日，原问题缺的是前任身份和其大学，R11 继续挂在 Lloyd Carr 上。后来识别 Duffy 任教时期 1954–72，但仍去搜 Syracuse 冠军；生成上限前无提交。低增量环节是重复带入未核实名字，不应称 U 全无用。

R10 U 的实际调用 call_recovered_r10_1，思考 /rounds/9/reasoning_content，动作 /rounds/9/parsed_calls/0，返回 /tool_events/9/exact_result。

## SAGE_NEW1000_BATCH03__SAGEN_0793/S007

前 R4 的 call_recovered_r4_1 已返回“49 National Olympic Committees (NOCs) participating in a total of 129 events in 19 sports”，R5/6 明确采用。R6 call_recovered_r6_1 返回 FZK“frequency 243 kHz”。R7 把此前独立事实转成同日、243 天的具体小行星查询；这是第一次有 243 天约束的 query，返回 VMSB-243 与自行车赛事，没找到小行星。原 R8–10 原样/小改动反复查，R11 靠奥运材料提交 49。首次带约束的验证可作为正常探索；没有信息收益后继续重复才是更强冗余候选。从回答字段看，旁支并未进入 49 的证据链。

R7 U 的实际调用 call_recovered_r7_1，思考 /rounds/6/reasoning_content，动作 /rounds/6/parsed_calls/0，返回 /tool_events/6/exact_result。

## SAGE_NEW1000_BATCH03__SAGEN_0289/S001

R1@0 前没有外部取证。U 拆解提供题面未给出的机构名，Search 返回 Samuel Abraham Poznański 条目里的“succeeded at the Great Synagogue by Moses Schorr in 1923”。R2 使用 Great Synagogue 查毁坏者，继而把 Jürgen Stroop 与报告关联，最终交 2017。候选实体首次返回、明确采用、成为真实查询的三处均可定位。一次具体身份取得是后续所需，不因四支能重新答对而标冗余。

R1 U 的实际调用 chatcmpl-tool-a5e5eeebbdf5c24b，思考 /rounds/0/reasoning_content，动作 /rounds/0/parsed_calls/0，返回 /tool_events/0/exact_result。

## SAGE_NEW1000_BATCH03__SAGEN_0376/S010

R9 call_recovered_r9_1 已返回 wiki25:645742“ In 1805, Emperor Napoléon I ... gave it its motto”，R10 思考明确引用此得到 1805 后仍打开同一 doc_id，试确认缺失法语和精确年。Open 给同一授予年份与英语翻译；原 R11 直接引用其文本并提交 1805。返回有采纳，但答案相关字段与切前证据重复。题目只问年份，法语本身未被问。可在切点识别到有明确同事件/同校/同年的材料，核对工具可省；必要的身份及年份判断仍应保留。

R10 U 的实际调用 call_recovered_r10_1，思考 /rounds/9/reasoning_content，动作 /rounds/9/parsed_calls/0，返回 /tool_events/9/exact_result。

## SAGE_EXISTING_BATCH02__SAGEE_0835/S001

R1@0 前只有题面，原题已经给出“with Charlton Athletic being Gareth Gwillim's professional debut opponent”。U 自己在列条件时括注 Charlton Athletic，再搜职业首秀对手，返回“against Charlton Athletic”。R2 把该名称带进 Parkinson 助教查询，唯一关系与题面一致。次序搭架有用，首次工具核验对目标字段重复，可提前发现。下游 R3/R4 同 query 重复并在后续选手关系迷失，原停于长度上限，无国家名。

R1 U 的实际调用 chatcmpl-tool-ba975fc628a4dad1，思考 /rounds/0/reasoning_content，动作 /rounds/0/parsed_calls/0，返回 /tool_events/0/exact_result。
