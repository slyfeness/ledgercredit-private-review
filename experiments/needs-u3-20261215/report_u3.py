from run_u3 import *
from statistics import median
import tarfile,shutil
from concurrent.futures import ThreadPoolExecutor
base=preflight()
health=q.health(root/'resident')
cfg=q.read(out/'CONFIG.json')
cfg.update(per_replica_limit=40,run=q.read(out/'RUN_META.json'),health_after=health,retry=False,
           u2t_source='5f691882740803814740082f74691d5ab5cbc94b',u2_source='898c4390ef1bccc8be359dd552275565371db761',thinking_budget=None)
save(out/'CONFIG.json',cfg)
stats=q.read(out/'STATS.json')
assert len(stats['requests'])==80 and len(set(cfg['groups'].values()))==4
def one(x):
    k,g=x['key'],x['group']
    f=Path(g)/(k+'.json')
    raw=q.read(out/'RAW'/f)
    r=raw['request']
    assert r==q.read(out/'REQUESTS'/f)==dict(base[g,k],messages=[dict(role='system',content=p.read_bytes().decode()),base[g,k]['messages'][1]],cache_salt=cfg['groups'][g],max_tokens=98304-x['input'])
    msg=raw['raw_response']['choices'][0]['message']
    text=msg.get('content') or ''
    def count(s):
        return q.Relay().request(q.backend.ENDPOINTS[raw['replica']]+'/tokenize',dict(model=q.MODEL,prompt=s,add_special_tokens=False),timeout=180)['count'] if s else 0
    x['content']=count(text)
    reason=msg.get('reasoning')
    if reason is None:reason=msg.get('reasoning_content')
    if reason is None:reason=''
    assert isinstance(reason,str)
    dest=out/'THINK'/f.with_suffix('.txt')
    if modes[g]:
        save(dest,reason.encode('utf-8'))
        assert dest.read_bytes()==reason.encode('utf-8')
    x['reasoning_chars']=len(reason)
    x['reasoning_sha256']=sha(reason.encode('utf8'))
    x['reasoning']=count(reason)
    save(out/'OUTPUTS'/f.with_suffix('.md'),text)
    parsed=q.read(out/'PARSED'/f)['data']
    assert parsed==q.inspect(text,r['messages'][1]['content'])
    return parsed
with ThreadPoolExecutor(10) as pool:
    values=list(pool.map(one,stats['requests']))
pairs=list(zip(stats['requests'],values))
def summarize(pairs):
    rows=[t for x,a in pairs for t in a['items']]
    return dict(total=len(pairs),items=len(rows),json_fail=sum(not a['json_ok'] for x,a in pairs),
      format_fail=sum(not a['format_ok'] for x,a in pairs),bare=sum(a['bare_json'] for x,a in pairs),
      **{k:sum(t['match'][k] for t in rows) for k in ('exact','trim','casefold','both')},
      **{k:sum(x[k] for x,a in pairs) for k in ('input','content','reasoning','completion')},
      median_s=median(x['elapsed'] for x,a in pairs),
      median_chars=median(x['reasoning_chars'] for x,a in pairs),
      max_chars=max(x['reasoning_chars'] for x,a in pairs),
      max_key=max((x for x,a in pairs),key=lambda t:t['reasoning_chars'])['key'],
      empty_think=sum(not x['reasoning_chars'] for x,a in pairs),
      flags=[(x['group'],x['key'],x['flags']) for x,a in pairs if x['flags']])
ss={g:summarize([(x,a) for x,a in pairs if x['group']==g]) for g in groups}
ss['U3']=summarize([(x,a) for x,a in pairs if not modes[x['group']]])
ss['U3T']=summarize([(x,a) for x,a in pairs if modes[x['group']]])
s=ss['total']=summarize(pairs)
miss=[]; counts={}; bad=[];wrapped=[]
for x,a in pairs:
    k,g=x['key'],x['group']
    counts[k,g]=len(a['items']) or None
    if not a['format_ok']:bad.append(dict(group=g,key=k,errors=a['errors'],file=f'OUTPUTS/{g}/{k}.md',items=a['items']))
    if a['json_ok'] and not a['bare_json']:wrapped.append([g,k])
    for i,item in enumerate(a['items'],1):
        if not item['match']['exact']:miss.append(dict(group=g,key=k,index=i,**item))
save(out/'EXCEPTIONS.json',dict(invalid=bad,quote_misses=miss,wrapped=wrapped))
old=u2('STATS.json')
oldT=u2t('STATS.json')
assert [r[:-2] for r in oldT['counts']]==old['counts']
table=[[r[0],*r[-4:],*[counts[r[0],g] for g in groups]] for r in oldT['counts']]
assert [r[0] for r in table]==keys
same={};comparable={}
for i,k in enumerate(['U2','U2T','U3','U3T']):
    vals=[r[1+i*2:3+i*2] for r in table]
    same[k]=sum(a is not None and a==b for a,b in vals)
    comparable[k]=sum(a is not None and b is not None for a,b in vals)
assert same['U2']==old['same'] and same['U2T']==oldT['same']
stats.update(stats=ss,counts=table,same=same,comparable=comparable,retry=0)
save(out/'STATS.json',stats)
print('same',same,comparable,'80 requests',stats['wall_seconds'],flush=True)
print(ss['U3'],ss['U3T'],flush=True)
def rate(a,n):return f'{a}/{n}（{100*a/n:.2f}%）' if n else '—'
lines=[f"U3 关思考有 {same['U3']}/20 题两遍条数相同，开思考有 {same['U3T']}/20 题相同。U2 对应为 {same['U2']}/20 和 {same['U2T']}/20。80 次请求共耗时 {stats['wall_seconds']:.2f} 秒。",'',
'| 组 | 需求条数 | JSON 失败 | 格式失败（含 JSON） | 逐字 | 去首尾空白 | 忽略大小写 | 两者同时 |',
'|---|---:|---:|---:|---:|---:|---:|---:|']
for g,t in ss.items():
    lines.append('| '+' | '.join(map(str,[g,t['items'],t['json_fail'],t['format_fail'],*[rate(t[j],t['items']) for j in ('exact','trim','casefold','both')]]))+' |')
lines+=['',f"沿用 U2 解析器，允许 Markdown 代码围栏，直接为 JSON 的有 {s['bare']}/80 份。要求非空数组、从 C1 起连续的编号和非空 quote、text。引文命中只作统计，分母为可解析的所有需求项。按每份的 1/m 分配预算。未修正或重发。见 [异常明细](EXCEPTIONS.json)。",'']
if not bad:lines.append('本轮没有 JSON 解析失败或格式错误。')
for b in bad:
    failures=['第 %d 项 '%i+', '.join(r['errors']) for i,r in enumerate(b['items'],1) if r['errors']]
    lines.append(f"- [{b['group']} {b['key']}]({b['file']}) {' '.join(b['errors']+failures)}")
lines+=['','## 每题需求条数','','| NEW20C | U2-1 | U2-2 | U2T-1 | U2T-2 | U3-1 | U3-2 | U3T-1 | U3T-2 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in table:lines.append('| '+' | '.join(str(t) if t is not None else '—' for t in r)+' |')
lines+=['| 合计 | '+' | '.join(str(sum(r[j] or 0 for r in table)) for j in range(1,9))+' |','',
f"— 表示无可用条数。U3 两遍均可计数 {comparable['U3']} 题，U3T 两遍均可计数 {comparable['U3T']} 题。条数一致只比较项数。复用 [U2](https://github.com/slyfeness/ledgercredit-private-review/blob/898c4390ef1bccc8be359dd552275565371db761/experiments/needs-u2-20261215/STATS.json) 和 [U2T](https://github.com/slyfeness/ledgercredit-private-review/blob/5f691882740803814740082f74691d5ab5cbc94b/experiments/needs-u2t-20261215/STATS.json) 的固定统计。",'',
'## 运行','','| 组 | 输入 token | 正文 token | 思考 token | 总生成 token | 中位耗时（秒） |','|---|---:|---:|---:|---:|---:|']
for g,t in ss.items():
    lines.append('| '+' | '.join(map(str,[g,*[t[k] for k in ('input','content','reasoning','completion')],round(t['median_s'],3)]))+' |')
m=stats['metrics']
lines+=['','## 思考长度','','| 组 | 字符数中位数 | 最大值 | 最长题号 | 思考字段为空 |','|---|---:|---:|---|---:|']
for g in ("U3T-1","U3T-2","U3T"):
    t=ss[g]
    lines.append(f"| {g} | {t['median_chars']:g} | {t['max_chars']} | {t['max_key']} | {t['empty_think']} |")
lines+=['','按响应中原始思考字符串的 Unicode 码点计数，含空白和换行。每份按 UTF-8 原样保存至 [THINK](THINK/)，逐一与 RAW 核对。']
def flagged(k):return sum(k in a['flags'] for a in stats['requests'])
lines+=['',f"80 次调用同时入队，每副本并发 40，每组各 10 条，整批 {stats['wall_seconds']:.3f} 秒。空正文 {flagged('empty')}，标记异常 {flagged('marker')}，截断 {flagged('length')}，重发 0。正文与思考按 V4 重新分词，生成总数取服务端 usage。MTP 接受率 {m['mtp_acceptance_rate']:.2%}，KV 峰值 {max(m['peak_kv_fraction']):.2%}，抢占 {int(m['preemptions'])}。",'',
"Qwen3.8-27B，vLLM 0.19.1，双 TP2、MTP 2、CUDA Graph 512、前缀缓存。温度 0.6，top_p 0.95，U3 关闭思考，U3T 开启思考，不传思考预算，无 seed，四组各用独立盐，max_tokens = 98304 减实际模板输入。80 条用户消息逐条与 U2 或 U2T 一致，系统消息逐字节保留文件末尾换行。",'',
f"服务步 {health['job']}.{health['step']}，客户端步 214928.{cfg['run']['step']}。跑完继续常驻，两个端点均返回 HTTP 200，四卡显存 {' / '.join(map(str,health['memory_MiB'].values()))} MiB。",'',
'[提示词](PROMPT_NEEDS_U3.md) · [请求](REQUESTS/) · [原始响应](RAW/) · [正文](OUTPUTS/) · [解析](PARSED/) · [配置](CONFIG.json) · [统计](STATS.json)']
save(out/'REPORT.md','\n'.join(lines)+'\n')
for f in (p,root/'u3/run_u3.py',root/'u3/gen_quick.py',root/'u3/quick_u3.py',Path(__file__),root/'audit.py',root/'QUICK_TESTS.log',root/'u3/run.log'):
    shutil.copyfile(f,out/f.name)
for f in list(root.glob('ledgercredit/*.py'))+list(root.glob('tests/*.py'))+list(root.glob('inputs/*.json')):
    save(out/f.relative_to(root),f.read_bytes())
for sub in ('REQUESTS','RAW','PARSED','OUTPUTS','THINK'):
    assert len(list((out/sub).glob('*/*')))==(40 if sub=='THINK' else 80)
manifest=[]
for f in sorted(out.rglob('*')):
    if not f.is_file() or f.name=='SHA256SUMS':continue
    n=f.relative_to(out).as_posix()
    b=f.read_bytes()
    q.safe(n,b)
    manifest.append(sha(b)+'  '+n+'\n')
save(out/'SHA256SUMS',''.join(manifest))
tmp=out.with_suffix('.part')
with tarfile.open(tmp,'w') as t:
    for f in sorted(out.rglob('*')):
        if f.is_file():t.add(f,f.relative_to(out).as_posix())
tmp.replace(out.with_suffix('.tar'))
print('sealed',len(manifest)+1,sha((out/'SHA256SUMS').read_bytes()),flush=True)
