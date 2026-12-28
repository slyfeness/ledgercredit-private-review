# 数据字典与可复核范围

三个包按同一个根目录展开。表头使用英文，空单元格表示不适用、不可得或无法判定，不能默认成零。涉及匿名键的表可直接连接。指标名在不同表内可能重用，例如结局 N 是未提交，恢复码 N 是未观察到重做。

## 01 至 09 及辅助输入

| 文件 | 一行代表什么 | 主要来源 |
|---|---|---|
| 01_stage_master | 代际内唯一历史深度卡 | 两代最终索引与第二批终审，EXISTING_STRUCTURED |
| 02_evidence_state | 一个可识别的局部关系需求 | 原计时字段及局部 NEW_REVIEW，按 sample 分列 |
| 03_search_action | 一个实际取证切点 | 前态冻结，origin 表示主判据 |
| 04_rollout_outcome | 一次原后缀 O、删除支 Z 或保留支 K | 最终状态与成本账本，恢复另有 recovery_origin |
| 05_error_source | 一处原阶段内的判断 | kind 与位置来自终审，依赖与纠正为本次核读 |
| 06_error_action_edges | 来源与一项取证调用的位置组合 | 时间顺序及成本来自工具和生成账本，强度及作用为复读 |
| 07_review_queue | 最初待补字段的轨迹 | 去重后的一次局部阅读任务。详表、文本与绝对定位只在受限区 |
| 08_review_progress | 一次主字段使用或补充 | 字段、来源、范围、未定标记，单位之间不可相加成样本量 |
| 09_missingness | 表和字段 | 原始空白数、非空数，原因按本页对应表名查。显式 U、SU、unknown 要另计 |
| search_eligibility | 全部搜索任务阶段 | 冻结工具定位、是否纳入前态分析 |
| evidence_detail | 旧时钟需求 | 等待期 Search、直接错误标记、删失字段与恢复账本原值 |
| historical_natural | 既有同切点自然行为对比 | 原表各状态和视图，右组减左组，不同视图有重复 |
| first_window | 真实首个决定窗口 | flag 为早期采用 1、未采用 0 或 ?。不确定不硬分组 |
| interventions | 已构建的判断级候选 | 来源池、字符起点、判断宽度、边界关系、静态输入与运行数量 |
| recheck、recheck_ext | 同一模型二次核读 | y1、y2 分别是先后两次编码，agree 为一致，sub 为局部序号 |

### 连接、题键与范围

gen 为 I 或 II。ds 表示库。q 按库内主问题，SciCode 先取主问题。traj 保留代际和原运行。sid 还区分阶段和旧实验条件，不能跨代用相似编号替代。did 是需求，jid 是判断位置，root 合并同源重述，eid 是调用，rid 是生成轮。ref、anchor、evidence 是不可公开回溯的匿名证据键。散列由带未发布密钥的单向映射生成，内部保留原指针。时间、状态和计数为研究需要保留。原文阅读无法仅从这份公开表独立重建。

01 中 original 是原结局，C 正确，W 有答但错，N 无正式答案。submitted 是按历史交卷口径派生的标志。保留得分口径，不由本轮证据质量改分。历史 group 和 legacy 是回溯分组，不作前态输入。align 的 map、audit 为严格映射，both 为双端复位，window 仅扩窗，none 无复核。control 表示存在历史保留对照。review 的 Q 是探索、T 有据提取采用或作答、R 沿用或修正、P 操作、O 遗漏、M 待辨、E 明确误读、H 未经核实的前提。不同代码不是互斥的心理状态，只是历史主码。

### 证据与时间

02 的 legacy 是旧需求时钟，added 来自状态已获但时钟不足的补读候选。新增 key 绑定具体切点。core、aux 和 local 分别为核心、外围、尚不能确定层次的局部关系。计时来源见 origin，旧行角色、等待期相关与其他目标分解、正向行动提示来自本轮按旧说明补读，属于 EXISTING_TEXT，不能当作原始结构字段。新增行的 clue 仅取可核的关系窗口，未必是最早弱线索。ret 充分进入可见，opp 可响应，use 实际采用。lag 为 use−opp，空白不填零。delay 的 now、one、two3、fourplus、unused、unknown、absent 依次为当即、延迟一轮、二至三轮、四轮及以上、有机会但未见使用、待定、未取得。suff=1 才进计时分母。误读、遗漏及纠正看 error、mis、fix。未编码的错误不解释为没有。action 仅保留明确改变行动的正向记录，未知不算否。use 能判断局部需求是否得到使用，无法替代整题完成状态。

tailR/L/N 自机会轮起计全部剩余生成轮、词元、检索与打开。w1～w3 只保留所示轮数，提前结束就按观察到的实际轮数，另算足两轮子集。waitN/L 为等待期间总量，related 与 other_goal 按现有依据拆分，后者不保证每次都必要。reget_search 和 reget_L 是历史明确再次取证的保守记录，旧表未标出的记零只表示零个已确认。linkN/L 是历史局部关联成本。preexisting 只标补充样本的先验猜测。没有同等材料时留空。原文可见时钟的早期版本与终审以最后时钟为准。

### 前态与恢复

03 中 S0=缺目标证据，S1=已有充分依据但尚未正确采用，S2=已正确使用，SU=不确定。vote 的 0、1、2 分别为对应一般状态，i 是 S2 仍有具体核验目标，r 为同目的再试，v 为改路，p 为外围未闭合，k 为纠正需要，后四者在 S0。u 和 x 分别为未定和冲突待辨，均列 SU。history 为未补读前记录的初值。prospective 仅标记第二代前态视图，不保证独立盲法。target_count 记录映射范围内的调用目标条目数，multi 也可由多项需求触发，不把多个目标拆成多个切点。op 是首个 Search 或 Open。r、prior、earlier_S 是生成轮、此前真实工具数和此前搜索数，left20 只对预算可对齐者赋值。exact 是相同工具和参数在此前是否出现。mapped 为可定位，lower 只确认保守范围，unknown 缺边界。其余为冲突、独立核验、新目标、限定缺口、外围、换路、探索、纠正、全局就绪的独立标志，正向证据不足留空。部分标志由已冻结判读代码按定义展开，非独立观察。没有汇总多个目标的后验效果反推状态。

04 的 rep 是同臂编号。valid 与 answer 分开。原后缀为该段及后文，删除从切点开始，保留账本已含原段。K 沿用匹配切点的引导长度，预算含保留行动。I 的首句或末段无引导，II 的原后继前两词元或无引导。first_clear 为旧可靠标志，first_risk 为其余，neutral、continuation、direction、entity、unknown 按封存类型。都可能改变收尾或对象选择。valid 沿用冻结有效性，包括检索任务早期技术停止的原例外及测试环境异常，不从 stop 重新猜。其他或未记录的停止原因合并到 other。无效支即使有 N 也不当作有效失败。四支条件分母含原切点，失效支不能贡献达标票。

L 是新生成，Lmax 为原段切点不精确时的上界，P 为输入，g_tokens 独立。mode 有原生、重建、界限、第二代观察和含原段等。工具 tool、搜索 search、打开 opened、两者之和 fetch 与模型请求 actor 各自独立。第一代某些提示成本不含已经进入的原轮，不能把 P 与 L 当成相同代价。代码问题不把执行测试认作检索。正式表使用 L 下界，另算计引导、只数 Search 及上界。adopt_legacy、active_legacy 仅在对应旧视图有含义。正确性变化按切点等权。未交算失败，未判或技术无效不补为错。

恢复 F 完整、P 部分、T 替代、N 未观察到重做、U 未定。第二代 S 是相同产物、D 是产物不同。两者不足以区分替代、部分重做和未尝试。未见重做的交集只数明确 N。local_support 是有局部支持的正向记录，full_support 是完整支持可判的 1 或 0。两者取自已有判读文字的定向复核，不属于独立质量实验。未给证据等级的支留空。strict3/4 是同一支满足未重做、答对、生成取证双降且明确完整支持的计数下限，不能宣称已经普遍验证原新证据等价。

### 来源、行动与代价

05 的 kind 固定，origin 是来源判定的出处，dependency 是后续依赖判断的出处。exposed 为明确边数，wide 再纳入部分依赖，unknown 是其余无法归责的后续调用数。follow 余轮，tail_events 余取证数，opportunity 包含同轮可见行动。complete 表示有正式终点的观察代理，不能保证全记录无缺失。no_chance 无机会，no_signal 未见明确或部分信号，obs_none 为有机会且无信号。impact 的 y/m/n/u 是提交可见关联、混合、未见、未定，NA 无提交。fix_possible 与 fix_verified 区分可能修正与明确纠正。fix_r/gap/stage 指首次候选纠正轮、轮差和阶段差，强结论只取已确认行。mixed_progress 是同段并存的正向迹象，缺值不证明纯错误。

06 按原始顺序记录。rd 为轮差，sd 为阶段差，缺边界不强配，dr、ds_gap 为分档。clear 有明确行动依赖，partial 尚有独立合理目的，temporal 只有时序或缺乏足够的关系证据。role 的 drift 是错误方向，repeat 是相同参数的错误方向，repair 是纠错，verification 仅见核验，progress 伴随有效推进，mixed 多目的，unknown 不可归类。只要资料不足就不提升为明确。用 temporal 与 unknown 可以标出不能判断作用的关联，无法始终再区分独立行动和证据缺失。重复参数本身另用 exact 检查。

判断区间 srcL、源发言自身的工具数 source_tools、下游 drift、repair、other 的行动数及对应 _L 生成量分开。other 只覆盖能正向确认为有效进展的已连边行动，不是所有剩余轮次。全量独立正常工作不能由未标记项补成。对同轮或多调用的生成不按比例分摊，该轮可量的后续关联量记零，调用仍计。3B_concentration 先对 eid 去重，随后对 rid 去重，按题汇总。不同作用不强制互斥。ratio 只在能测 srcL 时算，above_link 的关联量只含错误方向与纠错。汇总不得将多个阶段的重叠后缀累加为一条轨迹的节省。

### 审阅及输出约定

07 的 experiments 对应三组分析。08 的 timing、state、recovery、dependency 为主要审阅单位。结构沿用 EXISTING_STRUCTURED，已有文字提取 EXISTING_TEXT，回读原件 NEW_REVIEW，计数和相同返回确定性核对 COMPUTED，不能确认 UNKNOWN。来源记录描述字段的主依据，不等于全部都是新增。unresolved 对依赖标记包括提交影响未定或存在部分依赖，和“没有传播”含义不同。复读按库、状态及多目标，来源类型及观察长度，或恢复类型与文本难度抽取。pre 按 0/1/2/u 粗分，src 的 d/y/p/n 依次为错误方向、其他明确依赖、部分、未见。扩展复读只用于质检，未知一致也单列，不修改冻结判读。

bootstrap 的 test、metric、weight 唯一确定一个对比。n1/q1/sum1 和 n0/q0/sum0 是单侧规模及单位值之和，若是率的均值，sum 可能非整数。q_overlap 表示两边都有的题目数。unit 用该指标自然单位等权，question 在每题每侧先平均，之后题等权。finite 为 10,000 次抽样中两侧可计算的次数。lo/hi 为百分位区间。单侧均值的 0 侧留作零计数。matched_cells 报固定位置单元等权差，eligible_pos 报可配单元入选后的总体差，二者权重不同。

2A 的 low = 原下界减删除生成，savedN = 原取证减删除取证。best/rest 是恢复缺失全算成功或失败的上下界。2B 的 d 为保留减删除。2C 使用包含库、代际、操作的岭回归，连续特征折内标准化，分类独热，五折按题切分，固定正则 10。恢复率预测裁至零到一。need 加入新目标、多目标与冻结前态细分类。3C_each 按位置复原不同实验臂。sensitivity 按 guide、original、origin、位置及单一目标等分层。历史自然视图的 deltaR 为正确率百分点，主分析 bootstrap 内为零到一量纲。计数由 summary.py 输出为 TABLES.md。

