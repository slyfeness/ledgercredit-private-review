from run import *
from collections import Counter,defaultdict
from final_stage import extract
from plain_request import reasoning_counts
import statistics,html,tarfile
types=['P-ret','P-use','E','O','W']
def units(k):
 return [*loc[k]['rows'],*([loc[k]['tail']] if loc[k]['tail'] else []),'未映射']
def unit(k,u):
 assert u in units(k) or not u,(k,u)
 return u or '未映射'
def md(s):
 return html.escape(str(s),quote=False).replace('|','&#124;').replace('\n','<br>').replace('*','&#42;').replace('[','&#91;').replace(']','&#93;')
def state(st):
 return '(未知)' if not st else '('+str(st['h'])+','+str(st['s'])+')'
def table(r):
 return '| '+' | '.join(str(x) for x in r)+' |'
def head(cols):
 return ['',table(cols),table(['---']*len(cols))]
def parsed(k,b):
 obj,diag=p.mapped(b,k,loc[k])
 an,compat,m,c=extract(b,loc[k])
 assert m['events']==obj['events'] and m['states']==obj['states']

 assert len({i['original_line'] for i in obj['events']})==len(obj['events'])
 for x in obj['events']:
  assert x['original_cells'][0] in types
  unit(k,x['location']['unit'])
 for i in c['history']:
  unit(k,i['unit'])
 return obj,diag,an,compat,c
def describe(k,g,obj,c):
 ev=defaultdict(list); st=defaultdict(list)
 def link(n):
  return f'[行{n}](OUTPUTS/{g}/{k}.md#L{n})'
 for row in obj['events']:
  t,need,cand,at,h,s,behavior,evide,why=row['original_cells']
  u=unit(k,row['location']['unit'])
  ev[u].append(f'**{t}** {md(need)} · {md(cand)}<br>{md(at)} · {link(row["original_line"])}<br>{md(behavior)}')
 for row in c['history']:
  if row['kind'] not in ['P-ret','P-use','STATE']:continue
  u=unit(k,row['unit'])
  pref='**'+row['kind']+'** '+md(row['need'])+' · '+md(row['candidate'])
  status=state(row['before'])+' → '+state(row['after']) if row['applied'] else '未应用，原值 '+state(row['before'])
  st[u].append(pref+'<br>'+md(row['where'])+' · '+link(row['original_line'])+'<br>'+status)
 return ev,st
def audit():
 assert (out/'PROMPT_M3_P20_1.md').read_bytes()==sysmsg
 assert read(out/'LOCATIONS.json')=={k:loc[k] for k in keys} and read(out/'STOPS.json')=={k:stops[k] for k in keys}
 audit=read(out/'REQUEST_AUDIT.json'); assert len(audit)==16
 salts=set()
 for k in keys:
  src=read(e/'REQUESTS/E2E-1'/(k+'.json'))
  pre,body,post=parts(src['messages'][1]['content'])
  for g in groups:
   a,=[a for a in audit if a['key']==k and a['group']==g]
   req=read(out/'REQUESTS'/g/(k+'.json'))
   assert req['messages'][0]['content'].encode()==sysmsg
   x,y,z=parts(req['messages'][1]['content'])
   assert (pre,post)==(x,z)
   needs=read(out/('NEEDS_COARSE.json' if g[0]=='G' else 'NEEDS_FINE.json'))[k]
   assert y=='\n'.join(f'| C{i} | '+needs[f'C{i}']+' |' for i in range(1,len(needs)+1))
   assert y=='\n'.join(f'| C{i} | '+s+' |' for i,s in enumerate(spec['needs'][k[-2:]][int(g[0]=='F')].splitlines(),1))
   assert a['user']==sha((x+y+z).encode()) and a['system']==sha(sysmsg)
   assert req==quick.payload(sysmsg.decode(),x+y+z,a['prompt_tokens'],req['cache_salt'],True,None)
   rev=copy.deepcopy(req);rev['messages'][1]['content']=x+body+z
   assert dict(rev,cache_salt=src['cache_salt'],max_tokens=src['max_tokens'])==src
   salts.add(req['cache_salt'])
 assert len(salts)==16
def probe():
 audit()
 for k in keys:
  b=(e/'OUTPUTS/E2E-1'/(k+'.md')).read_text()
  obj,diag,an,compat,c=parsed(k,b)
  ev,st=describe(k,'G1',obj,c)
  print('frozen parser probe',k,len(obj['events']),sum(map(len,ev.values())),len(c['history']),sum(map(len,st.values())))
def collect():
 audit()
 assert len(list((out/'RAW').glob('*/*.json')))==16
 te=read(out/'TELEMETRY.json')
 costs=[]; work=[]; data={}; result={}; distr={}
 for g in groups:
  for k in keys:
   path=Path(g)/(k+'.json')
   r=read(out/'RAW'/path);req=read(out/'REQUESTS'/path)
   assert r['request']==req
   raw=r['raw_response']; ch,=raw['choices']
   msg=ch['message'];reason=msg.get('reasoning') or msg.get('reasoning_content') or ''
   b,stat=quick.response(raw,req)
   assert b==(msg.get('content') or '') and stat['input']+req['max_tokens']==98304
   ids=ch.get('token_ids') or []
   a=dict(group=g,key=k,call_id=g+'/'+k,replica=r['replica'],start=r['start'],end=r['end'],seconds=r['elapsed'],input_tokens=stat['input'],max_tokens=req['max_tokens'],completion_tokens=stat['completion'],finish_reason=ch['finish_reason'],empty=not b.strip(),empty_thinking=not reason.strip(),marker_count=ids.count(248069),marker_anomaly=ids.count(248069)!=1 or bool(re.search(r'</?think>',b)),length=ch['finish_reason']=='length',flags=stat['flags'],thinking_by_marker=stat['thinking'],retries=0)
   costs.append(a)
   work.append(dict(call_id=a['call_id'],replica=r['replica'],attempts=[dict(attempt=1,usage=raw['usage'],reasoning_content=reason,content=b,finish_reason=ch['finish_reason'])]))
   save(out/'OUTPUTS'/path.with_suffix('.md'),b)
   save(out/'THINK'/path.with_suffix('.txt'),reason)
   obj,diag,an,compat,c=parsed(k,b)
   for d,t in [('MAPPED_OUTPUTS',obj),('STATES',obj['states']),('EVENTS',obj['events']),('STATE_HISTORY',c['history']),('CONVERSION_LOGS',c),('PARSE_AUDIT',diag)]:
    save(out/d/path,t)
   save(out/'COMPATIBLE_OUTPUTS'/path.with_suffix('.md'),compat)
   data[g,k]=describe(k,g,obj,c)
   bins={u:Counter() for u in units(k)}
   for i in obj['events']:bins[unit(k,i['location']['unit'])][i['original_cells'][0]]+=1
   distr.setdefault(k,{})[g]={u:{t:bins[u][t] for t in types} for u in bins}
   d={t:sum(h[t] for h in bins.values()) for t in types}
   assert sum(d.values())==len(obj['events'])==sum(map(len,data[g,k][0].values()))
   result.setdefault(g,{})[k]=dict(**d,events=len(obj['events']),explicit_STATE=sum(x['original_cells'][0]=='STATE' for x in obj['states']),state_rows=len(obj['states']),status_entries=sum(map(len,data[g,k][1].values())),**{t:diag[t] for t in ['invalid','failed','unmapped','unmapped_state']},**{t:an['summary'][t] for t in ['expected','covered','complete_five','terminal_count']},issue_counts=dict(Counter(x['code'] for x in c['issues'])))
 totals={g:{t:sum(result[g][k][t] for k in keys) for t in result[g][keys[0]] if t!='issue_counts'} for g in groups}
 def delta(name):
  if not all(name in b for b in te['after']):return None
  return int(sum(b[name]-a.get(name,0) for a,b in zip(te['before'],te['after'])))
 draft=delta('spec_decode_num_draft_tokens_total');acc=delta('spec_decode_num_accepted_tokens_total')
 quick.health(q/'resident')
 for row,n in zip(costs,reasoning_counts(be.Relay(),work),strict=True):
  assert row['call_id']==n['call_id'] and n['reasoning_tokens'] is not None and n['content_tokens'] is not None
  row.update(n)
 def subtotal(C):
  return dict(**{t:sum(a[t] for a in C) for t in ['input_tokens','reasoning_tokens','content_tokens','completion_tokens','length','empty','empty_thinking','marker_anomaly','retries']},median_s=statistics.median(a['seconds'] for a in C),max_s=max(a['seconds'] for a in C))
 cost=dict(wall_s=max(a['end'] for a in costs)-min(a['start'] for a in costs),start_span_s=max(a['start'] for a in costs)-min(a['start'] for a in costs),total=subtotal(costs),groups={g:subtotal([a for a in costs if a['group']==g]) for g in groups},draft=draft,accepted=acc,acceptance=acc/draft if draft and acc is not None else None,kv_peak=te['peak'],preemptions=delta('num_preemptions_total'),requests=costs)
 save(out/'COST.json',cost)
 save(out/'STATS.json',dict(counts=totals,per_question=result,positions=distr,types=types))
 return data,totals,distr,cost

def comparison(data):
 for j,filename in enumerate(['COMPARE_EVENTS.md','COMPARE_STATES.md']):
  m=['# GS-01 · '+('事件' if j==0 else '需求状态')+'逐位置对照','',
  '先看[需求对应表](NEEDS_MAPPING.md)。G1、G2 用粗清单，F1、F2 用细清单。每一列独立保留原编号、候选和原始位置。左侧是真实生成单元，第四列认知按冻结位置表归属。行号指向对应原始作答。','',
  ('每个单元依次展示标签、需求、候选、原位置、输出行号和具体行为。完整判定依据见原始作答。空格用「—」表示该单元没有解析出的事件。' if j==0 else
   '括号内依次为 h、s。按冻结程序的历史记录列出 P-ret、P-use 与显式 STATE 的更新前后值，同值和未应用的记录也保留。「—」表示这里没有状态记录，不能据此推定状态为零。完整记录见 [STATE_HISTORY](STATE_HISTORY/)。'),'']
  count=0
  for k in keys:
   m+=['## '+k,'', '原始作答　'+'　'.join(f'[{g}](OUTPUTS/{g}/{k}.md)' for g in groups),'']
   m+=head(['真实位置']+groups)
   for u in units(k):
    cells=[data[g,k][j].get(u,[]) for g in groups]
    if u=='未映射' and not any(cells):continue
    count+=sum(map(len,cells))
    m.append(table([u+('（未完成）' if k.endswith('15') and u==loc[k]['tail'] else '')]+['<br><br>'.join(items) or '—' for items in cells]))
   m.append('')
  assert count==sum(len(rows) for v in data.values() for rows in v[j].values())
  save(out/filename,'\n'.join(m))
def report(data,t,d,c):
 comparison(data)
 stats=read(out/'STATS.json')
 cfg=read(out/'CONFIG.json')
 total=c['total']
 def pooled(gs,f):return sum(t[g][f] for g in gs)
 G,F=groups[:2],groups[2:]
 def pair(gs):return '、'.join(str(t[g]['events']) for g in gs)
 def pct(x):return '未采到' if x is None else f'{x:.2%}'
 def vc(vals):return ' / '.join(map(str,vals))
 lines=[f'四道题用粗清单时两遍分别记录 {pair(G)} 条事件，用细清单时分别记录 {pair(F)} 条，16 次并发请求合计耗时 {c["wall_s"]:.1f} 秒。','',
 '# GS-01 · 信息需求粒度对照','',
 '[逐位置事件](COMPARE_EVENTS.md) · [状态及变化位置](COMPARE_STATES.md) · [粗细对应](NEEDS_MAPPING.md) · [逐请求成本](COST.json) · [统计数据](STATS.json)','',
 '## 事件分布','',
 '每遍包含相同的 4 条轨迹、57 个搜索 Stage。粗清单共有 24 项，细清单共有 39 项。逐行计数，保留重复和未映射记录。显式 STATE 单列，程序根据 P 产生的状态更新不计作新事件。']
 lines+=head(['组别']+types+['事件合计','显式 STATE'])
 cols=types+['events','explicit_STATE']
 for g in groups:lines.append(table([g]+[t[g][i] for i in cols]))
 lines.append(table(['细两遍合计 − 粗两遍合计']+[f'{pooled(F,i)-pooled(G,i):+d}' for i in cols]))
 lines+=['','清单粒度和编号不同，跨清单不按编号匹配，也不把数量差当成语义差异。没有复算 M4–M6，现有实现尚未核验与这套 M3 输出的完整结算衔接。','',
 '## 运行与核验','',
 '[冻结来源](https://github.com/slyfeness/ledgercredit-private-review/tree/'+spec['commit']+'/experiments/ledgercredit-m2m3-v1-20261214) · [输入核验](REQUEST_AUDIT.json) · [配置](CONFIG.json) · [位置表](LOCATIONS.json) · [终止记录](STOPS.json)','',
 '从 E2E-1 的原请求替换需求表。16/16 条发送前和落盘后核验一致。系统消息、题目、表头、四列思维链和终局均按字节保留。每条独立缓存盐，按服务端实际模板输入重算 98,304 减输入的生成上限，逐条与响应计数核对。仅调用 M3。','',
 f'复用 214928.{cfg["health"]["step"]}，客户端 214928.{cfg["client_step"]}。Qwen3.8-27B，vLLM 0.19.1，双 TP2，MTP 2，前缀缓存开，CUDA Graph 512。开启思考，不传预算与 seed，温度 0.6，top_p 0.95。每副本 8 条，全部请求发出相隔 {c["start_span_s"]:.3f} 秒。']
 lines+=head(['组别','输入 token','思考 token','正文 token','总生成 token','耗时中位数（秒）','最长（秒）'])
 for g,a in [*c['groups'].items(),('全部',total)]:
  lines.append(table([g]+[f'{a[i]:,}' for i in ['input_tokens','reasoning_tokens','content_tokens','completion_tokens']]+[f'{a[i]:.2f}' for i in ['median_s','max_s']]))
 lines+=['','思考、正文沿用冻结计数方式，优先取服务端分项，缺失时由同一分词器独立计数。总生成直接取接口用量，包含分隔标记。四组同时运行，墙钟从首次发送计到最后返回。','',
 f'MTP 接受率 {pct(c["acceptance"])}，两副本 KV 峰值 {vc(map(pct,c["kv_peak"]))}，抢占 {c["preemptions"] if c["preemptions"] is not None else "未采到"} 次。长度终止 {total["length"]}，空正文 {total["empty"]}，空思考 {total["empty_thinking"]}，标记异常 {total["marker_anomaly"]}，重发 {total["retries"]}。','',
 '## 结构核对']
 lines+=head(['组别','真实搜索 Stage 覆盖','前五项齐全的小节（含额外小节）','终局小节数','解析失败','非法标签','未映射事件','未映射显式 STATE'])
 for g,a in t.items():
  lines.append(table([g,str(a['covered'])+'/'+str(a['expected'])]+[a[i] for i in ['complete_five','terminal_count','failed','invalid','unmapped','unmapped_state']]))
 lines+=['','[异常原行](PARSE_AUDIT/) · [转换日志](CONVERSION_LOGS/) · [原始响应](RAW/) · [原始正文](OUTPUTS/) · [思考文本](THINK/) · [事件与状态映射](MAPPED_OUTPUTS/)','']
 lines+=['G1、G2、F2 的 15 题各列出一个额外的 S2 小节。该题只有一次真实搜索，冻结位置表将 S2 记为末尾未完成生成。覆盖率只统计原始搜索 Stage，前五项齐全的小节数包含额外小节。F2 的 06 题识别到两个终局小节。','',
 '16 份返回都各有一个思考结束 token。另按正文字符串检查，F2 的 06 题第 23 行包含一处字面量 &lt;/think&gt;，单独计为一次标记异常。两条无法映射的显式 STATE 同时引用了第三、第四列，保留原记录。','']
 issues=Counter()
 for g in groups:
  for k in keys:issues.update(stats['per_question'][g][k]['issue_counts'])
 if issues:lines+=['冻结程序的提示计数为 '+'、'.join(str(n)+' '+i for i,n in issues.items())+'。未修改任何输出。','']
 exceptions=[]
 for g in groups:
  for k in keys:
   diag=read(out/'PARSE_AUDIT'/g/(k+'.json'))
   for row in diag['locations']+diag['unparsed']:
    exceptions.append(table([g,k[-2:],row['line'],row['kind'],md(row.get('place',row.get('raw')))]))
 if exceptions:lines+=['### 未映射及未解析原行']+head(['组别','题号','输出行号','类别','发生位置或未解析文本'])+exceptions+['']
 lines+=['## 按真实位置分列','',
 '各格顺序均为 **P-ret / P-use / E / O / W**。差值为细清单两遍合计减粗清单两遍合计。全零记为「—」。未映射行独立列出，15 题的 S2 是末尾未完成生成。']
 def disp(v,sign=False):return vc([f'{x:+d}' if sign and x else x for x in v]) if any(v) else '—'
 for k in keys:
  lines+=['','### '+k]
  lines+=head(['位置']+groups+['差值'])
  for u in units(k):
   vals=[[d[k][g][u][i] for i in types] for g in groups]
   if u=='未映射' and not any(map(any,vals)):continue
   delta=[r+s-a-b for a,b,r,s in zip(*vals)]
   lines.append(table([u]+[disp(x) for x in vals]+[disp(delta,True)]))
 save(out/'REPORT.md','\n'.join(lines)+'\n')
def bundle():
 for f in ['spec.json','run.py','report.py']:
  save(out/'CODE'/f,(w/'CODE'/f).read_bytes())
 files=sorted(x for x in out.rglob('*') if x.is_file() and x.name!='SHA256SUMS')
 checks=[]
 pattern=re.compile(rb'(?i)'+b'|'.join([b'sk'+b'-',b'hf'+b'_',b'ghp'+b'_',b'github'+b'_pat_',b'api'+b'_key',b'Authori'+br'zation:\s*Bearer',b'-----BEGIN '+br'(?:\w+ )?PRIVATE KEY']))
 for x in files:
  n=x.relative_to(out).as_posix()
  assert not x.is_symlink() and not n.endswith(('.part','.pyc'))
  b=x.read_bytes();assert len(b)<50000000 and not pattern.search(b),n
  checks.append(sha(b)+'  '+n)
 save(out/'SHA256SUMS','\n'.join(checks)+'\n')
 with tarfile.open(w/'gs.tar','w') as ar:
  for f in files+[out/'SHA256SUMS']:ar.add(f,arcname=f.relative_to(out).as_posix(),recursive=False)
 print('SECRET_SCAN=0',len(files)+1,'files',sha((out/'SHA256SUMS').read_bytes()),'tar bytes',(w/'gs.tar').stat().st_size)
if __name__=='__main__':
 if '--probe' in sys.argv:probe()
 else:
  a=collect()
  report(*a)
  bundle()

