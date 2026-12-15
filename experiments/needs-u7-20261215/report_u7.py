from run_u7 import *
from statistics import median
import tarfile,shutil
from concurrent.futures import ThreadPoolExecutor
base=preflight()
health=q.health(root/'resident')
cfg=q.read(out/'CONFIG.json')
cfg.update(per_replica_limit=40,run=q.read(out/'RUN_META.json'),health_after=health,retry=False,
           u6_source='039fba0513a1f24fa5661785086b58b2a59f8e40',thinking_budget=None)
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
ss['U7']=summarize([(x,a) for x,a in pairs if not modes[x['group']]])
ss['U7T']=summarize([(x,a) for x,a in pairs if modes[x['group']]])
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
oldT=u6('STATS.json')
table=[[r[0],*r[-4:],*[counts[r[0],g] for g in groups]] for r in oldT['counts']]
assert [r[0] for r in table]==keys
same={};comparable={}
for i,k in enumerate(['U6','U6T','U7','U7T']):
    vals=[r[1+i*2:3+i*2] for r in table]
    same[k]=sum(a is not None and a==b for a,b in vals)
    comparable[k]=sum(a is not None and b is not None for a,b in vals)
assert all(same[k]==oldT['same'][k] for k in ['U6','U6T'])
stats.update(stats=ss,counts=table,same=same,comparable=comparable,retry=0)
save(out/'STATS.json',stats)
print('same',same,comparable,'80 requests',stats['wall_seconds'],flush=True)
print(ss['U7'],ss['U7T'],flush=True)
def rate(a,n):return f'{a}/{n}（{100*a/n:.2f}%）' if n else '—'
lines=[f"U7 关思考有 {same['U7']}/20 题两遍条数相同，开思考有 {same['U7T']}/20 题相同。U6 对应为 {same['U6']}/20 和 {same['U6T']}/20。80 次请求共耗时 {stats['wall_seconds']:.2f} 秒。",'',
'| 组 | 需求条数 | JSON 失败 | 格式失败（含 JSON） | 逐字 | 去首尾空白 | 忽略大小写 | 两者同时 |',
'|---|---:|---:|---:|---:|---:|---:|---:|']
for g,t in ss.items():
    lines.append('| '+' | '.join(map(str,[g,t['items'],t['json_fail'],t['format_fail'],*[rate(t[j],t['items']) for j in ('exact','trim','casefold','both')]]))+' |')
lines+=['',f"沿用 U6 解析器，允许 Markdown 代码围栏，直接为 JSON 的有 {s['bare']}/80 份。要求非空数组、从 C1 起连续的编号和非空 quote、text。引文命中只作统计，分母为可解析的所有需求项。按每份的 1/m 分配预算。未修正或重发。见 [异常明细](EXCEPTIONS.json)。",'']
if not bad:lines.append('本轮没有 JSON 解析失败或格式错误。')
for b in bad:
    failures=['第 %d 项 '%i+', '.join(r['errors']) for i,r in enumerate(b['items'],1) if r['errors']]
    lines.append(f"- [{b['group']} {b['key']}]({b['file']}) {' '.join(b['errors']+failures)}")
lines+=['','## 每题需求条数','','| NEW20C | U6-1 | U6-2 | U6T-1 | U6T-2 | U7-1 | U7-2 | U7T-1 | U7T-2 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in table:lines.append('| '+' | '.join(str(t) if t is not None else '—' for t in r)+' |')
lines+=['| 合计 | '+' | '.join(str(sum(r[j] or 0 for r in table)) for j in range(1,9))+' |','',
f"— 表示无可用条数。U7 两遍均可计数 {comparable['U7']} 题，U7T 两遍均可计数 {comparable['U7T']} 题。条数一致只比较项数。复用 [U6 与 U6T 的固定统计](https://github.com/slyfeness/ledgercredit-private-review/blob/039fba0513a1f24fa5661785086b58b2a59f8e40/experiments/needs-u6-20261215/STATS.json)。",'',
'## 运行','','| 组 | 输入 token | 正文 token | 思考 token | 总生成 token | 中位耗时（秒） |','|---|---:|---:|---:|---:|---:|']
for g,t in ss.items():
    lines.append('| '+' | '.join(map(str,[g,*[t[k] for k in ('input','content','reasoning','completion')],round(t['median_s'],3)]))+' |')


from html import escape
from itertools import zip_longest
v3=u5('STATS.json')
prior='https://github.com/slyfeness/ledgercredit-private-review/blob/'+cfg['u6_source']+'/experiments/needs-u6-20261215/'
link3='https://github.com/slyfeness/ledgercredit-private-review/blob/e5b4935a606759e3506475afd7d4acc2bef8ff20/experiments/needs-u5-20261215/STATS.json'
ov=['','[打开 20 题、八组逐题对照](COMPARE_U6_U7.md) · [U5 统计]('+link3+') · [U6 统计]('+prior+'STATS.json)','',
'## 三版拆分结果','','| 组 | 第一遍条数 | 第二遍条数 | 两遍条数一致 | 英文引文逐字命中 | 输入 Token | 思考 Token | 正文 Token | 生成 Token | 单条中位秒 |',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
tot=['','| 版本 | 总条数 | 输入 Token | 生成 Token | 输入与生成合计 | 80 条合并墙钟秒 |','|---|---:|---:|---:|---:|---:|']
summary={}
for v,data in [('U5',v3),('U6',oldT),('U7',stats)]:
    vs=data['stats']
    for g in [v,v+'T']:
        z=vs[g]
        ov.append('| '+' | '.join(map(str,[g,vs[g+'-1']['items'],vs[g+'-2']['items'],rate(data['same'][g],20),rate(z['exact'],z['items']),*[z[h] for h in ('input','reasoning','content','completion')],round(z['median_s'],3)]))+' |')
    z=vs['total']
    tot.append('| '+' | '.join(map(str,[v,z['items'],z['input'],z['completion'],z['input']+z['completion'],round(data['wall_seconds'],3)]))+' |')
    summary[v]=dict(wall_seconds=data['wall_seconds'],stats=vs,same={g:data['same'][g] for g in (v,v+'T')})
save(out/'VERSION_STATS.json',summary)
ov.append('')
ov.append('历史 U5-2 第 09 题有一份 JSON 解析失败，该遍的 111 条来自可解析的 19 份。')
lines[1:1]=ov+tot+['','T 表示开启思考。条数一致仅比较同题两遍的条数，引文命中仅检查连续原文。各版本均用 20 题 × 四组，U5 和 U6 复用历史记录。统计仅辅助人工验收，不代表语义准确率。','','## U7 四组明细']
def fmt(x):
    if x is None:return ''
    d=x['raw']
    def clean(v):
        return escape(str(v),quote=False).replace('|','&#124;').replace('\n','<br>').replace('*','&#42;').replace('_','&#95;')
    if x['errors']:return clean(json.dumps(d,ensure_ascii=False))
    return '**'+clean(d['id'])+'** '+clean(d['text'])+'<br>'+clean(d['quote'])
doc=['# NEW20C · U6 与 U7 逐题验收','','20 道英文原题，每题八份输出。每个表头链接到对应的原始正文，左右只按输出顺序排版，不按语义配对。空格表示该侧没有对应序号。','',' · '.join(f'[{k[-2:]}](#{k})' for k in keys),'']
checklist=[]
for k in keys:
    question=q.read(root/'inputs'/(k+'.json'))['question']
    doc+=['## '+k,'','~~~~text',question,'~~~~','']
    for g in groups:
        label=('开思考' if modes[g] else '关思考')+' · 第 '+g[-1]+' 遍'
        cols=[];titles=[];unparsed=[]
        for ver in [6,7]:
            n=g.replace('7',str(ver))
            path=n+'/'+k+'.json'
            obj=u6('RAW/'+path) if ver==6 else q.read(out/'RAW'/path)
            assert obj['request']['messages'][1]['content']==question
            body=obj['raw_response']['choices'][0]['message'].get('content') or ''
            a=q.inspect(body,question)
            assert a==(u6('PARSED/'+path) if ver==6 else q.read(out/'PARSED'/path))['data']
            c=a['items']
            assert (len(c) or None)==table[keys.index(k)][1+groups.index(g)+(ver-6)*4]
            cols.append(c)
            assert (not modes[g] or ver==6 or (out/'THINK'/n/(k+'.txt')).is_file())
            if not a['format_ok']:unparsed.append((n,body))
            titles.append(f"[{n}]({prior if ver==6 else ''}OUTPUTS/{n}/{k}.md) · "+(f'{len(c)} 条' if a['format_ok'] else '解析异常，见下方原文'))
            checklist.append(dict(key=k,group=n,question_sha256=sha(question.encode()),output_sha256=sha(body.encode()),items=len(c),format_ok=a['format_ok']))
        doc+=['### '+label,'','| '+' | '.join(titles)+' |','|---|---|']
        for l,r in zip_longest(*cols):
            doc.append('| '+fmt(l)+' | '+fmt(r)+' |')
        doc+=['']
        for n,body in unparsed:doc+=['**'+n+' 原始正文（无法完整解析）**','','~~~~text',body,'~~~~','']
assert len(checklist)==160 and len({(r['key'],r['group']) for r in checklist})==160
assert all(body['group'].startswith(('U6','U7')) for body in checklist)
save(out/'COMPARISON_CHECKS.json',checklist)
save(out/'COMPARE_U6_U7.md','\n'.join(doc))
print('comparisons',len(checklist),sum(r['items'] for r in checklist),flush=True)

m=stats['metrics']
lines+=['','## 思考长度','','| 组 | 字符数中位数 | 最大值 | 最长题号 | 思考字段为空 |','|---|---:|---:|---|---:|']
for g in ("U7T-1","U7T-2","U7T"):
    t=ss[g]
    lines.append(f"| {g} | {t['median_chars']:g} | {t['max_chars']} | {t['max_key']} | {t['empty_think']} |")
lines+=['','按响应中原始思考字符串的 Unicode 码点计数，含空白和换行。每份按 UTF-8 原样保存至 [THINK](THINK/)，逐一与 RAW 核对。']
def flagged(k):return sum(k in a['flags'] for a in stats['requests'])
lines+=['',f"80 次调用同时入队，每副本并发 40，每组各 10 条，整批 {stats['wall_seconds']:.3f} 秒。空正文 {flagged('empty')}，标记异常 {flagged('marker')}，截断 {flagged('length')}，重发 0。正文与思考按 V4 重新分词，生成总数取服务端 usage。MTP 接受率 {m['mtp_acceptance_rate']:.2%}，KV 峰值 {max(m['peak_kv_fraction']):.2%}，抢占 {int(m['preemptions'])}。",'',
"Qwen3.8-27B，vLLM 0.19.1，双 TP2、MTP 2、CUDA Graph 512、前缀缓存。温度 0.6，top_p 0.95，U7 关闭思考，U7T 开启思考，不传思考预算，无 seed，四组各用独立盐，max_tokens = 98304 减实际模板输入。80 条用户消息逐条与 U6 或 U6T 一致，系统消息逐字节保留文件末尾换行。",'',
f"服务步 {health['job']}.{health['step']}，客户端步 214928.{cfg['run']['step']}。跑完继续常驻，两个端点均返回 HTTP 200，四卡显存 {' / '.join(map(str,health['memory_MiB'].values()))} MiB。",'',
'[提示词](PROMPT_NEEDS_U7.md) · [请求](REQUESTS/) · [原始响应](RAW/) · [正文](OUTPUTS/) · [解析](PARSED/) · [配置](CONFIG.json) · [统计](STATS.json)']
lines+=['',f"提示词 SHA-256 为 {sha(p.read_bytes())}。与 U6 比较时保留英文原题和全部输出，未做语义判定。"]
save(out/'REPORT.md','\n'.join(lines)+'\n')
for f in (p,root/'u7/run_u7.py',root/'u7/quick_u7.py',Path(__file__),root/'audit.py',root/'QUICK_TESTS.log',root/'u7/run.log'):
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
