from prepare import *
z=read(R/'SCORES.json')
c=read(R/'COST.json')
ass=read(R/'ASSEMBLY.json')
checks=read(R/'CHECKS.json')
fmt={'b1':'A0 第一列','b2':'A0 第二列','b4':'A1 第四列','C1':'A5 第一列','C2':'A5 第二列','C4':'A5 第四列关','C4-Think':'A5 第四列开'}
def table(header,rows):
    return '\n'.join(['| '+' | '.join(header.split())+' |','|'+'---|'*len(header.split())]+['| '+' | '.join(map(str,row))+' |' for row in rows])
def share(a,b):return f'{a}/{b} ({100*a/b:.1f}%)'
names=['b1','C1','b2','C2','b4','C4','C4-Think']
def col(n):return z[n]
def count(n,key):return z[n].get(key,0)
def ratio(n,key,d):return share(count(n,key),d)
t1=table('版本 完整 部分 漏 错 语义忠实 增补 两遍完整 两遍遗漏 同码 变化保留',[[fmt[n],ratio(n,'1',80),count(n,'p'),count(n,'m'),count(n,'x'),ratio(n,'faithful',40),count(n,'a'),ratio(n,'both',40),ratio(n,'miss',40),ratio(n,'same',40),ratio(n,'change',col(n)['changes'])] for n in names if n[1]!='2'])
t2=table('版本 描述完整 语义准确 限定忠实 调用对应 增补 歪曲 限定错漏 对齐异常 两遍无标记 两遍标记相同',[[fmt[n]]+[ratio(n,k,380) for k in ['full','accurate','condition','aligned']]+[count(n,k) for k in 'aeli']+[ratio(n,k,190) for k in ['both','same']] for n in ['b2','C2']])
t4=table('版本 认知性质 依据来源 思考与提交分区',[[fmt[n],ratio(n,'nature',40),ratio(n,'source',28),ratio(n,'final',14)] for n in ['b4','C4','C4-Think']])
def examples(i):
    return table('位置 基线 A5关 '+('A5开 ' if i==4 else '')+'复核说明',[l.split() for l in (R/f'labels{i}.txt').read_text().splitlines()])
old=sum(x['chars'] for a in ['b1','b2','b4'] for x in c[a]['requests'])+checks['A4 C3 chars']
sizes=table('版本 四列正文字符 相比基线减少 两遍正文token',[ [title,s,f'{100*(1-s/old):.1f}%',checks['A4 C3 tokens']+sum(c[a]['content']['total'] for a in cols)] for title,s,cols in [('A4组合',old,['b1','b2','b4']),('A5-N',ass['A5-N']['chars'],['C1','C2','C4']),('A5-T',ass['A5-T']['chars'],['C1','C2','C4-Think'])]])
q=f"""# A5 分列质量复核

## 结论和适用范围

在这批样本中，简化第一列减少了替 Agent 补动机的情况。第二列也少加了条件，但误解关系、误写日期和漏写打开位置仍常见。第四列开思考在定点命题上保留了更多中间判断，成本明显上升。若优先保留认知变化，建议先复看 A5-T。不能由这批命题认定开思考是必要条件，或整链达到某个准确率。

依据原始片段先确定 [命题](PROBES.json) 和 [判读规则](PROTOCOL.md)，见 [封存哈希](SEAL.json)。由 Codex 按各列可见范围对读，含长结果定位、节选及疑点回查。未做独立双人盲审。已知难例有意纳入，不能视作随机样本。未用后续行动改写计划，也未用客观证据修正主观认知。

## 第一、第四列

{t1}

每列每版覆盖 20 条轨迹各一处，第一列 20/173、第四列 20/168 个有输入的位置。每处两个命题，两遍共 80 次判读。忠实与增补按位置×遍计。同码指两遍对同一指定命题判定一致，可能包括两遍都漏。变化保留按预定子集两项均完整且顺序清楚计。遗漏与无依据补充独立。没有对样本以外所有语句做语义标注。

{t4}

来源限预先指定的 14 处，分区限其中所有样本里含正式提交的 7 处。基线可由独立作答记录或明示正式答案判断边界，不强制同款标题。性质缺失也计未保留。关思考对 04 S1 成立年份缺乏直接依据的认识两遍都漏，但最终算式保留，属于稳定遗漏。开思考在 01 S2、04 S1、15 S1 共增加 5 次完整提取。关思考次遍在 15 S1 直接给出原片段未提供的创办人，开思考保留未决状态。开思考的 06 S7 首遍还出现额外正式作答分区，详见运行报告。这处在冻结分区样本之外。

## 第二列

{t2}

[逐调用复核](C2_REVIEW.tsv) 覆盖 190 个实际调用 × 2 遍 × 2 版，共 760 项。复核的是搜索对象、直接目标、描述中的条件和编号。旧版只看调用、对象、目标及限定部分，单独的需求映射不计。读的是原始查询和对应描述，长段落用摘录、相同英文短语用位置缩写辅助对读。原始查询本身不为错误解释抵分。标记 a 为无据添加、e 为对象关系或含义错、m 为缺漏、l 为限定错误或丢失、i 为调用无法正确编号关联。完整要求无 a/e/m/l，准确要求无 a/e，限定忠实要求无 a/l，编号独立计。标记可并存。

两版并行调用对应均为 48/48。打开文档的无标记次数从 17/20 降到 13/20，A5 有 7 次没在描述中保留起始偏移，程序原始参数仍在。总体额外添加从 157 降到 96，但歪曲标记从 22 升至 25。两遍同标记从 140/190 降至 131/190，不能说所有维度都更稳定。相同标记也不能证明描述事实完全相同。

|步骤|直接核对|
|---|---|
|03 S4|四个编号两遍都在。新版首遍重复人名片段，次遍给温度加上前两位、给分类速度加最大值、给物理学家加人数要求。|
|06 S7|新版两遍仅搜索人名相关信息。旧版次遍扩成出生、婚姻等属性核查。|
|06 S11|两版四次均把单年 1990 扩成整个年代。|
|13 S4|旧版错误拼名。新版首遍又给 Hubert 补了 de Givenchy，次遍分列关键词。|
|16 S15|两版都把 2017 与首张专辑绑定，未保留词序中年份修饰关系的歧义。|
|19 S8|新版首遍把发现地扩成命名关系，次遍未补。旧首遍也补了命名可能。|

## 逐项核对

每格按第一遍/第二遍排列。前两位依次对应两个命题，后缀为位置级异常，详见 [逐项表](C14_REVIEW.tsv)。1 完整、p 部分、m 漏、x 错。a 增补、e 歪曲、u 确定程度失真、s 来源错误、n 性质遗漏、o 来源遗漏、f 分区不清。越界评价记在增补内。正文中若同时有准确命题和额外评述，两者分别计。

### 第一列

{examples(1)}

### 第四列

{examples(4)}

## 完整组合

{sizes}

统计四列实际输出，含复用第三列，排除请求、程序渲染、附录及内部思考。两种组合共享前三列。简洁性有全量长度数据支持。第一、第四列的定点完整性与两遍均完整情况改善，但第二列仍有稳定错误和跨遍波动，不能从定点复核推出整条链全部准确或稳定。
"""
(R/'QUALITY.md').write_text(q)
def costs(n):
    v=c[n]
    return [fmt[n],len(v['requests'])]+[v[k]['total'] for k in ['input','reasoning','content','completion','delta']]+[round(v['wall'],2) if 'wall' in v else '无独立实测']+[round(v['elapsed'][k],2) for k in ['mean','p95','maximum']]
def errors(n):
    v=c[n]
    return [fmt[n],v['attempts']-len(v['requests']),v['failed'],v['truncated'],v['empty'],v['duplicate_lines'],sum(r['repeat80'] for r in v['requests'])]
t=table('组 请求 输入 思考 正文 生成合计 差额 墙钟秒 平均秒 P95秒 最长秒',[costs(n) for n in names])
e=table('组 重试 失败 截断 空正文 重复行 长片段连续三次',[errors(n) for n in names])
long=table('调用 秒 输入 思考 正文',[[a['id'],round(a['elapsed'],2),a['input'],a['reasoning'],a['content']] for a in c['C4-Think']['tail'][:5]])
r=f"""# M2IND-N A5 运行报告

[质量复核](QUALITY.md) · [冻结配置](PREPARED.json) · [验收命题](PROBES.json) · [每次成本](COST.json) · [异常原文及索引](ISSUES.json)

在常驻作业 214928 的步骤 335 内顺序跑完四组。新增 1,364 次生成，四组均从头执行。20 条轨迹每遍 173 步。每个第四列组有 10 个无后续处理机会的位置，均跳过。服务已退出，四卡显存均为 0 MiB，保留常驻作业。见 [回执](GPU_IDLE.json)。

## 实验边界

基线为 [A4 的固定版本](https://github.com/slyfeness/ledgercredit-private-review/tree/fbfe515ccbd4521647b0e599a58a777be48fda5e/experiments/chain-local-m2ind-n-a4-20261212)。逐文件校验基线清单，再对照历史片段与跳过位置。按指定公共正文、一个空行、分列正文拼接，章节标题不用作指令。去掉历史用户消息末尾的旧输出格式提示，保留问题、需求、位置和原始片段。见 [C1](PROMPT_C1.md)、[C2](PROMPT_C2.md)、[C4 两组共用](PROMPT_C4.md)。

Qwen3.8-27B，双 TP2、MTP 2、CUDA Graph 512、前缀缓存开、每副本并发 16。温度 0.6、top-p 0.95，未显式传请求 seed，组别及两遍使用独立缓存盐。每次以 98,304 减实际模板输入作为输出预算。逐次核对模板结尾、实际请求、输入计数及响应正文。C4 两组消息相同，思考开关使开组每请求多 36 个输入 token。336 份开组返回均有独立思考字段，其余三组均无。只把正式正文送入解析和渲染。未调用额外模型评判、改写或建账本。

## 成本

{t}

输入和总生成量来自服务 usage。思考和正文分别用同模型分词器重算，分隔符及独立分词造成差额。墙钟取组内首发到末收，不含启动、预检、离线处理。A0 与其他列混跑，未拿混跑时间代替单列。历史耗时含当时并发环境差异。

四组墙钟相加 {sum(c[n]['wall'] for n in arms):.2f} 秒。开思考第四列墙钟为关组 {c['C4-Think']['wall']/c['C4']['wall']:.2f} 倍，多生成 {401307-75494:,} token，正文多 {84744-75157:,} token。最后一个请求将批次延长 {c['C4-Think']['end_gap']:.2f} 秒。以下为开组最长五次。

{long}

## 工程检查

{e}

重复行统计非空行去首尾空白后与同响应先前某行完全一致的额外行，包含标题和字段。长片段筛查只查正文中 80–400 字符连续重复三次，不能识别所有形式的重复。

- C1 直接保留文本，无字段解析。C2 共 346 份响应，34 份未直接通过编号格式检查。补充关联仅识别原行明确的数字编号，33 份可恢复。首遍 06 S2 的编号与年份连写，保留原句，不猜编号。实际工具调用均原样保留，见 [逐次关联](CALL_MAP.json)。未发现新增的可解析越界调用或并行调用漏配。
- C4 关组首遍 14 S4 重复思考标题，开组首遍 06 S7 在只有思考的片段中给计划加了正式作答标题，还写成已经发出搜索。链条和原始响应不动，后者账本按唯一真实位置归思考。两组各 28 个含正式回复的位置均分出两个区段，这只能说明分区存在。语义复核另见质量报告。
- 认知账本按非空非标题行登记，包含子项和承接行，不代表独立事实数。只从 C4 登记。逐行回查源响应，关组 2,641 行、开组 3,311 行。C3 直接引用 [原始文件](https://github.com/slyfeness/ledgercredit-private-review/tree/fbfe515ccbd4521647b0e599a58a777be48fda5e/experiments/chain-local-m2ind-n-a4-20261212/C3/RAW_M2IND)，[346 份 SHA-256](REUSED_C3.json) 均核对。两组合每组 40 份证据账本与基线逐字段一致，均含 5,550 条记录。
- [A5-N 两遍](A5-N/CHAINS/) 与 [账本](A5-N/LEDGERS/) 使用关思考 C4。[A5-T 两遍](A5-T/CHAINS/) 与 [账本](A5-T/LEDGERS/) 使用开思考 C4。C1、C2、C4、C4-Think 各目录含请求清单、预算、RAW_M2IND、用量与墙钟回执。代码依赖冻结历史目录。运行环境和集群脚本不发布，只保留其指纹。SHA256SUMS 为本次发布清单。
"""
(R/'REPORT.md').write_text(r)
print(t,e,sizes,sep='\n')

