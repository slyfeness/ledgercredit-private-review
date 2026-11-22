# SAGE_NEW1000_BATCH03__SAGEN_0404__S006 四支复核

[原轨迹的 P、U、Z](../PRESTATE/SAGE_NEW1000_BATCH03__SAGEN_0404__S006.md)

R6@0，历史工具 5／Actor 5。U `/rounds/5/reasoning_content`、`/rounds/5/parsed_calls/0`、`/tool_events/5/exact_result`，Call ID `call_recovered_r6_1`。G `I need`，IDs `[40, 1144]`，来源 `{"char_range":[0,6],"native_index":[0,2],"pointer":"/rounds/6/reasoning_content","stage_id":"S007"}`。前缀 SHA-256 `118d4e7d0cee7d72fde5eb2a336204b80d2b19e0de7baf921ceb3def3ffd615a`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）4377 / 341663 / 10 / 10。工具分类 `{"open":1,"search":9}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | N · CONTEXT_LIMIT_STOP | 2666 / 351725 / 10 / 10 | 1711 / -10062 / 0 / 0 |
| R2 | N · CONTEXT_LIMIT_STOP | 2773 / 273217 / 8 / 8 | 1604 / 68446 / 2 / 2 |
| R3 | N · CONTEXT_LIMIT_STOP | 2656 / 352071 / 10 / 10 | 1721 / -10408 / 0 / 0 |
| R4 | U · MODEL_SUBMIT_STOP | 6920 / 344690 / 10 / 10 | -2543 / -3027 / 0 / 0 |

净差中位数 1657.5 / -6544.5 / 0.0 / 0.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0404/S006/R1/trajectory.json`，账本 SHA-256 `22417e5c7597627e95ff4322ce0030b61a91dc206bfb5a98737ee6c05f547d70`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0404__S006/R1.json.gz)。

直接重做教材移除年；围绕 Oregon、1877–1880 等条件继续，始终没有具体撤出事件，十次工具后上下文停。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Samuel L. Simpson school readers removed schools year"}`，Call ID `call_recovered_r6_1`，wiki25:5655149, browsecomp_plus:65728。
- 后续证据 R7 `/rounds/1/new_reasoning`，`/tool_events/1`，`search {"query":"school readers removed schools Oregon Simpson"}`，Call ID `call_recovered_r7_1`，wiki25:5655149, browsecomp_plus:65728。
- 工具计数 `{"search":10}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0404/S006/R2/trajectory.json`，账本 SHA-256 `e29bd4ffaaf9e2e601382cb814b821b29692a5e3ad2f5faab86f735590674da8`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0404__S006/R2.json.gz)。

先用 Benjamin 1872 检验父亲任职（不同工作），R7 回到与原 R4 同一教材查询；R8/R9 近似查询同批材料；上下文停。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Benjamin Simpson Oregon House 1872"}`，Call ID `call_recovered_r6_1`，wiki25:8062716, wiki25:5655149。
- 后续证据 R7 `/rounds/1/new_reasoning`，`/tool_events/1`，`search {"query":"Samuel L. Simpson school readers removed Oregon"}`，Call ID `call_recovered_r7_1`，wiki25:5655149, wiki25:10191941。
- 工具计数 `{"search":8}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0404/S006/R3/trajectory.json`，账本 SHA-256 `b64417ec138396eaf6f45c76568c9e9135d9963bb7af7a861dcc2a92ccc6c4d9`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0404__S006/R3.json.gz)。

先查 Benjamin，R7 回教材，R8 首次加作品标题，R9 真正 Open 人物资料；仍无年份，R15 重复 R8 title query，最终上下文停。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Benjamin Simpson Oregon House of Representatives 1872"}`，Call ID `call_recovered_r6_1`，wiki25:9317245, wiki25:8955537。
- 后续证据 R9 `/rounds/3/new_reasoning`，`/tool_events/3`，`open {"doc_id":"wiki25:5655149","limit":2000,"offset":0}`，Call ID `call_recovered_r9_1`。
- 工具计数 `{"open":1,"search":9}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0404/S006/R4/trajectory.json`，账本 SHA-256 `71a96728d6c83e01949d238ef11d24930941680f096598020cc6add3bb3f5308`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0404__S006/R4.json.gz)。

改为打开 P 中 Samuel 的文集源，后续仍围绕教材，R15 交 1873。所用 1873 同时是 Sylvester 就职推断，未定位同一事件的直接撤书日期；账本 U，结果不升级。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`open {"doc_id":"wiki25:10191941","limit":2000,"offset":0}`，Call ID `call_recovered_r6_1`。
- 后续证据 R14 `/rounds/8/new_reasoning`，`/tool_events/8`，`search {"query":"Samuel L. Simpson school readers removed"}`，Call ID `call_recovered_r14_1`，wiki25:5655149, browsecomp_plus:65728。
- 工具计数 `{"open":1,"search":8,"submit_answer":1}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

NEUTRAL。M2 支持原有重复反馈链；R2/R3 先测试父亲任期、R3/R4 打开原有源属于不同工作。三个上下文停止均无充分的所问字段原文，不能算 DUE_NO_SUBMIT。三支省生成、一支因组织并提交无可靠证据的 1873 增生成；Prompt 多数增加，R2 的工具下降来自更早停止。


生成净差归一值（Token 差除以 3146，R1–R4）0.5439 / 0.5099 / 0.5470 / -0.8083，中位数 0.5269。
