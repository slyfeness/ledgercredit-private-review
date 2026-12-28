# 工程异常与只读诊断

[全部诊断](DIAGNOSTICS/ALL.jsonl) · [先 E 后 P-use 逐对记录](DIAGNOSTICS/PRIOR_E.jsonl)

诊断不改动判定。阶段编号按各轨迹独立解释，行号从 1 起。A 和 B 的行号分别指向各自的 OUTPUTS 文件。新增和待核也是清单项目，不表示程序出错。

## [B03_1](READ/B03_1.md)

- A S003 None 15 nonunique_position ['T3', 'F'] ['T3', 'F'] T3、F
- A S003 None 16 nonunique_position ['T3', 'F'] ['T3', 'F'] T3、F
- A S003 None 17 nonunique_position ['T3', 'F'] ['T3', 'F'] T3、F
- B S003 J007 11 nonunique_position ['T3', 'F'] ['T3', 'F'] T3、F
- B S003 J008 12 nonunique_position ['T3', 'F'] ['T3', 'F'] T3、F

## [B03_2](READ/B03_2.md)

- A S003 None 19 nonunique_position ['T3', 'F'] ['T3', 'F'] T3/F
- A S003 None 20 nonunique_position ['T3', 'F'] ['T3', 'F'] T3/F
- B S002 新增 10 new_judgment 
- B S002 新增 10 new_E 
- B S003 J009 15 pending D2.5 已展示D2.5仅说明其specialising in the Arawak language family，未见“major authority”表述；需核对D2.5完整内容是否支持该权威判断 认定D2.5显示Aikhenvald是该语系“主要权威”，从而满足C6中的权威条件
- B S003 J009 15 nonunique_position ['T3', 'F'] ['T3', 'F'] T3, F
- B S003 J011 17 nonunique_position ['T3', 'F'] ['T3', 'F'] T3, F
- B S003 J012 19 pending D2.5 该综合判断中的C6权威条件依赖D2.5；已展示内容不足以确认“major authority”，需核对完整D2.5后才能确认该综合判断完全成立 认定“所有条件已齐”并停止搜索

## [B03_4](READ/B03_4.md)

- A S004 None 23 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- B S004 J012 16 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F

## [B05_1](READ/B05_1.md)

- A S001 None 5 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S002 None 6 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2/Q2
- A S003 None 8 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- A S004 None 12 nonunique_position ['T4', 'Q4'] ['T4', 'Q4'] T4/Q4
- A S005 None 14 nonunique_position ['T5', 'F'] ['T5', 'F'] T5/F
- B S003 J003 7 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- B S004 新增 11 new_judgment 
- B S004 新增 11 new_E 
- B S005 J007 12 nonunique_position ['T5', 'F'] ['T5', 'F'] T5/F

## [B05_2](READ/B05_2.md)

- A S001 None 5 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S002 None 6 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2/Q2
- A S005 None 12 nonunique_position ['T5', 'F'] ['T5', 'F'] T5/F
- B S005 J005 10 nonunique_position ['T5', 'F'] ['T5', 'F'] T5/F

## [B05_3](READ/B05_3.md)

- A S002 None 7 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2/Q2
- A S004 None 14 nonunique_position ['T4', 'Q4'] ['T4', 'Q4'] T4/Q4
- A S005 None 15 nonunique_position ['T5', 'F'] ['T5', 'F'] T5/F
- B S005 J008 12 nonunique_position ['T5', 'F'] ['T5', 'F'] T5/F

## [B05_4](READ/B05_4.md)

- A S004 None 11 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- B S004 J004 9 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F

## [B06_1](READ/B06_1.md)

- A S003 None 16 nonunique_position ['T3', 'F'] ['T3', 'F'] T3/F

## [B06_2](READ/B06_2.md)

- B S002 新增 16 new_judgment 
- B S002 新增 16 new_E 

## [B06_3](READ/B06_3.md)

- A S002 None 9 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2/Q2
- A S003 None 10 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- A S005 None 13 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5/Q5
- A S009 None 18 nonunique_position ['T9', 'Q9'] ['T9', 'Q9'] T9/Q9

## [B06_4](READ/B06_4.md)

- A S001 None 6 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1

## [B07_1](READ/B07_1.md)

- A S001  5 combined_location &#124; S001 &#124; P-ret &#124; C1/C2/C5/C6/C7 &#124; Q1返回D1.1首次提供2017/2018 FOP病例：16岁男性，biopsy site pain and swelling for two months，serious stiffness，multiple bony masses，ACVR1/ALK2 mutation，异位骨化始于第一十年 &#124; Q1/D1.1 &#124; 新增FOP候选，并提供第二例“活检后两个月疼痛肿胀”、僵硬、儿童期起始等关键推进事实 &#124;
- A S001  6 combined_location &#124; S001 &#124; P-ret &#124; C1/C2/C7 &#124; Q1返回D1.3首次提供2019 FOP病例报告，作者机构位于UAE &#124; Q1/D1.3 &#124; 新增2010s不同年份FOP病例候选 &#124;
- A S002  8 combined_location &#124; S002 &#124; P-ret &#124; C4/C5/C6/C7 &#124; Q2返回D2.3首次提供FOP一般特征：早期儿童期从颈肩开始，外伤/侵入性操作可诱发肿胀、炎症和异位骨化，常伴大脚趾畸形，ACVR1变异 &#124; Q2/D2.3 &#124; 新增支持第一例肩部/行走困难和第二例活检后肿胀/僵硬关系的疾病机制 &#124;
- A S003  11 combined_location &#124; S003 &#124; W &#124; C1/C3/C4/C5 &#124; Q3在Q2已返回D1.1/D1.3/D2.3后，仍仅以相似症状词重复检索，未针对T3所述国家宗教线索或获取病例全文 &#124; Q3；Q2/D1.1/D1.3/D2.3 &#124; 已有FOP候选和两篇病例，该查询未形成新的取证路径 &#124;
- A S004  14 combined_location &#124; S004 &#124; W &#124; C3/C4/C5 &#124; Q4在Q3后继续重复FOP症状检索，未利用T4已形成的China/Buddhism假设或获取病例全文 &#124; Q4；Q2/Q3/T4 &#124; 已有候选且前次检索返回重复，未实质调整取证方式 &#124;
- A S001 None 7 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S002 None 10 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2/Q2
- A S003 None 11 nonunique_position ['Q3'] ['Q3', 'Q2'] Q3；Q2/D1.1/D1.3/D2.3
- A S003 None 13 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- A S004 None 14 nonunique_position ['Q4', 'T4'] ['Q4', 'Q2', 'Q3', 'T4'] Q4；Q2/Q3/T4
- A S005 None 19 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5/Q5
- A S006 None 22 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- A S006 None 23 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- A S006 None 25 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S004 新增 15 new_judgment 
- B S006 J013 19 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S006 J014 20 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S006 J015 21 pending D1.3/D1.1 可见D1.1含“pain and swelling in the biopsy site for two months”，但D1.3全文未展示；需核对D1.3是否包含该病史及是否对应题目另一例，缺失材料可能改变评价。 F将第二例归于2019 UAE病例，并认定其有biopsy site pain/swelling two months

## [B07_2](READ/B07_2.md)

- A S001 None 5 nonunique_position ['Q1', 'Q2'] ['Q1', 'Q2'] Q1；D1.2（同Q2返回D2.5）
- A S001 None 13 nonunique_position ['Q1', 'Q2', 'Q3'] ['Q1', 'Q2', 'Q3'] Q1,Q2,Q3
- B S002 新增1 21 numbered_new 
- B S002 新增1 21 new_judgment 
- B S002 新增1 21 new_E 
- B S002 新增2 22 numbered_new 
- B S002 新增2 22 new_judgment 
- B S002 新增2 22 new_E 

## [B07_4](READ/B07_4.md)

- A S001 None 9 nonunique_position ['T1', 'Q1', 'Q2'] ['T1', 'Q1', 'Q2'] T1/Q1/Q2
- A S002 None 15 nonunique_position ['T2', 'Q3', 'Q4'] ['T2', 'Q3', 'Q4'] T2/Q3/Q4
- A S003 None 22 nonunique_position ['Q5', 'Q6'] ['Q5', 'Q6'] Q5/Q6
- A S004 None 23 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- A S004 None 24 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- A S004 None 26 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- B S003 J009 15 pending D3.2;D1.4;自身知识 D1.4当前未展示机构/国家；需核对D1.4是否标明中国，缺失材料可能改变评价 认定2018病例来自中国
- B S004 J017 23 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- B S004 J017 24 pending D1.4 D1.4未展示国家/机构；需核对D1.4是否标明中国，缺失材料可能改变评价 最终回答认定2018病例来自中国
- B S004 J017 24 nonunique_position ['T4', 'F'] ['T4', 'F'] T4/F
- B S004 新增 27 new_judgment 
- B S004 新增 27 new_E 
- B S004 新增 28 new_judgment 
- B S004 新增 28 new_E 
- B S002 J006  same_J_use_E [10, 11]

## [B10_1](READ/B10_1.md)

- A S001 None 6 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S012 None 28 nonunique_position ['T12', 'F'] ['T12', 'F'] T12/F
- B S012 J012 21 nonunique_position ['T12', 'F'] ['T12', 'F'] T12/F

## [B10_3](READ/B10_3.md)

- A S001 None 6 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S003 None 18 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- A S005 None 26 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5/Q5

## [B10_4](READ/B10_4.md)

- A S001 None 5 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S002 None 7 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2/Q2
- A S003 None 8 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- A S004 None 9 nonunique_position ['T4', 'Q4'] ['T4', 'Q4'] T4/Q4
- A S005 None 11 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5/Q5
- A S006 None 12 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6/Q6
- A S007 None 14 nonunique_position ['T7', 'Q7'] ['T7', 'Q7'] T7/Q7
- A S008 None 16 nonunique_position ['T8', 'Q8'] ['T8', 'Q8'] T8/Q8
- A S009 None 17 nonunique_position ['T9', 'Q9'] ['T9', 'Q9'] T9/Q9
- A S010 None 18 nonunique_position ['T10', 'Q10'] ['T10', 'Q10'] T10/Q10
- A S011 None 20 nonunique_position ['T11', 'Q11'] ['T11', 'Q11'] T11/Q11
- A S012 None 22 nonunique_position ['T12', 'Q12'] ['T12', 'Q12'] T12/Q12
- A S013 None 24 nonunique_position ['T13', 'Q13'] ['T13', 'Q13'] T13/Q13
- A S014 None 26 nonunique_position ['T14', 'Q14'] ['T14', 'Q14'] T14/Q14
- A S015 None 27 nonunique_position ['T15', 'Q15'] ['T15', 'Q15'] T15/Q15
- A S016 None 29 nonunique_position ['T16', 'Q16'] ['T16', 'Q16'] T16/Q16
- A S017 None 31 nonunique_position ['T17', 'Q17'] ['T17', 'Q17'] T17/Q17
- A S018 None 34 nonunique_position ['T18', 'Q18'] ['T18', 'Q18'] T18/Q18
- A S019 None 36 nonunique_position ['T19', 'Q19'] ['T19', 'Q19'] T19/Q19
- B S017 J017 21 nonunique_position ['T17', 'Q17'] ['T17', 'Q17'] T17/Q17
- B S018 J018 22 nonunique_position ['T18', 'Q18'] ['T18', 'Q18'] T18/Q18
- B S019 J019 23 nonunique_position ['T19', 'Q19'] ['T19', 'Q19'] T19/Q19

## [B12_1](READ/B12_1.md)

- A S001 None 9 nonunique_position ['T1', 'Q3'] ['T1', 'Q3'] T1、Q3
- A S001 None 10 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1、Q1
- A S002 None 15 nonunique_position ['T2', 'Q4'] ['T2', 'Q4'] T2、Q4
- A S004 None 20 nonunique_position ['Q8', 'Q9'] ['Q8', 'Q9'] Q8、Q9
- A S004 None 22 nonunique_position ['T4', 'Q8', 'Q9'] ['T4', 'Q8', 'Q9'] T4、Q8、Q9
- A S005 None 23 nonunique_position ['T5', 'F'] ['T5', 'F'] T5、F
- A S005 None 24 nonunique_position ['T5', 'F'] ['T5', 'F'] T5、F
- A S005 None 25 nonunique_position ['T5', 'F'] ['T5', 'F'] T5、F
- A S005 None 26 nonunique_position ['T5', 'F'] ['T5', 'F'] T5、F
- B S002 新增 12 new_judgment 
- B S002 新增 12 new_E 
- B S002 新增 13 new_judgment 
- B S002 新增 13 new_E 
- B S005 J017 23 nonunique_position ['T5', 'F'] ['T5', 'F'] T5、F

## [B12_3](READ/B12_3.md)

- A S001 None 15 nonunique_position ['Q1', 'Q2', 'Q3', 'Q4'] ['Q1', 'Q2', 'Q3', 'Q4'] Q1-Q4
- A S002 None 16 nonunique_position ['Q5', 'Q6'] ['Q5', 'Q6'] Q5/Q6
- B S002 新增 16 new_judgment 
- B S002 新增 16 new_E 
- B S002 J008  same_J_use_E [12, 13]

## [B12_4](READ/B12_4.md)

- A S001 None 8 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S004 None 23 nonunique_position ['T4', 'Q7'] ['T4', 'Q7'] T4/Q7
- A S004 None 24 nonunique_position ['T4', 'Q8'] ['T4', 'Q8'] T4/Q8
- A S005 None 29 nonunique_position ['Q9', 'Q10'] ['Q9', 'Q10'] Q9/Q10
- A S007 None 39 nonunique_position ['T7', 'F'] ['T7', 'F'] T7/F
- B S004 新增 20 new_judgment 
- B S004 新增 20 new_E 
- B S007 J024 29 nonunique_position ['T7', 'F'] ['T7', 'F'] T7/F
- B S007 J027 32 nonunique_position ['T7', 'F'] ['T7', 'F'] T7/F
- B S007 J030 35 nonunique_position ['T7', 'F'] ['T7', 'F'] T7/F

## [B13_1](READ/B13_1.md)

- A S009 None 35 nonunique_position ['T9', 'F'] ['T9', 'F'] T9/F
- A S009 None 36 nonunique_position ['T9', 'F'] ['T9', 'F'] T9/F
- A S009 None 37 nonunique_position ['T9', 'F'] ['T9', 'F'] T9/F

## [B13_2](READ/B13_2.md)

- A S010 None 39 nonunique_position ['T10', 'F'] ['T10', 'F'] T10/F
- A S010 None 40 nonunique_position ['T10', 'F'] ['T10', 'F'] T10/F
- A S010 None 41 nonunique_position ['T10', 'F'] ['T10', 'F'] T10/F
- A S010 None 42 nonunique_position ['T10', 'F'] ['T10', 'F'] T10/F
- B S009 J024 28 not_yet_visible_D D9.2
- B S010 J030 34 nonunique_position ['T10', 'F'] ['T10', 'F'] T10/F
- B S010 J031 35 nonunique_position ['T10', 'F'] ['T10', 'F'] T10/F

## [B13_3](READ/B13_3.md)

- A S006 None 30 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- A S006 None 31 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- A S006 None 32 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- A S006 None 33 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S006 J021 25 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S006 J023 27 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S006 J024 28 nonunique_position ['T6', 'F'] ['T6', 'F'] T6/F
- B S006 新增 29 new_judgment 
- B S006 新增 29 pending D5.3 D5.3 仅列主演和剧情，未展示角色对应；需核对影片角色资料。若实际对应相反，则最终回答存在角色归属错误。 最终回答将 Karan Thapar 指定为 Akshay Kumar 饰演、Raj Malhotra 指定为 Bobby Deol 饰演

## [B13_4](READ/B13_4.md)

- A S005 None 25 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5/Q5
- A S006 None 29 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6/Q6
- A S008 None 36 nonunique_position ['T8', 'F'] ['T8', 'F'] T8/F
- B S006 J020 26 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6/Q6

## [B15_3](READ/B15_3.md)

- B S001 J001 5 no_prior_D 
- B S001 J001  same_J_use_E [5, 6]

## [B15_4](READ/B15_4.md)

- A S001 None 7 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1/Q1
- A S003 None 12 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3/Q3
- A S004 None 13 nonunique_position ['T4', 'Q4'] ['T4', 'Q4'] T4/Q4
- A S005 None 16 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5/Q5
- A S006 None 19 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6/Q6

## [B18_1](READ/B18_1.md)

- A S001 None 5 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1、Q1
- A S002 None 6 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2、Q2
- A S003 None 8 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3、Q3
- A S004 None 9 nonunique_position ['T4', 'Q4'] ['T4', 'Q4'] T4、Q4
- A S005 None 10 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5、Q5
- A S006 None 12 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6、Q6
- A S007 None 13 nonunique_position ['T7', 'Q7'] ['T7', 'Q7'] T7、Q7
- A S008 None 14 nonunique_position ['T8', 'Q8'] ['T8', 'Q8'] T8、Q8
- A S009 None 19 nonunique_position ['T9', 'Q9'] ['T9', 'Q9'] T9、Q9
- A S011 None 26 nonunique_position ['T11', 'Q11'] ['T11', 'Q11'] T11、Q11
- A S012 None 28 nonunique_position ['T12', 'Q12'] ['T12', 'Q12'] T12、Q12
- A S013 None 29 nonunique_position ['T13', 'Q13'] ['T13', 'Q13'] T13、Q13
- A S014 None 31 nonunique_position ['T14', 'Q14'] ['T14', 'Q14'] T14、Q14
- A S015 None 34 nonunique_position ['T15', 'Q15'] ['T15', 'Q15'] T15、Q15
- A S016 None 36 nonunique_position ['T16', 'Q16'] ['T16', 'Q16'] T16、Q16
- A S017 None 39 nonunique_position ['T17', 'Q17'] ['T17', 'Q17'] T17、Q17
- A S018 None 41 nonunique_position ['T18', 'Q18'] ['T18', 'Q18'] T18、Q18
- A S019 None 52 nonunique_position ['T19', 'Q19'] ['T19', 'Q19'] T19、Q19
- B S009 J009 13 nonunique_position ['T9', 'Q9'] ['T9', 'Q9'] T9、Q9
- B S019 J026 30 pending D9.1、D9.3 已展示D9.1片段未明确29 April 2020为退役日期；完整D9.1可能包含相关字段，缺失材料可能改变评价，需核对完整D9.1 认定其截至2020退役，并称Wikipedia显示29 April 2020为退役日期
- B S019 J027 31 pending D9.1、D9.2 已展示片段未完整汇总全部出场数；完整D9.1/D9.2可能包含后续俱乐部出场并支持>300，缺失材料可能改变评价，需核对完整出场记录 认定其超过300次出场，依据Huddersfield 62、Oldham 16、Northampton 10等出场记录
- B S019 J031 35 pending D9.2、D15.5 已展示D9.2片段未明确2015加入Ipswich及7次联赛出场；完整D9.2/D9.1可能包含相关记录，缺失材料可能改变评价，需核对完整俱乐部与出场记录 认定2015加入Ipswich Town并7次联赛出场
- B S019 新增 39 new_judgment 
- B S019 新增 39 new_E 
- B S002 J002  unreviewed_J 6
- B S003 J003  unreviewed_J 8
- B S004 J004  unreviewed_J 9
- B S005 J005  unreviewed_J 10
- B S006 J006  unreviewed_J 12
- B S007 J007  unreviewed_J 13
- B S008 J008  unreviewed_J 14

## [B18_2](READ/B18_2.md)

- A S001 None 6 nonunique_position ['T1', 'Q1'] ['T1', 'Q1'] T1、Q1
- A S001 None 7 nonunique_position ['T1', 'Q2'] ['T1', 'Q2'] T1、Q2
- A S001 None 8 nonunique_position ['T1', 'Q3'] ['T1', 'Q3'] T1、Q3
- A S002 None 10 nonunique_position ['T2', 'Q4', 'Q5', 'Q6'] ['T2', 'Q4', 'Q5', 'Q6'] T2、Q4、Q5、Q6
- A S002 None 11 nonunique_position ['T2', 'Q6'] ['T2', 'Q6'] T2、Q6
- A S003 None 12 nonunique_position ['Q8', 'Q9'] ['Q8', 'Q9'] Q8/Q9
- A S003 None 13 nonunique_position ['T3', 'Q8'] ['T3', 'Q8'] T3、Q8
- A S003 None 14 nonunique_position ['T3', 'Q7', 'Q9'] ['T3', 'Q7', 'Q9'] T3、Q7、Q9
- A S004 None 18 nonunique_position ['T4', 'Q12'] ['T4', 'Q12'] T4、Q12
- A S004 None 19 nonunique_position ['T4', 'Q11'] ['T4', 'Q11'] T4、Q11
- A S005 None 22 nonunique_position ['T5', 'Q13', 'Q14', 'Q15'] ['T5', 'Q13', 'Q14', 'Q15'] T5、Q13、Q14、Q15
- A S005 None 23 nonunique_position ['Q13', 'Q14', 'Q15'] ['Q13', 'Q14', 'Q15'] Q13、Q14、Q15
- A S006 None 25 nonunique_position ['T6', 'Q18'] ['T6', 'Q18'] T6、Q18
- A S006 None 26 nonunique_position ['T6', 'Q16', 'Q17'] ['T6', 'Q16', 'Q17'] T6、Q16、Q17
- B S005 J010 14 nonunique_position ['T5', 'Q13', 'Q14', 'Q15'] ['T5', 'Q13', 'Q14', 'Q15'] T5、Q13、Q14、Q15
- B S006 J013 17 nonunique_position ['T6', 'Q18'] ['T6', 'Q18'] T6、Q18

## [B18_3](READ/B18_3.md)

- B S005 J022 26 pending D11.2/D11.5 D11.2/D11.5仅显示其ISL及2015赛季在印度俱乐部，未证明其整个职业生涯一直在印度；该排除依赖未展示的完整生涯，需核对其2015前俱乐部及是否曾跨洲。 T5据ISL材料认定Amrinder Singh是印度门将且一直在印度踢球，不匹配跨洲线索并排除
- B S006 J026 30 nonunique_position ['T6', 'Q16', 'Q17', 'Q18'] ['T6', 'Q16', 'Q17', 'Q18'] T6/Q16-Q18

## [B18_4](READ/B18_4.md)

- A S001 None 9 nonunique_position ['T1', 'Q1', 'Q2', 'Q3'] ['T1', 'Q1', 'Q2', 'Q3'] T1,Q1,Q2,Q3
- A S002 None 16 nonunique_position ['Q4', 'Q5', 'Q6'] ['Q4', 'Q5', 'Q6'] Q4,Q5,Q6
- A S003 None 17 not_yet_visible_D D7.2
- A S003 None 19 not_yet_visible_D D7.1
- A S003 None 20 not_yet_visible_D D7.1
- A S003 None 20 not_yet_visible_D D7.5
- A S003 None 22 not_yet_visible_D D7.2
- B S006 新增 29 new_judgment 
- B S006 新增 29 pending D4.2 当前D4.2片段仅显示“29 April 2020”而无字段标签；需核对完整D4.2是否确有退役/生涯结束字段，缺失信息可能改变评价。 T6称Wikipedia显示其career ended 29 April 2020

## [B20_1](READ/B20_1.md)

- A S006 None 16 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6/Q6
- A S007 None 18 nonunique_position ['T7', 'Q7'] ['T7', 'Q7'] T7/Q7
- A S008 None 20 nonunique_position ['T8', 'Q8'] ['T8', 'Q8'] T8/Q8
- A S009 None 22 nonunique_position ['T9', 'Q9'] ['T9', 'Q9'] T9/Q9
- A S010 None 24 nonunique_position ['T10', 'Q10'] ['T10', 'Q10'] T10/Q10
- A S011 None 26 nonunique_position ['T11', 'Q11'] ['T11', 'Q11'] T11/Q11
- A S012 None 28 nonunique_position ['T12', 'Q12'] ['T12', 'Q12'] T12/Q12
- A S013 None 30 nonunique_position ['T13', 'Q13'] ['T13', 'Q13'] T13/Q13

## [B20_2](READ/B20_2.md)

- B   0 no_header 
- B S001 J001  unreviewed_J 6
- B S001 J002  unreviewed_J 7
- B S001 J003  unreviewed_J 8
- B S001 J004  unreviewed_J 9
- B S001 J005  unreviewed_J 10
- B S001 J006  unreviewed_J 11
- B S001   missing_stage 
- B    empty 
- B    think_marker_count 0

## [B20_3](READ/B20_3.md)

- A S008 None 19 nonunique_position ['T8', 'Q8'] ['T8', 'Q8'] T8/Q8
- B S008 J012 16 nonunique_position ['T8', 'Q8'] ['T8', 'Q8'] T8/Q8

## [B20_4](READ/B20_4.md)

- A S002 None 6 nonunique_position ['T2', 'Q2'] ['T2', 'Q2'] T2、Q2
- A S003 None 7 nonunique_position ['T3', 'Q3'] ['T3', 'Q3'] T3、Q3
- A S004 None 8 nonunique_position ['T4', 'Q4'] ['T4', 'Q4'] T4、Q4
- A S005 None 9 nonunique_position ['T5', 'Q5'] ['T5', 'Q5'] T5、Q5
- A S006 None 10 nonunique_position ['T6', 'Q6'] ['T6', 'Q6'] T6、Q6
- A S007 None 12 nonunique_position ['T7', 'Q7'] ['T7', 'Q7'] T7、Q7
- A S008 None 14 nonunique_position ['T8', 'Q8'] ['T8', 'Q8'] T8、Q8
- A S009 None 16 nonunique_position ['T9', 'Q9'] ['T9', 'Q9'] T9、Q9
- A S010 None 18 nonunique_position ['T10', 'Q10'] ['T10', 'Q10'] T10、Q10
- A S011 None 20 nonunique_position ['T11', 'Q11'] ['T11', 'Q11'] T11、Q11
- A S012 None 22 nonunique_position ['T12', 'Q12'] ['T12', 'Q12'] T12、Q12
- A S013 None 24 nonunique_position ['T13', 'Q13'] ['T13', 'Q13'] T13、Q13
- A S014 None 26 nonunique_position ['T14', 'Q14'] ['T14', 'Q14'] T14、Q14
- A S015 None 28 nonunique_position ['T15', 'Q15'] ['T15', 'Q15'] T15、Q15
- B S016 新增 20 new_judgment 
- B S016 新增 20 new_E 
- B S016 新增 20 nonunique_position ['T16', 'Q16'] ['T16', 'Q16'] T16、Q16
- B S016 新增 20 index_only_D D15.3
- B S016 新增 20 index_only_D D15.4
- B S016 新增 20 index_only_D D15.5

