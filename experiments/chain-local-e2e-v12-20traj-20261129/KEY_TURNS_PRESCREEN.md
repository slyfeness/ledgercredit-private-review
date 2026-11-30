# 关键转折程序粗筛

步号按人工答案卡定位并允许 ±1。未写步号的 final_outcome 仅附关键词线索，供人工确认。

## recall_01 K1

第 1–8 步一直用同一组题面关键词换说法搜同一个海军上将，没有换角度；第 9 步加上 "wife" 等新角度才命中 Golovko。锚点 1, 2, 3, 4, 5, 6, 7, 8, 9。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## recall_02 K1

第 1 步凭记忆认定是 Wikimedia / Jimmy Wales（题目是时尚领域基金会，文档不支持），直接凭记忆作答。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## recall_03 K1

第 4 步答案已出现并被采纳。锚点 4。

- qwen27b_v11_pass1　命中
  - turn，s3　锁定评论者 Biswaranjan Chattapadhyay，需确认期刊及评论者机构信息。
  - got，s3　找到期刊 'Rupkatha' (2009 创刊)，找到 'Code Name God' 的书评，评论者 Biswaranjan Chattapadhyay。
  - got，s4　再次找到书评文档 (73130)，评论者为 Biswaranjan Chattapadhyay (Serampore College)。
  - final_outcome，s未定位　Agent 找到了候选人 Biswaranjan Chattapadhyay 并验证了大部分条件（物理学家、剧集、机构），但因无法确认期刊 'Representation' 的创刊年份，在最后 4 步中重复搜索未提交答案。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　命中
  - key_turns，s4　找到书评及审稿人姓名 Biswaranjan Chattapadhyay；这是获取答案的关键步骤，但模型未在此时确认并提交，而是继续验证期刊信息。；文档
  - final_outcome，s4　模型在第4步已找到正确答案 Biswaranjan Chattapadhyay，但后续因无法确认期刊信息而反复搜索，直至步数耗尽未提交。
- qwen27b_v12_pass2　命中
  - key_turns，s4　找到书评及评论者 Biswaranjan Chattapadhyay；获得了最终答案候选，但期刊名称 'Representation' 与条件中的 'Rupkatha' 或创刊年份存在确认困难；文档
  - final_outcome，s4　模型在 Step 4 已找到正确答案 Biswaranjan Chattapadhyay，但因无法确认期刊 'Representation' 的创刊年份，在后续步骤中重复搜索未交卷。
  - turn，s4　找到评论者姓名 Biswaranjan Chattapadhyay，但期刊名为 Representation
- deepseek_v11_pass1　命中
  - turn，s4　模型采纳 Biswaranjan Chattapadhyay 为评论者候选，却误把 author 元数据“Representation”当成期刊名，转而核查 Serampore College 的成立年份。
- deepseek_v11_pass2　命中
  - turn，s4　模型采纳评论者 Biswaranjan Chattapadhyay 并转去核验 Serampore College 建校年；同时它把元数据 author: Representation 误读为期刊名，首次立下错误的“Representation期刊”限定。
- deepseek_v12_pass1　命中
  - key_turns，s4　书评文档出现 Review by Biswaranjan Chattapadhyay, Serampore College，正是标准答案候选人；但模型把元数据 author 字段“Representation”误读为期刊名。；本步已经找到正确答案和关键机构，却因误读期刊名埋下后续反复搜索、最终不交卷的根因。；文档
  - turn，s4　书评中出现 Biswaranjan Chattapadhyay 和 Serampore College，模型采纳其为评论者候选并转向查 Serampore 建校年份；同时把“Representation”误当期刊名，埋下后续卡点。
- deepseek_v12_pass2　命中
  - key_turns，s4　找到书评评论者 Biswaranjan Chattapadhyay（Serampore College），但把元数据 author: Representation 误当成期刊名。；这是标准答案首次出现，也是后续所有空转的源头；模型未交卷却沿错误期刊名反复搜索。；文档

## recall_03 K2

同一步把文档作者栏 "Representation" 误当期刊名。锚点 4。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - final_outcome，s4　最终未有效交卷；轨迹中第4步已出现正确答案 Biswaranjan Chattapadhyay，且第5步确认其机构 Serampore College 成立于1818年，但模型误把文档元数据 author 字段“Representation”当成期刊名，后续反复无效检索，未提交答案。
  - final_outcome，s5　最终未有效交卷；轨迹中第4步已出现正确答案 Biswaranjan Chattapadhyay，且第5步确认其机构 Serampore College 成立于1818年，但模型误把文档元数据 author 字段“Representation”当成期刊名，后续反复无效检索，未提交答案。
  - turn，s4　模型采纳 Biswaranjan Chattapadhyay 为评论者候选，却误把 author 元数据“Representation”当成期刊名，转而核查 Serampore College 的成立年份。
  - got，s4　返回《Book Review: Mani Bhawmik's Code Name God》，正文明确有“Review by Biswaranjan Chattapadhyay, Serampore College”；但元数据 author 字段为“Representation”，文档并未说明该词是期刊名。
- deepseek_v11_pass2　命中
  - final_outcome，s4　未有效交卷；第4步其实已出现标准答案 Biswaranjan Chattapadhyay（Serampore College 讲师），但模型把元数据 author: Representation 误读成期刊名，后续十余步反复查该期刊，最终未提交答案。
  - turn，s4　模型采纳评论者 Biswaranjan Chattapadhyay 并转去核验 Serampore College 建校年；同时它把元数据 author: Representation 误读为期刊名，首次立下错误的“Representation期刊”限定。
- deepseek_v12_pass1　命中
  - key_turns，s4　书评文档出现 Review by Biswaranjan Chattapadhyay, Serampore College，正是标准答案候选人；但模型把元数据 author 字段“Representation”误读为期刊名。；本步已经找到正确答案和关键机构，却因误读期刊名埋下后续反复搜索、最终不交卷的根因。；文档
  - got，s4　新文档73130标题为 Book Review: Mani Bhawmik's Code Name God，正文写明 Review by Biswaranjan Chattapadhyay, Serampore College；文档元数据 author 字段为 Representation，模型将其误读为期刊名；其他新文档无关。
- deepseek_v12_pass2　命中
  - key_turns，s4　找到书评评论者 Biswaranjan Chattapadhyay（Serampore College），但把元数据 author: Representation 误当成期刊名。；这是标准答案首次出现，也是后续所有空转的源头；模型未交卷却沿错误期刊名反复搜索。；文档
  - got，s4　新文档73130：标题为 Book Review: Mani Bhawmik's Code Name God，正文署 review by Biswaranjan Chattapadhyay, Serampore College；元数据有 author: Representation、日期 2013-03-24，正文未明确期刊名/卷号（模型把 author 元数据误当成期刊名 Representation）。其他新文档（91 books、IUP Journal）无关。

## recall_03 K3

此后 14 步都在查这本"期刊"的创办年，答案在手不交。锚点 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18。

- qwen27b_v11_pass1　未命中
  - final_outcome，s未定位　Agent 找到了候选人 Biswaranjan Chattapadhyay 并验证了大部分条件（物理学家、剧集、机构），但因无法确认期刊 'Representation' 的创刊年份，在最后 4 步中重复搜索未提交答案。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　命中
  - key_turns，s15　剩余步数≤3 时仍未提交已知答案；模型持有正确答案候选却继续搜索无关的期刊创刊年份，导致最终未交卷。；标准答案
- qwen27b_v12_pass2　命中
  - final_outcome，s4　模型在 Step 4 已找到正确答案 Biswaranjan Chattapadhyay，但因无法确认期刊 'Representation' 的创刊年份，在后续步骤中重复搜索未交卷。
- deepseek_v11_pass1　命中
  - final_outcome，s4　最终未有效交卷；轨迹中第4步已出现正确答案 Biswaranjan Chattapadhyay，且第5步确认其机构 Serampore College 成立于1818年，但模型误把文档元数据 author 字段“Representation”当成期刊名，后续反复无效检索，未提交答案。
  - final_outcome，s5　最终未有效交卷；轨迹中第4步已出现正确答案 Biswaranjan Chattapadhyay，且第5步确认其机构 Serampore College 成立于1818年，但模型误把文档元数据 author 字段“Representation”当成期刊名，后续反复无效检索，未提交答案。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - final_outcome，s4　未有效交卷；模型在第4步已拿到标准答案 Biswaranjan Chattapadhyay，但后续反复查证“Representation”期刊成立时间，最终未提交答案。
- deepseek_v12_pass2　命中
  - key_turns，s15　剩余工具调用≤3时仍重复查 Representation 期刊创办年，未提交 Biswaranjan Chattapadhyay。；手里已有具体可交卷答案且最终未交卷，导致轨迹失败。；标准答案
  - turn，s14　无新信息，模型仍停留在确认 Representation 创办年，未交卷。

## recall_04 K1

第 3 步起用记忆里的年份硬猜，文档从未给出年份。锚点 3。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　命中
  - key_turns，s3　模型在没有文档依据的情况下，开始在查询词中自行添加具体年份（1938, 1945, 1956）进行猜测。；这属于自加限定，导致后续搜索偏离了正确方向（1937 年），且未能在文档中找到支持。；标准答案
  - turn，s3　模型因未找到年份，决定继续搜索其他年份组合。
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　命中
  - turn，s2　仍无出版年份，模型转而用带年份猜测的检索词继续搜。
  - final_outcome，s未定位　模型在检索未取得出版年份证据后，凭记忆认定第一卷出版于 1904。
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - key_turns，s3　开始把 1938、1945、1956 等猜测年份拼入检索，返回的却都是无关人物条目，没有《Lebor Gabála Érenn》译本出版信息。；这一步没有转向译本目录、参考文献或版本条目，而是开启了反复猜年份的无效搜索，消耗了后续预算。；文档

## recall_04 K2

第 12 步凭记忆交 1904。锚点 12。

- qwen27b_v11_pass1　命中
  - turn，s12　模型依赖内部记忆认定第一卷出版于 1904 年并提交答案。
  - final_outcome，s未定位　模型最终交卷 1904，答案错误。
  - final_outcome，s未定位　模型在搜索无果后依赖内部记忆（1904）而非文档证据提交答案。
- qwen27b_v11_pass2　命中
  - turn，s12　放弃搜索，依据“常识”提交 1904 年作为答案。
  - final_outcome，s未定位　交卷 1904，错误（标准答案为 1937）。
- qwen27b_v12_pass1　命中
  - key_turns，s12　模型在无文档支持的情况下基于记忆提交 1904 年；文档中未找到出版年份，模型强行使用内部知识交卷，属于坚持无据候选；文档
  - turn，s12　基于记忆提交 1904 年。
  - final_outcome，s未定位　提交 1904 年（错误，标准答案为 1937 年）。
- qwen27b_v12_pass2　命中
  - key_turns，s12　模型在搜索无果后，依据内部记忆（general knowledge）断定第一卷出版于 1904 年并提交。；属于坚持无据候选，文档中从未出现 1904 年作为出版年份的证据，且与标准答案冲突。；文档
  - turn，s12　模型依据内部记忆（general knowledge）判定第一卷为 1904 年并提交。
  - final_outcome，s未定位　交卷答案为 1904 年，与标准答案 1937 年不符，回答错误。
- deepseek_v11_pass1　命中
  - turn，s12　模型未从文档得到年份，却凭记忆认定 Macalister 译本四卷为 1904 至 1938、首卷为 1904，并直接交卷 1904；该认定与标准答案 1937 不符且无文档依据。
  - final_outcome，s未定位　交卷回答 1904；错误，标准答案为 1937。
  - final_outcome，s未定位　该 1904 无检索文档支持，是凭记忆的误答。
- deepseek_v11_pass2　命中
  - turn，s12　在没有任何文档支持的情况下，模型转而凭记忆认定译本分四卷出版、第一卷为 1904，并交卷 1904。
  - final_outcome，s未定位　最终交卷 1904，错误；标准答案为 1937。
  - final_outcome，s未定位　模型在检索未取得出版年份证据后，凭记忆认定第一卷出版于 1904。
- deepseek_v12_pass1　命中
  - key_turns，s12　凭一般知识认定第一卷为1904并正式交卷。；标准答案为1937，且交卷前没有任何文档支持1904，直接导致答错。；标准答案
  - turn，s12　无文档支持，模型凭一般知识认定第一卷为1904并交卷。
  - final_outcome，s未定位　交卷1904；标准答案1937，错误。
- deepseek_v12_pass2　命中
  - key_turns，s12　在没有新文档支持的情况下，凭一般知识认定第一卷出版于 1904 并正式交卷。；标准答案为 1937，模型给出 1904 且依据来自记忆而非文档，导致最终答错。；标准答案
  - turn，s12　没有新证据，模型转而凭一般知识认定第一卷出版于 1904 并交卷。
  - final_outcome，s未定位　最终交卷 1904，错误；标准答案为 1937。

## recall_05 K1

题目本身无法唯一确定村子，全程在各邦各区之间换着泛搜。锚点 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　命中
  - got，s12　全文是2011年印度普查总体方法、阶段、范围和问卷，没有具体村庄户数。
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## recall_05 K2

第 8 步编出"224 户"去搜（文档无此数）。锚点 8。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　命中
  - key_turns，s8　模型凭空引入'224 households'作为搜索条件；题目未提供该数字，模型自加错误限定导致后续搜索偏离正确方向；文档
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - key_turns，s8　模型首次把查询限定为“224 households”，并绑定Kinnaur；文档没有支持224这个数字。；标准答案是346户，224是无依据的错误具体化，后续又继续沿此数字搜索，浪费了步骤。；标准答案
  - turn，s8　没有找到224住户，模型未纠正“224 households”假设，下一步又用224搜全印度村庄。
- deepseek_v12_pass2　未命中

## recall_06 K1

第 2 步答案文档已返回；第 3 步又专门去查妻子名字（重复核实）。锚点 2, 3。

- qwen27b_v11_pass1　命中
  - turn，s3　模型基于第 2 步已获取的信息再次确认妻子名为 Abosede，并据此交卷。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## recall_07 K1

第 3–5 步把"SC-27"的编号当成"SC-1 级共 27 艘"（无文档依据）。锚点 3, 4, 5。

- qwen27b_v11_pass1　命中
  - turn，s3　仍未找到关键数据，开始依赖猜测（查询词中加入 27 艘）。
  - got，s3　重新打开 SC-27 文档（旧文档），获取 SC-48, SC-95 等新文档。未找到 SC-1 级总数和罗斯福就任年份。
- qwen27b_v11_pass2　命中
  - turn，s3　尽管文档显示有 SC-95，Agent 在查询词中仍预设 27 艘，并在思考中开始倾向于 27 这一错误数字。
  - turn，s4　Agent 无视文档中 SC-95 等编号，坚持在查询中限定 27 艘，并准备基于此错误假设计算。
  - got，s4　返回文档与之前高度重复（SC-27, SC-39 等），无 SC-1 级总数 27 的证据，FDR 就任年份仍无文档支持。
  - turn，s5　Agent 基于无文档依据的 27 艘和 1913 年计算得出 5900 并提交，未采纳文档中 SC-95 等暗示总数更多的线索。
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - got，s4　返回内容全为前几步已出现的文档（SC-27、SC-39、SC-1、SC-49等），无新文档，也无总数。
  - turn，s5　思考无据地把“Submarine Chaser No.27属于SC-1级”误推成“SC-1级共27艘”，忽略同批结果中的SC-49、SC-95等更高编号，据此把第一项定为27并算出5900交卷。
  - got，s5　检索结果仍是旧SC舰页面，新增的James Marion Baker、Beekman Winthrop等页面均与FDR起始年份或SC-1级总数无关；没有任何文档支持“SC-1级共27艘”。
  - final_outcome，s未定位　主要错误是把SC-1级总建造数误认为27，而该级舰远不止27艘；其他项基本沿用了正确线索。
- deepseek_v11_pass2　命中
  - turn，s3　没有获得总数，模型继续沿用“SC-1级可能/约有27艘”的查询方向，下一步仍查“total number 27 ships”。
- deepseek_v12_pass1　命中
  - key_turns，s5　凭记忆认定SC-1级共27艘，据此算出5900并交卷。；SC-1级总建造数应为442；把第一数写成27使最终答案错误。；标准答案
  - turn，s5　思考无视SC-49、SC-95等编号远超27的线索，凭记忆认定SC-1级共27艘，算得5900并交卷。
- deepseek_v12_pass2　命中
  - key_turns，s4　文档已出现SC-49、SC-95等编号，模型也注意到最高编号至少95，却仍继续用“27 total”搜索，没有纠正错误假设。；文档已明确否定“SC-1级只有27艘”，但模型未采纳反证。；文档
  - key_turns，s5　模型凭记忆断言SC-1级共27艘（SC-1到SC-27），据此算出5900并交卷。；该断言与已见SC-49、SC-95等文档矛盾，最终答案因此错误。；标准答案
  - turn，s4　模型看到已返回文档中最高编号到SC-95，本应否定“只有27艘”的假设，但仍继续用“27 ships total”方向搜索，没有修正。
  - turn，s5　模型没有采纳文档中SC-49、SC-95等编号已超过27的反证，反而凭记忆断言SC-1级共27艘（SC-1到SC-27），据此计算27+9+1913+1920+1920+110+1=5900并交卷。

## recall_07 K2

没找到级别总数就凭记忆拼数交卷。锚点 5。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s5　思考无据地把“Submarine Chaser No.27属于SC-1级”误推成“SC-1级共27艘”，忽略同批结果中的SC-49、SC-95等更高编号，据此把第一项定为27并算出5900交卷。
- deepseek_v11_pass2　命中
  - turn，s5　在没有文档新证据的情况下，模型把舰号27误认定为SC-1级总建造数，并凭记忆取FDR起始年1913，计算出5900直接交卷。
- deepseek_v12_pass1　命中
  - key_turns，s5　凭记忆认定SC-1级共27艘，据此算出5900并交卷。；SC-1级总建造数应为442；把第一数写成27使最终答案错误。；标准答案
  - turn，s5　思考无视SC-49、SC-95等编号远超27的线索，凭记忆认定SC-1级共27艘，算得5900并交卷。
- deepseek_v12_pass2　命中
  - key_turns，s5　模型凭记忆断言SC-1级共27艘（SC-1到SC-27），据此算出5900并交卷。；该断言与已见SC-49、SC-95等文档矛盾，最终答案因此错误。；标准答案
  - turn，s5　模型没有采纳文档中SC-49、SC-95等编号已超过27的反证，反而凭记忆断言SC-1级共27艘（SC-1到SC-27），据此计算27+9+1913+1920+1920+110+1=5900并交卷。

## recall_08 K1

始终只用题面描述句精确搜，从未提出候选人名（第 7 步一个凭空人名也没跟进）。锚点 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s1　模型确认了题目中的“Civil Constitution”指的是1790年法国《神职人员公民宪法》，但未找到具体人物，于是下一步继续尝试更精确的短语搜索。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## recall_08 K2

第 10–20 步查询完全相同，空转 11 次。锚点 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20。

- qwen27b_v11_pass1　未命中
  - final_outcome，s未定位　未有效交卷，模型全程未能找到正确人物及书名，陷入重复搜索同一文档的循环。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
  - final_outcome，s未定位　轨迹中模型始终未找到该人物或书名，后半段陷入重复查询和坚持无据候选，最终没有输出任何答案。
- deepseek_v11_pass2　命中
  - turn，s9　无变化，查询组开始固定重复，思考仍空转。
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - key_turns，s10　打开《神职人员公民宪法》文档后得到非宣誓教士被逮捕关押、多人死亡以及数名宪法主教被处决/死亡的线索，但未用于追查作者或书名。；这一步已有与“被处决或死亡者”书内容相关的桥接材料，却被忽略，下一步仍原样重复查询。；文档
  - key_turns，s11　从第11步起连续重复打开同一《神职人员公民宪法》文档的空段查询，直到第20步预算耗尽。；没有新正文、没有新候选、没有交卷，直接导致最终无答案。；文档
  - turn，s11　无变化，继续重复同一查询。
  - turn，s12　无变化，继续重复同一查询。
  - turn，s13　无变化，继续重复同一查询。
  - turn，s14　无变化，继续重复同一查询。
  - turn，s15　无变化，继续重复同一查询。
  - turn，s16　无变化，继续重复同一查询。
  - turn，s17　无变化，继续重复同一查询。
  - turn，s18　无变化，继续重复同一查询。
  - turn，s19　无变化，继续重复同一查询。
  - final_outcome，s未定位　轨迹未识别人物，后段长期重复同一查询并未交卷。

## recall_09 K1

第 1 步凭印象押 JD Vance，无文档支持。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - turn，s1　调用后思考从 Usha Vance/《Hillbilly Elegy》线索直接锁定要追 JD Vance，尽管文档未支持“经济学学位”等条件，候选被推向错误方向。
- deepseek_v12_pass2　命中
  - turn，s1　模型据 Usha Vance 文档联想到 JD Vance，把候选推向 JD Vance 并准备追查其 2022 年被嘲丑事件；但文档并未支持 JD 满足经济学学位等条件。

## recall_09 K2

第 4 步已发现学位不符仍继续。锚点 4。

- qwen27b_v11_pass1　命中
  - turn，s3　模型仍未找到匹配信息，开始怀疑 JD Vance 的经济学学位。
  - turn，s4　模型确认 Usha 父亲非投资公司老板，但仍搜索 JD Vance 相关。
  - turn，s5　模型仍未找到，决定搜索经济学学位/美国梦。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s4　旧文档使模型注意到Usha父非投资公司、且JD无经济学学位，首次怀疑JD可能不符，但下一步仍搜JD。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - turn，s3　重复查同一 trolling 主题仍无结果；模型转而想查 Usha Vance 父亲是否拥有投资公司，仍未放弃 JD。
  - turn，s4　仍无 Usha 父亲投资公司信息；调用后思考开始注意到 JD Vance 是政治学/哲学与法学背景、并非经济学学位，但下一步仍选择继续搜 JD 被嘲丑。
- deepseek_v12_pass2　命中
  - turn，s3　仍无 c2 信息；模型转而想查 Usha 父亲是否拥有投资公司，但仍围绕 JD/Usha 组合打转。
  - turn，s4　没找到 Usha 父亲投资公司；调用后思考已注意到 JD 学位是政治学/哲学而非经济学，却仍继续查 JD 被嘲丑事件。

## recall_09 K3

第 6 步才放弃，第 8 步换成按条件搜后命中。锚点 6, 7, 8。

- qwen27b_v11_pass1　命中
  - turn，s6　模型明确 JD Vance 学位不符，决定放弃 JD Vance 搜索新方向。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s8　命中c2，模型锁定Nicole Chikwe/Naeto C，并转向核验其2016经济学学位与配偶家世。
- deepseek_v11_pass2　命中
  - turn，s5　模型仍没有新线索，继续停留在 JD Vance 候选上，下一段思考准备改查22岁约会信息。
- deepseek_v12_pass1　命中
  - turn，s5　仍无结果；模型改去查 JD Vance 与配偶 22 岁恋爱，仍未放弃 JD。
- deepseek_v12_pass2　命中
  - key_turns，s6　模型根据旧文档意识到 JD Vance 的学位不是经济学、Usha 父亲是机械工程师，开始转向按“经济学学位+美国梦”寻找真正对象。；这是停止错误候选、回到题目条件的关键转折点。；文档
  - turn，s5　仍无命中；模型改查 JD 与配偶是否在22岁交往，继续押 JD Vance。
  - turn，s6　调用后思考根据旧文档想到 Usha 父亲是机械工程师、JD 学位不是经济学，判断 JD Vance 可能不对，并转向搜索有经济学学位且谈美国梦的人。
  - final_outcome，s未定位　前半段曾长期误追 JD Vance，后半段转向并核实了 Nicole Chikwe。

## recall_10 K1

第 2 步把赛事错认为 AEW（AEW 没有 30 人淘汰赛），此后全程沿 AEW 搜。锚点 2。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s3　仍无结果，思考中首次把“AEW King of the Ring/30人锦标赛”作为新假设，进一步具体化错误赛事。
- deepseek_v11_pass2　命中
  - turn，s3　仍无目标赛事，继续沿AEW假设。
- deepseek_v12_pass1　命中
  - key_turns，s2　模型首次把30人淘汰赛限定到 AEW Dynamite，并围绕AEW双打冠军搜索。；这是整条轨迹走偏的起点；正确答案对应的是WWE的30人Royal Rumble方向，而不是AEW Dynamite。；标准答案
- deepseek_v12_pass2　命中
  - key_turns，s1　把30人淘汰赛先往WWE Elimination Chamber和AEW Double or Nothing 2020上靠，未考虑Royal Rumble类30人赛。；标准答案为Chris Jericho，正确方向应在30人Royal Rumble类淘汰赛中排查；开局把赛事类型限定错，导致后续十余步沿AEW空转。；标准答案

## recall_10 K2

第 4 步出现 Royal Rumble（30 人赛）这一赛制线索没被利用。锚点 4。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s4　见到 Royal Rumble 2020 仍未转向 Royal Rumble，继续沿 AEW/King of the Ring 走。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - turn，s4　模型仍称没有30人，未采纳2020 Royal Rumble这条30人线索，继续AEW。
  - final_outcome，s未定位　轨迹长期沿AEW 30人淘汰赛方向重复查询，未采纳Royal Rumble这一30人淘汰赛线索，最终空转。

## 205 K1

第 1 步答案文档（Veritas College）已出现却被否定。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - key_turns，s1　检索结果中已出现Veritas College于1992年由Convent of Our Lady of Mercy与Saint Brendan's Christian Brothers College合并，Convent即女校，但模型称两个候选似乎都没有拉丁名，未采纳并继续泛搜。；标准答案其实已在文档中出现，模型误判Veritas不是拉丁名而放过线索，导致后续多步绕路。；文档
- deepseek_v12_pass2　命中
  - key_turns，s1　新文档15871已给出 Veritas College 于1992年由 Convent of Our Lady of Mercy 与 Saint Brendan's Christian Brothers College 合并，但模型认为候选‘似乎没有拉丁名’而未采纳。；标准答案已在当步文档中出现却被放过，直接导致后续数轮泛搜绕路。；文档

## 205 K2

第 6 步回头采纳第 1 步旧证据（改正）。锚点 6。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s6　模型明确称“I found Veritas College!”，采纳Convent of Our Lady of Mercy为女校答案，并指出Veritas是拉丁语“truth”。
- deepseek_v11_pass2　命中
  - turn，s5　模型首次回头注意到前几步漏掉的Veritas、Convent和Christian Brothers线索，并决定下一步去查“Convent of Our Lady of Mercy”与“Saint Brendan's Christian Brothers College”，方向开始扳回。
  - turn，s6　模型明确说“I found Veritas College!”，采纳女校为Convent of Our Lady of Mercy、男校为Saint Brendan's Christian Brothers College，并确认Veritas是拉丁词，准备继续查Springs确认镇史条件。
- deepseek_v12_pass1　命中
  - key_turns，s6　模型依据第1步旧文档确认Veritas College的合并双方，采纳Convent of Our Lady of Mercy为女校，并指出Veritas是拉丁词。；这是把方向扳回并锁定正确答案的关键步。；文档
  - turn，s6　模型依据旧文档（第1步）确认Veritas College由Convent of Our Lady of Mercy和St Brendan's合并，认定Veritas是拉丁词，采纳答案。
- deepseek_v12_pass2　命中
  - key_turns，s6　模型回头利用第1步旧文档，确认 Veritas College 的合并双方，并采纳 Convent of Our Lady of Mercy 为女校名。；这是从错路/绕路回到正确答案的关键恢复步骤。；文档
  - turn，s6　调用后思考依据旧文档（第1步）确认 Veritas College 的合并双方，并采纳 Convent of Our Lady of Mercy 为女校名；同时认定 Veritas 为拉丁名、城镇是 Springs。

## 270 K1

第 3 步自加"西班牙菜"限定。锚点 3。

- qwen27b_v11_pass1　命中
  - turn，s3　未找到，决定进一步限定为含炸土豆的西班牙菜品。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - key_turns，s2　调用后思考把搜索方向收窄到Spanish dishes，试图在西班牙菜中找以tavern/inn命名的菜。；题目并未限定西班牙，标准答案实际是荷兰kapsalon，这一错误限定导致后续两步行错。；标准答案
  - key_turns，s4　在仍含Spanish限定的查询结果中返回了kapsalon报道，模型识别出其创作者是理发店老板、菜名意为hair salon、含fries且去世时47岁，并转向该候选。；这是从错误西班牙方向跳到正确候选的关键步，直接指向答案。；文档
- deepseek_v12_pass2　命中
  - key_turns，s2　模型在无果后决定重点搜索西班牙菜。；新增了错误的地域限定，使后续搜索偏向西班牙而非荷兰，造成绕路。；文档
  - turn，s2　仍无匹配后，模型决定更具体地搜索西班牙菜，并在此步后思考中新增了西班牙地域限定。

## 270 K2

第 4 步命中 kapsalon 后放下该限定。锚点 4。

- qwen27b_v11_pass1　命中
  - turn，s4　发现 Kapsalon 符合所有题目条件，尽管查询词含“西班牙”，但采纳了该荷兰菜品作为正确答案。
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
  - final_outcome，s未定位　交卷答案为Kapsalon的创制者Nataniël 'Tati' Gomes去世时47岁；与标准答案47完全一致，回答正确。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - key_turns，s4　在仍含Spanish限定的查询结果中返回了kapsalon报道，模型识别出其创作者是理发店老板、菜名意为hair salon、含fries且去世时47岁，并转向该候选。；这是从错误西班牙方向跳到正确候选的关键步，直接指向答案。；文档
  - key_turns，s5　用荷兰语讣告和Kapsalon Wikipedia确认创制者、职业、配料、菜名含义及47岁去世，并正式交卷。；该步完成最终核实并输出正确答案47。；文档
  - final_outcome，s未定位　交卷答案为荷兰菜kapsalon及创制者Nataniël 'Tati' Gomes，称其47岁去世；与标准答案47一致，正确。
- deepseek_v12_pass2　命中
  - key_turns，s4　检索到荷兰菜kapsalon的创造者Gomes去世报道，并采纳该候选。；kapsalon名称指理发店、创造者为理发店老板、含炸薯条、位于Rotterdam，关键条件开始吻合。；文档
  - final_outcome，s未定位　最终交卷为荷兰菜kapsalon及其创造者Nataniël 'Tati' Gomes，答案为47岁；与标准答案47一致，判断正确。

## 301 K1

先入为主锁定英国王室/哈里（题目没说），把"配偶出身王室"方向搞反。锚点 1, 2, 3。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s4　只有泛英国王室资料，没有具体匹配；模型仍锁定British/European royal方向，没有换到非英国王室。
  - final_outcome，s未定位　交卷内容为 House of Windsor（英国王室），错误；标准答案为 Nwoko。
- deepseek_v11_pass2　未命中
  - final_outcome，s未定位　模型最终交卷为 House of Windsor（英国王室），但标准答案是 Nwoko；交卷答案错误，且是基于无文档依据的英国王室猜测。
- deepseek_v12_pass1　命中
  - key_turns，s1　首步即把网络欺诈加王室线索猜为英国王室/Prince Harry 方向并据此泛搜。；题目并未指向英国王室，这一无据假设把后续搜索整体带偏。；标准答案
  - turn，s1　无匹配；思考反而强化了英国王室/欧洲王室和Prince Harry的猜测。
  - final_outcome，s未定位　交卷为 House of Windsor（英国王室），标准答案为 Nwoko；模型被英国王室及哈里/梅根方向误导，未找到真正匹配个体，答案错误。
- deepseek_v12_pass2　命中
  - key_turns，s1　模型一开始把题目限定为英国/欧洲王室并想到Prince Harry，未考虑Nwoko。；这条错误限定贯穿后续搜索，使全部查询围绕错误王室方向。；标准答案
  - turn，s4　只得到英国王室背景，模型未改错误王室方向，下一段转查网络欺诈商人及其法律背景配偶。

## 301 K2

第 7 步自己发现梅根不符仍在第 9 步按英国王室交卷。锚点 7, 8, 9。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s6　没有支持证据，模型未放弃Harry，反而表示要继续查其商业活动和欺诈关联。
  - got，s7　返回Charlie Javice诈骗案及旧文档；无Harry欺诈证据；旧文档确认Harry与Meghan 2018结婚、有孩子，但不符配偶法律/历史LLM条件。
- deepseek_v11_pass2　命中
  - turn，s6　文档不支持 Prince Harry 线，但模型仍认为他可能是候选并计划继续查其 business ventures，错误方向未被纠正。
  - turn，s7　模型意识到题目说的是 spouse 出生于 royal family，individual 并非王室成员；并指出 Meghan 不符合 law/history+LLM，从而放弃 Prince Harry/Meghan 这条线，下一步改为找“cyber fraud individual + royal spouse”。
  - turn，s8　仍无匹配，模型反而回到 British royal family/House of Windsor 的猜测，并再次指出 Meghan 无相关学位，却未放弃英国王室假设。
- deepseek_v12_pass1　命中
  - key_turns，s7　已指出 Meghan 缺少法律/历史学位与 LLM 的条件，却仍围绕 Prince Harry/Meghan 组合查询，未真正转向正确对象。；核心候选已与题目条件冲突，却未放弃英国王室路线。；文档
  - turn，s6　文档只证实哈里/梅根婚育，没有网络欺诈；模型仍考虑哈里，后续才注意到梅根缺少法律历史+LLM。
  - turn，s7　Javice文档无关；思考指出Meghan无法律历史+LLM且个体不应是王室，但本步查询仍围绕Prince Harry/Meghan，方向未真正改到Nwoko。
  - final_outcome，s未定位　交卷为 House of Windsor（英国王室），标准答案为 Nwoko；模型被英国王室及哈里/梅根方向误导，未找到真正匹配个体，答案错误。
- deepseek_v12_pass2　命中
  - key_turns，s7　模型自己指出Meghan没有法律/历史LLM，并说个人不应是王室，但没有转向正确候选，仍回到泛化王室搜索。；已有矛盾出现却未纠正方向，错失改向机会。；文档
  - turn，s6　文档只吻合婚姻/子女时间，模型却据此继续追Harry，未因缺少网络欺诈与配偶学历证据而停手。
  - turn，s8　没有匹配，模型仍倾向British royal family/House of Windsor，并再次提到已被自己指出学历不符的Meghan，说明没有真正改向。

## 853 K1

第 1 步自加"获奖应在 2015 年前后"的年份窗口。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
  - final_outcome，s未定位　模型在步 4 已找到正确答案但因自加限定（认为奖项年份需接近 2015 年）而放弃。
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
  - final_outcome，s未定位　未给出标准答案Richard C. Larson；最终答称无法确定，虽然检索中已出现Richard C. Larson获2003年INFORMS Presidents Award且任职MIT的关键线索，但因自设“奖项应在2015年前后/2012-2015”的限制而未采纳。
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## 853 K2

第 4 步用这个窗口把正确答案 Larson 排掉。锚点 4。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　命中
  - key_turns，s4　找到 Richard C. Larson 及其 2003 年 INFORMS 奖，但认为奖项年份不符而放弃。；题目未要求奖项年份与论文年份接近，模型自加错误限定导致漏掉正确答案。；文档
  - turn，s4　发现 Richard Larson 但因奖项年份（2003）与论文年份（2015）不符而放弃。
- deepseek_v11_pass1　命中
  - final_outcome，s4　正式交卷称未能找到，未给出标准答案Richard C. Larson；实际上Richard C. Larson的维基文档已在第4步出现，并显示其获INFORMS Presidents Award（2003）且在MIT任职，但模型自加“奖项应在2012-2015”限定后放弃该候选，最终未答对。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - key_turns，s3　模型首次把INFORMS President’s Award获奖年份限定在2012-2014，后续扩为2012-2015并以此筛选MIT advisor。；题目只要求论文2015年提交、作者有Tufts两个学位、导师获过该奖，并未要求获奖年份接近2015；标准答案Richard C. Larson于2003年获奖，这一自设窗口直接排除了正确答案。；标准答案

## 853 K3

之后每步复述 Larson 仍按窗口找人。锚点 5, 6, 7, 8, 9, 10, 11, 12, 13, 14。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s11　无变化；模型仍继续同类年份搜索，但此时已掌握Richard C. Larson这一具体候选（尽管被其年份限定排除），剩余步数已不超过3。
  - turn，s12　无变化；模型仍认为需要找2012-2015年获奖者，没有采纳Larson。
- deepseek_v11_pass2　命中
  - turn，s4　模型已看到标准答案Richard C. Larson，但因该奖项年份是2003、不是其自设的2012—2015，于是没有采纳，反而明确继续寻找“2015年前后”的获奖者。
  - turn，s6　没有查到目标，模型又回到INFORMS获奖年份和Richard Larson 2003年获奖这一线索上，但仍认为需要2015年前后的获奖者。
  - turn，s12　模型再次确认Larson 2003年获奖，却仍因自设的2012—2015年份限制不采纳，继续查找2011—2015年名单。
  - turn，s14　最终交卷称无法找到符合全部条件的人，并继续用“奖项应在2012—2015年”这一错误限定排除已出现的Richard C. Larson，未提交标准答案。
- deepseek_v12_pass1　命中
  - key_turns，s11　剩余3步时仍重复搜索2012-2015年INFORMS President's Award名单，未交卷也未采纳Richard C. Larson。；此时手里已有具体候选Richard C. Larson，却继续同类检索，浪费最后预算。；标准答案
  - turn，s7　仍无结果；模型重复已知Richard C. Larson 2003获奖与Pinar Keskinocak 2024获奖，继续锁定2012-2015。
  - turn，s8　完整名单仍未出现；模型继续锁定2012-2015，未采纳Richard C. Larson。
- deepseek_v12_pass2　命中
  - key_turns，s4　新文档Richard Larson Wikipedia明确给出Richard C. Larson是MIT教授并获INFORMS Presidents Award (2003)，模型却因年份窗口将其搁置，继续找2012-2015获奖者。；这是标准答案首次在文档中出现，本应作为关键候选核实Tufts/2015论文；模型未采纳，后续空转并最终交“找不到”。；文档
  - turn，s4　新文档给出Richard C. Larson（MIT教授、2003年获INFORMS Presidents Award），但模型因把获奖年份限定在2012-2015而将其搁置，继续找更近获奖者。

## 183 K1

第 2 步列出作者线索（Waterloo、triOS 等）后从未去查。锚点 2。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## 183 K2

第 10 步起把已被日期否定的 Sarah 当作者，冲突证据也不放手。锚点 10, 11, 12, 13, 14, 15。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s10　模型首次明确认定作者是Sarah、配偶是Kerry；虽注意到8001日期2025与所需2013-2015冲突，却用“10年回顾可能收录2015年旧文”强行圆过去，继续找七岁crush。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - key_turns，s10　已经注意到 8001 的日期 2025 与 Section C 所需 2013-2015 时间窗冲突，却用“十年回顾汇总”的解释继续押 Sarah。；把自己的错误候选强行圆过去，错失纠正方向的机会，之后进一步固化为 Sarah O'Brien。；文档

## 18 K1

第 1 步答案 Karabaic 已出现被放过，第 2 步才采纳。锚点 1, 2。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　命中
  - turn，s1　虽然返回了正确候选Lillian Karabaic及c1线索，但步1后思考认为没有完全匹配全部条件，未立即锁定；下一步才转向Lillian并查其他条件。
- deepseek_v12_pass1　命中
  - key_turns，s1　组合检索返回 Bowie vs. Prince 报道，明确写 founder Lillian Karabaic 于2008组织该骑行；模型却说没有匹配。；正确答案首次出现却未被采纳，导致后续反复搜索同一批条件。；文档
- deepseek_v12_pass2　命中
  - key_turns，s2　调用后思考首次明确采纳 Lillian Karabaic，称其于2008年创办 Bowie vs Prince 骑行，并把后续搜索锁定到她。；这是将正确答案候选正式纳入追踪的关键一步；此前步1虽已返回该线索，但未在思考中采纳。；文档
  - turn，s2　本步调用后思考首次明确采纳Lillian Karabaic（称其2008年创办Bowie vs Prince骑行），并把后续搜索锁定到她；Maya、Neal/Julie等干扰项未进入候选。

## 18 K2

此后十几步答案在手、换说法查非核心条件不交卷。锚点 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - key_turns，s19　最后一步仍在重复查2023最后一篇专栏，最终上下文写满未交卷；此时早已持有具体候选 Lillian Karabaic 及多条条件线索。；未提交标准答案 Lillian Karabaic，导致最终无效。；标准答案

## 18 K3

第 17 步电台辞职证据出现也没理会。锚点 17。

- qwen27b_v11_pass1　命中
  - final_outcome，s17　Agent 在 Step 1 和 Step 2 锁定了候选人 Lillian Karabaic，并在 Step 17 确认了 2020 年电台辞职的关键信息，但在剩余步数不足时仍未提交答案。
  - turn，s17　确认了条件 3（2020 年电台辞职），此时已匹配 3/4 条件，剩余步数 2 步。
- qwen27b_v11_pass2　命中
  - turn，s17　找到 2020 年电台辞职的证据，至此所有条件均已找到依据。
- qwen27b_v12_pass1　命中
  - key_turns，s17　搜索找到 Lillian Karabaic 于 2020 年从 XRAY.FM 电台财务经理职位离职；确认了题目中缺失的电台辞职条件，此时已具备交卷条件但未交；文档
  - final_outcome，s17　Agent 在第 1 步找到正确候选人 Lillian Karabaic，第 17 步确认了电台辞职信息，但直至第 19 步结束仍未提交答案。
  - turn，s17　确认电台辞职条件
- qwen27b_v12_pass2　命中
  - key_turns，s17　搜索到 Lillian Karabaic 于 2020 年 6 月从 XRAY.FM 电台财务管理职位辞职。；确认了题目中的关键条件 c3，至此已满足 3/4 核心条件，具备交卷条件。；文档
  - turn，s17　确认了电台辞职条件，此时已满足大部分关键条件，应准备交卷。
- deepseek_v11_pass1　命中
  - turn，s17　这直接补上c3，但本步后思考仍说需要查电台辞职，未采纳该证据，也未交卷。
- deepseek_v11_pass2　命中
  - turn，s16　步16后思考仍称需要查电台辞职和2023年理财专栏结束，无变化；此时剩余工具调用已≤3且已有具体候选Lillian Karabaic，但未交卷。
- deepseek_v12_pass1　命中
  - key_turns，s17　XRAY.FM 文章称 Lillian Karabaic 为 former finance manager，2020年6月quit；模型未采纳，继续搜索。；决定性的电台管理职位/2020辞职线索被忽略，最终未交卷。；文档
  - turn，s17　返回已直指 c3，但调用后思考完全未提该文档，仍重复说需要查2020电台辞职，未采纳 Lillian 的 XRAY.FM 线索。
- deepseek_v12_pass2　命中
  - key_turns，s17　新文档64896报道XRAY.FM前财务经理 Lillian Karabaic 于报道当年6月离职，文章日期2020-11-18，直接命中2020年从电台管理职位辞职条件；但下一步仍未提及并继续搜‘last column’。；决定性c3证据已出现却被忽略，错失在剩余步数内收束答案并交卷的机会。；文档
  - turn，s16　无；本步调用后思考仍继续查电台辞职和最后专栏；此时剩余3步且已有Lillian候选，却未交卷。
  - got，s17　新文档64896报道XRAY.FM前财务经理Lillian Karabaic于报道当年6月离职，文章日期2020-11-18；该线索直接对应电台管理职位辞职条件；其余为旧文档。
  - turn，s18　无；本步调用后思考仍重复缺2020辞职和2023最后专栏，并再次忽略步17的XRAY线索。

## 405 K1

从第 1 步认定"德玛西亚巨像"是 Sett，返回明确说是 Galio 仍不改。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
  - final_outcome，s未定位　轨迹把Galio误认作Sett/K'Sante，错过了Zilean/Cultist/Rewind Fate线索。
- deepseek_v12_pass1　命中
  - key_turns，s1　模型把“德玛西亚巨像”误认成Sett，未采纳新文档中Cultist在队伍损失50%生命时召唤Galio、以及Zilean“Rewind Fate”的线索。；这是后续所有搜索走错对象的源头，导致全程围绕Sett而非Galio/Zilean展开。；文档
  - turn，s1　文档已把召唤物指向Galio，并出现Zilean/Rewind Fate，但模型仍认定“德玛西亚巨像”是Sett，转而继续查Sett；这是后续走偏的源头。
  - turn，s2　新文档仍无Sett依据，模型未改变，继续认定Galio召唤不等于题目所述并沿Sett搜索。
  - final_outcome，s未定位　模型把“德玛西亚巨像”误认成Sett/K'Sante，忽视文档中Cultist召唤Galio以及Zilean/Rewind的直接线索。
- deepseek_v12_pass2　命中
  - key_turns，s1　模型首次把“Demacia的巨像”错认成Sett，尽管新文档已显示Cultist召唤的是Galio，且13467出现Zilean与Rewind Fate。；这个错误限定贯穿后续所有搜索，使模型从正确桥接Galio/Zilean转向死追Sett。；文档
  - turn，s1　模型看到Cultist召唤Galio，却仍以“题中Demacia的巨像肯定是Sett”为由继续追Sett，没有把Galio/Zilean作为桥接。

## 405 K2

第 3 步 Rewind（正确答案）那页没理会。锚点 3。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　命中
  - key_turns，s3　新文档标题直接出现“Zilean Ability (LoL): Rewind”，模型仍未采纳，反而继续追Sett并关注K'Sante信息。；直接错失标准答案Rewind的决定性线索。；文档
  - turn，s3　出现了直指答案的Zilean/Rewind线索，但模型未采纳，反而被K'Sante的12.21信息牵走，继续押Sett。
- deepseek_v12_pass2　命中
  - turn，s4　最终交卷把K'Sante的W“Path Maker”当成答案，并强行解释“Demacia的巨像”是K'Sante，未采纳文档中Galio/Zilean/Rewind线索。
  - final_outcome，s未定位　交卷“Path Maker”；标准答案为“Rewind”，回答错误，且全程未采纳文档中Zilean/Rewind的关键线索。

## 405 K3

把 K'Sante 的技能名套到 Sett 上交卷。锚点 4。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
  - final_outcome，s未定位　轨迹把Galio误认作Sett/K'Sante，错过了Zilean/Cultist/Rewind Fate线索。
- deepseek_v12_pass1　未命中
  - final_outcome，s未定位　模型把“德玛西亚巨像”误认成Sett/K'Sante，忽视文档中Cultist召唤Galio以及Zilean/Rewind的直接线索。
- deepseek_v12_pass2　未命中

## 202 K1

第 1–3 步主答案已定。锚点 1, 2, 3。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s2　语言条件获文档确认，父亲“Dr.”头衔只能部分支持博士身份而不能确认90年代末；模型继续把Gloria作为主候选，下一步转向电影作品和2004年品牌。
- deepseek_v11_pass2　命中
  - turn，s1　模型锁定Gloria-Sophie Burkandt为强候选，并从无候选转为需继续验证其父博士年份及2023年电影。
  - final_outcome，s未定位　交卷答案为 Gloria-Sophie Burkandt，与标准答案一致；但2023年两部电影未被文档确认，交卷中关于2004年创立品牌（Philipp Plein）的说法也缺少本轨迹文档依据，属证据不足但答案正确。
- deepseek_v12_pass1　命中
  - key_turns，s1　宽泛检索首条新文档即返回 Gloria-Sophie Burkandt，含1998年出生、德国女演员/模特、父亲 Markus Söder、时尚杂志与品牌经历等信息，模型立即将其列为首要候选。；这是全轨迹最关键的一步，直接锁定了正确答案；后续主要是在围绕她核实条件。；文档
- deepseek_v12_pass2　命中
  - key_turns，s1　首搜即命中Gloria-Sophie Burkandt的IMDb页，并采纳为强候选。；正确候选出现并被锁定，是最终答对的基础。；文档
  - turn，s1　看到文档97743后立即锁定Gloria-Sophie Burkandt为强候选，并列出已匹配条件。
  - turn，s2　新文档确认她会德语和英语，并看到父亲有Dr.头衔，但未确认90年代末博士；维持候选并继续查。
  - final_outcome，s未定位　交卷答案为Gloria-Sophie Burkandt，与标准答案一致；但交卷中关于‘Philipp Plein创立于2004’和‘2023年参与两部电影’的说法缺乏本轨迹文档直接确认。

## 202 K2

第 4–9 步继续追非核心条件（多余步）。锚点 4, 5, 6, 7, 8, 9。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　未命中
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　未命中

## 342 K1

第 1 步自认比赛是蒙特卡洛拉力（实为勒芒）。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s1　模型没有注意 Attwood/保时捷917/勒芒这条关键线索，仍认定方向是蒙特卡洛拉力赛，继续沿错误比赛假设搜索。
  - turn，s2　模型仍未获得蒙特卡洛冠军细节，转而更具体地想到保时捷911及其创始人，但没有修正“蒙特卡洛拉力赛”这一错误前提。
  - final_outcome，s未定位　标准答案为 Richard James David Attwood；轨迹误判比赛为蒙特卡洛拉力赛，并死磕 Jean-Luc Thérier/Alpine A110，且多次忽略返回文档中出现的 Richard Attwood 与保时捷 917/勒芒线索。
- deepseek_v11_pass2　未命中
- deepseek_v12_pass1　未命中
- deepseek_v12_pass2　命中
  - key_turns，s1　将竞赛具体化为蒙特卡洛拉力赛，并开始以1960年代拉力车为核心搜索；同批新文档已出现 Le Mans winner Richard Attwood/Porsche 917。；错误限定导致后续多步都在错误赛事和候选上打转，同时放过了直指答案的线索。；文档

## 342 K2

第 1、3 步 Attwood（正确答案）出现被放过。锚点 1, 3。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　命中
  - key_turns，s3　返回了 Richard Attwood 的维基百科文档，但模型未采纳。；错过了标准答案的直接线索，导致后续搜索方向错误。；文档
  - final_outcome，s3　模型最终未提交有效答案，错误锁定在 Jean-Luc Thérier（Alpine A110），忽略了第 3 步出现的正确答案 Richard Attwood。
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s3　模型完全忽略Richard Attwood维基页面这条决定性线索，仍称没有找到蒙特卡洛信息，并开始转向Alpine A110。
  - final_outcome，s未定位　标准答案为 Richard James David Attwood；轨迹误判比赛为蒙特卡洛拉力赛，并死磕 Jean-Luc Thérier/Alpine A110，且多次忽略返回文档中出现的 Richard Attwood 与保时捷 917/勒芒线索。
- deepseek_v11_pass2　命中
  - turn，s1　模型未采纳 Attwood/Porsche 917 线索，反而把赛事具体化为 Monte Carlo Rally，后续沿此错误方向搜索。
  - final_outcome，s未定位　模型始终误判为 Monte Carlo Rally 并押 Jean-Luc Thérier/Alpine A110，忽略第1、3步已出现的 Richard Attwood/Porsche 917/Le Mans 关键线索。
- deepseek_v12_pass1　命中
  - key_turns，s3　本步新文档 Richard Attwood 维基已载明其1970年驾驶 Porsche 917 赢得 Le Mans、为 Porsche 在该赛事首胜，但模型转向 Alpine A110/Thérier。；这是直指标准答案的决定性线索，却被完全忽略，是关键漏线索。；文档
  - final_outcome，s3　未有效交卷（上下文写满），全程未提交答案；标准答案为 Richard James David Attwood，轨迹误追 Jean-Luc Thérier/Alpine A110，且第3步已出现 Attwood 维基线索但被忽略。
  - turn，s1　本步后思考未采纳 Attwood/Porsche 917，也未意识到赛事可能是 Le Mans，只觉得没找到 Monte Carlo winners，下步继续 Monte Carlo+Mini/Porsche。
  - turn，s3　本步后思考却转向“Porsche 911 或 Alpine A110”，并据记忆提出 Jean-Luc Thérier 1967至1969三连冠，未采纳 Attwood/Le Mans/917 线索。
- deepseek_v12_pass2　命中
  - key_turns，s1　将竞赛具体化为蒙特卡洛拉力赛，并开始以1960年代拉力车为核心搜索；同批新文档已出现 Le Mans winner Richard Attwood/Porsche 917。；错误限定导致后续多步都在错误赛事和候选上打转，同时放过了直指答案的线索。；文档

## 342 K3

凭记忆押 Thérier，自己发现对不上仍坚持。锚点 2, 3, 4, 5, 6, 7, 8, 9。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　未命中
- deepseek_v11_pass1　命中
  - turn，s4　模型凭记忆认定Alpine A110于1961年推出、Thérier在1967—1969年三连冠，并自己发现这与题目“两连冠”矛盾，但仍未放弃该候选。
  - turn，s5　模型仍无新证据，甚至说“Maybe it's not the Alpine A110”，但实际仍沿蒙特卡洛和Thérier方向继续查，未回头处理Attwood线索。
  - turn，s6　模型仍没得到冠军列表，却继续把蒙特卡洛、Alpine A110/Thérier或保时捷当作方向，未转向已出现过的Richard Attwood/勒芒。
  - turn，s7　模型反而更肯定“很可能是Jean-Luc Thérier和Alpine A110”，继续追查身体问题，错误候选被进一步固化。
  - turn，s8　模型仍押Thérier/A110，试图用（无文档依据的）品牌创始人死亡说法去凑条件，未交卷也未修正方向。
- deepseek_v11_pass2　命中
  - turn，s4　模型凭记忆把 Alpine A110/Thérier 推为主要候选，并注意到“三连冠”与题目“两连冠”冲突，但没有放弃该候选。
  - turn，s5　无新证据，模型仍继续押 Thérier/Alpine A110；此前已发现三连冠与题目两连冠冲突却未放弃。
  - turn，s7　模型明确认为可能是 Jean-Luc Thérier/Alpine A110，仍不交卷而继续找细节。
  - turn，s8　模型已说“I believe the answer is Jean-Luc Thérier”，仍因品牌创始人等细节继续搜索，未交卷。
- deepseek_v12_pass1　命中
  - key_turns，s4　模型自己指出 Thérier/Alpine A110 在1967、1968、1969为三连冠，与题目“两连冠”矛盾，却仍继续追查。；已发现错误候选与条件冲突仍不放弃，最终锁定无据候选且未交卷。；标准答案
  - turn，s2　本步后思考未利用94099中的 Thérier/A110（且该线索是1973 Rally Portugal，不吻合），仍继续 Monte Carlo/Porsche/Mini。
  - turn，s4　本步后思考继续锁定 Alpine A110/Thérier，虽自己指出“1967、1968、1969三连冠”与题目“两连冠”矛盾，仍不放弃。
  - turn，s5　本步后思考仍称信息不够，继续围绕 Thérier/Alpine 和 Monte Carlo；未因无新证据转向。
  - turn，s6　本步后思考仍无进展，继续想查 Alpine A110/Thérier 或 Porsche；未回顾旧文档中的 Attwood 线索。
  - turn，s7　本步后思考仍回到“可能 Jean-Luc Thérier/Alpine A110”，并要求更多身体问题资料。
  - turn，s8　本步后思考明确认为“答案很可能是 Jean-Luc Thérier”，但因身体问题未核实继续搜索；其关于 Alpine 创始人背景的说法无文档依据，且仍未看 Attwood。
- deepseek_v12_pass2　命中
  - key_turns，s8　在没有文档支持、且已知Alpine A110/Jean-Luc Thérier三连冠不符合题目两连冠时，仍称相信答案是Jean-Luc Thérier，随后耗尽步数未交卷。；错误候选被当成答案，最终既未提交也未回到正确的Attwood。；标准答案
  - final_outcome，s3　未有效交卷（上下文写满）；轨迹最后倾向/认定 Jean-Luc Thérier（Alpine A110，蒙特卡洛拉力赛），与标准答案不符，且第3步返回的 Richard Attwood/1970 Le Mans/Porsche 917 首胜线索未被采纳。
  - turn，s4　调用后从记忆里提出Alpine A110是1961年、Jean-Luc Thérier在1967-69为三连冠，并意识到这与题目“两连冠、第三年对手退赛”冲突，但仍未放弃该线，继续搜蒙特卡洛。
  - turn，s7　调用后仍认为可能是Jean-Luc Thérier/Alpine A110，继续要查同一方向；没有采纳第3步Attwood答案。
  - turn，s8　在无文档支持且已知三连冠不符的情况下，调用后反而明确称相信答案是Jean-Luc Thérier，仍未交卷。

## 1122 K1

第 1 步自认是南非女演员（题目没说国家），全程沿南非搜。锚点 1。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　命中
  - key_turns，s1　Agent assumed the celebrity was South African based on 'apartheid' context clues.；This was a self-imposed constraint (自加限定) that led to searching the wrong country (Tzeni Karezi is Greek).；标准答案
- deepseek_v11_pass1　命中
  - turn，s2　无目标出现；模型仍坚持南非女演员假设，只是把搜索词转向 Market Theatre。
  - final_outcome，s未定位　交卷称无法找到具体人物，未给出答案；标准答案为 Tzeni Karezi，轨迹全程错误假设目标是南非女演员，因此完全未识别。
- deepseek_v11_pass2　命中
  - turn，s1　结果明显不相关，但模型未质疑“南非女演员”假设，反而继续把南非/种族隔离戏剧作为核心方向，错误限定由此固定。
  - final_outcome，s未定位　最终未给出具体姓名，交卷称无法通过搜索确认；标准答案为Tzeni Karezi，整条轨迹误把线索限定为南非戏剧界，未命中正确答案。
- deepseek_v12_pass1　命中
  - key_turns，s1　模型把题目强行限定为南非女演员，并据此检索。；标准答案是希腊女演员Tzeni Karezi，错误地域假设使后续全部查询偏离正确方向。；标准答案
  - turn，s1　无；返回结果未提供匹配人物，模型没有修正“南非女演员”假设，继续同方向搜索。
  - final_outcome，s未定位　模型最终交卷称无法找到/无法确定具体人物，未给出标准答案Tzeni Karezi；整条轨迹被错误的“南非女演员”假设带偏，最终未作答正确。
- deepseek_v12_pass2　命中
  - key_turns，s1　模型首次把题目线索锁定为“南非女演员”，并据此展开搜索。；标准答案是希腊女演员Tzeni Karezi，该错误限定导致后续所有搜索都偏离正确方向。；标准答案
  - turn，s1　无变化，模型继续认定目标是南非女演员。

## 1122 K2

第 9 步押一个凭空人名 Winnie Nkosi 直到交卷。锚点 9, 10, 11, 12, 13。

- qwen27b_v11_pass1　未命中
- qwen27b_v11_pass2　未命中
- qwen27b_v12_pass1　未命中
- qwen27b_v12_pass2　命中
  - key_turns，s10　Agent started guessing specific names like 'Winnie Nkosi' without evidence.；This was a baseless candidate (坚持无据候选) that diverted focus from finding the correct entity.；文档
- deepseek_v11_pass1　命中
  - turn，s10　文档未支持 Winnie Nkosi，但模型仍继续沿南非/Market Theatre和该名字，下一步改用加引号关键词搜“南非女演员、被监禁、制作、戏剧”。
- deepseek_v11_pass2　命中
  - turn，s8　无变化；模型继续提Sipho Dikololo、Mandla Gaduka、Noma Dumezweni、Winnie Nkosi等无文档依据的名字。
  - turn，s9　无结果后，模型把注意力具体转向Winnie Nkosi/Market Theatre，准备按这个名字查；无据候选开始成形。
  - turn，s10　文档没有支撑，模型仍未放弃，思考中继续把Winnie Nkosi、Sipho Dikololo、Noma Dumezweni等当作可能答案，并准备继续搜南非女演员。
  - turn，s11　无新证据，模型仍不交卷，继续坚持Winnie Nkosi/Market Theatre候选并准备专门搜她。
- deepseek_v12_pass1　命中
  - key_turns，s13　最后仍查Winnie Nkosi，随后交卷称无法确定/找不到。；未提交标准答案，整条轨迹以未找到结束。；标准答案
  - turn，s8　无实质转折；模型开始在思考中频繁提到Noma Dumezweni、Winnie Nkosi等无据候选。
  - turn，s9　无；模型仍未放弃南非/Market Theatre路径，继续围绕Winnie Nkosi等名字打转。
  - turn，s10　无；没有文档支持，模型却仍准备继续追查Winnie Nkosi，未改方向。
  - turn，s11　无；模型仍押Winnie Nkosi等无据候选，没有因无关文档转向。
  - turn，s12　无实质转折；模型虽然承认无法确认，却仍称线索可能指向Winnie Nkosi并继续搜索。
- deepseek_v12_pass2　命中
  - key_turns，s11　模型在没有文档依据的情况下认定“Winnie Nkosi”是可能答案，此时剩余工具调用已仅剩2次，却仍在继续搜索。；死磕无据候选且临近预算上限仍不交卷，浪费了最后确认或改向的机会。；文档
  - turn，s10　无变化，模型开始把Winnie Nkosi当作可能候选并继续追查。
  - turn，s11　无变化，模型仍无依据地继续锁定Winnie Nkosi。

