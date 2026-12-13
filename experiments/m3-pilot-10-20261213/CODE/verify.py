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
base=P('../m3-pilot-09-20261213/position-replay/bundle')
cfg=data('CONFIG')
seal=data('SEAL')
rs=data('REQUEST_SEAL')
logs=data('LOCATIONS')
cost=data('COST')
arm=cost['arms']['10']
assert arm['judge_calls']==len(arm['requests'])==cost['judge_calls']==20 and cost['retries']==0
assert set(arm['requests'])==set(logs)==set(rs['sha256']['10'])
assert seal['at'] < rs['at'] <= arm['start']
assert all(digest(P(n))==v for n,v in seal['files'].items())
assert digest(base/'SHA256SUMS')==cfg['baseline_manifest_sha256']
assert digest(P('mapping.py'))==cfg['mapping_sha256']==digest(base/'CODE/mapping.py')
source=base
assert digest(P('LOCATIONS.json'))==digest(base/'LOCATIONS.json')
assert digest(P('split.py'))==cfg['split_sha256']
assert sum(v['steps'] for v in logs.values())==173
prevloc=read(base/'LOCATIONS.json')
assert len(prevloc)==20 and all(logs[k]==v for k,v in prevloc.items())
for folder in ('MAPPED_OUTPUTS','COMPATIBLE_OUTPUTS','CONVERSION_LOGS','STATE_HISTORY'):P(folder).mkdir(exist_ok=True)
issues=Counter(); kinds=Counter(); tails=Counter(); affected=set()
previous=(base/'PROMPT_M3.md').read_text()
system=P('PROMPT_M3.md').read_text()
assert P('PROMPT_M3.md').read_bytes()==P('RUN_CODEX.md').read_bytes().split(b'--- BEGIN ---\n\n')[1].split(b'\n\n--- END ---')[0]
assert digest(P('PROMPT_M3.md'))==cfg['prompts']['10']
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
idle=data('GPU_IDLE')
assert idle['four_idle'] and idle['model_stopped'] and idle['exit_code']==0 and idle['step']==cost['step'] and idle['allocation']==cost['allocation']
assert [r[-1].strip() for r in csv.reader(P('runtime/GPU_BEFORE.csv').read_text().splitlines())]==[r[3].strip() for r in idle['hardware']]
stats={}; ids=set(); rows=[]; flags=[]; total=Counter(); times=[]
P('MAPPED_OUTPUTS').mkdir(exist_ok=True)
for k,log in logs.items():
    raw=data('RAW/'+k)
    req=raw['request']
    assert signature(req)==rs['sha256']['10'][k]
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
        if section=='events':assert [r['events_line'] for r in expect]==sorted(r['events_line'] for r in expect)
        else:assert [m['source_line'] for m in mapped['states']]==[x['line'] for x in conv['history'] if x['kind'] in STATES]
        counts[section+'_flagged']=sum(bool(r['location']['issues']) for r in expect)
        assert len(readback[section])==len(mapped[section])
        for orig,r in zip(readback[section],mapped[section]):
            assert all(r[key]==v for key,v in orig.items())
            assert r['raw']==text.splitlines()[r['line']-1]
            if not r['location']['issues']:
                assert r['location']['unit'] and r['location']['candidates']==[r['location']['unit']]
            else: assert r['location']['unit'] is None
    # Independent state replay and projection cross-check.
    hist=conv['history']
    assert len(hist)==sum(x.get('cells',[''])[0] in STATES|EVENTS and 'location' in x for x in conv['rows'])
    ordered=[(x['time'],x['line']) for x in hist if x['time']]
    assert ordered==sorted(ordered)
    assert [m['source_line'] for m in mapped['events']]==[r['line'] for r in conv['rows'] if 'location' in r and r['cells'][0] in EVENTS]
    cells={r['line']:r['cells'] for r in conv['rows'] if 'location' in r}
    sc={m['source_line']:m['cells'][3:5] for m in mapped['states']}
    state={}
    for row in hist:
        line=row['line'];kind=row['kind'];key=(row['need'],row['candidate'])
        assert row['raw']==rawlines[line-1]
        if row['before'] is not None:assert row['before']==state.get(key,{'h':'0','s':'0'})
        if row['applied']:
            assert row['time'] and kind in STATES
            target=['1',row['before']['s']] if kind=='P-ret' else ['1','1'] if kind=='P-use' else cells[line][4:6]
            assert row['after']==dict(zip(('h','s'),target)) and sc[line]==target
            state[key]=row['after']
        else:
            assert row['before']==row['after']
            if kind in STATES:assert row['issues']
        if kind in ('E','O','W'):assert not row['applied']
    counts['history']=len(hist)
    counts['state_applied']=sum(x['applied'] for x in hist)
    counts['state_not_applied']=counts['states']-counts['state_applied']
    hp=P('STATE_HISTORY',k+'.json')
    snapshot=dict(**shared,history=hist,last_valid=[dict(need=a,candidate=b,**v) for (a,b),v in state.items()])
    write(hp,snapshot)
    assert read(hp)==snapshot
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
write(P('COST.json'),cost)
old=read(base/'COST.json')
prev=old['summary']
prior=read(base/'STRUCTURE.json')['total']
assert set(old['arms']['09']['requests'])==set(logs)
for k in ('launch','scheduler','requests','concurrency_per_replica','context','seed','client_timeout','budget_field_omitted','vllm','mtp','tp','replicas'):
    assert cfg[k]==read(base/'CONFIG.json')[k]
def comp(label,a,b):return f'|{label}|{a}|{b}|'
compare=[comp('正式请求',old['judge_calls'],cost['judge_calls']),comp('整批秒数',round(old['judge_wall_s'],2),round(cost['judge_wall_s'],2))]
compare+=[comp(n,prev[k],agg[k]) for n,k in [('输入','input'),('思考','reasoning'),('正文','content'),('总生成','completion'),('输入加生成','total_tokens'),('截断','truncated'),('空正文','empty')]]
compare+=[comp(n,prior[k],t[k]) for n,k in [('单表头','source_tables'),('事件行','events'),('状态行','states'),('原表位置异常行','location_issues'),('兼容表回读异常行','readback_failed')]]
report=f"""# M3-Pilot-10 运行记录

20 条轨迹共 173 次真实搜索，每条发出一次请求，收回 20 份独立响应。正式墙钟 {cost['judge_wall_s']:.2f} 秒。自主结束思考 {t['autonomous_end']}/20，思考标记异常 {t['marker_anomaly']}，上下文耗尽 {t['context_limit']}，截断 {t['truncated']}，正文缺失 {t['empty']}，重试 0。

[指令](RUN_CODEX.md) · [实际 Prompt](PROMPT_M3.md) · [完整差异](PROMPT_DIFF.md) · [部署与请求配置](CONFIG.json) · [冻结输入](INPUTS/) · [输入核验](INPUT_AUDIT.md) · [位置索引](LOCATIONS.json)

## 工程对照

Pilot-09 采用[修复后提交](https://github.com/slyfeness/ledgercredit-private-review/tree/{cfg['baseline']}/experiments/m3-pilot-09-20261213/) 已存成本及结构统计，没有重新推理或作语义评价。两轮均为 Qwen3.8-27B、vLLM 0.19.1、双 TP2、每副本并发 3。关闭 MTP，开启前缀缓存和思考，省略预算和 seed，不设客户端读取超时。温度 0.6，top_p 0.95，每条生成空间为 98304 减原聊天模板对本轮消息的实际输入 Token 数。按原路由、盐和搜索步数降序运行。逐条核对 user 字节、system 摘要、全部固定参数、输入 token 和响应原文。

|指标|Pilot-09 修复版|Pilot-10|
|---|---:|---:|
"""+'\n'.join(compare)+f"""

服务就绪耗时 {cost['service_start_to_ready_s']:.2f} 秒，在线预检 {cost['prepare_online_s']:.2f} 秒，均不计入正式墙钟。正式起止 UTC 时间为 {stamp(arm['start'])} 至 {stamp(arm['end'])}。思考和正文分别重分词，服务端总生成数含控制标记与分词边界差异。

[完整请求与响应](RAW/) · [原始正文](OUTPUTS/) · [兼容表](COMPATIBLE_OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [状态历史](STATE_HISTORY/) · [转换日志](CONVERSION_LOGS/) · [逐条成本](COST.json)

|轨迹|搜索|副本|输入|思考|正文|生成|秒|终止|事件行|状态行|原表定位异常行|提示数|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

## 拆表与状态更新

[原位置解析器](CODE/mapping.py) 与修复版逐字节一致。仅解析真实位置栏，不借用历史证据位置。事件表保留原行次序与全部事件，状态表按真实时间排序。历史中 time 为生成单元序号和阶段号，阶段 1 为生成，2 为调用，3 为返回。第 k 行第四列归入下一真实生成的阶段 1，与第 k 行第三列分离，也不与下一行工具返回合并。Final 或末尾未完成生成位于最后搜索之后。时间相同按原行排序。位置不唯一的记录置于历史末尾，保留原行而不更新。

状态按每条轨迹内的需求 ID 和候选字段精确分开，初值 (0,0)。P-ret 令 h 为 1 并保留 s，P-use 令 h 和 s 都为 1，STATE 使用显式值并保留未知。负向事件不改状态。记录 before、after、原行与定位，applied 表示执行了赋值，未必发生数值变化。P 行误填的状态字段只作异常留档。缺键、非法显式状态、位置不明和同一时点互斥的状态不强行写入。重复贡献保留原事件并提示，不结算奖励。候选标识只提示大小写、空白或兼容字符等字面差异，不合并别名。原顺序倒置会留痕并依可核验时间排序。异常详情均指向原作答行号。

原表共有 {t['history']} 条进入历史，事件表 {t['events']} 行，状态表 {t['states']} 行，其中执行状态赋值 {t['state_applied']} 行，未赋值 {t['state_not_applied']} 行。事件表位置异常 {t['events_flagged']} 行，状态表位置异常 {t['states_flagged']} 行。P 行同时进两表，不能将两表异常行相加作为原表异常数。兼容表回读异常 {t['readback_failed']} 行。合计 {t['issues']} 个结构提示，涉及 {len(affected)} 条轨迹。一行可能有多个提示。[结构统计](STRUCTURE.json)

|工程提示|次数|
|---|---:|
"""+('\n'.join(f'|{k}|{v}|' for k,v in sorted(issues.items())) or '|无|0|')+'\n\n'+('|文件|原行|提示|关联行|\n|---|---:|---|---:|\n'+'\n'.join(flags) if flags else '')+f"""

## 工程检查和释放

8 项位置测试和 18 项虚构拆表与状态测试通过。在线运行前离线校验两队列各 10 条。全量二次转换一致，另逐行复算状态转移，核对两张兼容表与原文的对应关系。脚本存放于 [CODE](CODE/)，封存清单内脚本名相对于实际运行根目录。

仅停止本轮服务步骤 {idle['allocation']}.{idle['step']}，四卡显存 {', '.join(x[3].strip() for x in idle['hardware'])} MiB，常驻分配保留。[停服回执](GPU_IDLE.json) · [完整性清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print('verified',dict(t),dict(issues),dict(tails),cost['judge_wall_s'])

