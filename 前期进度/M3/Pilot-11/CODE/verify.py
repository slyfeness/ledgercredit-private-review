"""Postflight. Check raw replies, call the frozen mapper and report engineering counters only."""
import hashlib,json,re,shutil,csv
from collections import Counter
from pathlib import Path as P
from datetime import datetime,timezone
from service_backend_m2ind import read,write,digest
from final_stage import extract
from mapping import tables
from split import convert,EVENTS,STATES
from statistics import mean,median
def data(name):return read(P(name+'.json'))
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='milliseconds')
def signature(q):
    return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fixed(q):return {k:v for k,v in q.items() if k not in ('messages','max_tokens')}
base=P('../m3-pilot-10-20261213')
cfg=data('CONFIG')
seal=data('SEAL')
rs=data('REQUEST_SEAL')
logs=data('LOCATIONS')
cost=data('COST')
arm=cost['arms']['11']
assert arm['judge_calls']==len(arm['requests'])==cost['judge_calls']==20 and cost['retries']==0
assert set(arm['requests'])==set(logs)==set(rs['sha256']['11'])
assert seal['at'] < rs['at'] <= arm['start']
assert all(digest(P(n))==v for n,v in seal['files'].items())
assert digest(base/'SHA256SUMS')==cfg['baseline_manifest_sha256']
assert digest(P('mapping.py'))==cfg['mapping_sha256']==digest(base/'mapping.py')
source=base
assert digest(P('LOCATIONS.json'))==digest(base/'LOCATIONS.json')
assert digest(P('split.py'))==cfg['split_sha256']
assert sum(v['steps'] for v in logs.values())==173
prevloc=read(base/'LOCATIONS.json')
assert len(prevloc)==20 and all(logs[k]==v for k,v in prevloc.items())
stage_summary={}
for folder in ('STAGE_ANALYSIS','MAPPED_OUTPUTS','COMPATIBLE_OUTPUTS','CONVERSION_LOGS','STATE_HISTORY'):P(folder).mkdir(exist_ok=True)
issues=Counter(); kinds=Counter(); tails=Counter(); affected=set()
previous=(base/'PROMPT_M3.md').read_text()
system=P('PROMPT_M3.md').read_text()
assert digest(P('split.py'))==digest(base/'split.py')
assert system.endswith(P('RUN_CODEX.md').read_bytes().split(b'--- BEGIN ---\n\n')[1].split(b'\n\n--- END ---')[0].decode())
assert digest(P('PROMPT_M3.md'))==cfg['prompts']['11']
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
idle=data('GPU_IDLE')
assert idle['four_idle'] and idle['model_stopped'] and idle['exit_code']==0 and idle['step']==cost['step'] and idle['allocation']==cost['allocation']
assert [r[-1].strip() for r in csv.reader(P('runtime/GPU_BEFORE.csv').read_text().splitlines())]==[r[3].strip() for r in idle['hardware']]
stats={}; ids=set(); rows=[]; flags=[]; total=Counter(); times=[]
P('MAPPED_OUTPUTS').mkdir(exist_ok=True)
for k,log in logs.items():
    raw=data('RAW/'+k)
    req=raw['request']
    assert signature(req)==rs['sha256']['11'][k]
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
    analysis,text,mapped,conv=extract(body,log)
    stage_summary[k]=analysis['summary']
    write(P('STAGE_ANALYSIS',k+'.json'),analysis)
    assert ''.join(x['raw'] for x in analysis['sections'])==body[len(analysis['preamble']):]
    assert all(r['raw']==body.splitlines()[r['original_line']-1] for r in conv['rows'])
    compat=P('COMPATIBLE_OUTPUTS',k+'.md')
    mappedfile=P('MAPPED_OUTPUTS',k+'.json')
    logfile=P('CONVERSION_LOGS',k+'.json')
    compat.write_text(text)
    shared=dict(key=k,output_sha256=digest(path),log_sha256=log['log_sha'],compatible_sha256=digest(compat))
    write(mappedfile,dict(mapped,**shared))
    write(logfile,dict(conv,**shared))
    assert read(logfile)==dict(conv,**shared)
    assert read(mappedfile)==dict(mapped,**shared)
    assert (analysis,text,mapped,conv)==extract(body,log)
    readback=tables(compat.read_text(),log)
    rawlines=conv['merged'].splitlines()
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
        flags.append(f"|[{k}](CONVERSION_LOGS/{k}.json)|{x.get('original_line') or '—'}|{x['code']}|{x.get('previous','—')}|")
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
assert set(old['arms']['10']['requests'])==set(logs)
for k in ('launch','scheduler','requests','concurrency_per_replica','context','seed','client_timeout','budget_field_omitted','vllm','mtp','tp','replicas'):
    assert cfg[k]==read(base/'CONFIG.json')[k]
details=[];checks=Counter()
for k,s in stage_summary.items():
    for name in ('covered','expected','found','complete_five','sixth'):
        checks[name]+=s[name]
    for name in ('opportunity_table','explicit_empty_rows','empty_with_explanation','duplicate','missing','nonexistent','unparsed','possible_non_table','alerts'):
        checks[name]+=len(s[name])
    checks['ordered']+=int(s['ordered'])
    checks['terminal']+=int(s['terminal_last'] and s['terminal_body'])
    checks['terminal_count']+=s['terminal_count']
    details.append(f"|[{k}](STAGE_ANALYSIS/{k}.json)|{s['expected']}|{s['found']}|{s['complete_five']}|{s['sixth']}|{s['missing']} / {s['duplicate']} / {s['nonexistent']}|{s['unparsed']}|{int(s['terminal_last'] and s['terminal_body'])}|")
write(P('STAGE_CHECK.json'),dict(total=checks,requests=stage_summary))
print('stage',checks)
print('structure',t,issues)
report=f"""# M3-Pilot-11 运行记录

收回 {len(ids)}/20 份独立响应。按编号匹配到 {checks['covered']}/173 个真实搜索 Stage，前五项均有内容的段落共 {checks['complete_five']} 个。终局核验标题唯一、居末且正文非空的有 {checks['terminal']}/20 条。以下只检查结构和位置。

## 执行与输入

基准为 [Pilot-10](https://github.com/slyfeness/ledgercredit-private-review/tree/2521805a1330ac34152704bf01dec411a9f6ff0a/experiments/m3-pilot-10-20261213/)。原四列和需求清单直接复用。35 项生成前离线测试及 20 条离线组装检查先通过，再启动推理。每条只请求一次，不投票、不重试。提交的 20 条用户消息、路由、缓存盐及采样字段与基准逐项相同。新系统消息 SHA-256 为 `{digest(P('PROMPT_M3.md'))}`。请求封存哈希、落盘恢复、原始正文、Token 数、返回 ID 唯一性已核对。模型原始响应见 [RAW](RAW/)，正文见 [OUTPUTS](OUTPUTS/)。

本轮保持 Pilot-10 服务与调度。Qwen3.8-27B，vLLM 0.19.1，双 TP2，每副本并发 3，MTP 关，开思考，不传思考预算和 seed。温度 0.6，top_p 0.95，输出上限按 98304 减实际输入。启动到就绪 {cost['service_start_to_ready_s']:.2f} 秒。正式请求自 {stamp(arm['start'])} 至 {stamp(arm['end'])}，墙钟 {arm['judge_wall_s']:.2f} 秒，{agg['completion_tps']:.2f} 生成 token/s。仅释放本轮作业步 {idle['allocation']}.{idle['step']} 的服务，停服后四卡读数 {[int(r[3]) for r in idle['hardware']]} MiB。

|指标|结果|
|---|---:|
|输入 / 思考 / 正文 / 总生成 Token|{t['input']} / {t['reasoning']} / {t['content']} / {t['completion']}|
|自主结束思考 / 标记异常|{t['autonomous_end']} / {t['marker_anomaly']}|
|截断 / 空正文 / 上下文耗尽|{t['truncated']} / {t['empty']} / {t['context_limit']}|
|Stage 总段落 / 编号顺序完整的轨迹|{checks['found']} / {checks['ordered']}|
|缺失 / 重复编号 / 越界编号|{checks['missing']} / {checks['duplicate']} / {checks['nonexistent']}|
|第六项非空段落 / 段落检查提示|{checks['sixth']} / {checks['alerts']}|
|未解析表行 / 疑似非表格记录|{checks['unparsed']} / {checks['possible_non_table']}|
|事件行 / 状态行 / 状态已应用 / 未应用|{t['events']} / {t['states']} / {t['state_applied']} / {t['state_not_applied']}|
|位置异常行 / 兼容表回读异常行|{t['location_issues']} / {t['readback_failed']}|
|拆表及状态程序提示|{t['issues']}|

思考与正文分别重新分词，总生成取服务返回用量，包含边界符。逐条见 [COST.json](COST.json)。

按提示类型统计，{issues['unchanged_state']} 行为状态未变化，{issues['multiple_moments']} 行为一个生成单元对应多个时点，{issues['inconsistent_state']} 行为状态值矛盾。位置映射异常只计无法归属到真实单元的行，多时点由状态程序另报。提示逐行列在文末，全部保留模型原文。

[独立行号核对](ROW_AUDIT.json) 从原文直接识别六类记录，对照事件、状态与历史的原文行号。{t['history']} 行记录可逐项追溯，P-ret、P-use 同时投影为事件和状态，所以两表行数不能相加当作原始记录数。终局正文中机会和终止相关字样各出现于 20/20 条，仅作字面检查。

## 逐段检查

[STAGE_ANALYSIS](STAGE_ANALYSIS/) 保留各段原文、字段行号和表行位置，可无损还原正文。第六项允许填“无”。终局检查只核对标题、位置、正文，无法由格式证明遗漏核验正确。原始表行按出现顺序拼接，重复表头和分隔符不算数据行。“无”占位单列保留。正式生成前测试的 stage.py 将部分嵌套的终局事件小标题重复计为终局，并将带说明的“无”行送入映射。只在离线解析层用 final_stage.py 兼容这两种格式，并单独保存以机会 ID 开头的辅助核验表，不将机会编号推断为 O。离线核对与补测合计 39 项通过。字段 1 明写“无”且第 2 至 6 列为空或占位时仅保留原行和说明，不构造信用事件。共 {checks['explicit_empty_rows']} 行，其中 {checks['empty_with_explanation']} 行带说明。辅助机会表共 {checks['opportunity_table']} 行（含标题、分隔符）。嵌套事件表的正式数据行照常提取。由原版 split.py 与 mapping.py 处理状态与真实位置。转换日志中 original_line 指向原始正文，line 指向合并表。无程序推断或标签补写。

|轨迹|应有|实有|五项齐|第六项|缺 / 重 / 越界|未解析原行|终局|
|---|---:|---:|---:|---:|---|---|---:|
"""+'\n'.join(details)+"""

## 运行明细

|轨迹|步|副本|输入|思考|正文|生成|秒|终止|事件|状态|位置异常|提示|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+"""

## 解析及状态提示

|轨迹|原文行|提示|关联的合并表行|
|---|---:|---|---|
"""+'\n'.join(flags or ['|—|—|无|—|'])+'\n\n阶段编号、字段、终局与疑似未解析行见 [STAGE_CHECK.json](STAGE_CHECK.json)。逐条拆表见 [CONVERSION_LOGS](CONVERSION_LOGS/)。\n'
P('REPORT.md').write_text(report)
print('wall',cost['judge_wall_s'], 'GPU',idle['hardware'])

