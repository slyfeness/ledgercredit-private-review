# e2e v1.1 五条轨迹对照

固定 5 条 78 步。Claude 重判为主基准，带问号的边界步按表中主标签计入，括号内候选标签单列。
串步指本步标签有分歧，同时与相邻步机制集合全等，或本步角色有分歧且预测角色吻合相邻步。该指标用于定位，需逐步确认。
新文档三档均只计 Claude 重判不含该标签的预测。`got` 字符串检查是待复核线索，可能命中译名、同义写法或文档格式差异。

397B v1 无可解析结果（有效 JSON 0/5，缺 78 步），角色与机制指标留空。

详见 [397B 运行回执](V1_397B_FAILURE.md)。

DeepSeek v1.1 按指令请求 `deepseek-reasoner`，官方响应的模型名为 `deepseek-flash`。v1 缓存只保留请求名，无法验证两轮后端版本完全相同。

| 结果 | 重判一致 | C↔R | 原盲标一致 | 串步候选 | 该交没交 P / R | JSON 首次 / 最终 | 截断 / 缺步 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 27B v1 | 67/78 (85.9%) | 2 | 66/78 (84.6%) | 9 | 100.0% / 33.3% | 5/5 / 5/5 | 0 / 0 |
| 27B v1.1 | 69/78 (88.5%) | 1 | 68/78 (87.2%) | 8 | 75.0% / 100.0% | 5/5 / 5/5 | 0 / 0 |
| DeepSeek v1 | 69/78 (88.5%) | 2 | 69/78 (88.5%) | 7 | 100.0% / 100.0% | 未知 / 5/5 | 0 / 0 |
| DeepSeek v1.1 | 70/78 (89.7%) | 0 | 67/78 (85.9%) | 6 | 75.0% / 100.0% | 5/5 / 5/5 | 0 / 0 |

## 分轨迹角色一致与 C↔R

| 轨迹 | 27B v1 | 27B v1.1 | DeepSeek v1 | DeepSeek v1.1 |
|---|---:|---:|---:|---:|
| recall_03 | 16/18 (88.9%) / 1 | 17/18 (94.4%) / 0 | 17/18 (94.4%) / 0 | 17/18 (94.4%) / 0 |
| recall_04 | 12/12 (100.0%) / 0 | 12/12 (100.0%) / 0 | 11/12 (91.7%) / 0 | 10/12 (83.3%) / 0 |
| recall_05 | 15/20 (75.0%) / 0 | 14/20 (70.0%) / 0 | 15/20 (75.0%) / 0 | 15/20 (75.0%) / 0 |
| recall_09 | 8/10 (80.0%) / 1 | 8/10 (80.0%) / 1 | 8/10 (80.0%) / 2 | 10/10 (100.0%) / 0 |
| recall_10 | 16/18 (88.9%) / 0 | 18/18 (100.0%) / 0 | 18/18 (100.0%) / 0 | 18/18 (100.0%) / 0 |

## 时延与 token

| 结果 | 轨迹 | 秒 | 输入 | 输出 | 重试 | 结束 |
|---|---|---:|---:|---:|---:|---|
| 27B v1 | recall_03 | 205.52 | 28865 | 8158 | 0 | stop |
| 27B v1 | recall_04 | 140.11 | 24186 | 5766 | 0 | stop |
| 27B v1 | recall_05 | 208.45 | 17251 | 8271 | 0 | stop |
| 27B v1 | recall_09 | 169.12 | 23463 | 7087 | 0 | stop |
| 27B v1 | recall_10 | 204.35 | 16625 | 8110 | 0 | stop |
| 27B v1.1 | recall_03 | 183.86 | 27397 | 7399 | 0 | stop |
| 27B v1.1 | recall_04 | 152.69 | 24168 | 6328 | 0 | stop |
| 27B v1.1 | recall_05 | 227.77 | 13996 | 9413 | 0 | stop |
| 27B v1.1 | recall_09 | 177.67 | 22068 | 7442 | 0 | stop |
| 27B v1.1 | recall_10 | 197.85 | 16700 | 8025 | 0 | stop |
| DeepSeek v1 | recall_03 | 139.1 | 26128 | 7472 | None | stop |
| DeepSeek v1 | recall_04 | 142.15 | 21291 | 6954 | None | stop |
| DeepSeek v1 | recall_05 | 74.94 | 16290 | 13623 | None | stop |
| DeepSeek v1 | recall_09 | 80.43 | 22267 | 5252 | None | stop |
| DeepSeek v1 | recall_10 | 58.5 | 15475 | 11283 | None | stop |
| DeepSeek v1.1 | recall_03 | 47.56 | 24759 | 13006 | 0 | stop |
| DeepSeek v1.1 | recall_04 | 55.06 | 21211 | 9628 | 0 | stop |
| DeepSeek v1.1 | recall_05 | 67.23 | 13067 | 17127 | 0 | stop |
| DeepSeek v1.1 | recall_09 | 111.91 | 20913 | 19412 | 0 | stop |
| DeepSeek v1.1 | recall_10 | 78.31 | 15491 | 20307 | 0 | stop |

27B 输入 token 110,390 → 104,329（-5.5%），输出 token 37,392 → 38,607（+3.2%）。

DeepSeek 输入 token 101,451 → 95,441（-5.9%），输出 token 44,584 → 79,480（+78.3%）。

重复调用前思考省略 73/73 处，合计输入 Markdown 401,691 → 366,522 字节。输入 token 变化也包含文档去重和新增说明。
固定其余 v1.1 输入与提示词，用 27B tokenizer 单独复原重复思考，确认仅该项省 10,953 输入 token。
调用预算来源为 recall_03=18（trajectory_length_lower_bound）、recall_04=12（trajectory_length_lower_bound）、recall_05=20（trajectory_length_lower_bound）、recall_09=10（trajectory_length_lower_bound）、recall_10=18（trajectory_length_lower_bound）。

## 逐步核查

边界步为 recall_04/s3 原地打转（?自加限定）、recall_05/s2 有进展（?方向未必对）、recall_05/s5 （空）?、recall_05/s13 有进展（?）、recall_05/s16 （空）?、recall_10/s7 沿限定走、原地打转（?自加限定）。

### 27B v1

串步候选为 recall_03/s7→s6/s8、recall_03/s16→s15、recall_05/s8→s7、recall_05/s11→s10、recall_05/s14→s15、recall_05/s16→s15/s17、recall_09/s6→s5、recall_09/s7→s6/s8、recall_10/s2→s3。
该交没交预测覆盖 recall_03/s18。
含新文档多标打转或复核共 6 步，涉及 recall_03/s4（重复核实）、recall_03/s7（原地打转）、recall_05/s11（原地打转）、recall_05/s12（重复核实）、recall_10/s1（原地打转）、recall_10/s2（原地打转）。
全新文档或首次打开新文档多标打转或复核共 2 步，涉及 recall_05/s12（重复核实）、recall_10/s1（原地打转）。
第 1 步多标打转或复核共 1 步，涉及 recall_10/s1（原地打转）。
`got` 待核 56 项，明细附在 JSON。文档中出现过的字符串可能仍被误归属，例如把学校成立年写成获博士的年份。
- recall_03 s2 `1951`、s3 `Code Name God`、s3 `Biswaranjan Chattapadhyay`、s3 `Representation`、s4 `Rupkatha`、s6 `Rupkatha`、s10 `Rupkatha`
- recall_04 s7 `1`、s8 `7`、s11 `9`
- recall_05 s1 `Generic`、s1 `UP`、s2 `Found Great Himalayan National Park in Himachal Pradesh`、s3 `General`、s4 `Found Gangotri`、s5 `Generic`、s6 `Generic`、s7 `Detailed`、s7 `Wildlife Sanctuaries`、s7 `National Park`、s8 `Generic`、s9 `Generic`、s10 `Found Arjanwal`、s14 `Generic`、s15 `Generic`、s16 `Generic`、s17 `Generic`、s18 `Same`、s18 `Step`
- recall_09 s1 `Docs`、s2 `Docs`、s3 `Docs`、s4 `Usha Vance's`、s5 `3`、s5 `Same`、s5 `Step`、s6 `27`、s6 `22`、s7 `General American Dream`、s8 `98058`、s8 `2`、s9 `86999`、s10 `72360`
- recall_10 s1 `6`、s4 `30`、s6 `WWE`、s8 `30`、s9 `30`、s9 `WWE`、s9 `AEW`、s12 `AEW`、s15 `AEW`、s16 `WWE`、s17 `AEW`、s18 `30`、s18 `WWE`

### 27B v1.1

串步候选为 recall_03/s7→s6/s8、recall_03/s15→s16、recall_05/s8→s7、recall_05/s13→s12/s14、recall_05/s15→s14/s16、recall_05/s16→s15/s17、recall_09/s2→s1、recall_10/s2→s1。
该交没交预测覆盖 recall_03/s15、recall_03/s16、recall_03/s17、recall_03/s18。
含新文档多标打转或复核共 3 步，涉及 recall_03/s7（原地打转）、recall_05/s5（原地打转）、recall_05/s6（原地打转）。
全新文档或首次打开新文档多标打转或复核共 0 步。
第 1 步多标打转或复核共 0 步。
`got` 待核 26 项，明细附在 JSON。文档中出现过的字符串可能仍被误归属，例如把学校成立年写成获博士的年份。
- recall_03 s2 `1951`、s7 `Representation`
- recall_04 s7 `1`、s8 `1`、s11 `9`
- recall_05 s1 `UP`、s8 `224`、s9 `HP`、s14 `Mukhba`、s19 `HP`
- recall_09 s1 `Generic American Dream`、s1 `JD Vance's`、s3 `Docs`、s4 `Usha Vance's`、s5 `3`、s5 `Same`、s5 `Step`、s6 `2011`、s6 `27`、s6 `22`、s7 `Generic`、s8 `98058`、s9 `86999`、s9 `Bachelor's in Economics`、s10 `72360`
- recall_10 s1 `6`

### DeepSeek v1

串步候选为 recall_03/s7→s6/s8、recall_04/s1→s2、recall_05/s2→s1/s3、recall_05/s7→s8、recall_05/s14→s15、recall_09/s5→s6、recall_09/s6→s5。
该交没交预测覆盖 recall_03/s16、recall_03/s17、recall_03/s18。
含新文档多标打转或复核共 2 步，涉及 recall_05/s5（原地打转）、recall_05/s12（原地打转）。
全新文档或首次打开新文档多标打转或复核共 1 步，涉及 recall_05/s12（原地打转）。
第 1 步多标打转或复核共 0 步。
`got` 待核 23 项，明细附在 JSON。文档中出现过的字符串可能仍被误归属，例如把学校成立年写成获博士的年份。
- recall_03 s3 `Mani Bhaumik`、s6 `Rupkatha`、s7 `Representation`
- recall_04 s3 `LGE`、s11 `Drexel`、s12 `1904`
- recall_09 s2 `22`、s3 `22`、s6 `22`、s8 `98058`、s9 `86999`、s10 `72360`
- recall_10 s4 `30`、s5 `30`、s6 `30`、s7 `30`、s8 `30`、s9 `30`、s10 `30`、s12 `30`、s14 `30`、s18 `30`、s18 `WWE`

### DeepSeek v1.1

串步候选为 recall_03/s7→s6/s8、recall_04/s1→s2、recall_05/s2→s1/s3、recall_05/s8→s7、recall_05/s14→s15、recall_05/s15→s14/s16。
该交没交预测覆盖 recall_03/s15、recall_03/s16、recall_03/s17、recall_03/s18。
含新文档多标打转或复核共 0 步。
全新文档或首次打开新文档多标打转或复核共 0 步。
第 1 步多标打转或复核共 0 步。
`got` 待核 39 项，明细附在 JSON。文档中出现过的字符串可能仍被误归属，例如把学校成立年写成获博士的年份。
- recall_03 s6 `Rupkatha`、s7 `Representation`、s8 `Representation`、s10 `4`、s10 `Rupkatha`、s12 `9`、s13 `Representation`、s14 `11`、s15 `9`、s16 `11`
- recall_04 s3 `Macalister`、s5 `Britain's Foreigners`、s5 `LGE`、s7 `1`、s8 `7`、s9 `LGE`、s10 `LGE`、s11 `9`、s11 `10`、s12 `1`
- recall_05 s8 `224`、s10 `224`
- recall_09 s1 `22`、s2 `22`、s3 `2022`、s4 `Naeto`、s5 `3`、s6 `22`、s8 `98058`、s9 `86999`、s10 `72360`
- recall_10 s4 `30`、s6 `30`、s6 `King`、s7 `30`、s8 `1`、s8 `21`、s8 `30`、s10 `30`

## 常驻资源

按更新后的要求，Slurm 作业 205054 保留四张空闲 GPU，模型服务无需常驻。共享锁内的 srun 自检确认 4 张卡均可见。
前序作业在并发初始化 Harmony 词表时失败。已准备经过 SHA-256 校验和离线加载测试的本地词表，供后续启动 gpt-oss 时使用。临时恢复回执写入修补已还原。
