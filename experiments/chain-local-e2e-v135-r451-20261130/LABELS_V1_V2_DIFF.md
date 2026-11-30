# R45 标签 v1 与 v2 逐条对照

逐遍原始候选、交集、并集均与同口径旧结果比较。正式标签相对旧并集，L7、L9 用双遍门槛。

## new20b

| 标签 | 范围 | 新增步 | 去掉步 |
| --- | --- | --- | --- |
| L1 | pass1 | 0 | 2 |
| L1 | pass2 | 0 | 2 |
| L1 | intersection | 0 | 2 |
| L1 | union | 0 | 2 |
| L1 | accepted_labels | 0 | 2 |
| L2 | pass1 | 0 | 1 |
| L2 | pass2 | 0 | 1 |
| L2 | intersection | 0 | 1 |
| L2 | union | 0 | 1 |
| L2 | accepted_labels | 0 | 1 |
| L3 | pass1 | 0 | 1 |
| L3 | pass2 | 0 | 1 |
| L3 | intersection | 0 | 1 |
| L3 | union | 0 | 1 |
| L3 | accepted_labels | 0 | 1 |
| L4_explicit | pass1 | 0 | 0 |
| L4_explicit | pass2 | 0 | 0 |
| L4_explicit | intersection | 0 | 0 |
| L4_explicit | union | 0 | 0 |
| L4_explicit | accepted_labels | 0 | 0 |
| L4_unheld | pass1 | 0 | 5 |
| L4_unheld | pass2 | 3 | 5 |
| L4_unheld | intersection | 0 | 5 |
| L4_unheld | union | 3 | 5 |
| L4_unheld | accepted_labels | 3 | 5 |
| L5 | pass1 | 0 | 0 |
| L5 | pass2 | 0 | 0 |
| L5 | intersection | 0 | 0 |
| L5 | union | 0 | 0 |
| L5 | accepted_labels | 0 | 0 |
| L6 | pass1 | 5 | 2 |
| L6 | pass2 | 5 | 5 |
| L6 | intersection | 5 | 5 |
| L6 | union | 5 | 2 |
| L6 | accepted_labels | 5 | 2 |
| L7 | pass1 | 0 | 0 |
| L7 | pass2 | 0 | 0 |
| L7 | intersection | 0 | 0 |
| L7 | union | 0 | 0 |
| L7 | accepted_labels | 0 | 52 |
| L8 | pass1 | 0 | 0 |
| L8 | pass2 | 0 | 0 |
| L8 | intersection | 0 | 0 |
| L8 | union | 0 | 0 |
| L8 | accepted_labels | 0 | 0 |
| L9 | pass1 | 0 | 0 |
| L9 | pass2 | 0 | 0 |
| L9 | intersection | 0 | 0 |
| L9 | union | 0 | 0 |
| L9 | accepted_labels | 0 | 23 |
| L9_bad_question | pass1 | 0 | 0 |
| L9_bad_question | pass2 | 0 | 0 |
| L9_bad_question | intersection | 0 | 0 |
| L9_bad_question | union | 0 | 0 |
| L9_bad_question | accepted_labels | 0 | 7 |
| L11 | pass1 | 0 | 0 |
| L11 | pass2 | 0 | 0 |
| L11 | intersection | 0 | 0 |
| L11 | union | 0 | 0 |
| L11 | accepted_labels | 0 | 0 |

| 轨迹 | 范围 | 标签 | 新增步号 | 去掉步号 | 规则原因 |
| --- | --- | --- | --- | --- | --- |
| new20b_01 | accepted_labels | L7 | [] | 4、6、12、13 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_01 | accepted_labels | L9 | [] | 11、15 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_01 | accepted_labels | L9_bad_question | [] | 11、15 | 双遍都标 narrowing 的步任一遍 question 不在题面时另记。 |
| new20b_02 | accepted_labels | L7 | [] | 4、5、6、7、8、9、10、11、12、13、14、15 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_02 | accepted_labels | L9 | [] | 4 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_03 | pass1 | L1 | [] | 1 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_03 | pass1 | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20b_03 | pass2 | L1 | [] | 1 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_03 | pass2 | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20b_03 | intersection | L1 | [] | 1 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_03 | intersection | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20b_03 | union | L1 | [] | 1 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_03 | union | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20b_03 | accepted_labels | L1 | [] | 1 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_03 | accepted_labels | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20b_04 | accepted_labels | L7 | [] | 2、4 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_05 | accepted_labels | L7 | [] | 3、6、8、9、10、11、12、13 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_08 | accepted_labels | L7 | [] | 2、3、4、5 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_08 | accepted_labels | L9 | [] | 5 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_09 | accepted_labels | L7 | [] | 2 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_09 | accepted_labels | L9 | [] | 2、6 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_10 | accepted_labels | L7 | [] | 2 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_10 | accepted_labels | L9 | [] | 3、10 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_11 | accepted_labels | L7 | [] | 4、6 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_11 | accepted_labels | L9 | [] | 3、5 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_13 | accepted_labels | L7 | [] | 2、3、5、6、7、9、12、13、15 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_13 | accepted_labels | L9 | [] | 2、6、12、14、18 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_13 | accepted_labels | L9_bad_question | [] | 2、6、12、14、18 | 双遍都标 narrowing 的步任一遍 question 不在题面时另记。 |
| new20b_14 | pass1 | L1 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | pass1 | L2 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | pass1 | L4_unheld | [] | 2 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_14 | pass2 | L1 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | pass2 | L2 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | pass2 | L4_unheld | [] | 2 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_14 | intersection | L1 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | intersection | L2 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | intersection | L4_unheld | [] | 2 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_14 | union | L1 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | union | L2 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | union | L4_unheld | [] | 2 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_14 | accepted_labels | L1 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | accepted_labels | L2 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20b_14 | accepted_labels | L4_unheld | [] | 2 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_15 | accepted_labels | L7 | [] | 4、5 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_16 | pass1 | L4_unheld | [] | 10、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_16 | pass1 | L6 | 11、12、13、14、15 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_16 | pass2 | L4_unheld | [] | 10、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_16 | pass2 | L6 | 11、12、13、14、15 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_16 | intersection | L4_unheld | [] | 10、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_16 | intersection | L6 | 11、12、13、14、15 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_16 | union | L4_unheld | [] | 10、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_16 | union | L6 | 11、12、13、14、15 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_16 | accepted_labels | L4_unheld | [] | 10、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_16 | accepted_labels | L6 | 11、12、13、14、15 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_16 | accepted_labels | L7 | [] | 10、13、14、15、16 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_16 | accepted_labels | L9 | [] | 4、6、9、10、11、12、13、14 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20b_17 | pass1 | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_17 | pass2 | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_17 | intersection | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_17 | union | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_17 | accepted_labels | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_18 | pass1 | L6 | [] | 2、3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_18 | pass2 | L6 | [] | 2、3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_18 | intersection | L6 | [] | 2、3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_18 | union | L6 | [] | 2、3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_18 | accepted_labels | L6 | [] | 2、3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_19 | pass2 | L6 | [] | 2 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_19 | intersection | L6 | [] | 2 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_19 | accepted_labels | L7 | [] | 3 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20b_20 | pass2 | L4_unheld | 2、3、4 | [] | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_20 | pass2 | L6 | [] | 3、4 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_20 | intersection | L6 | [] | 3、4 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20b_20 | union | L4_unheld | 2、3、4 | [] | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_20 | accepted_labels | L4_unheld | 2、3、4 | [] | 使用定位中通过引文校验的「提到但没押」。 |
| new20b_20 | accepted_labels | L7 | [] | 2 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |

## new20

| 标签 | 范围 | 新增步 | 去掉步 |
| --- | --- | --- | --- |
| L1 | pass1 | 0 | 5 |
| L1 | pass2 | 0 | 4 |
| L1 | intersection | 0 | 5 |
| L1 | union | 0 | 4 |
| L1 | accepted_labels | 0 | 4 |
| L2 | pass1 | 0 | 0 |
| L2 | pass2 | 0 | 2 |
| L2 | intersection | 0 | 2 |
| L2 | union | 0 | 0 |
| L2 | accepted_labels | 0 | 0 |
| L3 | pass1 | 0 | 1 |
| L3 | pass2 | 0 | 1 |
| L3 | intersection | 0 | 1 |
| L3 | union | 0 | 1 |
| L3 | accepted_labels | 0 | 1 |
| L4_explicit | pass1 | 0 | 0 |
| L4_explicit | pass2 | 0 | 0 |
| L4_explicit | intersection | 0 | 0 |
| L4_explicit | union | 0 | 0 |
| L4_explicit | accepted_labels | 0 | 0 |
| L4_unheld | pass1 | 2 | 7 |
| L4_unheld | pass2 | 0 | 11 |
| L4_unheld | intersection | 0 | 10 |
| L4_unheld | union | 2 | 8 |
| L4_unheld | accepted_labels | 2 | 8 |
| L5 | pass1 | 0 | 0 |
| L5 | pass2 | 0 | 0 |
| L5 | intersection | 0 | 0 |
| L5 | union | 0 | 0 |
| L5 | accepted_labels | 0 | 0 |
| L6 | pass1 | 0 | 2 |
| L6 | pass2 | 1 | 0 |
| L6 | intersection | 0 | 1 |
| L6 | union | 1 | 1 |
| L6 | accepted_labels | 1 | 1 |
| L7 | pass1 | 0 | 0 |
| L7 | pass2 | 0 | 0 |
| L7 | intersection | 0 | 0 |
| L7 | union | 0 | 0 |
| L7 | accepted_labels | 0 | 47 |
| L8 | pass1 | 0 | 0 |
| L8 | pass2 | 0 | 0 |
| L8 | intersection | 0 | 0 |
| L8 | union | 0 | 0 |
| L8 | accepted_labels | 0 | 0 |
| L9 | pass1 | 0 | 0 |
| L9 | pass2 | 0 | 0 |
| L9 | intersection | 0 | 0 |
| L9 | union | 0 | 0 |
| L9 | accepted_labels | 0 | 12 |
| L9_bad_question | pass1 | 0 | 0 |
| L9_bad_question | pass2 | 0 | 0 |
| L9_bad_question | intersection | 0 | 0 |
| L9_bad_question | union | 0 | 0 |
| L9_bad_question | accepted_labels | 0 | 0 |
| L11 | pass1 | 0 | 0 |
| L11 | pass2 | 0 | 0 |
| L11 | intersection | 0 | 0 |
| L11 | union | 0 | 0 |
| L11 | accepted_labels | 0 | 0 |

| 轨迹 | 范围 | 标签 | 新增步号 | 去掉步号 | 规则原因 |
| --- | --- | --- | --- | --- | --- |
| new20_01 | pass1 | L4_unheld | [] | 3、10、11、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_01 | pass2 | L4_unheld | [] | 3、10、11、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_01 | intersection | L4_unheld | [] | 3、10、11、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_01 | union | L4_unheld | [] | 3、10、11、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_01 | accepted_labels | L4_unheld | [] | 3、10、11、12、14 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_01 | accepted_labels | L7 | [] | 14、19 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_01 | accepted_labels | L9 | [] | 8、18 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_02 | accepted_labels | L7 | [] | 2、4、6、7、8、9、10、11、12 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_03 | accepted_labels | L7 | [] | 2、4、6 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_03 | accepted_labels | L9 | [] | 8 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_04 | pass1 | L4_unheld | [] | 13 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_04 | pass2 | L4_unheld | [] | 13 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_04 | intersection | L4_unheld | [] | 13 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_04 | union | L4_unheld | [] | 13 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_04 | accepted_labels | L4_unheld | [] | 13 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_04 | accepted_labels | L7 | [] | 6、7、9 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_05 | pass1 | L1 | [] | 8 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_05 | intersection | L1 | [] | 8 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_06 | accepted_labels | L7 | [] | 10、17、18 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_09 | accepted_labels | L7 | [] | 2、3、4、5、6、7、8、9、10、11、12、13、14、15 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_10 | pass1 | L1 | [] | 4 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | pass1 | L4_unheld | 2、3 | [] | 使用定位中通过引文校验的「提到但没押」。 |
| new20_10 | pass1 | L6 | [] | 3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_10 | pass2 | L1 | [] | 4 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | pass2 | L2 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | intersection | L1 | [] | 4 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | intersection | L2 | [] | 3 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | intersection | L6 | [] | 3 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_10 | union | L1 | [] | 4 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | union | L4_unheld | 2、3 | [] | 使用定位中通过引文校验的「提到但没押」。 |
| new20_10 | accepted_labels | L1 | [] | 4 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_10 | accepted_labels | L4_unheld | 2、3 | [] | 使用定位中通过引文校验的「提到但没押」。 |
| new20_10 | accepted_labels | L7 | [] | 4 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_10 | accepted_labels | L9 | [] | 3 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_11 | accepted_labels | L9 | [] | 5 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_12 | pass1 | L1 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_12 | pass2 | L1 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_12 | intersection | L1 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_12 | union | L1 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_12 | accepted_labels | L1 | [] | 2 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_13 | accepted_labels | L7 | [] | 3 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_13 | accepted_labels | L9 | [] | 2 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_14 | accepted_labels | L7 | [] | 6 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_14 | accepted_labels | L9 | [] | 5、15 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_15 | accepted_labels | L7 | [] | 4、5、6、7、8、9、11、12 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_16 | pass1 | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_16 | pass2 | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_16 | intersection | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_16 | union | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_16 | accepted_labels | L4_unheld | [] | 1 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_16 | accepted_labels | L9 | [] | 1 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_17 | accepted_labels | L9 | [] | 1、4、7 | 单遍候选取 narrowing 非空步，正式标签仅保留双遍同一步。 |
| new20_18 | pass1 | L1 | [] | 1、5 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | pass1 | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20_18 | pass2 | L1 | [] | 1、5 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | pass2 | L2 | [] | 6 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | pass2 | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20_18 | pass2 | L4_unheld | [] | 6 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_18 | intersection | L1 | [] | 1、5 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | intersection | L2 | [] | 6 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | intersection | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20_18 | intersection | L4_unheld | [] | 6 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_18 | union | L1 | [] | 1、5 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | union | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20_18 | accepted_labels | L1 | [] | 1、5 | 非名字类只纳入引文核对通过的定位；名字类并入合格的程序名字匹配。 |
| new20_18 | accepted_labels | L3 | [] | 1 | 按新版 L1/L2 重算，第 t 步有答案出现且 t、t+1 都没有提及。 |
| new20_18 | accepted_labels | L7 | [] | 5、6 | 单遍候选取合法 same_as，正式标签只取两遍均非空的同一步。 |
| new20_19 | pass2 | L4_unheld | [] | 2、3、4 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_19 | pass2 | L6 | 3 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_19 | intersection | L4_unheld | [] | 2、4 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_19 | union | L4_unheld | [] | 3 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_19 | union | L6 | 3 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_19 | accepted_labels | L4_unheld | [] | 3 | 使用定位中通过引文校验的「提到但没押」。 |
| new20_19 | accepted_labels | L6 | 3 | [] | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_20 | pass1 | L6 | [] | 4 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_20 | union | L6 | [] | 4 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
| new20_20 | accepted_labels | L6 | [] | 4 | 首次核对通过的「押它」之后、正式交卷之前；仅答对轨迹。 |
