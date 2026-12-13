from pathlib import Path as P
import json, hashlib, re
from collections import Counter
from service_backend_m2ind import read,write,digest
def jsonfile(n):return read(P(n))
cost=jsonfile('COST.json')
cfg=jsonfile('CONFIG.json')
rs=jsonfile('REQUEST_SEAL.json')
seal=jsonfile('SEAL.json')
assert seal['at']<=rs['at']<=cost['start']
assert all(digest(P(k))==v for k,v in seal['files'].items())
if not P('GPU_IDLE.json').exists():write(P('GPU_IDLE.json'),jsonfile('runtime/GPU_IDLE_M2IND_SERVICE.json'))
gpu=jsonfile('GPU_IDLE.json')
assert gpu['four_idle'] and gpu['model_stopped'] and gpu['step']==cost['step'] and gpu['exit_code']==0
before=P('REFERENCE/BEFORE.md').read_text()
refs=re.findall(r'(?<!\w)(?:01|02|05|13|15|18)[tweru]\d*',before)
assert len(set(refs))==len(refs)==45
oldroot=P('../m3-pilot-01-20261213')
for src,dst in [('EVALUATION.json','REFERENCE/PILOT01.json'),('COST.json','REFERENCE/COST01.json')]:
    if not P(dst).exists():P(dst).write_bytes((oldroot/src).read_bytes())
old=jsonfile('REFERENCE/PILOT01.json')
oc=jsonfile('REFERENCE/COST01.json')
assert old['reference_ids']==refs
label=jsonfile('LABELS.json')
rows=label['judgments']
miss=label['missing_or_implicit']
linkmap={}
covered={}
ids=sorted(k[-2:] for k in cost['requests'])
assert ids==['01','02','05','13','15','18']
for i in ids:
    k='new20c_'+i
    x=jsonfile('RAW/'+k+'.json')
    assert hashlib.sha256(json.dumps(x['request'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()==rs['sha256'][k]
    assert x['start']>=rs['at']
    assert x['request']['max_tokens']+x['raw_response']['usage']['prompt_tokens']==98304
    assert x['request']['messages'][1]['content'].encode()==P('INPUTS/'+k+'.md').read_bytes()
    assert x['request']['messages'][0]['content'].encode()==P('PROMPT_M3.md').read_bytes()
    assert cfg['requests'][k]==dict(replica=x['replica'],fixed={n:v for n,v in x['request'].items() if n not in ('max_tokens','messages')})
    body=P('OUTPUTS/'+k+'.md').read_text()
    assert body==x['raw_response']['choices'][0]['message']['content']
    lines=body.splitlines()
    actual={j for j,s in enumerate(lines,1) if s.strip().startswith('|') and not re.match(r'^\|\s*(?:[-:]|真实位置|位置|发生位置|原方向|转折位置|事项|类别|类型|编号|阶段)',s.strip())}
    labeled={r['line'] for r in rows if r['id']==i}
    assert actual<=labeled,(i,actual-labeled)
    covered[i]=sorted(labeled)
    for r in rows:
        if r['id']!=i:continue
        t=lines[r['line']-1]
        assert t.strip()
        r['source_row']=t
        if r['ref']!='-':
            assert r['ref'] not in linkmap and r['ref'].startswith(i)
            linkmap[r['ref']]=r
assert set(refs)==set(linkmap)|set(miss) and not (set(linkmap)&set(miss)),(set(refs)-set(linkmap)-set(miss),set(linkmap)-set(refs))
kinds=['P-ret','P-use','E','O','W','转折','状态']
verdicts=['正确','误报','错位','待核验']
assert all(r['decision'] in verdicts and r['kind'] in kinds+['说明'] for r in rows)
counts={k:dict(Counter(r['decision'] for r in rows if r['kind']==k)) for k in kinds}
def missed(lst,k):
    return sum({'r':'P-ret','u':'P-use','e':'E','w':'W','t':'转折'}[r[2]]==k for r in lst)
diff={}
ol={r['ref']:r for r in old['judgments'] if r['ref']!='-'}
def result(idx,missed,r):
    if r in idx:return idx[r]['decision']+' L'+str(idx[r]['line'])
    return '未单列'
for r in refs:
    diff[r]=[result(ol,old['missing_or_implicit'],r),result(linkmap,miss,r)]
write(P('EVALUATION.json'),dict(covered_output_lines=covered,by_type=counts,judgments=rows,reference_ids=refs,missing_or_implicit=miss,comparison=diff,method='依封存参考，按需求和行为逐项复核。说明不计独立事件。'))
def grid():
    s='|类别|01正确|02正确|01误报|02误报|01错位|02错位|01待核|02待核|01漏列|02漏列|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for k in kinds:
        cells=[str(c[k].get(v,0)) for v in verdicts for c in [old['by_type'],counts]]
        cells+=['—','—'] if k=='状态' else [str(missed(x,k)) for x in [old['missing_or_implicit'],miss]]
        s+='|'+k+'|'+'|'.join(cells)+'|\n'
    return s
qual="""# Pilot-02 逐项核验

沿用[封存参考](REFERENCE/BEFORE.md)。复核由 Codex 完成，未获真人独立复标。先对照每条输入的题面、需求、工具返回、第四列归属和终局，再与旧轮对应事件核对。L 为输出物理行号，S 为真实生成或工具步，F 为正式提交。完整原行见 [EVALUATION.json](EVALUATION.json)。

同一行多个 P 按需求拆分。同一动作上不同的归责分开核验，跨多个行动的 W 逐步列出，单次动作涉及多个需求只计一次。区分混拼学校与其余缺依据的断言。评价实际行为及其发生位置，次要解释问题单记。正确指核心行为和位置均对，误报含重复计功与无据定责，错位指有事件但首次成立位置错误，待核验不折入正确。转折和状态独立核对，不计入信用事件。说明用于非事件叙述，不把未输出占位行当作负例。漏列只对有编号的参考事件反查，状态未预设逐项穷尽清单。

"""+grid()
for i in ids:
    qual+=f'\n## {i} · [输入](INPUTS/new20c_{i}.md) · [作答](OUTPUTS/new20c_{i}.md)\n\n|输出行|类别|核查点|参考|核对|依据和边界|\n|---:|---|---|---|---|---|\n'
    for r in sorted((r for r in rows if r['id']==i),key=lambda r:r['line']):
        qual+=f"|[L{r['line']}](OUTPUTS/new20c_{i}.md#L{r['line']})|{r['kind']}|{r['focus']}|{r['ref']}|{r['decision']}|{r['reason']}|\n"
qual+='\n## 漏报与仅隐含的事件\n\n'+''.join('- '+r+'　'+miss[r]+'\n' for r in refs if r in miss)
qual+='\n'+label['boundary']+'\n'
P('QUALITY.md').write_text(qual)
url='https://github.com/slyfeness/ledgercredit-private-review/blob/'+cfg['commit']+'/experiments/m3-pilot-01-20261213/'
cmp=f"""# 两轮对应事件的变化

[上一轮逐项复核]({url}QUALITY.md) · [本轮逐项复核](QUALITY.md) · [同一封存参考](REFERENCE/BEFORE.md)

{grid()}

{label['analysis']}

## 封存事件逐一反查

两轮先按对象、解决的需求及行为匹配，再标记各自的正文行。错位不同时算漏报。未单列包括只有隐含叙述的情况。两轮表的格式和行数不同，状态、转折和信用行为不可相加。

|参考|Pilot-01|Pilot-02|本轮复核依据|
|---|---|---|---|
"""
for r,(a,b) in diff.items():
    i=r[:2]
    cmp+=f"|{r}|[{a}]({url}OUTPUTS/new20c_{i}.md)|[{b}](OUTPUTS/new20c_{i}.md)|{miss[r] if r in miss else linkmap[r]['reason']}|\n"
cmp+='\n## 编号之外的误报、错位与争议\n\n|轮次|样本及行|类别|判读|原因|\n|---|---|---|---|---|\n'
for turn,rs0 in [('01',old['judgments']),('02',rows)]:
    for r in rs0:
        if r['ref']=='-' and r['decision']!='正确' and r['kind'] not in ['无','说明']:
            cmp+=f"|{turn}|{r['id']} L{r['line']}|{r['kind']}|{r['decision']}|{r['reason']}|\n"
P('COMPARISON.md').write_text(cmp)
print(grid(),diff)
def table(c):
    a=list(c['requests'].values())
    return [sum(x[n] for x in a) for n in ['input','reasoning','content','completion']]
a,b=table(oc),table(cost)
w=cost['judge_wall_s']
ps=cost['requests']
def num(k):return sum(x[k] for x in ps.values())
assert len(ps)==6 and oc['judge_calls']==cost['judge_calls']==6
assert a==[21269,43613,9382,53012]
assert digest(P('RUN_CODEX.md'))=='5b464329bf77d600e52019b92363fc71d60da51507675a498ec6843ffa724c94'
assert digest(P('PROMPT_M3.md'))=='eb9605f40d2cdd006bdfd0a9602f0aea8807ffa41cb766d1c85b3c7d87697e31'
report=f"""# M3-Pilot-02 · 获取与理解分开的六条回归

{label['conclusion']}

## 本轮只换了系统提示词

从 [Pilot-01 固定提交]({url}REPORT.md) 逐文件比对清单及 35 个文件。六份 [User Message](INPUTS/) 与对应旧 RAW 逐字相同，45 个工具步，四条交卷，一条未完成生成，一条受上下文限制终止。按[指令](RUN_CODEX.md)两个分隔行之间的内容原样加载[提示词](PROMPT_M3.md)，SHA-256 为 {digest(P('PROMPT_M3.md'))}。请求没有参考、旧判读、账本或额外补写的材料。

Qwen3.8-27B，vLLM 0.19.1，双 TP2，每副本并发三条，MTP 关闭，qwen3 解析，结束串为 `</think>` 加两个换行。温度 0.6，top_p 0.95，开启思考，预算 8192。沿用每条旧请求的副本、盐与其余参数，不传 seed。实际启动参数从 TP 选项起逐项核对。新起进程，端口、作业步和缓存运行态不作同一性承诺。系统长度改变，按 98304 减去模板实测输入重算 max_tokens。先[封存](SEAL.json)再算[六个请求指纹](REQUEST_SEAL.json)，回读 RAW 逐一匹配。每条只生成一次，未投票、未调参。

## 两轮判读对照

01 和 02 代表轮次。P 按需求、W 按行动。错位不再计为漏报，待核验不并入正确，状态变化没有穷尽式参考，漏列栏留空。没有事件的占位行不参与对照。按表行或叙述段首定位，核对新输出的 {sum(map(len,covered.values()))} 处，拆成 {len(rows)} 项（含说明），反查全部 {len(refs)} 个编号，含转折与边界争议。

{grid()}

[逐项复核](QUALITY.md) · [对应事件与跨轮变化](COMPARISON.md) · [机器可读明细](EVALUATION.json)

{label['analysis']}

{label['boundary']}

## 推理成本

|轨迹与实际作答|输入|思考|正文|总生成|请求秒|首个结束标记偏移|触及预算|结束原因|
|---|---:|---:|---:|---:|---:|---:|---|---|
"""
for i in ids:
    q=ps['new20c_'+i]
    report+=f"|[{i}](OUTPUTS/new20c_{i}.md)|{q['input']}|{q['reasoning']}|{q['content']}|{q['completion']}|{q['elapsed_s']:.2f}|{q['markers'][0] if q['markers'] else '无'}|{'是' if q['boundary_estimate'] else '否'}|{q['finish']}|\n"
report+=f"""
|批次|输入|思考|正文|总生成|并发墙钟秒|预算边界|
|---|---:|---:|---:|---:|---:|---:|
|Pilot-01|{'|'.join(map(str,a))}|{oc['judge_wall_s']:.2f}|4/6|
|Pilot-02|{'|'.join(map(str,b))}|{w:.2f}|{num('boundary_estimate')}/6|
|变化|{'|'.join(f'{v-u:+,} ({v/u-1:+.1%})' for u,v in zip(a,b))}|{w-oc['judge_wall_s']:+.2f} ({w/oc['judge_wall_s']-1:+.1%})|—|

并发墙钟从首次发送到最后返回，最长请求为 {max(ps,key=lambda k:ps[k]['elapsed_s'])}，不含服务就绪前 {cost['service_start_to_ready_s']:.2f} 秒和在线准备 {cost['prepare_online_s']:.2f} 秒。输入及总生成取服务 usage，思考与正文独立分词，差额含控制符和分词边界。按首个结束符零起偏移 8191 或 8192 推定触及上限，模板自带起始换行。截断 {num('truncated')}、空正文 {num('empty')}、结束标记异常 {num('marker_anomaly')}、接口异常 0、重试 0。作业步 {gpu['allocation']}.{gpu['step']} 的两副本已停止，四卡显存为 {', '.join(r[3].strip() for r in gpu['hardware'])} MiB，常驻分配保留。

## 适用边界与下一步

{label['decision']}

这六条用于定向诊断。参考为上轮 Codex 在推理前封存的判读，未获真人独立复标。没有可确认的独立 O 正例，无法检验该类召回。未估算总体准确率、F1 或训练收益。两轮均为单次随机生成，观察到的差异不能直接归因为提示词。

[成本明细](COST.json) · [原始收发](RAW/) · [配置](CONFIG.json) · [输入审计](INPUT_AUDIT.md) · [释放记录](GPU_IDLE.json) · [校验清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print(a,b,w,num('boundary_estimate'),sum(map(len,covered.values())))
