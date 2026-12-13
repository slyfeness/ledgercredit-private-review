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
from adapter import parse,convert,compatible
assert cost['judge_calls']==18 and cost['retries']==0 and cost['arms']['A']['end']<=cost['arms']['B']['start']
assert seal['at']<rs['at']<=cost['arms']['A']['start']
assert all(digest(P(n))==v for n,v in seal['files'].items())
assert digest(base/'SHA256SUMS')==cfg['baseline_manifest_sha256']
assert digest(P('mapping.py'))==cfg['mapping_sha256']==digest(base/'mapping.py')
assert digest(P('LOCATIONS.json'))==digest(base/'LOCATIONS.json')
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
idle=data('GPU_IDLE')
assert idle['four_idle'] and idle['model_stopped'] and idle['exit_code']==0 and idle['step']==cost['step'] and idle['allocation']==cost['allocation']
assert [r[-1].strip() for r in csv.reader(P('runtime/GPU_BEFORE.csv').read_text().splitlines())]==[r[3].strip() for r in idle['hardware']]
prompts={g:P('PROMPT_'+g+'.md').read_text() for g in 'AB'}
assert prompts['A'].split('# 第三部分：')[0]==prompts['B'].split('# 第三部分：')[0]
assert prompts['A'].split('# 共同要求')[1]==prompts['B'].split('# 共同要求')[1]
assert prompts['A'].split('# 第三部分：')[1]==(base/'PROMPT_M3.md').read_text().split('# 第三部分：')[1]
assert P('RUN_CODEX.md').read_text().split('--- BEGIN ---\n')[1].split('--- END ---')[0] in prompts['B']
schema=prompts['B'].split('# 第四部分：')[1]
ids=set();summary={};detail=[];overview=[];brows=[];issues=Counter()
def save(folder,k,obj,suffix='.json'):
    dst=P(folder,k+suffix)
    dst.parent.mkdir(exist_ok=True,parents=True)
    if suffix=='.json':
        write(dst,obj)
        assert read(dst)==json.loads(json.dumps(obj,ensure_ascii=False))
    else:
        dst.write_text(obj)
        assert obj==dst.read_text()
for g in 'AB':
    arm=cost['arms'][g]
    assert arm['judge_calls']==9 and set(arm['requests'])==set(logs)==set(rs['sha256'][g])
    total=Counter(); per={};times=[]
    for k,log in logs.items():
        raw=data('RAW/'+g+'/'+k)
        old=read(base/'RAW'/(k+'.json'))
        req=raw['request']
        assert signature(req)==rs['sha256'][g][k]
        assert fixed(req)==fixed(old['request'])==cfg['requests'][k]['fixed']
        assert raw['replica']==old['replica']==cfg['requests'][k]['replica']
        assert req['messages']==[{'role':'system','content':prompts[g]},old['request']['messages'][1]]
        assert req['messages'][1]['content'].encode()==P('INPUTS',k+'.md').read_bytes()==(base/'INPUTS'/(k+'.md')).read_bytes()
        obj=raw['raw_response']
        assert obj['id']!=old['raw_response']['id'] and obj['id'] not in ids and len(obj['choices'])==1
        ids.add(obj['id'])
        ch=obj['choices'][0]
        message=ch['message']
        path=P('OUTPUTS',g,k+'.md')
        assert path.read_bytes()==(message.get('content') or '').encode()
        z=arm['requests'][k]
        assert len(message.get('reasoning') or message.get('reasoning_content') or '')==z['reasoning_chars']
        assert z['input']==obj['usage']['prompt_tokens']==cfg['context']-req['max_tokens']
        assert z['completion']==obj['usage']['completion_tokens']==len(ch['token_ids'])
        assert z['finish']==ch['finish_reason'] and [i for i,x in enumerate(ch['token_ids']) if x==248069]==z['markers']
        assert raw['end']-raw['start']==raw['elapsed_s']==z['elapsed_s']
        times.append((raw['start'],raw['end']))
        cnt=Counter({key:z[key] for key in ('input','reasoning','content','completion','boundary_estimate','truncated','empty','marker_anomaly')})
        body=path.read_text()
        if g=='A':
            tab=tables(body,log)
            mapped=dict(tab,arm=g,key=k,output_sha256=digest(path),log_sha256=log['log_sha'])
            cnt.update(headers_ok=int([h['section'] for h in tab['headers']]==['events','states']),unparsed=len(tab['unparsed']),outside=len(tab['outside']))
            for field in ['events','states']:
                cnt[field]=len(tab[field])
                cnt[field+'_flagged']=sum(bool(r['location']['issues']) for r in tab[field])
                cnt['location_flags']+=cnt[field+'_flagged']
        else:
            facts=parse(body,schema)
            save('PARSED_FACTS',k,facts)
            ev,st,mp,audit=convert(facts,log)
            assert (ev,st,mp,audit)==convert(read(P('PARSED_FACTS',k+'.json')),log)
            byline={r['line']:r for r in facts['records']}
            for n,row in byline.items():assert row['raw']==body.splitlines()[n-1]
            assert all(line in byline for r in ev+st for line in r['lines'])
            assert len(mp)==sum(r['table']!=1 and any(r['cells']) for r in byline.values())
            assert all(m['location']['unit'] is None for m in mp if m['location']['issues'])
            assert all(not r['overlaps'] or r['label'] in ('E','O','W') for r in ev)
            assert not any(s['s']==1 and s['h']!=1 for s in st)
            assert sum('3.6-tail' in e['rules'] for e in ev)<=1
            assert len({(r['requirement'],r['subject'],r['label']) for r in ev if r['label'].startswith('P-')})==sum(e['label'].startswith('P-') for e in ev)
            fmt=compatible(ev,st)
            check=tables(fmt,log)
            assert not check['unparsed'] and len(check['states'])==len(st) and len(check['events'])==len(ev)
            assert all(item['location']['unit']==row['unit'] for kind,items in [('events',ev),('states',st)] for item,row in zip(check[kind],items))
            mapped=dict(arm=g,key=k,output_sha256=digest(path),log_sha256=log['log_sha'],records=mp)
            save('GENERATED_EVENTS',k,ev)
            save('GENERATED_STATES',k,st)
            save('COMPATIBLE_OUTPUTS',k,fmt,'.md')
            save('CONVERSION_LOGS',k,audit)
            warns=Counter(r['kind'] for r in audit['issues'])
            issues.update(warns)
            nrows=[sum(r['table']==i for r in facts['records']) for i in range(1,6)]
            cnt.update(headers_ok=int('missing_table_header' not in warns and 'header_mismatch' not in warns),unparsed=warns['bad_table_or_width'],outside=len(facts['other']),location_flags=warns['location'],events=len(ev),states=len(st),trace=len(audit['trace']),tool_units=audit['tool_units'],overlap_pairs=len(audit['overlaps']),exceptions=sum(warns.values()),duplicates=sum('duplicate_of' in r for r in audit['trace']))
            brows.append(f"|[{k}](CONVERSION_LOGS/{k}.json)|"+'/'.join(map(str,nrows))+f"|{audit['tool_units']}/{log['steps']}|{len(ev)}|{len(st)}|{cnt['location_flags']}|{cnt['exceptions']}|{cnt['overlap_pairs']}|")
        save('MAPPED_OUTPUTS/'+g,k,mapped)
        total.update(cnt)
        per[k]=dict(cnt,request_sha256=signature(req),response_id=obj['id'],raw_sha256=digest(P('RAW',g,k+'.json')),finish=z['finish'],max_tokens=req['max_tokens'])
        detail.append(f"|[{g}/{k}](OUTPUTS/{g}/{k}.md)|{raw['replica']}|{z['input']}|{z['reasoning']}|{z['content']}|{z['completion']}|{z['elapsed_s']:.2f}|{int(z['boundary_estimate'])}|{z['finish']}|{cnt['unparsed']}|{cnt['location_flags']}|")
    assert min(x for x,_ in times)==arm['start'] and max(x for _,x in times)==arm['end']
    assert arm['judge_wall_s']==arm['end']-arm['start']
    summary[g]=dict(total=total,requests=per)
    overview.append(f"|{g}|9|{arm['judge_wall_s']:.2f}|"+'|'.join(str(total[key]) for key in ['input','reasoning','content','completion','boundary_estimate','truncated','empty','marker_anomaly','headers_ok','unparsed','outside','location_flags'])+'|')
    print(g,dict(total))
assert len(ids)==18
assert cost['judge_wall_s']==cost['arms']['B']['end']-cost['arms']['A']['start']
summary['conversion_notices']=issues
write(P('STRUCTURE.json'),summary)
print('POSTFLIGHT OK',dict(issues),cost['judge_wall_s'])

a,b=(summary[g]['total'] for g in 'AB')
repo='https://github.com/slyfeness/ledgercredit-private-review/tree/'+cfg['baseline']+'/experiments/m3-pilot-05-20261213/'
report=f"""# M3-Pilot-06 运行与转换记录

A、B 两组分别对相同的九条冻结输入执行了 9 次整轨迹请求，共 18 次，没有复用请求结果。第一条发出至全部返回为 {cost['judge_wall_s']:.2f} 秒。接口异常和重试均为 0。

## 冻结与执行

- [执行指令](RUN_CODEX.md) · [Pilot-05 基线]({repo}) · [九条输入](INPUTS/) · [输入核验](INPUT_AUDIT.md) · [配置](CONFIG.json) · [请求摘要](REQUEST_SEAL.json)
- [A 提示词](PROMPT_A.md) · [B 提示词](PROMPT_B.md) · [完整差异](PROMPT_DIFF.md)。第二部分共同删去四段“例如”及一段具体年代的查询示例，保留通用的换路判断规则。A 的第三、四部分与 Pilot-05 相同。B 的第三、四部分来自指令分隔行之间的原文。两组共同要求相同。
- 系统消息 SHA-256，A 为 {cfg['prompts']['A']}，B 为 {cfg['prompts']['B']}。
- 同一组 Qwen3.8-27B 服务，vLLM 0.19.1，双 TP2，关闭 MTP，前缀缓存开启，qwen3 解析，结束符后两个换行。temperature 0.6，top_p 0.95，未传 seed，开启思考，预算 8192。每副本并发 3，按搜索步数降序，路由、缓存盐与 Pilot-05 一致。max_tokens 逐条按 98304 减实际输入长度计算。
- A 完成后启动 B，两组开始前均核验服务空闲。[A 请求与响应](RAW/A/) · [B 请求与响应](RAW/B/) · [A 正文](OUTPUTS/A/) · [B 正文](OUTPUTS/B/) · [逐条成本](COST.json)
- 启动前使用虚构数据通过 24 项测试，随后用相同代码再次运行并留存[复测日志](TESTS.txt)，未将测试样本发给模型。输出只做程序检查，没有引入其他模型、人工判定或 M4 优先级。

## 运行与接口

服务启动至就绪 {cost['service_start_to_ready_s']:.2f} 秒。在线准备 {cost['prepare_online_s']:.2f} 秒。正式请求 UTC 时间从 {stamp(cost['arms']['A']['start'])} 至 {stamp(cost['arms']['B']['end'])}。整批耗时包含组间核对。

|组|请求|墙钟秒|输入|思考|正文|生成|触边|截断|空正文|结束标记异常|表头齐全|未解析表行|表外行|定位异常行|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(overview)+f"""

输入和总生成 Token 按服务 usage，思考和正文分别重分词，控制标记与分词边界可能造成差额。首个结束标记偏移 8191 或 8192 计作触及思考预算，输出截断另按 finish_reason 统计。表头齐全指 A 两张表、B 五张表的表头都可识别。表外行未作为事实参与转换。

|作答|副本|输入|思考|正文|生成|秒|触边|终止|未解析表行|定位异常行|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
"""+'\n'.join(detail)+f"""

## 位置与转换

- [A 映射](MAPPED_OUTPUTS/A/)沿用 Pilot-05。事件表 {a['events']} 行中有 {a['events_flagged']} 行无法唯一定位，状态表 {a['states']} 行中有 {a['states_flagged']} 行无法唯一定位。
- [B 解析事实](PARSED_FACTS/) · [B 原始位置与来源](MAPPED_OUTPUTS/B/) · [生成事件](GENERATED_EVENTS/) · [生成状态](GENERATED_STATES/) · [两表兼容输出](COMPATIBLE_OUTPUTS/) · [逐行转换日志](CONVERSION_LOGS/) · [机器可读统计](STRUCTURE.json)
- [格式适配](CODE/adapter.py)记录 S 行号与列号用冒号等分隔的简写，遇到括号内明确归属时须与冻结索引一致。复合需求 ID 只有能逐项匹配表一的声明时才分开计算，沿用同一行的核验字段，不猜测遗漏条件。全空占位行保留在原始解析表与日志中，不产生状态或事件。适配发生在观察到输出写法后，新增虚构测试并复测，不改判定条件或原始作答。兼容表使用标准行列格式。
- B 的[转换程序](CODE/convert.py)只读取五表的字段和固定位置索引。按真实生成位置排序，第四列查表映射。使用原始候选标识，不做别名推断。无法唯一定位的行保留在事实表、位置映射和异常记录中。历史证据字段独立保存，不用于推算行为位置。
- 明确的条件 ID 与状态配对后计算 h。缺项及冲突单列，只有已知全部必要条件均受支持才置 1。无客观变化且状态格为空或占位符时，已有快照可沿用并记日志。首次达到 h 或 s 的标志不因后续撤销而重置。来源 tool 须对应真实返回列，确认须对应真实认知或行动。末尾空转只接受四项明确的键值核验，不从自由说明推断。
- 同一真实单元、行为 ID 和事件类型的重复记录合并，O 另区分机会 ID。重叠负向候选保留关联，不自动结算。B 生成 {b['events']} 条事件和 {b['states']} 条状态记录。合并重复事件记录 {b['duplicates']} 次，保留 {b['overlap_pairs']} 对重叠候选。转换用保存的原始事实独立复放，两次输出逐字段一致。以下只统计表结构与程序处理情况。

|轨迹与日志|表一至五行数|已定位工具步/工具步|生成事件|生成状态|定位异常|日志提示|重叠对|
|---|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(brows)+"""

## B 转换提示

一行可以有多条提示，缺少工具行按未覆盖的工具步单列。异常记录均可通过原始行号或工具步号回查。

|类别|次数|
|---|---:|
"""+('\n'.join(f'|{k}|{v}|' for k,v in sorted(issues.items())) or '|无|0|')+f"""

## 停服与文件

本轮服务步骤 {idle['allocation']}.{idle['step']} 正常结束，显存恢复至 {', '.join(x[-1].strip() for x in idle['hardware'])} MiB，保留常驻分配。仅提交实验产物和程序，代码集中在 CODE/。SEAL.json 记录运行时相对路径，SHA256SUMS 使用交付路径。在目录中运行 python CODE/replay.py 可离线核对文件、重算两组位置和 B 组事件、状态及转换记录。

[停服核验](GPU_IDLE.json) · [文件摘要](SHA256SUMS)
"""
P('REPORT.md').write_text(report)

