"""Postflight. Check raw replies, call the frozen mapper and report engineering counters only."""
import hashlib,json,re,shutil,csv
from collections import Counter
from pathlib import Path as P
from datetime import datetime,timezone
from service_backend_m2ind import read,write,digest
from mapping import tables
from split import convert,EVENTS,STATES
from statistics import mean,median
def data(name):return read(P(name+'.json'))
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='milliseconds')
def signature(q):
    return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fixed(q):return {k:v for k,v in q.items() if k not in ('messages','max_tokens')}
base=P('../m3-pilot-08-20261213')
cfg=data('CONFIG')
seal=data('SEAL')
rs=data('REQUEST_SEAL')
logs=data('LOCATIONS')
cost=data('COST')
arm=cost['arms']['09']
assert arm['judge_calls']==len(arm['requests'])==cost['judge_calls']==20 and cost['retries']==0
assert set(arm['requests'])==set(logs)==set(rs['sha256']['09'])
assert seal['at'] < rs['at'] <= arm['start']
assert all(digest(P(n))==v for n,v in seal['files'].items())
assert digest(base/'SHA256SUMS')==cfg['baseline_manifest_sha256']
assert digest(P('mapping.py'))==cfg['mapping_sha256']==digest(base/'mapping.py')
source=P('../m3-pilot-03-20261213')
assert digest(source/'SHA256SUMS')==cfg['input_manifest_sha256']
assert sum(v['steps'] for v in logs.values())==173
prevloc=read(base/'LOCATIONS.json')
assert len(prevloc)==9 and all(logs[k]==v for k,v in prevloc.items())
for folder in ('MAPPED_OUTPUTS','COMPATIBLE_OUTPUTS','CONVERSION_LOGS'):P(folder).mkdir(exist_ok=True)
issues=Counter(); kinds=Counter(); tails=Counter(); affected=set()
previous=(base/'PROMPT_M3.md').read_text()
system=P('PROMPT_M3.md').read_text()
assert P('PROMPT_M3.md').read_bytes()==P('RUN_CODEX.md').read_bytes().split(b'--- BEGIN ---\n\n')[1].split(b'\n\n--- END ---')[0]
assert digest(P('PROMPT_M3.md'))==cfg['prompts']['09']
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
idle=data('GPU_IDLE')
assert idle['four_idle'] and idle['model_stopped'] and idle['exit_code']==0 and idle['step']==cost['step'] and idle['allocation']==cost['allocation']
assert [r[-1].strip() for r in csv.reader(P('runtime/GPU_BEFORE.csv').read_text().splitlines())]==[r[3].strip() for r in idle['hardware']]
stats={}; ids=set(); rows=[]; flags=[]; total=Counter(); times=[]
P('MAPPED_OUTPUTS').mkdir(exist_ok=True)
for k,log in logs.items():
    raw=data('RAW/'+k)
    req=raw['request']
    assert signature(req)==rs['sha256']['09'][k]
    assert fixed(req)==cfg['requests'][k]['fixed'] and 'thinking_token_budget' not in req
    assert raw['replica']==cfg['requests'][k]['replica']
    assert req['messages']==[{'role':'system','content':system},{'role':'user','content':P('INPUTS',k+'.md').read_text()}]
    assert req['messages'][1]['content'].encode()==(source/'INPUTS'/(k+'.md')).read_bytes()
    if k in prevloc:
        old=read(base/'RAW'/(k+'.json'))
        assert req['messages'][1]==old['request']['messages'][1] and fixed(req)==fixed(old['request'])
    obj=raw['raw_response']
    assert obj['id'] not in ids and len(obj['choices'])==1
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
    body=path.read_bytes().decode()
    text,mapped,conv=convert(body,log)
    compat=P('COMPATIBLE_OUTPUTS',k+'.md')
    mappedfile=P('MAPPED_OUTPUTS',k+'.json')
    logfile=P('CONVERSION_LOGS',k+'.json')
    compat.write_text(text)
    shared=dict(key=k,output_sha256=digest(path),log_sha256=log['log_sha'],compatible_sha256=digest(compat))
    write(mappedfile,dict(mapped,**shared))
    write(logfile,dict(conv,**shared))
    assert read(logfile)==dict(conv,**shared)
    assert read(mappedfile)==dict(mapped,**shared)
    assert (text,mapped,conv)==convert(body,log)
    readback=tables(compat.read_text(),log)
    rawlines=body.splitlines()
    assert [r['raw'] for r in conv['rows']]==[r for r in rawlines if r.strip()]
    counts=Counter({x:int(z[x]) for x in ('input','completion','reasoning','content','truncated','empty','context_limit','marker_anomaly','autonomous_end','body_truncated')})
    counts['source_tables']=int(len(conv['headers'])==1)
    counts['issues']=len(conv['issues'])
    counts['location_issues']=sum(bool(r.get('location',{}).get('issues')) for r in conv['rows'])
    counts['latin_col_not_parsed']=sum(1 for r in conv['rows'] if 'stage_without_column' in r.get('location',{}).get('issues',[]) and re.search(r'(?i)\b(?:C|col)\s*[1-4]\b',r['location']['raw']))
    counts['readback_failed']=len(mapped['unparsed'])+len(mapped['outside'])
    kinds.update(r['cells'][0] for r in conv['rows'] if 'location' in r)
    for section,types in [('events',EVENTS),('states',STATES)]:
        expect=[r for r in conv['rows'] if 'location' in r and r['cells'][0] in types]
        counts[section]=len(expect)
        assert len(expect)==conv['projected'][section]
        assert [r[section+'_line'] for r in expect]==sorted(r[section+'_line'] for r in expect)
        counts[section+'_flagged']=sum(bool(r['location']['issues']) for r in expect)
        assert len(readback[section])==len(mapped[section])
        for orig,r in zip(readback[section],mapped[section]):
            assert all(r[key]==v for key,v in orig.items())
            assert r['raw']==text.splitlines()[r['line']-1]
            if not r['location']['issues']:
                assert r['location']['unit'] and r['location']['candidates']==[r['location']['unit']]
            else: assert r['location']['unit'] is None
    issues.update(conv['counts'])
    if conv['issues']:affected.add(k)
    for x in conv['issues']:
        flags.append(f"|[{k}](CONVERSION_LOGS/{k}.json)|{x['line'] or '—'}|{x['code']}|{x.get('previous','—')}|")
    tails[log['tail'] or 'none']+=1
    counts['total_tokens']=z['input']+z['completion']
    assert counts['total_tokens']==obj['usage']['total_tokens']
    z.update(max_tokens=req['max_tokens'],total_tokens=counts['total_tokens'],replica=raw['replica'],request_sha256=signature(req),structure=conv['counts'])
    total.update(counts)
    stats[k]=dict(counts,raw_sha256=digest(P('RAW',k+'.json')),response_id=obj['id'],issues=conv['counts'])
    rows.append(f"|[{k}](OUTPUTS/{k}.md)|{log['steps']}|{raw['replica']}|{z['input']}|{z['reasoning']}|{z['content']}|{z['completion']}|{z['elapsed_s']:.2f}|{z['finish']}|{counts['events']}|{counts['states']}|{counts['location_issues']}|{counts['issues']}|")
assert len(ids)==20 and min(x for x,_ in times)==arm['start'] and max(x for _,x in times)==arm['end']
assert cost['judge_wall_s']==arm['judge_wall_s']==arm['end']-arm['start']
assert total['issues']==sum(issues.values())
assert total['events']==sum(kinds[k] for k in EVENTS) and total['states']==sum(kinds[k] for k in STATES)
t=total
write(P('STRUCTURE.json'),dict(requests=stats,total=t,issues=issues,types=kinds,tails=tails))
agg={x:t[x] for x in ('input','completion','content','reasoning','total_tokens','truncated','empty','context_limit','autonomous_end','marker_anomaly')}
for field in ('input','reasoning','content','completion','elapsed_s'):
    values=[r[field] for r in arm['requests'].values()]
    agg['distribution_'+field]=dict(mean=mean(values),median=median(values),max=max(values),sum=sum(values))
agg['completion_tps']=t['completion']/arm['judge_wall_s']
cost['summary']=agg
cost['preflight']={'step':'214928.607','judge_calls':0,'outcome':'old input count guard, stopped before online request assembly','four_idle':True,'excluded_from_wall':True}
write(P('COST.json'),cost)
report=f"""# M3-Pilot-09 运行记录

20 条冻结输入覆盖 173 次搜索，每条完整请求一次。共 20 个独立响应，重试 0，正式墙钟 {cost['judge_wall_s']:.2f} 秒。自主结束思考 {t['autonomous_end']}/20，思考标记异常 {t['marker_anomaly']}，触及上下文 {t['context_limit']}，截断 {t['truncated']}，空正文 {t['empty']}。

[执行指令](RUN_CODEX.md) · [系统提示词](PROMPT_M3.md) · [相对 08 的差异](PROMPT_DIFF.md) · [配置](CONFIG.json) · [输入核验](INPUT_AUDIT.md) · [冻结输入](INPUTS/) · [位置索引](LOCATIONS.json)

## 执行与成本

两副本各 TP2，Qwen3.8-27B，vLLM 0.19.1，前缀缓存开启，关闭 MTP。各副本并发 3，按搜索步数降序排队，固定路由、缓存盐和 Pilot-08 一致。温度 0.6，top_p 0.95，不传 seed。开启思考，无额外预算，max_tokens 逐条等于 98304 减实际输入。沿用无客户端读取超时。服务端与模板指纹对照 [Pilot-08 的预算核验](https://github.com/slyfeness/ledgercredit-private-review/blob/{cfg['baseline']}/experiments/m3-pilot-08-20261213/BUDGET_AUDIT.md)。

服务启动 {cost['service_start_to_ready_s']:.2f} 秒，在线预检 {cost['prepare_online_s']:.2f} 秒，均不计入正式墙钟。正式请求从 {stamp(arm['start'])} 到 {stamp(arm['end'])}。输入 {t['input']:,}，思考 {t['reasoning']:,}，正文 {t['content']:,}，总生成 {t['completion']:,}，输入加生成 {t['total_tokens']:,} Token。思考与正文分开重分词，服务端总生成数含控制标记及分词边界差异。逐条核对请求摘要、输入原文、生成 ID 数、服务用量和未改写的正文。

[原始请求及响应](RAW/) · [原始正文](OUTPUTS/) · [兼容表](COMPATIBLE_OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [转换日志](CONVERSION_LOGS/) · [成本](COST.json)

|轨迹|搜索|副本|输入|思考|正文|生成|秒|终止|事件行|状态行|原表定位异常行|提示数|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

## 确定性拆分

单表头 {t['source_tables']}/20。按原文行序分别投影到旧接口，P-ret 与 P-use 同时进两表，E、O、W 仅进事件表，STATE 仅进状态表。事件表保留行为、历史和成立依据，状态表的变化依据取原行成立依据。两表映射结果附原行号和九个原字段。没有由状态补造事件，也没有重排、改标或去重。

事件表 {t['events']} 行，其中位置异常 {t['events_flagged']} 行。状态表 {t['states']} 行，其中位置异常 {t['states_flagged']} 行。两表回读中无法解析或位于表外的行共 {t['readback_failed']} 行。全量二次转换逐字段一致。

原表只按“真实发生位置”列调用未改动的 Pilot-08 定位程序，证据列不参与映射。按原表统计，位置异常 {t['location_issues']} 行。其中 {t['latin_col_not_parsed']} 行位置栏含 C4、col4 等英文列号，旧定位程序未解析出列号，以 stage_without_column 保留。另有 3 行使用 S1-D4(F) 写法，也未解析出列号。multiple_units 表示指向多个不同单元。均未按标签或证据位置补写。所有结构检查合计 {t['issues']} 个提示，涉及 {len(affected)} 条轨迹。同一行可有多个提示。完全重复按九字段比较，同一对象同一位置重复出现或状态不同分别提示，保留全部原行。单元内存在多次变化的可能，提示不表示语义结论。列数错误或类型不合规时在转换日志保留原行，没有可确定投影的记录不强行填充。详情见 [结构汇总](STRUCTURE.json)。

|提示类型|次数|
|---|---:|
"""+('\n'.join(f'|{k}|{v}|' for k,v in sorted(issues.items())) or '|无|0|')+'\n\n'+('|文件|原行|提示|关联行|\n|---|---:|---|---:|\n'+'\n'.join(flags) if flags else '')+f"""

## 核验与资源

[工程代码](CODE/) 中原定位测试 6 项，拆表测试 7 项，全部通过。脚本收录于 CODE，SEAL 中脚本名相对于实际运行根目录。发布时仅将 prepare.py 内部模型绝对路径替换为环境变量 MODEL_DIR。SEAL 保留运行时原件指纹，发布副本的哈希见 SHA256SUMS。首次启动 214928.607 期间先修正队列长度校验变量，随后入口仍沿用旧版 9 条断言，发出 0 个 Judge 请求即退出并释放显存。修正为 20 条后重新封存，离线请求队列演练通过，每副本 10 条。首次启动耗时 127 秒，未计入正式运行耗时，未改变模型设置或提示词。本次仅做工程核验。

本轮服务步 {idle['allocation']}.{idle['step']} 结束，四卡显存 {', '.join(x[3].strip() for x in idle['hardware'])} MiB。保留常驻作业。[停服回执](GPU_IDLE.json) · [文件清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print('verified',dict(t),dict(issues),dict(tails),cost['judge_wall_s'])
