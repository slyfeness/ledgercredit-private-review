from statistics_diag import *
s=load('STATS.json')
cfg=load('CONFIG.json')
e=s['events'];c=s['costs'];p=s['jaccard'];z=s['signals']
def fmt(v):return '—' if v is None else f'{v:.2%}'
def pc(r):return f"{r['n']}/{r['d']} ({fmt(r['p'])})"
def line(*xs):return '| '+' | '.join(map(str,xs))+' |'
def table(*xs):return [line(*xs),line(*(['---']*len(xs)))]
def joined(q):return '、'.join(f"{k} {n}" for k,n in q.items() if n) or '无'
pair=list(p)
j=[x['overall']['p'] for x in p.values()]
text=[f'逐行读全文两遍的事件键一致度为 {fmt(j[0])}，与只看历史相比为 {fmt(j[1])} 和 {fmt(j[2])}，与 Pilot-11 整条判定相比为 {fmt(j[3])} 和 {fmt(j[4])}。','',
'# M3-DIAG-01 · 逐行判定的可见范围','','本轮不评定事件对错。A0 复用 [Pilot-11 原结果](https://github.com/slyfeness/ledgercredit-private-review/tree/'+COMMIT+'/experiments/m3-pilot-11-20261213/)。A1、A2 逐行调用并提供全文，B 仅展示截至当前行的历史，末行另保留终局。相同轨迹与行号的四组原记录见[并排材料](OUT/SIDE_BY_SIDE/)。','',
'A2 的 new20c_06 S5 没有思考结束标记，正文为空。按回退约定，A1 和 A2 使用 MTP=2，B 关闭 MTP，三组并发均为每副本 48。A 与 B 的实测差异同时包含服务配置变化，无法单独归因于可见范围。','','## 事件一致度','',
*table('组别','总体','P-ret','P-use','E','W','同行事件有无一致')]
def score(t,s):return [pc(t[k]) for k in ['overall',*types,'presence']]
for nm in pair:text.append(line(nm,*score(p[nm],1)))
text+=['','事件键为（类型、原样需求 ID、映射后真实单元）。先在每条轨迹内取集合，再累加交集数和并集数，避免跨轨迹同名位置混算。集合比较不含 STATE 或 O，不改写任何原始行。映射缺失的记录保留在逐行计数中，不构造位置。同行有无按展示行或请求行比较，两边均无也算一致。A0 终局独立事件列在末行，O 保留在并排文件中，仅在对照时排除。','',
'下表按轨迹等权，双方集合均空的轨迹从相应平均中排除，括号为有效轨迹数。','',*table('组别','总体',*types)]
for nm in pair:
    text.append(line(nm,*[fmt(p[nm][t]['macro'])+f" ({p[nm][t]['nonempty']})" for t in ['overall',*types]]))
text+=['',f"以 A1 与 A2 的本次差异为参照，A1 与 B、A2 与 B 的 Jaccard 分别相差 {(j[1]-j[0])*100:+.2f}、{(j[2]-j[0])*100:+.2f} 个百分点。对应的 A0 比较分别相差 {(j[3]-j[0])*100:+.2f}、{(j[4]-j[0])*100:+.2f} 个百分点。只有一次复跑对照，不能据此做显著性推断。A0 使用整条输出和旧调度，另有终局核验任务，比较时仅剔除 O 事件，A 与 B 的末行只差历史提示句。",'',
'主表按全部 173 行统计可解析事件，空正文对应零条可解析事件，不能解释为模型明确判断无事件。下表仅补充两边都有正文的行，不替换主表。','',*table('比较','总体','P-ret','P-use','E','W','同行事件有无一致')]
for nm in pair:text.append(line(nm,*score(s['paired_nonempty_bodies'][nm],1)))
text+=['','## 事件与重复记功','',*table('组','P-ret','P-use','E','W','O 原行','四类合计','状态行','跨行重复键','重复 P-ret 行','重复 P-use 行','额外记功行')]
for g,r in e.items():
    text.append(line(g,*[r['counts'].get(t,0) for t in types+['O']],r['comparable'],r['states'],r['duplicate_keys'],*r['repeated'].values(),r['extra_rows']))
text+=['','上表保留事件原始条数。对同一轨迹、同一 P 类型、同一需求 ID 和候选标识，按出现的不同展示行计数，超过首行的部分计为重复记功。未合并别名。逐键明细见 [STATS.json](STATS.json)。','',
'## 思考文本中的字面迹象','',*table('组','范围','大于当前的 S 编号','终局字样','交卷全文 / 全部','交卷全文 / 有交卷')]
for part in ('other','last'):
    for g in groups:
        w=z[g][part]
        text.append(line(g,'末行' if part=='last' else '非末行',*[pc(w[i]) for i in ['future_row','terminal_words','answer_literal','among_submitted']]))
text+=['','只检索 Judge 返回的思考字段。行号按独立 S 加十进制数字且大于当前编号计。终局字样为“正式交卷”“最终答案”“最终提交”中任一个。交卷取终局中“正式交卷:”后全部原文，去掉两端空白，区分大小写做子串匹配。数字短串也可能自然命中，长答案不缩写，未交卷不计作命中。三列可重叠，不能据此判断错误。','',
'## 成本','',*table('组','调用','墙钟秒','输入','思考','正文','总生成','单条中位秒','MTP 接受率','KV 峰值 0 / 1','抢占')]
for g,t in c.items():
    text.append(line(g,str(t['calls'])+('（历史）' if g=='A0' else ''),round(t['wall'],2),t['input'],t['reasoning'],t['content'],t['completion'],round(t['median_s'],2),fmt(t['accept']),' / '.join(map(fmt,t['kv'])) if t['kv'] else '—',t['preempt'] if t['preempt']!=None else '—'))
text+=['','墙钟从首条发出至最后返回，排除服务启动、模板分词和离线核验。服务统计的总生成含边界符，思考、正文独立重分词。MTP 用两副本 accepted tokens 增量合计除以 draft tokens 增量合计。KV 每两秒采样。A0 只复用历史 20 次调用的成本，未加入本次 519 次。','',
'## 解析与运行异常','',*table('组','截断','空正文','标记异常','上下文耗尽','解析失败请求','未映射事件','字段不足请求','标题不符请求')]
for g,t in c.items():
    q=e[g]['parse']
    text.append(line(g,*[t[k] for k in ('truncated','empty','marker_anomaly','context_limit')],q.get('parse_failed',0),e[g]['position_unmapped'],q.get('missing_fields',0),q.get('heading_warning',0)))
text+=['','解析失败指正文为空、找不到分析分节或第六项、有未解析表行或兼容表回读失败。单独写“无”不计失败。若把“无”填入类型栏且其他列包含非占位内容，原解析器仍可能报未解析，按原程序保留。标题、字段和状态程序提示分别列出，可能重叠。逐行正文保持原样，按请求顺序拼回整条，原程序计算跨行状态。','']
for g,r in e.items():
    text.append('- '+g+'  ·  '+joined(r['issues'])+'。')
for g,r in e.items():
    for err in r['failures']:
        req=err['request']
        text.append(f"- [{g} {req}](OUTPUTS/{g}/{req}.md) 未解析表行 {err['unparsed_rows']}，其中类型栏为“无”的有 {err['none_rows']} 行，缺少的字段序号 {err['missing'] or '无'}。")
text+=['','## 请求核验','','20 份 INPUTS 和系统消息均按固定提交校验。系统 SHA-256 为 `'+sha(system.encode())+'`。519 份 messages 发送前、落盘后和最终离线重算均匹配。A1 与 A2 成对核验 173/173，仅盐不同。','',
'B 组移除准确提示句和范围说明后逐字节核对 173/173。153 个非末行精确截至对应表格行换行符，未出现后续表格行开头、“## 终局”标题或“正式交卷”。20 个末行保留终局，与原文完整一致。范围说明逐字节通过 519/519。详见 [B 的逐行哈希](B_PREFIX_AUDIT.json) 和 [消息封存表](MESSAGE_SEAL.json)。','',
'第一版字符串门禁在 06、08、13 号共误报 77 处，涉及 29 个请求。历史文本本来就包含后续查询的子串、相同查询或其他相同文字。按修正 1 保持消息不变，取消该匹配，只用原文前缀、行边界、终局标识和指定范围说明核验。','',
'## 配置','','默认配置＝M3-ENG-01 B。本轮每副本并发 48，按输入 token 降序交替分发。组内共享盐，组间分开，每组前后确认两个副本 running、waiting 均为零。Qwen3.8-27B，vLLM 0.19.1，双 TP2，CUDA Graph 512，前缀缓存开，温度 0.6，top_p 0.95，开思考，不传 seed 和思考预算，max_tokens 为 98304 减实际模板输入，无客户端读取超时。','',
'服务记录见 [CONFIG.json](CONFIG.json)。本轮只用 214928.686 作业步，A2 的 [06 S5](RAW/A2/new20c_06_S05.json) 生成 37,648 token，思考重分词 37,647，正文 0，finish_reason 为 stop，未耗尽上下文。原响应和零字节正文均保留，未补判、未重跑。A2 结束后停掉 MTP 服务，四卡空闲后在原作业步重启无 MTP 服务运行 B。'+f"停服后显存 {cfg['final_gpu_mib']} MiB。",'',
'## 数据索引','','[请求](REQUESTS/) · [原始响应](RAW/) · [原始正文](OUTPUTS/) · [逐组映射](MAPPED_OUTPUTS/) · [逐行解析日志](OUT/PARSE/) · [字面检索结果](OUT/SIGNALS/) · [成本与监测](METRICS/) · [驱动和统计代码](CODE/)','','## 按轨迹核对','']
for k in sorted(logs):
    text+=['### ['+k+'](OUT/SIDE_BY_SIDE/'+k+'.md)','',*table('比较','总体',*types,'有无一致')]
    for nm in pair:text.append(line(nm,*score(p[nm]['by_trajectory'][k],1)))
    text+=['']
put('REPORT.md','\n'.join(text)+'\n')
print('\n'.join(text[:14]))

