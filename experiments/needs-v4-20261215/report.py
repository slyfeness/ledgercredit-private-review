from pathlib import Path as P
import statistics,json,hashlib
from audit import inspect
def read(f):return json.loads(P(f).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def save(f,x):
    p=P(f);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def rate(a,n):return f'{a}/{n}（{a/n:.2%}）' if n else '—'
groups=['V4-1','V4-2']
v=read('V1_AUDIT.json')
qmap=v['inputs']
cfg=read('config.json')
assert cfg['auto']==groups and not cfg['needs_thinking'] and not cfg['needs_retry']
system=P(cfg['needs_prompt']).read_bytes()
assert sha(system)=='d00ec16880e8a4c89a2e4579f269e24b2251c88c48557bd0996b732b6cb40915'
cost=read('COST/needs.json')
attempts=cost['attempts']
by={(a['group'],a['key']):a for a in attempts}
assert len(by)==len(attempts)==40 and not P('RAW/RETRIED').exists()
assert len(list(P('RAW').glob('*/*.json')))==40
salts={g:set() for g in groups}
runs={g:{} for g in groups}
fails=[];checks=[];fenced=[];v1parse=read("AUTO/status.json")
for k,info in qmap.items():
    q=read(f'inputs/{k}.json')['question']
    assert sha(q.encode())==info['sha256']
    for g in groups:
        a=by[g,k]
        name=f'{g}/{k}'
        h=read('RAW/'+name+'.json')
        req=read('REQUESTS/'+name+'.json')
        o=h['raw_response'];ch=o['choices'][0];msg=ch['message']
        assert h['attempt']==1 and h['request']==req
        assert req==dict(model='Qwen3.8-27B',messages=[dict(role='system',content=system.decode()),dict(role='user',content=q)],cache_salt=req['cache_salt'],chat_template_kwargs=dict(enable_thinking=False),max_tokens=98304-o['usage']['prompt_tokens'],temperature=.6,top_p=.95,return_token_ids=True)
        salts[g].add(req['cache_salt'])
        assert o['usage']['prompt_tokens']==a['input'] and a['completion']==len(ch['token_ids'])
        body=msg.get('content') or ''
        assert body.encode()==P('OUTPUTS/'+name+'.md').read_bytes()
        r=inspect(body,q)
        for item in r['items']:item['match']={'exact':item['match']['exact']}
        r['source']='../../RAW/'+name+'.json'
        save('PARSED/'+name+'.json',r)
        if r['format_ok']:assert v1parse[g][k]['ok'] and v1parse[g][k]['count']==len(r['items'])
        if not r['bare_json']:fenced.append(name)
        runs[g][k]=r
        checks.append(dict(group=g,key=k,sha256=info['sha256'],system_sha256=sha(system),template=False,reasoning_tokens=a['reasoning'],marker_anomaly=h['marker'],reasoning_chars=len(msg.get('reasoning') or msg.get('reasoning_content') or ''),finish=a['finish']))
        if r['errors']:fails.append([name,None,r['errors'],body])
        for j,item in enumerate(r['items'],1):
            if item['errors']:fails.append([name,j,item['errors'],item['raw'],item['match']])
assert all(len(x)==1 for x in salts.values()) and salts[groups[0]]!=salts[groups[1]]
save('CHECKS.json',checks)
save('EXCEPTIONS.json',dict(non_bare_json=fenced,items=fails))
def aggregate(gs):
    results=[r for g in gs for r in runs[g].values()]
    items=[x for r in results for x in r['items']]
    attempts_g=[x for x in attempts if x['group'] in gs]
    return dict(total=len(results),bare_json=sum(r['bare_json'] for r in results),items=len(items),json_fail=sum(not x['json_ok'] for x in results),format_fail=sum(not x['format_ok'] for x in results),nonmatches=sum(not x['match']['exact'] for x in items),**{m:sum(x['match'][m] for x in items) for m in ('exact',)},**{f:sum(a[f] for a in attempts_g) for f in ('input','reasoning','content','completion','empty','marker','long')},median_s=statistics.median(a['elapsed'] for a in attempts_g))
stats={g:aggregate([g]) for g in groups}
s=stats['total']=aggregate(groups)
v3=read('V3_COUNTS.json')
old={row[0]:row for row in v3['counts']}
counts=[]
for k,x in qmap.items():
    assert old[k][:4]==[k,x['NEEDS_REF'],x['N1'],x['N2']]
    counts.append(old[k]+[len(runs[g][k]['items']) if runs[g][k]['items'] else None for g in groups])
v2same=sum(c[4] is not None and c[4]==c[5] for c in counts)
v3same=sum(c[6] is not None and c[6]==c[7] for c in counts)
same=sum(c[8] is not None and c[8]==c[9] for c in counts)
v1same=sum(c[2]==c[3] for c in counts)
idle=read('idle-mtp.json')
assert idle['allocation']=='214928' and idle['four_idle'] and idle['model_stopped']
save('STATS.json',dict(stats=stats,wall_s=cost['wall'],counts=counts,same=same,v1same=v1same,v2same=v2same,v3same=v3same,anomalies=len(fails),retry=0))
lines=[f"V4 两遍需求条数相同的题有 {same}/20 道，V3 为 {v3same}/20，V2 为 {v2same}/20，V1 为 {v1same}/20。逐字命中 {rate(s['exact'],s['items'])}，40 份输出中 JSON 解析失败 {s['json_fail']} 份。",'',
'## 格式与引文','',
'| 组别 | 需求数 | JSON 失败 | 格式失败（含 JSON） | quote 逐字命中 |','|---|---:|---:|---:|---:|']
for g,z in stats.items():
    lines.append(f"| {g} | {z['items']} | {z['json_fail']} | {z['format_fail']} | {rate(z['exact'],z['items'])} |")
lines+=['','沿用 V1 解析器，允许识别外层 Markdown 代码围栏。严格要求正文直接为 JSON 时，V4-1 和 V4-2 分别有 %d 和 %d 份带围栏，裸 JSON 合计 %d/40。围栏清单见 EXCEPTIONS.json。原始输出原样保留。格式检查要求 needs 为非空数组，编号从 C1 起连续，quote、text 均为非空字符串。逐项检查 quote 是否是英文原题的连续子串，分母为全部可枚举项。V4 允许不连续引文，未逐字命中不影响格式合格。每项预算 1/m，m 为该遍该题项数。' % (20-stats['V4-1']['bare_json'],20-stats['V4-2']['bare_json'],s['bare_json']),'',
f"原样未命中 {s['nonmatches']} 项。格式异常与带围栏的记录见 [异常清单](EXCEPTIONS.json)，按组别、题号、项序号保留原始记录。解析结果见 [PARSED](PARSED/)，未重发、未修正。",'',
'## 每题条数','','| NEW20C | NEEDS_REF | N1 | N2 | V2-1 | V2-2 | V3-1 | V3-2 | V4-1 | V4-2 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for row in counts:lines.append('| '+' | '.join(str(x) if x is not None else '—' for x in row)+' |')
lines+=['| 合计 | '+' | '.join(str(sum(row[i] or 0 for row in counts)) for i in range(1,10))+' |','',
f"英文题面逐字取自 [V1 两遍请求](https://github.com/slyfeness/ledgercredit-private-review/tree/{v['commit']}/experiments/ledgercredit-m2m3-v1-20261214/REQUESTS)。第 16、20 题的 NEEDS_REF 题面与 V1 请求不同，NEEDS_REF 只作条数对照。[V2、V3 条数](https://github.com/slyfeness/ledgercredit-private-review/blob/{v3['commit']}/experiments/needs-v3-20261215/STATS.json)取自已核验提交。系统消息保留文件末尾换行。",'',
'## 成本与运行记录','','| 组别 | 输入 token | 正文 token | 思考 token | 生成 token | 单条中位秒 |','|---|---:|---:|---:|---:|---:|']
for g,z in stats.items():lines.append(f"| {g} | {z['input']} | {z['content']} | {z['reasoning']} | {z['completion']} | {z['median_s']:.3f} |")
lines+=['',f"40 次请求同时入队，每副本并发 10。首发到末次返回共 {cost['wall']:.3f} 秒，空正文 {s['empty']} 次，标记异常 {s['marker']} 次，触及上限 {s['long']} 次。正文与思考按 V1 对相应字段重新分词，生成总数取服务端 usage。",'',
'Qwen3.8-27B，vLLM 0.19.1，双 TP2、MTP 2、前缀缓存、CUDA Graph 512。温度 0.6，top_p 0.95，不传 seed。两遍独立盐，分词和生成均关闭思考，max_tokens 为 98,304 减实际输入。沿用 V1 的 needs 入口，改动见 [补丁](needs.patch)，原版默认设置保留。','',
f"服务作业步 214928.{idle['step']} 已结束，停服后四卡显存 {' / '.join(str(x[-1]) for x in idle['hardware'])} MiB。常驻作业保留。",'']
P('REPORT.md').write_text('\n'.join(lines))
print('same',same,'wall',cost['wall'],stats)
print('table',counts)
print('exceptions',len(fails))
