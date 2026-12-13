"""Local file audit only. Neither score nor re-interpret any answers."""
from pathlib import Path as P
from collections import Counter
import json,re,hashlib,shutil
from service_backend_m2ind import read,write,digest
from mapping import tables
def data(key):return read(P(key+'.json'))
def fingerprint(q):return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
cfg=data('CONFIG')
c=data('COST')
s=data('SEAL')
rs=data('REQUEST_SEAL')
logs=data('LOCATIONS')
assert s['at'] < rs['at'] <= c['arms']['A']['start']
assert all(digest(P(f))==sha for f,sha in s['files'].items())
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
idle=data('GPU_IDLE')
assert idle['step']==c['step'] and idle['allocation']==c['allocation'] and idle['model_stopped'] and idle['four_idle'] and not idle['exit_code']
assert c['judge_calls']==18 and c['arms']['A']['end']<=c['arms']['B']['start']
assert len(logs)==9 and sum(x['steps'] for x in logs.values())==91
prompts={g:P(f'PROMPT_{g}.md').read_text() for g in 'AB'}
assert prompts['A'].split('# 一、理解搜索 Agent 的解题过程')[0]==prompts['B'].split('# 第二部分：怎样阅读和分析思维链')[0]
assert prompts['A'].split('# 第三部分：')[1]==prompts['B'].split('# 第三部分：')[1]
assert prompts['A']!=prompts['B']
summary=[];out={};overview=[];detail=[];flags=[];params={}; responses=set()
for g in 'AB':
    arm=c['arms'][g]
    assert set(arm['requests'])==set(logs) and arm['judge_calls']==9
    totals=Counter()
    times=[]
    for k,log in logs.items():
        uid=g+'/'+k
        raw=data('RAW/'+uid); o=raw['raw_response']
        assert o['id'] not in responses
        responses.add(o['id'])
        q=raw['request']
        assert fingerprint(q)==rs['sha256'][g][k]
        assert cfg['requests'][k]==dict(replica=raw['replica'],fixed={n:v for n,v in q.items() if n not in ['messages','max_tokens']})
        assert q['messages']==[dict(role='system',content=prompts[g]),dict(role='user',content=P(f'INPUTS/{k}.md').read_text())]
        fields={a:v for a,v in q.items() if a not in ('messages','max_tokens')}
        if g=='A':params[k]=fields
        else:assert fields==params[k]
        assert fields['temperature']==.6 and fields['top_p']==.95 and fields['chat_template_kwargs']==dict(enable_thinking=True) and 'seed' not in q and fields['thinking_token_budget']==8192
        ch=o['choices'][0]; msg=ch['message']
        assert len(o['choices'])==1
        path=P('OUTPUTS',uid+'.md')
        body=path.read_text()
        assert (msg['content'] or '').encode()==path.read_bytes()
        m=data('MAPPED_OUTPUTS/'+uid)
        tabs=tables(body,log)
        assert m['output_sha256']==digest(path) and all(m[n]==v for n,v in tabs.items())
        z=arm['requests'][k]
        assert z['input']==o['usage']['prompt_tokens']==98304-q['max_tokens'] and z['completion']==o['usage']['completion_tokens']==len(ch['token_ids'])
        assert z['finish']==ch['finish_reason']
        assert raw['elapsed_s']==raw['end']-raw['start']
        times.append((raw['start'],raw['end']))
        item={a:z[a] for a in ['input','reasoning','content','completion','boundary_estimate','truncated','empty','marker_anomaly']}
        counts=Counter()
        for part in ['events','states']:
            counts[part]=len(tabs[part])
            for x in tabs[part]:
                issues=x['location']['issues']
                if issues:
                    flags.append(f"|[{uid} L{x['line']}](MAPPED_OUTPUTS/{uid}.json)|{part}|"+x['location']['raw'].replace('|','&#124;')+'|'+', '.join(issues)+'|')
                    counts[part+'_flagged']+=1
        counts.update(unparsed=len(tabs['unparsed']),outside=len(tabs['outside']),two_headers=int([v['section'] for v in tabs['headers']]==['events','states']))
        out[uid]=dict(counts,events_flagged=counts['events_flagged'],states_flagged=counts['states_flagged'],prompt_tokens=z['input'],max_tokens=q['max_tokens'],request_sha256=fingerprint(q),response_id=o['id'],raw_sha256=digest(P('RAW',uid+'.json')))
        totals.update(item);totals.update(counts)
        detail.append(f"|[{uid}](OUTPUTS/{uid}.md)|{raw['replica']}|{z['input']}|{z['reasoning']}|{z['content']}|{z['completion']}|{z['elapsed_s']:.2f}|{int(z['boundary_estimate'])}|{z['finish']}|{counts['events_flagged']}/{counts['events']}|{counts['states_flagged']}/{counts['states']}|{counts['unparsed']}|")
    assert min(x for x,y in times)==arm['start'] and max(y for x,y in times)==arm['end']
    summary.append(f"|{g}|{totals['events']}|{totals['events_flagged']}|{totals['states']}|{totals['states_flagged']}|{totals['outside']}|")
    print(g,arm['judge_wall_s'],dict(totals))
    overview.append(f"|{g}|9|{arm['judge_wall_s']:.2f}|"+'|'.join(str(totals[n]) for n in ['input','reasoning','content','completion','boundary_estimate','truncated','empty','marker_anomaly','two_headers','unparsed'])+'|')
assert len(responses)==18
write(P('STRUCTURE.json'),out)
report=f"""# M3-Pilot-04 · 四列关系阅读 A/B 执行记录

两组各 9 条，每条仅一次完整请求，共 18 次。使用同一批 91 个真实搜索 Stage、6 个 Final、1 个末尾未完成生成单元，2 条末步之后无生成。运行顺序为 A 全部返回后再发 B。无旧输出复用、投票、语义复核或补采样。

## 文件与配置

- [执行指令](RUN_CODEX.md) · [冻结输入](INPUTS/) · [来源核验](INPUT_AUDIT.md) · [配置](CONFIG.json) · [请求哈希](REQUEST_SEAL.json)
- [A](PROMPT_A.md) 取 [Pilot-03 原文第 10 至 138 行](https://github.com/slyfeness/ledgercredit-private-review/blob/{cfg['pilot03']}/experiments/m3-pilot-03-20261213/PROMPT_M3.md#L10-L138) 替换 B 的第二部分（含节标题）。[B](PROMPT_B.md) 逐字取本次文件分隔行之间，含首尾空行。[完整差异](PROMPT_DIFF.md)。
- A 的 SHA-256 为 {cfg['prompts']['A']}，B 为 {cfg['prompts']['B']}。
- 同一服务窗口，Qwen3.8-27B，vLLM 0.19.1，双 TP2，无 MTP，前缀缓存开启，qwen3 解析，结束符后两个换行。每副本并发 3。温度 0.6，top_p 0.95，未传 seed，思考开启，预算 8192。max_tokens 等于 98304 减实际模板输入长度。用户消息、对应副本和采样字段逐对核对，差异只来自阅读段及由此产生的剩余空间变化。
- [A 原始请求与响应](RAW/A/) · [B 原始请求与响应](RAW/B/) · [A 正文](OUTPUTS/A/) · [B 正文](OUTPUTS/B/) · [A 位置](MAPPED_OUTPUTS/A/) · [B 位置](MAPPED_OUTPUTS/B/) · [逐条成本](COST.json)

## 运行记录

服务启动至就绪 {c['service_start_to_ready_s']:.2f} 秒，在线准备 {c['prepare_online_s']:.2f} 秒，首个 A 请求至末个 B 响应共 {c['judge_wall_s']:.2f} 秒，含组间统计与空闲核对。接口异常 0，重试 0。思考与正文独立重分词，总生成按服务原始 usage 记录，包含控制标记。首结束标记偏移为 8191 或 8192 计作触及预算，按模板起始换行估计。

|组|请求|墙钟秒|输入|思考|正文|生成|触边|截断|空正文|标记异常|双表头齐全|未解析表行|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(overview)+"""

## 确定性位置映射

[冻结行列索引](LOCATIONS.json) 由四列表标注与同一轨迹的 M1 逐步调用记录、后续思考和终止清单交叉核对。第一至第三列取本行，第四列查表。真实末尾纯生成沿用自身编号。只使用事件表的行为位置栏和状态表的对应位置栏。历史证据位置另存 source_raw，不用来替代行为位置。多个锚点归到同一真实位置才可合并。坐标缺失、无对应生成或跨多个生成单元，保留原始表行、所在行号与候选，unit 为空。不依据标签推断或修正位置。独立的映射结果没有写回正文。

|组|事件行|事件未唯一定位|状态行|状态未唯一定位|表外非标题行|
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(summary)+"""

下表两项定位列为无法唯一映射的行数 / 表行数。只核验接口及字节一致性，不判断事件或状态是否正确。[结构明细](STRUCTURE.json)

|请求|副本|输入|思考|正文|总生成|秒|触边|终止|事件定位|状态定位|未解析表行|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
"""+'\n'.join(detail)+"""

## 位置异常

"""+('|文件行号|表|原位置|原因|\n|---|---|---|---|\n'+'\n'.join(flags) if flags else '未发现无法唯一定位的表行。')+f"""

## 停服

服务步 {idle['allocation']}.{idle['step']} 已退出，四卡显存依次为 {', '.join(x[3].strip() for x in idle['hardware'])} MiB，与启动前相同。常驻分配保留。[停服回执](GPU_IDLE.json) · [文件清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print('VERIFIED',len(responses),'unique replies',len(flags),'location flags',c['judge_wall_s'])

