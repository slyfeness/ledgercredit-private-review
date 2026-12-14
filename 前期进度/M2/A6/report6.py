from read6 import *
from cost6 import arms
from statistics import mean
from collections import Counter
S=read(R/'SCORES.json')
D=read(R/'COST.json')
H=read(A5/'COST.json')
A=read(A4/'COST.json')
for k,o in [('A2','A2-C3'),('A4','A4-C3-Think')]:
    v=c3()
    S[k]=dict(bridge=sum(x[o].count('1') for x in v if x['类型']=='桥接'),qual=sum(x[o].count('1') for x in v if x['类型'] in ['限定','反证']),both=sum(x[o]=='11' for x in v[:44]),miss=sum(x[o]=='mm' for x in v[:44]),distort=sum(x[o].count('x') for x in v[44:53]),noise=sum(x[o].count('x') for x in v[53:]),**{'1':sum(x[o].count('1') for x in v[:44])})
D.update(A2=A['A2-C3'],A4=A['A4'])
for k,o in [('A5-Off','C4'),('A5-Think','C4-Think')]:
    S[k]=read(A5/'SCORES.json')[o];D[k]=H[o]
order=['C3-Unlimited','C4-Unlimited','C3-4K','C3-2K','C4-2K','C4-1K']
assert all(D[k]['calls']==(346 if k[1]=='3' else 336) for k in order)
def fmt(val):
    if type(val)==float:return f'{val:,.2f}'
    if type(val)==int:return f'{val:,}'
    return str(val)
def tab(lines,head,rows):
    lines.append('');lines.append('| '+' | '.join(head.split())+' |')
    lines.append('|'+'---|'*len(head.split()))
    for row in rows:
        assert len(row)==len(head.split()),(head,row)
        lines.append('| '+' | '.join(map(fmt,row))+' |')
    lines.append('')
metrics=['input','reasoning','content','completion']
def cost(d):return [d[k]['total'] for k in metrics]
def comp(cols,c3):
    dim=[('完整', '1',88),('桥接','bridge',28),('反证及限定','qual',28),('均完整','both',44),('均遗漏','miss',44),('指定失真','distort',18),('指定干扰','noise',12)] if c3 else [('完整','1',80),('均完整','both',40),('均遗漏','miss',40),('变化','change',20),('性质','nature',40),('依据','source',28),('增补','a',40),('思考与答复','final',14)]
    for label,key,n in dim:
        yield [label]+[f"{S[k].get(key,0)}/{n} ({S[k].get(key,0)/n:.1%})" for k in cols]
    for m,t in zip(metrics,'输入 思考 正文 总生成'.split()):
        yield [t]+[D[k][m]['total'] for k in cols]
    yield ['墙钟秒']+[D[k]['wall'] for k in cols]
    yield ['单请求P95秒']+[D[k]['elapsed']['p95'] for k in cols]
q=['# A6 开发集定点复核','', (R/'FINDINGS.md').read_text(), '## 同口径质量与成本']
for cols in [['A2','A4','C3-Unlimited','C3-4K','C3-2K'],['A5-Off','A5-Think','C4-Unlimited','C4-2K','C4-1K']]:
    tab(q,'指标 '+' '.join(cols),comp(cols,cols[0]=='A2'))
q+=['## 边界分层','按首个结束标记的零基位置是否达到预算减一分层。分母为该层命题次数，相同步的多道命题分别计数。长输入及困难样本更易触发，不能据此推断因果。']
tab(q,'配置 组别 完整/机会 指定失真/机会 指定干扰/机会',([k,b,f"{z.get('1',0)}/{z['total']}",*[f"{z.get(i,0)}/{z[i+'_n']}" if i+'_n' in z else '—' for i in ['distort','noise']]] for k in order[2:] for b,z in S[k]['conditional'].items()))
q+=['## 记录抽样','沿用固定位置与遍号，以及每条轨迹独立的记录随机种子。按原文及对应文档回查，Y 是、N 否、? 存疑。相关性按该条本身能否帮助定位或排除具体候选、关系、条件判断。只报告抽查，不外推。']
spots=list(csv.DictReader(open('SPOT_REVIEW.tsv'),delimiter='\t'))
tab(q,'配置 条数 忠实Y/N/? 相关Y/N/? 来源Y/N/?',([k,len(rows),*['/'.join(str(sum(x[f]==v for x in rows)) for v in 'YN?') for f in ['faithful','relevant','supported']]] for k in order if k[1]=='3' for rows in [[r for r in spots if r['arm']==k]]))
q+=['2K 抽查中，第 7 条将英文 words 写成“字”，严格按计量单位不符处理。第 13 条出现的另一种拼写在原文中只有名字，补齐姓氏的写法存疑。','',
'逐项记录见 [C3](C3_REVIEW.tsv)、[C4](C4_REVIEW.tsv)、[抽样](SPOT_REVIEW.tsv)。遵守 [C3 规则](FROZEN_C3/PROTOCOL.md) 和 [C4 规则](FROZEN_C4/PROTOCOL.md)。按命题定位相关片段并复看有疑义的正文。字符定位只用于查找，判定由复核给出。C4 若无正文，两项均记遗漏。标签文件记录差异，逐项判表列全所有结果。']
(R/'QUALITY.md').write_text('\n'.join(q)+'\n')
idle=read(R/'GPU_IDLE.json')
report=['# A6 固定思考预算实验','',q[2].split('\n\n')[0],'','[质量与逐项对照](QUALITY.md) · [完整链](COMBINED/CHAINS) · [账本](COMBINED/LEDGERS) · [逐请求成本、尾部及异常](COST.json) · [服务配置](CONFIG.json) · [释放回执](GPU_IDLE.json)','',
'## 兼容性预检',
'实际环境 vLLM 0.19.1。ChatCompletionRequest 在 chat_completion/protocol.py 第 183 行声明 thinking_token_budget，第 519 行传给 SamplingParams。原服务只设 qwen3 解析器。新增独立 ReasoningConfig，模型模板保持不动。开始标记 248068 后接换行 198，结束标记 248069。服务返回 token_ids，逐次记录结束位置。见 [vLLM 文档](https://docs.vllm.ai/en/v0.19.1/features/reasoning_outputs/) 与 [兼容性问题](https://github.com/vllm-project/vllm/issues/39573)。',
'',
'MTP=2 时，v1/sample/rejection_sampler.py 的草稿校验只对 MinTokensLogitsProcessor 调用专门处理，不能保证 ThinkingTokenBudgetLogitsProcessor 逐词生效。64 预算的三条在 1119、7909、9841 后结束思考，另一条耗尽 81732 个生成 token，空正文。停止该服务。无 MTP 单标记服务在 C4 2K 的 15 S1 先后两次输出结束标记，第一次后仍继续分析。qwen3 以首个标记切分，导致正文混入推理。',
'',
'独立兼容服务 sep 关闭 MTP，用原生模板的完整分隔符 `</think>` 加两个换行（248069、271）作为结束序列。12 条有预算和 4 条无预算预检均有单个结束标记及非空正文。仅改变服务端分隔配置，未改用户消息或模板。M0 的各次尝试全部单列，不择优替换。',
'',
'原始请求及响应在各组 RAW_M2IND 内，MARKERS.json 记录边界，TOKENS.json 记录分字段计数。模板中的换行已计入预算，结束标记前生成数通常为预算减一。按首个结束标记估计触及边界，不能区分恰好自然结束。推理和正文沿用各自重新分词，边界和特殊 token 导致两者之和与服务总生成量有差额。']
pre=[k for k in D if k.startswith('M0/')]
tab(report,'预检 调用 输入 思考 正文 总生成 秒 失败 MTP接受/草稿',([k,d['calls'],*cost(d),d['wall'],d['failed'],str(d['metrics']['mtp_accepted_tokens'])+'/'+str(d['metrics']['mtp_draft_tokens'])] for k in pre for d in [D[k]]))
report+=['## 正式组与同配置对照','常驻作业 214928。每组 20 条两遍，C4 跳过无后续的 10 处。Qwen3.8-27B 双 TP2、每副本并发 16、CUDA Graph 512、前缀缓存开启，按组及遍独立缓存盐，温度 0.6、top-p 0.95，请求不传 seed，服务 seed 0。每次 max_tokens 为 98304 减真实输入长度。核对两套历史清单 480 和 1586 项，逐请求比对两条消息。仅对照和四个预算组各跑一次，不限预算组也不补采。吞吐按总生成量除独立墙钟，尾等按第 ceil(95%×请求数) 条完成至末条完成计算。']
tab(report,'配置 次数 输入 思考 正文 总生成 墙钟秒 Token/s 平均秒 中位秒 P90 P95 最长秒 尾等秒',([k,d['calls'],*cost(d),d['wall'],d['tokens_per_sec'],*[d['elapsed'][t] for t in ['mean','median','p90','p95','maximum']],d['after95']] for k in order for d in [D[k]]))

def pct(v,n):return f'{v}/{n} ({v/n:.1%})'
def fr(v):return '/'.join(f'{i:.2%}' for i in v)
report+=['## 思考长度和结束位置','按结束标记位置分组。边界区间为预算减一到预算加三，另列实际超过名义值的位置差。分位数用最近秩，中位数取中间值。']
tab(report,'组 思考均值 中位 P90 P95 最大 边界估计 提前估计 超额位置差×次数 边界后接口失败',([k,*[d['reasoning'][t] for t in ['mean','median','p90','p95','maximum']],*[pct(d['boundary'].get(i,0),d['calls']) if k in order[2:] else '—' for i in ('boundary','early')],str(d['over_nominal']) if d['over_nominal'] else '无',d['failed_after_limit']] for k in order for d in [D[k]]))
report+=['依服务端生成 ID 计算，首个结束标记前的生成长度没有超出预算。把思考文本独立再分词会改变边界或空白的切分，以下单列两种计数。后者沿用历史成本口径。']
tab(report,'组 标记前总数 再分词总数 再分词超额次数 最大超额 达界但分隔异常',([k,sum(r['end_index'] for r in rr),sum(r['reasoning'] for r in rr),sum(r['reasoning']>r['budget'] for r in rr),max(0,max(r['reasoning']-r['budget'] for r in rr)),sum(r['budget_class']=='boundary' and (r['num_end']!=1 or r['tags_in_body']) for r in rr)] for k in order[2:] for rr in [D[k]['requests']]))
report+=['## 资源和异常','KV 是每 2 秒从两副本采到的占用比例，按副本分列。正式组关闭 MTP，接受率不适用。重行数按正文非空去空白行重复次数统计，连续重复要求长度 80 至 400 字符的片段在正文连续出现至少三次。重复标题、空值模板也会计入重行。']
tab(report,'组 KV均值 KV峰值 重试 失败 截断 空正文 重行 连续重复 正文标签 结束数异常 解析有提示',([k,fr(d['metrics']['mean_kv_fraction']),fr(d['metrics']['peak_kv_fraction']),*[d[t] for t in 'retries failed truncated empty duplicate_lines repeat80 tags_in_body'.split()],sum(r['num_end']!=1 for r in d['requests']),sum(bool(r['issues']) for r in d['requests'])] for k in order for d in [D[k]]))
tab(report,'组 最慢请求 输入 思考 正文 秒 有效文号/记录数',([k,r['id'],r['input'],r['reasoning'],r['content'],r['elapsed'],f"{d['valid_id']}/{d['records']}" if k[1]=='3' else '—'] for k in order for d in [D[k]] for r in d['tail'][:1]))
report+=['四组首个标记均未超额，无截断、空正文或重试，但 C3-2K 有 1/262 个到界请求在首次结束后继续分析，混入正文。4K 和两组 C4 到界后此类异常均为 0。第一标记位置相对预算为 −1 或 0。思考重复详见 [明细](REASONING_REPEATS.json)。','## 成本归因','相同的无 MTP 服务上，以不限预算组为参照估算预算收益。与历史 A4、A5 开思考的净差同时受推测解码与采样路径影响。新旧不限预算对照未固定逐请求随机数，不能把墙钟差全部归因于 MTP。']
tab(report,'组 对历史省秒 对历史省% 对同期省秒 对同期省% 对历史总生成减少',([k,h['wall']-d['wall'],f"{1-d['wall']/h['wall']:.2%}",u['wall']-d['wall'],f"{1-d['wall']/u['wall']:.2%}",h['completion']['total']-d['completion']['total']] for k in order for d,h,u in [(D[k],D['A4' if k[1]=='3' else 'A5-Think'],D[k[:2]+'-Unlimited'])]))
report+=['同期 C4 无上限组有一条耗尽 87,304 个生成 token，正文为空。尾部等待占整组 '+f"{D['C4-Unlimited']['after95']/D['C4-Unlimited']['wall']:.1%}。该次仍计入全部成本与遗漏，不能把避开单条失控得到的加速倍数当成日常收益。",
'## 四列候选累计','复用 A5 第一列 48.94 秒、第二列 23.25 秒。下表为四列独立墙钟相加，未进行联合计时。节省相对 A5 前两列加 A4 第三列与 A5 第四列开思考。']
def combo(i,j):
    parts=[H['C1'],H['C2'],D[i],D[j]]
    return dict(C3=i,C4=j,**{m:sum(d[m]['total'] for d in parts) for m in metrics},sum_wall=sum(d['wall'] for d in parts))
cs=[combo('A4','A5-Think')]+[combo(i,j) for i in order[2:4] for j in order[4:]]
for a in cs:a['saving']=1-a['sum_wall']/cs[0]['sum_wall']
tab(report,'C3 C4 输入 思考 正文 总生成 累计秒 节省',([*list(z.values())[:-1],f"{z['saving']:.2%}"] for z in cs))
sel=read(R/'COMBINATION.json')
a=read(R/'ASSEMBLY.json')
report+=['## 交付与核验',f"预算组 1,364 次，同配置不限预算对照 682 次，工程预检 {sum(D[k]['calls'] for k in pre)} 次。两遍合计 {a['stage']} 行，跳过 {a['skip']} 处无后续生成。共 {a['evidence']} 条材料记录、{a['cog']} 条认知记录。保留原始结果，解析提示见 [ISSUES](ISSUES.json)。",
'',
'公开版 seal.py 和 seal_sep.py 的模型模板路径改由 QWEN_MODEL_DIR 指定，原运行指纹仍在 FREEZE.json，发布版另见 SHA256SUMS。FREEZE_pre.json 的 CONFIG.json 对应 CONFIG_pre.json。两个基线固定提交为 fbfe515ccbd4521647b0e599a58a777be48fda5e 和 8f058f12ef7026ae3513ac103abc08db6dc8c896。本次服务步骤已退出，四卡均为空闲读数，保留 214928。未改其他列、训练模块或模型环境。固定清单见 [FREEZE](FREEZE.json)，逐请求次序与成本见各组 DONE、MARKERS、TOKENS 和 COST.json。']
write(R/'SUMMARY.json',dict(calls=sum(D[k]['calls'] for k in order),planned=1364,controls=682,m0=sum(D[k]['calls'] for k in pre),combinations=cs,selected=sel,scores=S,assembly=a))
(R/'REPORT.md').write_text('\n'.join(report)+'\n')
print(cs)

