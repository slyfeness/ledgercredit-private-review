from prepare import *
from collections import Counter
import statistics as st
V=read(R/'METRICS.json')
names=list(V)
assert names==['M2IND','A0','A1-C3','A2-C3','Low','Greedy']
armnames=['M2IND','A0','A1-C3','A2-C3','A3-Low','A3-Greedy']
assert sha(R/'SPOT_PROTOCOL.json')=='49e4b8f33861ab09f30a683f19ae5c4bca5fb311f8fde00626919779f33d026c'
assert sha(R/'PROPOSITIONS.json')==read(R/'FREEZE.json')['PROPOSITIONS.json']
probes=read(R/'PROPOSITIONS.json')
assert len(probes)==59
labels={}
for l in Path('labels.txt').read_text().splitlines():
    num,*codes=l.split()
    assert len(codes)==6 and all(re.fullmatch('[1mpx]{2}',c) for c in codes)
    labels[int(num)]=dict(zip(names,codes))
assert sorted(labels)==list(range(1,60))
def output_table(path,header,rows):
    Path(path).write_text('\n'.join('\t'.join(map(str,r)) for r in [header]+rows)+'\n')
output_table('JUDGMENTS.tsv',['ID','位置','文档','类型','命题']+armnames,[[p['id'],p['key'],p['doc'],p['type'],p['claim'],*labels[p['id']].values()] for p in probes])
def pct(a,b):return f'{a}/{b} ({100*a/b:.1f}%)' if b else '—'
def ids(kind):return [p['id'] for p in probes if p['type'] in kind]
positive=ids(['核心','桥接','反证','限定','部分'])
pairs=ids(['反证','限定'])
bridge=ids(['桥接'])
neg=ids(['失真'])
noise=ids(['干扰'])
def codes(v,q=positive):return [labels[i][v] for i in q]
def rate(v,q=positive,letter='1'):return pct(''.join(codes(v,q)).count(letter),len(q)*2)
def both(v,q=positive,test=lambda c:c=='11'):return pct(sum(test(c) for c in codes(v,q)),len(q))
def changes(v,group,fn):
    return [str(i) for i in group if fn(labels[i][v],labels[i]['A2-C3'])]
spots=read(R/'SPOTS.json')
old=(A2/'RECORD_AUDIT.tsv').read_text().splitlines()[1:]
new=Path('spots.txt').read_text().splitlines()
assert len(new)==len(old)==20
audit=[]
for n,(l,r) in enumerate(zip(old,new)):
    tid,*z,why=l.split('\t')
    ll,gg,comment=r.split(' ',2)
    a,b=spots[n*2:n*2+2]
    assert all((s['item'] is None)==(label=='---') for s,label in [(a,ll),(b,gg)])
    audit.append([a['job_id'],a['pass_id'],*z,ll,gg,why,comment])
output_table('SPOT_REVIEW.tsv',['Stage','遍']+armnames+['前四版原核对说明','新增两版核对说明'],audit)
kept=[r for r in audit if '---' not in r]
def spot(v,k,flag):return pct(sum(r[names.index(v)+2][k]==flag for r in kept),len(kept))
head='|指标|'+'|'.join(armnames)+'|\n|---|'+'---:|'*6
lines=[head]
def row(title,fn):
    lines.append('|'+title+'|'+'|'.join(str(fn(v,V[v]['total'])) for v in names)+'|')
row('重要事实完整提取',lambda v,t:rate(v))
row('抽样首项语义忠实',lambda v,t:spot(v,0,'Y'))
row('抽样首项无关比例',lambda v,t:spot(v,1,'N'))
row('桥接关系完整提取',lambda v,t:rate(v,bridge))
row('反证与限定条件完整提取',lambda v,t:rate(v,pairs))
row('部分相关事实完整提取',lambda v,t:rate(v,ids(['部分'])))
row('预定失真发生',lambda v,t:rate(v,neg,'x'))
row('预定干扰出现',lambda v,t:rate(v,noise,'x'))
row('两遍语义稳定 · 正向同码',lambda v,t:both(v,positive,lambda c:c[0]==c[1]))
row('两遍均完整',lambda v,t:both(v))
row('两遍均不完整',lambda v,t:both(v,positive,lambda c:'1' not in c))
row('两遍均遗漏',lambda v,t:both(v,positive,lambda c:c=='mm'))
row('两遍均触发同一失真',lambda v,t:both(v,neg,lambda c:c=='xx'))
row('原文全文逐字相同',lambda v,t:pct(t['exact'],173))
row('有效文档集合完全相同',lambda v,t:pct(t['same_docs'],173))
row('有效文档集合双空',lambda v,t:t['both_empty'])
row('排除双空后平均 Jaccard',lambda v,t:round(t['mean_doc_jaccard'],4))
row('一空一非空 Stage',lambda v,t:t['one_empty'])
row('文档编号有效率',lambda v,t:pct(t['same_step_ids'],t['records']))
row('分点或记录数',lambda v,t:t['records'])
row('无记录的步×遍',lambda v,t:t['no_record'])
row('两遍记录数不同的步',lambda v,t:t['count_change'])
row('两遍记录数绝对差均值',lambda v,t:round(t['abs_delta']/173,2))
row('条数 ≥2 倍且较大值 ≥3',lambda v,t:t['large_swing'])
for k,title in zip('calls attempts retries failed truncated input output thinking'.split(),['正式请求','尝试','重试','失败','截断','输入 token','输出 token 含思考','思考 token']):row(title,lambda v,t:t[k])
row('平均请求秒',lambda v,t:round(t['latency']/t['calls'],3))
row('请求总秒数（并发重叠）',lambda v,t:round(t['latency'],2))
row('第三列墙钟秒',lambda v,t:round(t['wall'],3) if 'wall' in t else '无独立计时')
table='\n'.join(lines)
print(table)
diff=['|相对 A2 的变化，编号见 JUDGMENTS.tsv|Low|Greedy|','|---|---|---|']
for title,group,fn in [('完整次数增加',positive,lambda a,b:a.count('1')>b.count('1')),('完整次数减少',positive,lambda a,b:a.count('1')<b.count('1')),('两遍都漏',positive,lambda a,b:a=='mm'),('新增失真或干扰次数',neg+noise,lambda a,b:a.count('x')>b.count('x')),('减少失真或干扰次数',neg+noise,lambda a,b:a.count('x')<b.count('x')),('两遍都出错或写入干扰',neg+noise,lambda a,b:a=='xx')]:
    diff.append('|'+title+'|'+'|'.join(', '.join(changes(v,group,fn)) or '无' for v in names[-2:])+'|')
print('\n'.join(diff))
stats=[]
for v in names[-2:]:
    check=read(R/v/'CHECKS.json')
    reasons=Counter(e['reason'] for r in check['steps'] for e in r['problems'])
    assert V[v]['total']['no_record']==check['summary']['no_info']
    n=sum(bool(r['problems']) for r in check['steps'])
    issues='、'.join(f'{k} {j}' for k,j in reasons.items())
    stats.append(f"- {v} 有 {n} 份输出带格式或编号提示，按行统计为 {issues}。无法定位到本步编号的行共 {check['summary']['lines']-check['summary']['correct_id']} 条，均保留。")
print(stats,len(kept))
idle=read(R/'GPU_IDLE.json')
run=read(R/'RUN.json')
assert idle['four_idle'] and run['server_seed']==[['0'],['0']]
assert all(V[x]['total']['attempts']==346 and V[x]['total']['failed']==V[x]['total']['truncated']==V[x]['total']['thinking']==0 for x in names[-2:])
report=f"""# M2IND-N A3 的第三列温度对照

{Path('QUALITY.md').read_text().strip()}

## 六版同口径对照

{table}

{chr(10).join(diff)}

## 怎么读这些数

- [预定命题](PROPOSITIONS.json) 于模型运行前固定，SHA-256 为 {sha(R/'PROPOSITIONS.json')}。按原始 user 消息的字符偏移定位，配有文档号与上下文。题目及片段全部来自同一批 20 条 NEW20C。扩展核对覆盖 {len(set(p['key'] for p in probes))}/173 步，各核两遍，含指定的 14 处。每版 59×2 个判断，六版 708 个。44 个正向命题中，桥接 {len(bridge)} 个，反证和限定 {len(pairs)} 个；另设 9 个事实失真与 6 个无关干扰检查点。选点偏重旧失败案例，不能推算总体准确率。
- [逐项对照](JUDGMENTS.tsv) 按 [冻结口径](PROTOCOL.md) 判读。每格两字符顺序对应第一遍、第二遍。1 表示完整，p 表示部分，m 表示遗漏，x 表示错误。失真与干扰行的 x 仅标出对应风险，1 包含未提及，少写也可能降低错误数。正文或明确原文摘录表达事实即计，不能用题面或其他步代填。19 个既有锚点的旧版判读沿用 A2，新增命题核对各版输出。语义稳定统计正向命题的同码，包含重复遗漏，不能据此断言整篇事实相同。
- [另行抽样](SPOT_PROTOCOL.json) 固定 A2 的 20 个位置×遍。按第一项实质陈述复核，六版均有记录的交集为 {len(kept)}/20。按是否忠实、是否相关、指定文档是否支持的顺序记录。与识别条件有关的属性、排除线索及中间关系算相关。只复述文档状态或没有鉴别作用的外围属性计无关。缺唯一来源记问号。旧四版沿用原表，新增版本在同一位置用同一种子各抽一行，见 [记录](SPOTS.json) 和 [判定](SPOT_REVIEW.tsv)。这组与命题复核可能重叠，不合并。复核由本次助手完成，未做第二位评审独立盲审。
- [全量程序检查](METRICS.json) 覆盖 6×346 份。旧版按旧字段解析并复用 A1 的显式编号修复，A2 和 A3 按冻结分点解析器逐行读取。旧版记录可能包含多项，不能把条数直接当事实数。一空一非空按能否提取记录，两组新输出另核对明确无相关信息标记。编号有效指能唯一定位到该步送达文档，和文档是否支持陈述分开。集合只取有效编号，排除两遍有效集合均空后逐步等权算 Jaccard。四位数字差异只供排查，不作语义判定。
- 第三列墙钟按本组首个请求起至末个请求结束。两组串行，加载、模板检查与停服不计。没有清空编译缓存，运行顺序固定，单次时间差不能单独归因于采样。M2IND 与 A0 四列混排，没有第三列单独墙钟，故另列并发请求累计耗时。

## 运行与核验

- [A2 提交](https://github.com/slyfeness/ledgercredit-private-review/commit/fa5e7c02ae2b6f2026f8ae29688d1543b74bd5a8) 直接复用。[提示词](PROMPT_A2_C3.md) SHA-256 为 {sha(R/'PROMPT_A2_C3.md')}。发送前逐请求比对 A2 的实际 payload，落盘后再核一遍，差异仅温度与每次独立缓存盐。同一消息的模板末尾为已闭合空思考段，逐响应核实无思考。未增加任何生成请求。A0 第一、二列与 A1 第四列原样复用 1,028 份回执，空片段沿用旧规则。两组 80 份账本的认知与未知项逐一核对。未改 M3 或训练。
- Qwen3.8-27B，双 TP2，MTP 2，每副本并发 16，CUDA 图 512，前缀缓存，最大输出为 98304 减输入。两个副本日志均为 seed=0，请求 seed 未设置。两遍分盐，不代表设了两个不同随机种子。692 份请求逐份交由服务相同版本 vLLM 0.19.1 的 ChatCompletionRequest.to_sampling_params 校验。两组均发送 top_p=0.95，0.2 进入 RANDOM，0.0 进入 GREEDY，后者内部 top_p 自动置为 1，未替换温度。见 [配置](PREPARED.json)、[时间与种子](RUN.json)、[冻结清单](FREEZE.json)。清单保留运维文件摘要，未上传集群运维脚本或日志。
- 作业步 {idle['job']}.{idle['step']}，两副本退出后显存 {idle['idle_mib']} MiB，保留原四卡分配。正式调用 692 次，0 重试、0 截断、0 失败。两组目录下各有 C3/RAW_M2IND 原始请求与响应、CHAINS 四列链、LEDGERS 账本、CHECKS.json 逐步核验和 ANOMALIES.json 格式变体及原文。

{chr(10).join(stats)}
"""
Path('REPORT.md').write_text(report)

