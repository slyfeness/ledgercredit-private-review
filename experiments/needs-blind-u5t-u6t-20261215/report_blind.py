from run_blind import *
from statistics import median
import tarfile,shutil
from concurrent.futures import ThreadPoolExecutor
modes={g:True for g in groups}
health=q.health(root/'resident')
cfg=q.read(out/'CONFIG.json')
cfg.update(per_replica_limit=40,run=q.read(out/'RUN_META.json'),health_after=health,retry=False,
           source_commits=sources,prompt_sha256=prompt_h,selection_sha256=sha((frozen/'SELECTION.json').read_bytes()),thinking_budget=None)
save(out/'CONFIG.json',cfg)
stats=q.read(out/'STATS.json')
assert len(stats['requests'])==80 and len(set(cfg['groups'].values()))==4
def one(x):
    k,g=x['key'],x['group']
    f=Path(g)/(k+'.json')
    raw=q.read(out/'RAW'/f)
    r=raw['request']
    assert r==q.read(out/'REQUESTS'/f) and r['max_tokens']==98304-x['input']
    verify_req(r,g,k,cfg['groups'][g])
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
for v in ['U5T','U6T']:ss[v]=summarize([(x,a) for x,a in pairs if x['group'].startswith(v)])
s=ss['total']=summarize(pairs)
miss=[]; counts={}; bad=[];wrapped=[]
for x,a in pairs:
    k,g=x['key'],x['group']
    counts[k,g]=len(a['items']) or None
    if not a['format_ok']:bad.append(dict(group=g,key=k,errors=a['errors'],file=f'OUTPUTS/{g}/{k}.md',items=a['items']))
    if a['json_ok'] and not a['bare_json']:wrapped.append([g,k])
    for i,item in enumerate(a['items'],1):
        if not item['match']['exact']:miss.append(dict(group=g,key=k,index=i,**item))
save(out/'EXCEPTIONS.json',dict(invalid=bad,quote_misses=miss,wrapped=wrapped,flags=s["flags"]))

from html import escape
from itertools import zip_longest
for n in ['SELECTION.json','QUESTIONS.json','BLIND_KEY.json']:
 save(out/n,(frozen/n).read_bytes())
lookup=q.read(out/'BLIND_KEY.json')
assert list(lookup)==keys
table=[[k,*[counts[k,g] for g in groups]] for k in keys]
same={v:sum(counts[k,v+'-1'] is not None and counts[k,v+'-1']==counts[k,v+'-2'] for k in keys) for v in ['U5T','U6T']}
stats.update(stats=ss,counts=table,same=same,retry=0)
save(out/'STATS.json',stats)
def clean(v):
 return escape(str(v),quote=False).replace('|','&#124;').replace('\n','<br>').replace('*','&#42;').replace('_','&#95;').replace('[','&#91;').replace(']','&#93;')
def render(k,g):
 rows=q.read(out/'PARSED'/g/(k+'.json'))['data']
 body=(out/'OUTPUTS'/g/(k+'.md')).read_bytes().decode()
 if body=='':return ['*正文为空，保留原始空位。*','']
 if not rows['format_ok']:
  return ['~~~~text',body,'~~~~','']
 ret=['| 编号 | 中文需求 | 英文引文 |','|---|---|---|']
 for it in rows['items']:
  ret.append('| '+' | '.join(clean(it['raw'][x]) for x in ('id','text','quote'))+' |')
 return ret+['']
audit=[]
for blind in (True,False):
 doc=['# 题目信息需求拆分 · '+('匿名验收' if blind else '版本对照'),'',
      '每题下的 A、B、C、D 仅在该题内有效，顺序逐题独立打乱。' if blind else '每道题按版本和遍次列出四份拆分。各小节标题链接至原始正文。',
      '',' · '.join('['+k[-2:]+'](#'+k.lower()+')' for k in keys),'']
 for k in keys:
  assert sorted(lookup[k].values())==sorted(groups) and list(lookup[k])==list('ABCD')
  doc+=['## '+k,'','~~~~text',questions[k]['question'],'~~~~','']
  for label,g in (lookup[k].items() if blind else [(g,g) for g in groups]):
   block=render(k,g)
   doc+=['### '+('结果 '+label if blind else f'[{g}](OUTPUTS/{g}/{k}.md)'),'']+block
   audit.append((k,g,sha('\n'.join(block).encode())))
 text='\n'.join(doc)
 if blind:assert not any(marker in text for marker in ['U5T','U6T','OUTPUTS/','BLIND_KEY','RAW/','U5-','U6-'])
 assert text.count('## BCP_')==20 and text.count('### ')==80
 save(out/('BLIND_REVIEW.md' if blind else 'COMPARE_U5T_U6T.md'),text)
assert len(audit)==160 and len(set(audit[:80]))==80 and sorted(audit[:80])==sorted(audit[80:])
save(out/'CHECKS.json',dict(prompt_sha256=prompt_h,verified_requests=80,body_matched=80,thinking_matched=80,question_count=20,anonymous_results=80,unblinded_results=80,rendered_blocks_equal=True,version_markers_in_blind=0,groups_per_question=4,query_id_overlap=sel['overlap'],calculation='1/m'))
selection=['# 抽样记录','','仅从固定的 664 道训练题中取样。候选和抽样顺序见 [SELECTION.json](SELECTION.json)，所选英文原文见 [QUESTIONS.json](QUESTIONS.json)。','',
 f"- 切分索引 {sel['split']}，SHA-256 为 {sel['split_sha256']}，只提取 train 数组。",
 f"- 题库 {sel['source']}，SHA-256 为 {sel['source_sha256']}。准备回执的 heldout_decoded 为 0，核对 664 个 ID 完全相同后只提取英文 question。",
 f"- 核对 {len(sel['history_inputs'])} 份输入目录，覆盖 NEEDS 历史拆分和人工验收使用的 NEW20C。用已有的历史索引进一步排除 M2 设计、人工核查、早期留出集、FRESH10、NEW10/B、NEW20/B/C、BCPNEW20 等历史题。只核对可追溯的使用记录，不推断未登记的人工使用。",
 f"- 取排除集合的并集去掉 {sel['excluded_count']} 题。按 NFKC、大小写折叠和空白规范化去重（只用于匹配），另排除 {len(sel['duplicate_ids'])} 题，剩 {sel['candidate_count']} 题。",
 f"- 以数字 ID 升序排列，用 Python {sys.version.split()[0]} 的 random.Random(42).sample 无放回抽取 20 题。按抽中顺序编号，没有按模型表现筛选。与每个排除集合的交集均为 0。",
 '- 抽样、题面和盲审映射均在请求前冻结。每题单独用系统随机源打乱四份结果，映射独立存档，与抽题种子分离。','',
 '| 编号 | query_id | 英文原题 SHA-256 |','|---|---:|---|']
for k,r in questions.items():selection.append(f"| {k} | {r['query_id']} | {r['sha256']} |")
save(out/'SELECTION.md','\n'.join(selection)+'\n')

m=stats['metrics']
def flags(k):return sum(k in a['flags'] for a in stats['requests'])
def rate(a,n):return f'{a}/{n}（{100*a/n:.2f}%）' if n else '—'
lines=[f"20 道新题共 80 份结果，{80-s['format_fail']} 份通过格式检查，合并耗时 {stats['wall_seconds']:.2f} 秒。两遍条数相同的题目，U5T 有 {same['U5T']} 道，U6T 有 {same['U6T']} 道。",'',
'[匿名验收](BLIND_REVIEW.md) · [抽样记录](SELECTION.md) · [逐请求统计](STATS.json) · [异常记录](EXCEPTIONS.json)','',
'| 组别 | 需求条数 | JSON 失败 | 格式失败（含 JSON） | 引文逐字命中 | 输入 Token | 思考 Token | 正文 Token | 总生成 Token | 单条中位秒 |',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for name_,v in ss.items():
 lines.append('| '+' | '.join(map(str,[name_,v['items'],v['json_fail'],v['format_fail'],rate(v['exact'],v['items']),*[v[t] for t in ['input','reasoning','content','completion']],round(v['median_s'],2)]))+' |')
for ex in bad:
 z=q.read(out/'RAW'/ex['group']/(ex['key']+'.json'))
 c=z['raw_response']['choices'][0]
 lines+=['',f"{ex['group']} 的 {ex['key']} 请求返回 {c['finish_reason']}，生成 {len(c['token_ids'])} Token，结束标记出现 {c['token_ids'].count(248069)} 次，正文为空，耗时 {z['elapsed']:.2f} 秒。空正文、标记异常及 JSON 失败均来自此请求。未重采样，未把思考文本当作正文。该组需求数仅来自 19 份可解析结果。U6T 的条数一致按全部题计算为 {same['U6T']}/20，仅限两遍都可解析的题为 {same['U6T']}/19。"]
lines+=['',f"80 份中有 {s['bare']} 份直接输出 JSON，U7 解析器允许代码围栏。预算沿用每份的 1/m。逐字命中按整段英文引文是否出现在原题统计。条数一致只比较两遍需求项数，分母均为 20。未做语义评分或输出修正。",
'',f"截断 {flags('length')}，空正文 {flags('empty')}，思考标记异常 {flags('marker')}，空思考 {s['empty_think']}，重发 0。MTP 接受率 {m['mtp_acceptance_rate']:.2%}，KV 峰值 {max(m['peak_kv_fraction']):.2%}，抢占 {int(m['preemptions'])}。思考和正文按原文重新分词，总生成取服务端 usage。",
'',f"沿用 U7 常驻作业步 {health['job']}.{health['step']}，客户端步 {cfg['run']['job']}.{cfg['run']['step']}。两副本健康检查均返回 HTTP 200，服务保持运行。",
'','Qwen3.8-27B，vLLM 0.19.1，双 TP2、MTP 2、CUDA Graph 512、前缀缓存。四组同时提交，每副本 40 条，每组独立缓存盐。温度 0.6，top_p 0.95，无 seed，开思考，不设思考预算，max_tokens = 98304 减实际模板输入。每条只有指定系统消息和原始英文问题。','',
'## 冻结来源','']
for v,c in sources.items():
 lines.append(f'- [{v} 固定提交](https://github.com/slyfeness/ledgercredit-private-review/commit/{c})'+(f" · [实际提示词](PROMPT_NEEDS_{v}.md) · SHA-256 为 {prompt_h[v]}" if v in prompt_h else ' · 快测程序、解析器和推理参数'))
lines+=['','## 验收后核对','','[具名对照](COMPARE_U5T_U6T.md) · [独立映射表](BLIND_KEY.json) · [请求](REQUESTS/) · [原始响应](RAW/) · [正文](OUTPUTS/) · [思考](THINK/) · [解析](PARSED/) · [核验记录](CHECKS.json)']
save(out/'REPORT.md','\n'.join(lines)+'\n')
for f in [d/'select_questions.py',d/'route.py',d/'run_blind.py',d/'quick_blind.py',d/'report_blind.py',d/'run.log',root/'audit.py',root/'u7/quick_u7.py']:
 shutil.copyfile(f,out/f.name)
for f in list(root.glob('ledgercredit/*.py'))+list(root.glob('tests/*.py')):
 save(out/f.relative_to(root),f.read_bytes())
for sub in ('REQUESTS','RAW','PARSED','OUTPUTS','THINK'):
 assert len(list((out/sub).glob('*/*')))==80
print('\n'.join(lines[:16]),flush=True)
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
