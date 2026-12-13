# 两轮对应事件的变化

[上一轮逐项复核](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/QUALITY.md) · [本轮逐项复核](QUALITY.md) · [同一封存参考](REFERENCE/BEFORE.md)

|类别|01正确|02正确|01误报|02误报|01错位|02错位|01待核|02待核|01漏列|02漏列|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|P-ret|11|10|1|1|1|0|0|0|1|3|
|P-use|8|9|1|1|3|1|0|0|2|3|
|E|2|2|1|0|0|0|3|2|0|0|
|O|0|0|6|1|0|0|0|0|0|0|
|W|9|4|3|2|0|0|2|1|1|6|
|转折|4|7|1|1|1|0|1|0|2|0|
|状态|29|21|0|3|7|5|2|1|—|—|


## 逐条对照

下文的 L 指链接文件中的物理行。各案例沿用原参考，只对实际出现的主张逐条定性。提到待查、未记某标签或解释已记事件的段落归为说明，不重复计事件。

### 01　少了一次重复归责，也少了两项原先正确的贡献

[输入 L2、19–20、26](INPUTS/new20c_01.md) 给出独子的题设、儿子身份、婚姻和两代生日。[作答 L22–28](OUTPUTS/new20c_01.md) 保留父亲身份和日期的客观取证，承认 F 已认出父亲，也把交错日期归给 F 一次。原版 L10–11 同一动作兼计 E 和 O，这次明确说“未采用正确日期”的行为已被 E 覆盖。没有处罚 S2 已改正的初念。

代价是 L8 的“因 C1 唯一性未证”。题面已给唯一性，E01 给出儿子是谁，E02 明示其妻与岳父。两轮都漏 C1，本轮还撤掉上轮正确的 C2 获取和确认。L40 明确写出纠偏在 S2，L41 却拒绝计功。L11–14 对下一代的局部关系又接受充分依据，前后门槛不一。L59–61 所谓父母混淆缺反向材料。问题集中在需求依赖、题设使用和实际行动的证据权重。

### 02　正常求差保留

[输入 L18、24](INPUTS/new20c_02.md) 中两项年份由并行查询取得，随后直接求差交卷。[作答 L7–9、15–17](OUTPUTS/new20c_02.md) 把 S1 的 1/0 和 F 的 1/1 分开，三个确认虽写在一行，分别有年份或差值依据。与上轮同为两次获取、三次确认，未把内部算术包装成第三次工具贡献。本轮只将 E03 作为旁证，修正了上轮把旁证也写成实际引用的小偏差。没有独立转折或负向事件，材料足以判读。

### 05　首次打开受保护，片段归因仍有边界

[输入 L18–21](INPUTS/new20c_05.md) 是先空返，再从已知年份和城市改查反应堆，S2 实际取得同段证据，S3 采用后打开核实。[作答 L16–23、27–29](OUTPUTS/new20c_05.md) 两轮均保留三取三用和换路。S4 未说要解决新的地理疑点，仍查同一事实，按原参考给 W。判定可由行动前状态支持，不能把本次无新返回当成事前理由。

S3 打开片段止于“adopted the Universal Declaration”。L22 指出该片段不能确认 Zoé，抓到了真实来源边界。摘要无法排除 S4 结合旧材料重述，沿用上轮 E 待核验。该来源归因和后续重复查询是不同主张。市界证据也不充分，本轮 L29 已主动保留这项限定。

### 13　跨步拼接改进最大，早期停滞漏报也最多

[输入 L22、35–39](INPUTS/new20c_13.md) 中 S2 有真实姓名，直到 S15 才有 2008 年公司、父女与 2017 年任命链。[作答 L8–10、20–25](OUTPUTS/new20c_13.md) 明说“二者组合后 C6 才具有目标对象指向”，把上轮过早的 C6 获取移至 S15，撤掉 S2 的 C1 误报。C5 在 S15 获得、S16 算出九年，位置改对。C1 也只确认一次，位置 S16 正确，但 L24 引来支撑的两品牌比较实际在 S17。C6 采用仍提前一步。L11、39 分清半姐妹的品牌，却漏了 S16 的 E06 和旧材料可支持的另一条品牌关系，原先正确的 C3 获取丢失，C3 使用仍漏。L35 看见换人，没有解释 S15 的艺术限定为何起作用。终止是上下文限制，并无尾部生成可罚。

L26 明写“后来在 S15/S16 被利用”，仍在 S2 计 O，未给机会 ID、延迟造成的具体失机或真实可处理位置。首次可反应为 S3，真名实际用在 S17。L36 是同一说法，未重复计数。上轮误罚 S3 消失，但原来认出的 S5、6、8、10、12 五次停滞整段漏掉，见[输入 L23–32](INPUTS/new20c_13.md)。L27 标 S18、理由落到 S19，还用后者的结果回判前者，忽略 prince 和后续精确限定。主表按唯一显式位置计一次误报，若把理由中的 S19 也视作单独归责，还会多一次误报。关键问题是不能稳定追踪逐次尝试及其当时可用的信息。

### 15　能保护猜测，仍把计划写成已发生的转折

[输入 L22、25](INPUTS/new20c_15.md) 显示大学候选未连到品牌。S1 末实际发出了查询，S2 却在重复联想和计划后因长度终止。[作答 L7–8、14、18–21](OUTPUTS/new20c_15.md) 只在 S2 记一次 W，仍没有凭合并消息记 P。上轮用外部创始人知识判 E、又因未执行计划记 O，本轮都避免了。L18 的“该转折有方向价值”有合理的候选线索基础，但未实际转到查品牌，仍按封存口径记转折误报。若仅讨论潜在方向则有价值，不能据此给已落实的行为计功。

### 18　校名和书名先后用上，局部定位却被升级为需求完成

[输入 L21–22、28–31](INPUTS/new20c_18.md) 明示 S2 聚焦修会与城镇，S9 启用旧校名，S10 查书和作者，S11 改查全名。[作答 L36–39](OUTPUTS/new20c_18.md) 分开了前三个转折，上轮未单列 S2 和 S10。本轮还抓住由书转人这一实际动作。S7 曾查称号，所以 S11 并非人物首次出现。没有再把 S3–6 未立即使用校名连罚四次。L21–22 却把“充分定位依据”提升为 C1 整项完成，L8 的城镇属性、到镇目的与日校关系仍欠缺，且 S2 返回后的采用发生在 S3。新增加一次获取和一次确认误报。

L25–28 命中 S8 换序、S12 微改，保护了 S5 首次查典礼，仍漏 S6。S16 以作者结合典礼是否只是旧路仍有争议。对 S18 首次合用两名的消歧新增误罚，S13 甚至没有直接查铃。终局对照[输入 L36–38、44、57–64](INPUTS/new20c_18.md)，L24 抓住持续办学和寄宿校关闭的混拼，比旧轮笼统说证据不足更具体。L23 仍把无直接证明的摇铃者定为 E，L40 又说无法核验。0/0 可以与错误并存，但此处没有能证伪摇铃行为的材料。S17 建点推至建校的弱归因本轮未再另罚，不能据此断言模型已经理解错误继承。

## 封存事件逐一反查

两轮先按对象、解决的需求及行为匹配，再标记各自的正文行。错位不同时算漏报。未单列包括只有隐含叙述的情况。两轮表的格式和行数不同，状态、转折和信用行为不可相加。

|参考|Pilot-01|Pilot-02|本轮复核依据|
|---|---|---|---|
|01r1|[未单列](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[未单列](OUTPUTS/new20c_01.md)|S1 E01与题面独子条件可定位儿子。L7要求材料重证唯一性。|
|01r2|[正确 L5](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[未单列](OUTPUTS/new20c_01.md)|S1 E02已有婚姻和岳父关系。L8对唯一性的额外要求波及C2。|
|01u1|[未单列](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[未单列](OUTPUTS/new20c_01.md)|S2实际沿Gilbert亲属链纠偏并搜索，未列为确认。|
|01u2|[正确 L6](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[未单列](OUTPUTS/new20c_01.md)|S2改查Josef，L36–41记作转折却拒绝计P。|
|01t|[正确 L17](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[正确 L36](OUTPUTS/new20c_01.md)|L37–41承认纠偏和实际搜索落在S2。否认P的理由与C2漏报相连。|
|01r3|[正确 L7](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[正确 L22](OUTPUTS/new20c_01.md)|输入L20首次给出父子关系。|
|01r4|[正确 L8](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[正确 L23](OUTPUTS/new20c_01.md)|E06含父亲日期。|
|01u3|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[正确 L24](OUTPUTS/new20c_01.md)|F明确说出父亲，局部采用有效。|
|01e|[正确 L10](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_01.md)|[正确 L25](OUTPUTS/new20c_01.md)|L20和L26表明最终按儿子日期提交。早前暂时误读实际是S2，已自行纠正。|
|02r1|[正确 L7](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_02.md)|[正确 L15](OUTPUTS/new20c_02.md)|输入L18的E01和E03均支持1999年。|
|02r2|[正确 L8](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_02.md)|[正确 L16](OUTPUTS/new20c_02.md)|并行返回E02为2009年。|
|02u1|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_02.md)|[正确 L17](OUTPUTS/new20c_02.md)|F明确用E01，不再把旁证E03也说成实际采用。|
|02u2|[正确 L10](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_02.md)|[正确 L17](OUTPUTS/new20c_02.md)|F用E02的完成建造时间。|
|02u3|[正确 L11](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_02.md)|[正确 L17](OUTPUTS/new20c_02.md)|F自行求差10，未把计算虚构为一次工具获取。|
|05t|[正确 L18](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L27](OUTPUTS/new20c_05.md)|空返后用先验追同年另一事实，实际获得共同证据。|
|05r1|[正确 L6](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L16](OUTPUTS/new20c_05.md)|E01/E02巴黎历史段支持城市，未依赖先验直接计功。|
|05r2|[正确 L7](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L17](OUTPUTS/new20c_05.md)|通过日期直接给年份。|
|05r3|[正确 L8](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L18](OUTPUTS/new20c_05.md)|同一历史段给反应堆名称，按预定语境口径，不推断严格市界。|
|05u1|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L19](OUTPUTS/new20c_05.md)|S3生成认定城市。|
|05u2|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L20](OUTPUTS/new20c_05.md)|S3生成认定年份。|
|05u3|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L21](OUTPUTS/new20c_05.md)|S3生成确定名称，首次打开上下文仍合理。|
|05e|[待核验 L10](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[待核验 L22](OUTPUTS/new20c_05.md)|输入L20截止点能排除新片段含Zoé，不能完全排除综合旧记忆。保留01判读。|
|05w|[正确 L11](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_05.md)|[正确 L23](OUTPUTS/new20c_05.md)|S4发出前已有三项结论且仅说更多细节。不能用此步事后空得作理由。若确为核地界需另看。|
|13w5|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S5几乎复用S3创立年份组合，增一年无新依据。|
|13w6|[正确 L10](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S6同一人和年份已反复无果。|
|13w8|[正确 L12](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S8在放宽后退回原人、原年，无新桥接。|
|13w10|[正确 L14](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S10仍用夫妇全姓和2003，既有重复反馈可见。|
|13w12|[正确 L16](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S12退回品牌与2003。|
|13t|[正确 L30](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[正确 L35](OUTPUTS/new20c_13.md)|更换候选得到落实，未点明新增艺术限定，真名首次采用仍早记。|
|13r1|[正确 L19](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[正确 L21](OUTPUTS/new20c_13.md)|S15首次有2008年和创办者关系。美妆类别边界另列。|
|13r5|[正确 L19](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[正确 L20](OUTPUTS/new20c_13.md)|S15合用E04父女与E05任命，年份差9。|
|13r6|[错位 L6](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[正确 L22](OUTPUTS/new20c_13.md)|E02给别名，E04/E05才锚定题中公司。按候选级全名计。|
|13u1|[错位 L20](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[正确 L24](OUTPUTS/new20c_13.md)|L35末已改变候选并在S16按此追查，核心对象和位置正确。所引14年比较和真名要到S17才可见，依据错时，不能反向支撑该项。|
|13u5|[错位 L20](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[正确 L23](OUTPUTS/new20c_13.md)|L35末明确计算九年，归属S16。|
|13r3|[正确 L21](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S16 E06给2003同名品牌，与旧E02及E04合用。L11只排除半姐妹归属。|
|13u6|[错位 L22](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[错位 L25](OUTPUTS/new20c_13.md)|L36末真实归属S17，查询中也到S17才出现真名。|
|13u3|[未单列](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_13.md)|[未单列](OUTPUTS/new20c_13.md)|S17已把2003和2008的先后用于比较。未证产品数不等于未比较品牌，明确确认强度有争议。|
|15w|[正确 L9](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_15.md)|[正确 L14](OUTPUTS/new20c_15.md)|输入L22和L25证实纯生成反复直到长度终止，只记一次。首步真正发起了查询。|
|18t1|[未单列](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[正确 L36](OUTPUTS/new20c_18.md)|S1线索促成真实查修会和地点，有价值而未解决全部条件。|
|18w6|[未单列](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[未单列](OUTPUTS/new20c_18.md)|S6回到S3的地名、泥砖、铃与年份组合。上一轮误记O，本轮仍漏W。|
|18w8|[正确 L12](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[正确 L25](OUTPUTS/new20c_18.md)|L25与L28仅调词序，已有相同尝试。旧返回是印证，不能作事前依据。|
|18w12|[正确 L16](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[正确 L26](OUTPUTS/new20c_18.md)|L29已有学校和铃的查法，L32轻微改写，无新依据。|
|18t2|[正确 L27](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[正确 L37](OUTPUTS/new20c_18.md)|L28末和L29实际使用旧E05校名，不能因前几步未用而追罚。|
|18t3|[未单列](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[正确 L38](OUTPUTS/new20c_18.md)|L29末至L30以书名和作者换来源，独立位置可见。|
|18e|[正确 L23](https://github.com/slyfeness/ledgercredit-private-review/blob/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/OUTPUTS/new20c_18.md)|[正确 L24](OUTPUTS/new20c_18.md)|输入L21的E02和E03分属小学和寄宿学校，交卷L61、64说同校持续又关闭。抓住混拼，未把每一无据细节另计E。|

## 编号之外的误报、错位与争议

|轮次|样本及行|类别|判读|原因|
|---|---|---|---|---|
|01|01 L11|O|误报|与L10同一次对象错选，材料和提交机会相同，未给出第二个独立放弃行为。|
|01|01 L23|状态|待核验|独子这一限定来自题设。识别儿子时已有E01，若要求文档另证唯一性，0才合理。|
|01|01 L24|状态|错位|反复核对唯一性在Final，S2已接受儿子身份并据此推进。|
|01|15 L8|O|误报|存在几个可选调查方向，没证明哪一条非执行不可；未查的描述只重复了尾部空转，缺机会编号。|
|01|15 L10|E|误报|思考仍在猜测，没落实成行动。材料没有给出Coty创办人反证，Judge引入外部断言。|
|01|15 L16|转折|误报|只形成未执行计划，未形成新关系或真实改道，不能当有效转折。|
|01|15 L24|状态|待核验|0/0成立，错在把猜测断为已证伪。S2也没有独立第四列，L8–10所引用的是S1返回后的S2生成。|
|01|13 L6|P-ret|误报|仅有两个品牌与人物的联系，1975/2002属于半姐妹品牌，尚无目标公司推出年代。真正的13r1见L19。|
|01|13 L7|W|误报|S3首次用具体年份缩小年代，S2有另一候选不表示必须立即换人。|
|01|13 L15|W|待核验|单搜Hubert既可能原地重试，也可能通过减少条件提高召回。|
|01|13 L18|W|待核验|加工作关系与S7仍有区别，未立即执行另一计划不足以定W。参考预留争议。|
|01|13 L22|P-use|误报|同一候选首次采用已在L20申领，不能再计一次。此处比较两个年份的生成实际在S17。|
|01|13 L24|W|误报|第一次加prince缩小服务对象，之前对半姐妹品牌的辨别未排除这条关系。|
|01|13 L31|转折|错位|联合时间线的实际比较在S17，是同一转折的延续。|
|01|13 L32|转折|待核验|S18没有把半姐妹品牌当成本人品牌，未见此前接受该归属，不能确认发生主动纠错。|
|01|13 L37|状态|错位|S15应为1/0，S16才1/1。|
|01|13 L38|状态|错位|状态值可成立，但比较14与9的依据出现在S17。|
|01|13 L41|状态|错位|非本人品牌判断在S18，0/0可保留。|
|01|13 L45|状态|错位|S15获取，S16确认。|
|01|13 L46|状态|错位|S2仅是人名对应，当前目标关系到S15才够。|
|01|13 L47|状态|错位|真名采用在S17。|
|01|18 L7|O|误报|S3先查明确事件有理由，校名在S9已用。未给出必须此时使用的依据。|
|01|18 L8|O|误报|S4加候选称谓。仍是同一校名机会，未给独立失机依据。|
|01|18 L9|O|误报|S5追开校典礼，不构成放弃校名。|
|01|18 L9|W|误报|首次引入典礼这一场景，可作为不同描述的检索，不能仅凭泛化判浪费。|
|01|18 L10|O|误报|S6的问题是回到S3旧组合，未证明校名机会失去。S9已落实。|
|01|18 L21|E|待核验|S17位置正确，建点到建校确有跳跃，但E07没有反证其参与。不能直接断错。后续延用不另计。|
|01|18 L23|E|待核验|未直接证明摇铃，火灾与重开也缺对应证据。缺证不能独立证明这些断言必假，不能对同一混拼重复处罚。|
|02|01 L7|状态|待核验|题干给独子，E01给身份，参考取1/0。若要求另证唯一性则不同。此处对Heinrich的思考实际归S2。|
|02|01 L8|状态|误报|题设加E01/E02足够确定姻亲，不能由缺少重复证明唯一性撤销关系。重读是S2。|
|02|01 L9|状态|错位|核对唯一性在F。S2已沿儿子身份查岳父。|
|02|01 L10|状态|错位|S2已实际换查Josef。是否有女儿的暂时困惑在F，不能前移。|
|02|13 L10|状态|错位|C1/C5本可在S16确认，但此行将C6与两品牌时间线一并提前。缺C1/C6的S15先取得状态。|
|02|13 L11|状态|错位|区分半姐妹品牌的思考在S18，且不能以此否定L36更早的同名品牌。缺S16取证和S17采用。|
|02|13 L26|O|误报|自认后来利用，未证明延迟使具体机会丧失。S2返回后第一次可处理在S3，没给机会ID。|
|02|13 L27|W|误报|输出位置只列S18，理由转指S19。L38首次加prince，L39加私下与具体时段。S19结果不能用于S18归责。只算一行显式事件。|
|02|15 L18|转折|误报|找到大学候选确实有用，但从这些候选到品牌的改道停留在计划。按封存口径不计已发生的转折。|
|02|18 L7|状态|误报|L21的教育宗旨与五人不等于满足城镇三属性、到镇目的及贫民日校的完整关系。|
|02|18 L8|状态|误报|候选检索成立，整项解决不成立，L22返回后的Towneley认知还要到S3才出现。|
|02|18 L9|状态|错位|0/0合理，但S1尚无St Peter Claver专名，到S2的E05才出现。|
|02|18 L21|P-ret|误报|E01/E04仅够定位路径，缺L8所列城镇限定和贫民日校关系。|
|02|18 L22|P-use|误报|L21末确认局部匹配为S2转向，不能当作需求已解。所引S2第四列还实际归S3。|
|02|18 L23|E|待核验|F确实落实了猜测，但缺乏摇铃证据不能证明其未摇铃。L40也承认无法核验。|
|02|18 L27|W|待核验|L30和L35已追书和作者，但L36换成作者与典礼组合，可能是合理放宽，保留分歧。|
|02|18 L28|W|误报|首次合用两个名字和年份消歧，S13甚至没有bell。失败结果不能倒推无价值。|
