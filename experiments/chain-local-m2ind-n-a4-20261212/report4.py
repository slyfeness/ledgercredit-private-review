from prepare import *
from collections import Counter
V=read(R/'METRICS.json')
cost=read(R/'COST.json')
names=list(V)
assert names==list(cost)==['M2IND','A0','A1-C3','A2-C3','Low','Greedy','A4']
armnames=['M2IND','A0','A1-C3','A2-C3','A3-Low','A3-Greedy','A4-C3-Think']
for n,h in read(R/'FREEZE.json').items():assert sha(R/n)==h
probes=read(R/'PROPOSITIONS.json')
old=Path('JUDGMENTS.tsv').read_text().splitlines()[1:]
new=Path('labels.txt').read_text().splitlines()
assert len(old)==len(new)==len(probes)==59
labels={}
def output_table(path,header,rows):
    Path(path).write_text('\n'.join('\t'.join(map(str,r)) for r in [header]+rows)+'\n')
notes={}
for i,(p,l,r) in enumerate(zip(probes,old,new),1):
    num,c,note=r.split(' ',2)
    z=l.split('\t')
    assert int(num)==int(z[0])==p['id']==i and p['key']==z[1]
    assert re.fullmatch('[1mpx]{2}' if i<=44 else '[1x]{2}',c) and len(z)==11
    labels[i]=dict(zip(names,z[5:]+[c]))
    notes[i]=note
output_table('JUDGMENTS_A4.tsv',['ID','位置','文档','类型','命题']+armnames+['A4 核对说明'],[[p['id'],p['key'],p['doc'],p['type'],p['claim'],*labels[p['id']].values(),notes[p['id']]] for p in probes])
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
spots=read(R/'SPOTS.json')
old=Path('SPOT_REVIEW.tsv').read_text().splitlines()[1:]
new=Path('spots.txt').read_text().splitlines()
assert len(new)==len(old)==len(spots)==20
audit=[]
for a,l,r in zip(spots,old,new):
    k,p,*z=l.split('\t')
    label,note=r.split(' ',1)
    assert k==a['job_id'] and int(p)==a['pass_id'] and len(label)==3
    assert (a['item'] is None)==(label=='---')
    audit.append([k,p,*z[:6],label,note])
output_table('SPOT_REVIEW_A4.tsv',['Stage','遍']+armnames+['A4 抽中记录说明'],audit)
kept=[r for r in audit if '---' not in r]
def spot(v,k,flag):
    s=[r[names.index(v)+2][k] for r in kept]
    return pct(s.count(flag),len(s)-s.count('?'))
lines=['|指标|'+'|'.join(armnames)+'|\n|---|'+'---:|'*7]
def row(title,fn):
    lines.append('|'+title+'|'+'|'.join(str(fn(v,V[v]['total'])) for v in names)+'|')
row('重要事实完整提取',lambda v,t:rate(v))
row('抽样记录语义忠实',lambda v,t:spot(v,0,'Y'))
row('抽样记录无关比例',lambda v,t:spot(v,1,'N'))
row('抽样来源支持 · 排除未决',lambda v,t:spot(v,2,'Y'))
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
row('正文 token',lambda v,t:cost[v]['content']['total'])
row('单请求耗时 P95 秒',lambda v,t:round(cost[v]['elapsed']['p95'],3))
row('平均请求秒',lambda v,t:round(t['latency']/t['calls'],3))
row('请求总秒数（并发重叠）',lambda v,t:round(t['latency'],2))
row('第三列墙钟秒',lambda v,t:round(t['wall'],3) if 'wall' in t else '无独立计时')

table='\n'.join(lines)
print(table)
def change(group,fn):
    return [str(i)+' '+probes[i-1]['key']+' '+labels[i]['A2-C3']+'→'+labels[i]['A4'] for i in group if fn(labels[i]['A2-C3'],labels[i]['A4'])]
diff=[]
for title,group,fn in [('完整命中增加',positive,lambda x,y:x.count('1')<y.count('1')),('完整命中减少',positive,lambda x,y:x.count('1')>y.count('1')),('A2 和 A4 两遍都漏',positive,lambda x,y:x==y=='mm'),('A4 两遍均漏',positive,lambda x,y:y=='mm'),('失真或错误次数下降',positive+neg,lambda x,y:x.count('x')>y.count('x')),('失真或错误次数上升',positive+neg,lambda x,y:x.count('x')<y.count('x')),('干扰次数变化',noise,lambda x,y:x.count('x')!=y.count('x')),('两遍均触发风险',neg+noise,lambda x,y:y=='xx')]:
    diff.append('- '+title+'　'+('，'.join(change(group,fn)) or '无'))
print(*diff,sep='\n')
c=cost['A4']
for v in names:
    t=V[v]['total']
    for k,f in [('input','input'),('completion','output'),('reasoning','thinking')]: assert t[f]==cost[v][k]['total']
summary=['|版本|指标|平均|中位|P90|P95|最大|总量|','|---|---|---:|---:|---:|---:|---:|---:|']
for v,name in zip(names,armnames):
    for k,s in zip(['input','reasoning','content','completion','elapsed'],['输入','思考','正文','总生成','请求秒']):
        summary.append('|'+name+'|'+s+'|'+'|'.join(str(round(i,3)) for i in cost[v][k].values())+'|')
slow=['|请求|耗时秒|输入|思考|正文|总生成|','|---|---:|---:|---:|---:|---:|']
for t in c['tail']:
    slow.append(f"|{t['id']}|{t['elapsed']:.2f}|{t['input']}|{t['reasoning']}|{t['content']}|{t['completion']}|")
tailpct=sum(t['completion'] for t in c['tail'])/c['completion']['total']
idle=read(R/'GPU_IDLE.json')
check=read(R/'CHECKS.json')
errs=Counter(e['reason'] for s in check['steps'] for e in s['problems'])
bad=check['summary']['lines']-check['summary']['correct_id']
doc=read(R/'LINE_AUDIT.json')
n_diff=sum(x['A4']['document_set_equal'] and not x['A4']['text_set_equal'] for x in doc.values())
emp=read(R/'EMPTY_CHECK.json')['A4']
def delta(k,v='A2-C3'):
    a,b=(c[k]['total'],cost[v][k]['total']) if k!='wall' else (c[k],cost[v][k])
    return f'{a-b:+,.2f} ({(a/b-1)*100:+.1f}%)' if b else f'{a-b:+,}'
print('time95',c['after95'],c['end_gap'],tailpct,'tokens',delta('completion'),delta('reasoning','M2IND'),delta('wall'),delta('content'),c['delta']['total'],c['dups'],errs,n_diff,emp['no_info'],len(emp['asymmetric']))
print('spot count',len(kept))

base=V['A2-C3']['total']
a=V['A4']['total']
def val(k):return c[k]['total']
def fmt(x):return f'{x:,.2f}'
def line(key):return doc['new20c_'+key.replace('.','/S')+'_c3']
def hit(v):return ''.join(codes(v)).count('1')
def fmtids(group,test):return '、'.join(change(group,test)) or '无'
def emit(path,lines):
    Path(path).write_text('\n'.join(lines)+'\n')
assert c['thought']==346 and c['tags_in_body']==0
assert len(doc)==len(read(R/'SCREENING.json'))==173
assert all(len(t['requests'])==346 for t in cost.values())
assert c['attempts']==346
qnotes=Path('FINDINGS.md').read_text()
emit('QUALITY.md',[
'# A4 语义复核与逐项差异','',
f"对 20 条轨迹的 38 个指定 Stage 做了 59 项定点复核，每项两遍，共 118 次判定。44 项正向命题有 88 次提取机会，9 项失真检查有 18 次机会，6 项干扰检查有 12 次机会。共 173 步的文本和账本都做了程序检查。未逐句标完所有材料，定点结果不能外推成全量准确率。",
'',
'## 同口径复核','',table,'',
'固定命题、规则、原六版分数和抽样位置分别见 [PROPOSITIONS.json](PROPOSITIONS.json)、[PROTOCOL.md](PROTOCOL.md)、[JUDGMENTS.tsv](JUDGMENTS.tsv)、[SPOT_PROTOCOL.json](SPOT_PROTOCOL.json)。原始六版未重判。按实际表达判定，不从其他列补足。',
'',
'[逐项结果](JUDGMENTS_A4.tsv) 的每格依次为第一、二遍。正向 1 为完整、p 为部分、m 为没写、x 为错误。失真与干扰项 x 表示触发，1 包含未提及。稳定性统计正向命题两遍同码，含稳定漏项。分点完全相同与文档一致另计。文档编号有效指编号属于该步可见文档，事实有无依据需回看原文。',
'',
f"抽样沿用 20 个位置及遍次，在 A4 每个位置用 20261212 加轨迹号作随机种子抽一条。可对照位置 {len(kept)}/20，任一版无记录则全版共同剔除该位置。三项分别为忠实、相关和来源支持，问号按原规则仅从相应分母排除。[抽中内容](SPOTS.json) 与 [逐条说明](SPOT_REVIEW_A4.tsv) 可复核。无关比例只针对所抽记录。",'',
'## 相对 A2 的逐项变化','',
'编号取自冻结命题，紧跟轨迹号与步号。两遍独立采样，按完整次数比较，不将同一遍号视为共用随机种子的配对。','',*diff,
'- 从完全没写到两遍完整　'+fmtids(positive,lambda x,y:x=='mm' and y=='11'),
'- 从完全没写到至少一遍完整　'+fmtids(positive,lambda x,y:x=='mm' and '1' in y),
'- 从两遍均完整退回部分或遗漏　'+fmtids(positive,lambda x,y:x=='11' and '1' not in y),
'- 原有错误消失　'+fmtids(positive+neg,lambda x,y:'x' in x and 'x' not in y),
'- 新发生错误　'+fmtids(positive+neg,lambda x,y:'x' not in x and 'x' in y),
'',qnotes])
emit('REPORT.md',[
'# A4-C3-Think 单变量对照','',
f"NEW20C 共 20 条、每遍 173 步。只运行第三列 346 次，两遍四列输出共 40 份。A2 到 A4 的完整提取由 {hit('A2-C3')}/88 变为 {hit('A4')}/88，两遍均完整由 {codes('A2-C3').count('11')}/44 变为 {codes('A4').count('11')}/44。总生成量变化 {delta('completion')}，墙钟变化 {delta('wall')} 秒。详见 [语义复核](QUALITY.md)。",
'','## 运行与复核边界','',
'- 冻结 A2 提示词 SHA-256 为 9f5cf162699d2fc9e19252b7dc2307cd9e57c99eb77e6ff58f5ae5c21ef94899。命题 SHA-256 为 9f45e32a11cd7444905356bbc57e6f546ccc7b4b5c19afd2476eb08f5286d90e。提交与配置见 [PREPARED.json](PREPARED.json)。提示词、消息、解析与账本沿用 A2，未更改原始 Agent 片段。只向模型提供单步问题、冻结需求及本步工具返回。',
'- Qwen3.8-27B 双 TP2，MTP 2，CUDA Graph 上限 512，启用前缀缓存，每副本并发 16。温度 0.6，top_p 0.95。请求未单设 seed，服务配置记录见 COST.json 中 A4.seeds。两遍缓存盐独立。仅打开 enable_thinking，未手动设置推理强度或限制思考长度。原生模板随之启用默认 xhigh。',
'- 预检在两副本验证思考起始模板，逐条核对渲染预算及与 A2 的请求差异。每份多 36 个输入 token，输出预算等于 98,304 减新输入，最小 81,732。未增加生成探针。回执再核对实际请求、模型用量与模板预算。',
f"- {c['thought']} 份回执思考非空，正文含思考标签 {c['tags_in_body']} 份。账本只解析正式输出，逐步比对全部解析项与证据账本。复用 A0 第一、二列和 A1-C4 第四列，另核验 1,028 份复用回执哈希、原始查询、所有列正文、认知与未知项。冻结清单含未随包发布的运维脚本指纹，发布文件完整性见 SHA256SUMS。",
f"- 常驻作业 {idle['job']}，服务步 {idle['step']}。已停止本次推理服务，四卡空闲显存占用 {idle['idle_mib']} MiB，保留作业。",
'','## 七版对照','',table,'',
'各版本均只统计第三列。M2IND 和 A0 未单独计第三列墙钟。原版 M2IND 同时存在指令和格式差异，仅作历史参照。定点复核、抽样与全量程序指标各用各自分母。','',
'## 全部请求成本分布','',
'按 346 个正式请求统计，P90、P95 取升序第 ceil(p×346) 项。耗时为单请求秒数，合计包含并发重叠。第三列墙钟从发出首个请求到收到最后回执，不含加载、模板预检、离线复核和停服。正文和思考依据回执与同一 tokenizer 分项计数，总生成按服务 usage，分项与总生成可能因边界、特殊符和重分词有差异。各项来源见 [COST.json](COST.json)。','',*summary,'',
f"A4 总生成减两项合计为 {val('delta'):,} token。相对 A2，输入变化 {delta('input')}，正文变化 {delta('content')}，新增思考 {val('reasoning'):,}，总生成 {val('completion')/cost['A2-C3']['completion']['total']:.2f} 倍，第三列墙钟 {c['wall']/cost['A2-C3']['wall']:.2f} 倍。相对原版 M2IND，思考变化 {delta('reasoning','M2IND')}，正文变化 {delta('content','M2IND')}，总生成变化 {delta('completion','M2IND')}。",
'','## 慢请求与异常','',
f"最慢 18 次占全部生成的 {tailpct:.1%}。已完成 95% 后还需 {c['after95']:.1f} 秒，最后一项单独等待 {c['end_gap']:.1f} 秒。下表按请求耗时倒序，输入长度和思考长度并列。",'',*slow,'',
f"尝试 {c['attempts']}，重试 {a['retries']}，失败 {c['failed']}，截断 {c['truncated']}，空正文 {c['empty']}。含完全重复非空行的请求 {len(c['dups'])}，额外重复行合计 {c['duplicate_lines']}。无效编号或缺编号共 {bad} 项。解析审计按原因计数为 {dict(errs)}。保留原文的异常见 [ANOMALIES.json](ANOMALIES.json)。",
'',
f"依冻结解析器统计无记录 {a['no_record']} 份。独立检查仅表示无相关信息的文本共 {emp['no_info']} 份，单边无信息 {len(emp['asymmetric'])} 步，差异见 EMPTY_CHECK.json，不回写账本。两遍有效文档集合相同、分点文字集合不同共 {n_diff} 步。SCREENING.json 的四位数字未逐字找到与连续片段重复是核对线索，不能自动当作失真。",
'','## 文件入口','',
'[第一遍](CHAINS/pass1/) · [第二遍](CHAINS/pass2/) · [证据与认知账本](LEDGERS/) · [原始请求和响应](C3/RAW_M2IND/) · [模板预算](BUDGETS.json) · [程序核验](CHECKS.json) · [提示词](PROMPT_A2_C3.md) · [复核说明](QUALITY.md)'])

