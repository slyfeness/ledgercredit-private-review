"""Postflight. Check raw replies, call the frozen mapper and report engineering counters only."""
import hashlib,json,re,shutil,csv
from collections import Counter
from pathlib import Path as P
from datetime import datetime,timezone
from service_backend_m2ind import read,write,digest
from mapping import tables
def data(name):return read(P(name+'.json'))
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='milliseconds')
def signature(q):
    return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fixed(q):return {k:v for k,v in q.items() if k not in ('messages','max_tokens')}
base=P('../m3-pilot-07-20261213')
cfg=data('CONFIG')
seal=data('SEAL')
rs=data('REQUEST_SEAL')
logs=data('LOCATIONS')
cost=data('COST')
arm=cost['arms']['08']
assert arm['judge_calls']==len(arm['requests'])==cost['judge_calls']==9 and cost['retries']==0
assert set(arm['requests'])==set(logs)==set(rs['sha256']['08'])
assert seal['at'] < rs['at'] <= arm['start']
assert all(digest(P(n))==v for n,v in seal['files'].items())
assert digest(base/'SHA256SUMS')==cfg['baseline_manifest_sha256']
assert digest(P('mapping.py'))==cfg['mapping_sha256']==digest(base/'mapping.py')
assert digest(P('LOCATIONS.json'))==digest(base/'LOCATIONS.json')
previous=(base/'PROMPT_M3.md').read_text()
system=P('PROMPT_M3.md').read_text()
assert system==previous and P('PROMPT_M3.md').read_bytes()==(base/'PROMPT_M3.md').read_bytes()
assert digest(P('PROMPT_M3.md'))==cfg['prompts']['08']
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
idle=data('GPU_IDLE')
assert idle['four_idle'] and idle['model_stopped'] and idle['exit_code']==0 and idle['step']==cost['step'] and idle['allocation']==cost['allocation']
assert [r[-1].strip() for r in csv.reader(P('runtime/GPU_BEFORE.csv').read_text().splitlines())]==[r[3].strip() for r in idle['hardware']]
stats={}; ids=set(); rows=[]; flags=[]; total=Counter(); times=[]
P('MAPPED_OUTPUTS').mkdir(exist_ok=True)
for k,log in logs.items():
    raw=data('RAW/'+k)
    old=read(base/'RAW'/(k+'.json'))
    req=raw['request']
    assert signature(req)==rs['sha256']['08'][k]
    expected=old['request'].copy()
    assert expected.pop('thinking_token_budget')==8192 and expected==req
    assert signature(req)==cfg['expected_requests'][k]
    assert fixed(req)==cfg['requests'][k]['fixed']
    assert raw['replica']==old['replica']==cfg['requests'][k]['replica']
    assert req['messages']==[{'role':'system','content':system},old['request']['messages'][1]]
    assert req['messages'][1]['content'].encode()==P('INPUTS',k+'.md').read_bytes()==(base/'INPUTS'/(k+'.md')).read_bytes()
    obj=raw['raw_response']
    assert obj['id']!=old['raw_response']['id'] and obj['id'] not in ids and len(obj['choices'])==1
    ids.add(obj['id'])
    ch=obj['choices'][0]
    message=ch['message']
    path=P('OUTPUTS',k+'.md')
    assert path.read_bytes()==(message.get('content') or '').encode()
    z=arm['requests'][k]
    assert len(message.get('reasoning') or message.get('reasoning_content') or '')==z['reasoning_chars']
    assert z['input']==obj['usage']['prompt_tokens']==cfg['context']-req['max_tokens']
    assert z['completion']==obj['usage']['completion_tokens']==len(ch['token_ids'])
    assert z['finish']==ch['finish_reason'] and [i for i,x in enumerate(ch['token_ids']) if x==248069]==z['markers']
    assert raw['end']-raw['start']==raw['elapsed_s']==z['elapsed_s']
    times.append((raw['start'],raw['end']))
    tab=tables(path.read_text(),log)
    mapped=P('MAPPED_OUTPUTS',k+'.json')
    write(mapped,dict(tab,arm='08',key=k,output_sha256=digest(path),log_sha256=log['log_sha']))
    saved=read(mapped)
    assert all(saved[a]==v for a,v in tables(path.read_text(),log).items())
    counts=Counter({key:z[key] for key in ('input','reasoning','content','completion','autonomous_end','truncated','empty','marker_anomaly','context_limit','body_truncated')})
    counts.update(unparsed=len(tab['unparsed']),outside=len(tab['outside']),two_headers=int([h['section'] for h in tab['headers']]==['events','states']))
    for section in ('events','states'):
        counts[section]=len(tab[section])
        counts[section+'_flagged']=0
        for row in tab[section]:
            loc=row['location']
            assert row['raw']==path.read_text().splitlines()[row['line']-1]
            if loc['issues']:
                assert loc['unit'] is None
                counts[section+'_flagged']+=1
                flags.append(f"|[{k} L{row['line']}](MAPPED_OUTPUTS/{k}.json)|{section}|{loc['raw'].replace('|','&#124;')}|{', '.join(loc['issues'])}|")
            else:assert loc['unit'] and loc['candidates']==[loc['unit']]
    for section in ('unparsed','outside'):
        for row in tab[section]:
            flags.append(f"|[{k} L{row['line']}](MAPPED_OUTPUTS/{k}.json)|{section}|见原文|保留原行|")
    z.update(max_tokens=req['max_tokens'],total_tokens=z['input']+z['completion'],actual_generated_before_end=z['markers'][0] if z['markers'] else None,structure={n:counts[n] for n in ['events','states','events_flagged','states_flagged','two_headers','unparsed','outside']})
    assert z['total_tokens']==obj['usage']['total_tokens']
    assert z['context_limit']==(z['total_tokens']==98304)
    total.update(counts)
    stats[k]=dict(counts,request_sha256=signature(req),response_id=obj['id'],raw_sha256=digest(P('RAW',k+'.json')),finish=z['finish'],max_tokens=req['max_tokens'])
    rows.append(f"|[{k}](OUTPUTS/{k}.md)|{raw['replica']}|{z['input']}|{z['reasoning']}|{z['content']}|{z['completion']}|{z['elapsed_s']:.2f}|{int(z['autonomous_end'])}|{z['finish']}|{int(z['context_limit'])}|{int(z['body_truncated'])}|{int(z['empty'])}|{counts['events_flagged']}/{counts['events']}|{counts['states_flagged']}/{counts['states']}|{counts['unparsed']}|")
assert len(ids)==9 and min(x for x,_ in times)==arm['start'] and max(x for _,x in times)==arm['end']
assert cost['judge_wall_s']==arm['judge_wall_s']==arm['end']-arm['start']
write(P('STRUCTURE.json'),dict(requests=stats,total=total))
t=total
ref='https://github.com/slyfeness/ledgercredit-private-review/tree/'+cfg['baseline']+'/experiments/m3-pilot-07-20261213/'

from statistics import mean,median
prev=read(base/'COST.json')['arms']['07']
def summarize(batch):
    rr=list(batch['requests'].values())
    values=[i['reasoning'] for i in rr]
    d={k:sum(x[k] for x in rr) for k in ['input','reasoning','content','completion','empty','truncated']}
    d.update(total_tokens=d['input']+d['completion'],mean_reasoning=mean(values),median_reasoning=median(values),max_reasoning=max(values),mean_latency_s=mean(x['elapsed_s'] for x in rr),sum_latency_s=sum(x['elapsed_s'] for x in rr),judge_wall_s=batch['judge_wall_s'],completion_tps=d['completion']/batch['judge_wall_s'])
    return d
a=summarize(prev);b=summarize(arm)
assert a['input']==b['input'] and set(prev['requests'])==set(arm['requests'])
b.update({k:t[k] for k in ('autonomous_end','context_limit','body_truncated','marker_anomaly')})
b['marker_above_8192']=sum(bool(r['markers'] and r['markers'][0]>8192) for r in arm['requests'].values())
cost.update(summary=b,reference_07=a)
write(P('COST.json'),cost)
def val(v):return f'{v:.2f}' if isinstance(v,float) else str(v)
def line(name,k):
    return f"|{name}|{val(a[k])}|{val(b[k])}|{val(b[k]-a[k])}|"+(f"{(b[k]/a[k]-1)*100:+.2f}%" if a[k] else '—')+'|'
labels=[('正式墙钟（秒）','judge_wall_s'),('输入 Token','input'),('思考 Token','reasoning'),('平均思考 Token','mean_reasoning'),('思考中位数','median_reasoning'),('最长思考 Token','max_reasoning'),('正文 Token','content'),('总生成 Token','completion'),('输入和生成总计','total_tokens'),('单请求平均秒','mean_latency_s'),('合计请求秒（含并发重叠）','sum_latency_s'),('生成 Token/秒','completion_tps'),('截断','truncated'),('空正文','empty')]
comp=f"""# Pilot-07 与 Pilot-08 工程成本

[对照组成本]({ref}COST.json)取自固定提交，未重跑。两次均为相同九条轨迹，每副本并发 3，墙钟从首个请求发出算到最后一个请求返回。下表差值为 08 减 07。百分比以 07 为基准。

|指标|07 · 8192|08 · 未指定预算|差值|相对变化|
|---|---:|---:|---:|---:|
"""+'\n'.join(line(*pair) for pair in labels)+"""

|轨迹|输入|07 思考|08 思考|07 正文|08 正文|07 生成|08 生成|07 秒|08 秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""
for k,r in arm['requests'].items():
    old=prev['requests'][k]
    assert old['input']==r['input']
    comp+=f"|{k}|{r['input']}|"+'|'.join(val(v[n]) for n in ('reasoning','content','completion','elapsed_s') for v in (old,r))+'|\n'
comp+='\n思考与正文均按两个原始字符串分别重分词，总生成取服务 usage，包含控制标记及分词边界差异。两次均未传 seed，单次观测不估计方差，不作语义比较。\n'
P('COMPARISON.md').write_text(comp)
probe=data('BUDGET_PROBE')
assert all(row['sampling'] is None and row['request'] is None and row['logits_unchanged'] and not row['budget_states'] for row in probe['probe'].values())
audit=f"""# 取消思考预算的核验

九条实际请求逐条与 Pilot-07 固定请求比对，均只删除 thinking_token_budget。请求体没有该字段，没有提供替代上限。服务启用思考并保留原解析器和结束序列。每条 max_tokens 等于 98304 减原模板输入 Token 数。另移除了客户端 1800 秒读取超时，以免先于上下文用尽而中断。服务启动参数不变。

## 安装环境

- vLLM {probe['vllm']} 的 entrypoints/openai/chat_completion/protocol.py 第 183、519 行将预算默认设为 None 并传给 SamplingParams。sampling_params.py 第 288、313、354 行保留 None。v1/engine/input_processor.py 第 102 行只在预算非空时检查相应配置。
- v1/sample/logits_processor/builtin.py 第 494–503 行对非空预算创建追踪状态，无预算则移除该槽的状态。第 524–550 行无状态时原样返回 logits，只有受控的 in_end 状态会强制写入结束序列。
- 服务保留 reasoning_config 和 qwen3 解析器，用 [/tokenize] 在两个本地副本分别核对模板结尾为 [248068, 198] 及结束序列为 [248069, 271]。单独指定起止标记不会给无预算请求创建计数器。reasoning/qwen3_reasoning_parser.py 第 75–94 行处理响应中的思考边界。关闭 MTP，开启前缀缓存，未注入其他停止词。
- 模板默认 reasoning_effort 为 xhigh，生成前缀为 <think> 后接换行。保持原模板，不额外设置 effort。chat_template.jinja、模型配置与 tokenizer 配置未发现思考长度字段。启动沿用 --generation-config vllm，模型 generation_config.json 无额外生成长度限制，EOS 列表为 {probe['eos']}，不含思考结束标记 248069。

## 离线与现场复核

[CPU 自检](budget_probe.py)对每份基线请求分别构造带预算及删除预算的真实协议类、采样参数与预算处理器。先验证旧请求建立 8192 计数，再在同一槽加入新请求，9/9 的请求与采样预算均为 None，状态数为零，处理器未改动测试 logits。未加载模型，未发送推理请求。源码和模板指纹见[审计明细](BUDGET_PROBE.json)。

正式推理中有 {b['marker_above_8192']}/9 条首个结束标记的零基偏移超过 8192。仅当无强制预算、生成序列中出现单一结束标记并且正文无额外思考标签时，将其记录为可确认的自主结束。原始结束原因与偏移逐条见 [COST.json](COST.json)。限制仅为总上下文，不保证模型一定生成正文。

|轨迹|输入|剩余生成空间|结束标记偏移|自主结束|终止原因|耗尽上下文|正文截断|正文缺失|
|---|---:|---:|---|---|---|---|---|---|
"""
for k,r in arm['requests'].items():
    audit+=f"|{k}|{r['input']}|{r['max_tokens']}|{r['markers']}|{r['autonomous_end']}|{r['finish']}|{r['context_limit']}|{r['body_truncated']}|{r['body_missing']}|\n"
P('BUDGET_AUDIT.md').write_text(audit.replace('<think>','<code>&lt;think&gt;</code>').replace('[/tokenize]','/tokenize'))
report=f"""# M3-Pilot-08 运行记录

九条原始输入各请求一次，正式墙钟 {b['judge_wall_s']:.2f} 秒，对照组为 {a['judge_wall_s']:.2f} 秒。可确认自主结束思考 {t['autonomous_end']}/9，耗尽上下文 {t['context_limit']} 次，正文截断 {t['body_truncated']} 次，正文缺失 {t['empty']} 次。接口异常 0，重试 0。

[运行指令](RUN_CODEX.md) · [冻结输入](INPUTS/) · [输入核验](INPUT_AUDIT.md) · [系统提示词](PROMPT_M3.md) · [Pilot-07]({ref}) · [配置](CONFIG.json) · [差异](CONFIG_DIFF.md) · [预算核验](BUDGET_AUDIT.md)

同一份 Qwen3.8-27B 权重与 vLLM 0.19.1 双 TP2 服务配置，MTP 关闭，前缀缓存开启，temperature 0.6，top_p 0.95，未传 seed。按搜索步数降序，每副本并发 3。九条请求在发送前及保存后均与基线逐字段核对，仅删除思考预算字段。系统消息 SHA-256 为 {cfg['prompts']['08']}。

服务启动与就绪 {cost['service_start_to_ready_s']:.2f} 秒，在线准备 {cost['prepare_online_s']:.2f} 秒，均未计入正式墙钟。正式起止 UTC 时间为 {stamp(arm['start'])} 至 {stamp(arm['end'])}。

输入 {b['input']}，思考 {b['reasoning']}，正文 {b['content']}，总生成 {b['completion']}，输入加生成 {b['total_tokens']} Token。每条思考平均 {b['mean_reasoning']:.2f}，中位数 {b['median_reasoning']}，最大值 {b['max_reasoning']}。两轮按相同分词与 usage 口径核对。

[原始请求与响应](RAW/) · [原始正文](OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [成本](COST.json) · [对照表](COMPARISON.md) · [结构统计](STRUCTURE.json)

## 解析与映射

沿用 Pilot-07 原程序。结束标记异常 {t['marker_anomaly']} 条，双表头齐全 {t['two_headers']}/9，未解析表行 {t['unparsed']} 行，表外非标题行 {t['outside']} 行。事件定位、状态定位两栏表示无法唯一映射行数 / 该表行数。程序保留原行与候选，不修改作答，不进行语义评价。布尔列用 1 表示是，0 表示否。

|轨迹|副本|输入|思考|正文|生成|秒|自主结束|终止|耗尽|正文截断|缺正文|事件定位|状态定位|未解析|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+"""

## 异常明细

"""+('|文件行号|表|原始位置|原因|\n|---|---|---|---|\n'+'\n'.join(flags) if flags else '未发现无法唯一定位或解析的表行。')+f"""

## 停服

本次服务步 {idle['allocation']}.{idle['step']} 正常结束，四卡显存恢复至 {', '.join(x[3].strip() for x in idle['hardware'])} MiB。常驻分配保留。[停服核验](GPU_IDLE.json) · [文件清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print('Verified',dict(total),b,len(flags))

