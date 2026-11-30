# LedgerCredit v19.3 pilot8 回归

a 遍共 8 条轨迹、100 步。holdout42 未启动。
具体实体门槛在运行前设为 43/100，同口径基线 33/100。
10 项人工核对中有 10 项送入 Q。

## 门禁

| 条件 | 结果 |
|---|---|
| 无截断 | 通过 |
| 无未恢复 JSON 解析失败 | 通过 |
| Q 无缺反应 | 通过 |
| 三种主动后续动作至少 10 步 | 未通过 |
| 具体实体步数达到预设增幅 | 通过 |
| 重点组全选条件至多 3/16 | 通过 |
| 人工关键事实至少 9/10 | 通过 |

## v19.2 A 与 v19.3

| 项目 | v19.2 A a 遍 | v19.3 a 遍 |
|---|---|---|
| 请求 | 492 | 494 |
| 执行耗时（秒） | —（与 b 遍并行） | 320.38 |
| T 具体实体步（含打开） | 33/100（33.0%） | 55/100（55.0%） |
| T 具体实体步（仅搜索） | 27/94（28.7%） | 49/94（52.1%） |
| 重点组全选条件 | 1/16（6.2%） | 1/16（6.2%） |
| T 重查已确认 | 2 | 4 |
| Q 缺反应 | 4 | 0 |
| Q 非采纳定位归零 | 0 | 14 |
| Q 无效反应 | 4 | 0 |
| plan 合格 / 缺失 / 超长 | — | 95 / 0 / 5 |
| follow_lead | 80 | 78 |
| switch_condition | 0 | 0 |
| rephrase_retry | 0 | 0 |
| verify_locked | 1 | 0 |
| open_doc | 8 | 7 |
| submit_answer | 5 | 5 |
| unclassified | 6 | 10 |

## 重查已确认明细

| 版本 | 轨迹 | 步 | 指向历史步 | 已确认对象和条件 | 查询 |
|---|---|---|---|---|---|
| v19.2 | 202 | 3 | — | Markus Söder / c3 | Markus Söder doctorate PhD University Erlangen Nuremberg 1998 1999 |
| v19.2 | 270 | 5 | — | Nataniël Gomes / c6, Nataniël Gomes / A | kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death |
| v19.3 | 202 | 2 | — | Gloria-Sophie Burkandt / c1 | Gloria-Sophie Burkandt Markus Söder doctorate PhD 1998 1999 |
| v19.3 | 202 | 3 | — | Markus Söder / c3 | Markus Söder doctorate PhD University Erlangen Nuremberg 1998 1999 |
| v19.3 | 270 | 5 | — | Nataniël Gomes / c6, Nataniël Gomes / A | kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death |
| v19.3 | SAGE_EXISTING_BATCH02__SAGEE_0036 | 8 | — | German State Museums / c1, German State Museums / A | Taq-i Kisra German State Museums expedition 1931 |

## 点名步骤核对

| 点名步骤 | 核对结果 |
|---|---|
| 18 s17 | 辞职原句 S21 与 2020 年报道日期均进入 Q，D 仍把 c3 标为“否定”。仅缺显式年份不构成矛盾。Q 保持“没提”，next_move 仍为 follow_lead。 |
| 18 s2 | [23742] S15 只有人名，A 从“支持”改为“线索”。S17 的主持关系完整保留。 |
| 202 s2 | T 从“未知”改为识别两个人名。D 仍把父亲的出生日期 S29 与女儿出生条件 c1 比较并标为“否定”。同一步的父亲政治身份与博士信息另归到 c3。 |
| 183 s3 | 作者与丈夫关系保留为线索。v19.2 有两条反应丢失。本次五条“没提”都带了定位，归零后五条保留。实际下一步从初恋条件转向教学引文，Q 仍标 follow_lead。 |
| 853 s1 | 2024 年的获奖证据保留。两条“没提”的定位均清空，Q 缺反应从 2 降为 0。 |
| 853 s4 | 2003 年获奖仍送 Q。Q 从“采纳”改为“否定”，把改换年份范围解读为明确排除，V 判成立。原思考只改换查找年份，因此采纳边界只修到一半。 |
| SAGEE_0036 s5 | 思考说要发关键词查询，next_move 从误标 open_doc 改为 follow_lead。该步的当前工具动作仍是打开文档。 |
| SAGEE_0036 s7 | T 从未知改为 Shapur，D 保留胜负关系。末句表示继续核查，Q 仍原始输出 submit_answer，程序拦截，未入账。 |
| SAGEN_0091 s5/s7 | s5 从船只线索转到配偶条件，s7 明说尝试更具体的搜索，两步仍标 follow_lead。 |

### 后续动作门禁原因

原始 Q 的 100 条类型为 follow_lead 85、open_doc 7、submit_answer 7、verify_locked 1。rephrase_retry 和 switch_condition 各 0。唯一 verify_locked 出现在 DSW7 s20，原始输出引用 N1，但本步没有可定位的思考或提交段，程序拦截。其余拦截包含 7 个定位失败的 follow_lead 和 2 个提前提交。最终三类主动动作合计 0。原始类型已集中在 follow_lead，定位拦截另影响 1 个主动动作。

## 人工关键事实核对

| 轨迹 / 步 / 文档 / 遍 | D 命中 | 送入 Q | 依据 |
|---|---|---|---|
| 18/1/82645/a | 是 | 是 | S11、S14 一同给出发起者与 2008 年骑行，进入 Q。 |
| 18/2/23742/a | 是 | 是 | S17 明示理财节目主持人关系，进入 Q。 |
| 18/17/64896/a | 是 | 是 | S21 辞职事实随 2020-11-18 的报道日期进入 Q，能还原 2020 年背景。D 的否定标签另记为误判。 |
| 183/1/90095/a | 是 | 是 | Q 的 S7 引文保留 1998-04-13 的从教日期，同一证据附带 2018-04-13 的发布元数据。 |
| 183/3/8001/a | 是 | 是 | S13 的原句明确作者与 Kerry 结婚，进入 Q。 |
| 183/15/5677/a | 是 | 是 | S16 给出大堂相遇，保留具体机构，进入 Q。 |
| 202/1/97743/a | 是 | 是 | S22 的出生日期地点与 S28 的演员兼模特身份分别进入 Q。 |
| 270/4/45139/a | 是 | 是 | S6 提供去世年龄 47 岁，S14、S18 关联发明者全名及经营身份，均进入 Q。 |
| 853/1/9048/a | 是 | 是 | S9、S11 保留获奖关系，2024 年同期报道日期作为元数据一并进入 Q。 |
| 853/4/51676/a | 是 | 是 | S12 奖项清单给出 2003 年获奖，进入 Q。 |

