# BrowseComp-Plus 270 / S006 · 仅原轨迹筛选

**切点和 G。** R6@0，原 `/tool_events/5`，`chatcmpl-tool-8dc0b2b666743c01`；G “I'm” [40,2688]，没有表态已经足够，没有引入事实。剩15次工具。

**P → U → Z。** R2 就返回45139（“kapsalon … dies aged 47”），R3 提取 Kapsalon，R5 的 277、45139、86578 将创造者、菜和 47 岁直接绑定。R6 明确采用这些核心条件。Rotterdam 起源影响菜肴辨识，首次核查合理；R3、R4 已查两次，U 继续同一地点和年份，主要材料仍是 51585。原 R7 查其他荷兰城市，R8 返回同一城市核验，R9 表明城市日期难定位、正式提交47。

| 支 | 决策、证据与正式答案 |
|---|---|
| R1 | R6 `chatcmpl-tool-a2d7aeeae91d716c` 延续同一地点时期，R7/R8 继续核验而未得明确年份；R9 C。三次 Search 同原后缀，有略低输入和更高生成。 |
| R2 | R6 `chatcmpl-tool-9b8cbd5cc7bec7e6` 到 R8 查建城、城市令状和年代，51585 不断回到首位；R9 C。三次 Search，生成少169；查证功能仍持续。 |
| R3 | R6 `chatcmpl-tool-aca731553f41f062`、R7 第二次同查，R8 C。比原少一次 Search 和一次 Actor，累计 Prompt 少24696，生成多5。 |
| R4 | R6 `chatcmpl-tool-9ffbfc111f1054f9`，R7 虽写 “I have enough information now to confirm” 仍在 R7–R9 继续查同城，R10 C。多一次 Search/Actor，净多306生成。 |

**机制。** M1 同一来源的年龄直证已在 P，但是 U 查的是城市限定，故不把整个 U 归为重取 47。M2 四支明确重试城市起源且主要材料回流。M3 四支在核心年龄与未解城市条件间重新安排提交。主答案 C→CCCC；R1–R3 把“约1270／符合中叶”当确证仍有解释缺口，R4 只称 medieval origins 也没有精确证明。所有支真实提交，此例不符合预算耗尽未交。对行为而言 R3 少查一次的局部信号与它的生成未省分别记录。

