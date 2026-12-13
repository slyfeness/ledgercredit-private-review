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
base=P('../m3-pilot-05-20261213')
cfg=data('CONFIG')
seal=data('SEAL')
rs=data('REQUEST_SEAL')
logs=data('LOCATIONS')
cost=data('COST')
arm=cost['arms']['07']
assert arm['judge_calls']==len(arm['requests'])==cost['judge_calls']==9 and cost['retries']==0
assert set(arm['requests'])==set(logs)==set(rs['sha256']['07'])
assert seal['at'] < rs['at'] <= arm['start']
assert all(digest(P(n))==v for n,v in seal['files'].items())
assert digest(base/'SHA256SUMS')==cfg['baseline_manifest_sha256']
assert digest(P('mapping.py'))==cfg['mapping_sha256']==digest(base/'mapping.py')
assert digest(P('LOCATIONS.json'))==digest(base/'LOCATIONS.json')
previous=(base/'PROMPT_M3.md').read_text()
system=P('PROMPT_M3.md').read_text()
block=P('RUN_CODEX.md').read_text().split('--- BEGIN ---\n')[1].split('--- END ---')[0]
assert system==block and system.encode()==P('RUN_CODEX.md').read_bytes().split(b'--- BEGIN ---\n')[1].split(b'--- END ---')[0]
assert digest(P('PROMPT_M3.md'))==cfg['prompts']['07']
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
    assert signature(req)==rs['sha256']['07'][k]
    assert fixed(req)==fixed(old['request'])==cfg['requests'][k]['fixed']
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
    write(mapped,dict(tab,arm='07',key=k,output_sha256=digest(path),log_sha256=log['log_sha']))
    saved=read(mapped)
    assert all(saved[a]==v for a,v in tables(path.read_text(),log).items())
    counts=Counter({key:z[key] for key in ('input','reasoning','content','completion','boundary_estimate','truncated','empty','marker_anomaly')})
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
    total.update(counts)
    stats[k]=dict(counts,request_sha256=signature(req),response_id=obj['id'],raw_sha256=digest(P('RAW',k+'.json')),finish=z['finish'],max_tokens=req['max_tokens'])
    rows.append(f"|[{k}](OUTPUTS/{k}.md)|{raw['replica']}|{z['input']}|{z['reasoning']}|{z['content']}|{z['completion']}|{z['elapsed_s']:.2f}|{int(z['boundary_estimate'])}|{z['finish']}|{counts['events_flagged']}/{counts['events']}|{counts['states_flagged']}/{counts['states']}|{counts['unparsed']}|")
assert len(ids)==9 and min(x for x,_ in times)==arm['start'] and max(x for _,x in times)==arm['end']
assert cost['judge_wall_s']==arm['judge_wall_s']==arm['end']-arm['start']
write(P('STRUCTURE.json'),dict(requests=stats,total=total))
t=total
ref='https://github.com/slyfeness/ledgercredit-private-review/tree/'+cfg['baseline']+'/experiments/m3-pilot-05-20261213/'
report=f"""# M3-Pilot-07 执行记录

9 条冻结输入各执行一次整轨迹请求，共 9 次。首个请求发出至最后一个响应返回用时 {arm['judge_wall_s']:.2f} 秒。重试 0 次，接口异常 0 次，截断 {t['truncated']} 次，空正文 {t['empty']} 次。

## 输入与对照

- [Pilot-05 原始对照]({ref}RAW/)直接复用，未重新请求。[原输出]({ref}OUTPUTS/)和[原映射]({ref}MAPPED_OUTPUTS/)保留在基线固定提交。
- [指令](RUN_CODEX.md) · [实际系统提示词](PROMPT_M3.md) · [差异](PROMPT_DIFF.md) · [输入](INPUTS/) · [输入核验](INPUT_AUDIT.md) · [配置](CONFIG.json) · [请求摘要](REQUEST_SEAL.json)
- 完整系统消息逐字节取自本次指令分隔行之间，包含空行。输出两张表的表头与基线一致。新系统消息 SHA-256 为 {cfg['prompts']['07']}。9 条 user 消息、固定请求字段、对应副本、位置索引与映射代码已核验。每条 max_tokens 按 98304 减实际模板输入长度重算。
- Qwen3.8-27B，vLLM 0.19.1，双 TP2，无 MTP，每副本并发 3，前缀缓存开启，按搜索步数降序排队。温度 0.6，top_p 0.95，无请求 seed，思考开启，预算 8192。沿用原缓存盐和结束串。
- [完整请求与响应](RAW/) · [原始正文](OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [逐条成本](COST.json) · [结构核对](STRUCTURE.json)

## 运行与预算

UTC 起止时间为 {stamp(arm['start'])} 至 {stamp(arm['end'])}。启动至服务可用用时 {cost['service_start_to_ready_s']:.2f} 秒，在线准备另用 {cost['prepare_online_s']:.2f} 秒。两项均未计入正式请求墙钟。

|输入 Token|思考 Token|正文 Token|总生成 Token|估计触及思考预算|结束标记异常|
|---:|---:|---:|---:|---:|---:|
|{t['input']}|{t['reasoning']}|{t['content']}|{t['completion']}|{t['boundary_estimate']}/9|{t['marker_anomaly']}|

输入与总生成取服务 usage。思考和正文独立重分词，控制标记与分词边界会使二者之和与总生成不同。按上一轮口径，考虑模板起始换行，首个思考结束标记偏移为 8191 或 8192 计触边。触边与输出截断分别统计。

## 解析及定位

两张表头齐全 {t['two_headers']}/9。未解析表行 {t['unparsed']} 行，表外非标题行 {t['outside']} 行。事件表 {t['events']} 行中有 {t['events_flagged']} 行无法唯一定位，状态表 {t['states']} 行中有 {t['states_flagged']} 行无法唯一定位。

直接调用基线 [mapping.py](mapping.py) 的 tables 函数，沿用 [LOCATIONS.json](LOCATIONS.json)。行为位置和历史来源分开存放。无法唯一定位的记录保留原始位置、行号、候选和原因，unit 置空。表中两项定位列为无法唯一定位行数 / 表行数。只做工程核验，不判定语义正误。

|轨迹|副本|输入|思考|正文|总生成|秒|触边|终止原因|事件定位|状态定位|未解析|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
"""+'\n'.join(rows)+"""

## 异常索引

"""+('|文件行号|表|原始位置|原因|\n|---|---|---|---|\n'+'\n'.join(flags) if flags else '无定位或表行异常。')+f"""

## 资源

本次服务步骤 {idle['allocation']}.{idle['step']} 已结束。四张卡显存回到 {', '.join(r[3].strip() for r in idle['hardware'])} MiB。常驻作业保留。[停服核验](GPU_IDLE.json) · [文件清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print('PASS',len(ids),dict(total),arm['judge_wall_s'],len(flags))

