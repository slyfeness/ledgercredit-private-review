from pathlib import Path as P
from collections import Counter
import json,re,hashlib,shutil
from service_backend_m2ind import read,write,digest
def load(f):return read(P(f+'.json'))
cost=load('COST')
c=cost['requests']
if not P('GPU_IDLE.json').exists():shutil.copyfile('runtime/GPU_IDLE_M2IND_SERVICE.json','GPU_IDLE.json')
assert load('GPU_IDLE')['four_idle'] and load('GPU_IDLE')['model_stopped'] and load('GPU_IDLE')['step']==cost['step']
cfg=load('CONFIG')
seal=load('SEAL')
rs=load('REQUEST_SEAL')
assert seal['at']<rs['at']<=cost['start']
assert all(digest(P(k))==v for k,v in seal['files'].items())
h=load('INPUT_HASHES')['files']
prior=[load('REFERENCE/ROUND'+str(j)) for j in (1,2)]
r=load('REFERENCE/REF')
ref={x['key']:x for x in r['events']}
def key(i,s):return i+'-'+s
def ns(k):return k[-2:]
allids=sorted(ns(k) for k in h)
six=['01','02','05','13','15','18']
same=[ns(k) for k in h if h[k]['identical']]
new=[i for i in allids if i not in six]
groups={'全部20条':allids,'历史六条':six,'严格同输入四条':same,'新增14条':new}
assert len(c)==len(allids)==cost['judge_calls']==20 and len(same)==4
review=load('LABELS')
def getrow(k):return P(f'OUTPUTS/{k}.md').read_text().splitlines()
rows=[];seen={};coverage={}
typ={'r':'P-ret','u':'P-use','w':'W','t':'W','d':'W','e':'E','o':'O'}
sub={'w':'停滞重试','t':'末尾空转','d':'重复确认'}
kinds=['P-ret','P-use','E','O','W','重复确认','停滞重试','末尾空转']
for k,meta in h.items():
 i=ns(k)
 raw=load('RAW/'+k)
 q=raw['request'];res=raw['raw_response']
 assert rs['sha256'][k]==hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 assert q['messages']==[dict(role='system',content=P('PROMPT_M3.md').read_text()),dict(role='user',content=P(f'INPUTS/{k}.md').read_text())]
 assert q['max_tokens']==98304-res['usage']['prompt_tokens']
 assert raw['replica']==cfg['requests'][k]['replica'] and {a:v for a,v in q.items() if a not in ['messages','max_tokens']}==cfg['requests'][k]['fixed']
 assert res['choices'][0]['message']['content']==P(f'OUTPUTS/{k}.md').read_text()
 lines=getrow(k)
 l=review[i]
 assert l['summary'] and l['process']
 expected=['S'+str(j+1) for j in range(meta['steps'])]
 if meta['submit_line']:expected.append('F')
 elif i=='15':expected.append('S2')
 act={}; events=[];other=[]
 for j,x in enumerate(lines,1):
    if not x.strip().startswith('|'):continue
    cells=[v.strip().strip('*') for v in x.strip().strip('|').split('|')]
    if len(cells)<2 or re.match(r'^(:?-|真实位置|位置|阶段|类型|行动位置|原方向|转折位置|需求ID)',cells[0]):continue
    if re.match(r'^(P-ret|P-use|[EOW])(?:\b|[（(、])',cells[1]):events.append(j)
    elif j<l['split']:
        s=re.match(r'^(S\s*\d+|Final|F|末尾|Partial)',cells[0],re.I)
        if s:act.setdefault(re.sub('^(?:Final|f)$','F',s[1].replace(' ',' ')).replace(' ',''),[]).append(j)
        else:other.append((j,cells[0]))
 for j,v in l.get('fix',{}).items():
    act.setdefault(v,[]).append(int(j))
 coverage[i]=dict(expected=expected,rows=act,missing=sorted(set(expected)-set(act)),extra=sorted(set(act)-set(expected)),event_rows=events,other=other)
 if coverage[i]['missing'] or coverage[i]['extra'] or other:print('coverage',i,coverage[i])
 marked=set()
 for ent in l['events']:
    j,codes,reason=ent.split(' ',2)
    j=int(j);marked.add(j)
    for code in codes.split(','):
        status={'^':'错位','!':'误报','?':'待核验'}.get(code[0],'正确')
        base=code.lstrip('^!?')
        cat=typ[base[0]]
        rid=key(i,base) if status in ('正确','错位') or (status=='待核验' and key(i,base) in ref) else None
        if rid:
            assert rid in ref and rid not in seen,(rid,ent)
            assert (status=='待核验')==ref[rid]['disputed'],rid
            seen[rid]=status
        rows.append(dict(id=i,line=j,kind=cat,subtype=sub.get(base[0]),decision=status,reference=rid,focus=base,reason=reason,original=lines[j-1]))
 if marked!=set(events):print('line check',i,events,marked)
 assert set(events)<=marked and all(1<=a<=len(lines) for a in marked)
def rat(a,b):return f'{a/b:.1%}' if b else '—'
def match(x,kind):return x['kind']==kind or x.get('subtype')==kind
def agg(ids,kind):
 a=Counter(x['decision'] for x in rows if x['id'] in ids and match(x,kind))
 keys=[s for s,x in ref.items() if s[:2] in ids and match(x,kind) and not x['disputed']]
 lost=[s for s in keys if s not in seen]
 tp,fp,loc,pend=[a[v] for v in ['正确','误报','错位','待核验']]
 n=len(keys);p=tp+fp+loc
 assert n==tp+loc+len(lost)
 return dict(positive=n,correct=tp,false=fp,misplaced=loc,missing=len(lost),pending=pend,precision=rat(tp,p),recall=rat(tp,n),F1=rat(2*tp,n+p) if n else '—',missed=lost)
stats={g:{t:agg(ids,t) for t in kinds} for g,ids in groups.items()}
def matrix(g):
 s='\n### '+g+'\n\n|类别|确定参考|正确|误报|错位|漏报|待核验|Precision|Recall|F1|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
 for t,metrics in stats[g].items():s+='|'+t+'|'+'|'.join(str(x) for x in list(metrics.values())[:-1])+'|\n'
 return s
def oldid(s):
 i,a,n=s.split('-')
 if i not in six:return ''
 if a[0]=='b':return i+'t'+({'2':'1','9':'2','10':'3'}[n] if i=='18' else '')
 if a[0] in 'twd':return i+'w'+(n if i in ['13','18'] else '')
 if a[0]=='e':return i+'e' if i!='18' or a=='e4' else ''
 return i+a
def oldresult(arm,u):
 vals=[a for a in arm['judgments'] if a['ref']==u]
 if not vals:
    assert u in arm['missing_or_implicit'],u
    return '漏报'
 return vals[0]['decision']+' L'+str(vals[0]['line'])
history={}
for s,x in ref.items():
 u=oldid(s)
 if u and u in prior[0]['reference_ids']:
    history[u]=[oldresult(a,u) for a in prior]+[seen.get(s,'未单列' if x['disputed'] or x['kind']=='转折' else '漏报') if x['kind']!='转折' else review[s[:2]]['turns'][u]]
assert set(history)==set(prior[0]['reference_ids']),set(prior[0]['reference_ids'])-set(history)
def historical(ids):
 s='\n|类别|01 正/误/错位/漏/待|02 正/误/错位/漏/待|03 正/误/错位/漏/待|\n|---|---|---|---|\n'
 for t in kinds[:5]:
    nums=[]
    for a in prior:
        g=Counter(z['decision'] for z in a['judgments'] if z['kind']==t and z['id'] in ids)
        miss=sum(u[:2] in ids and {'u':'P-use','r':'P-ret','w':'W','e':'E','t':'转折'}[u[2]]==t for u in a['missing_or_implicit'])
        nums.append([g['正确'],g['误报'],g['错位'],miss,g['待核验']])
    nums.append(list(agg(ids,t).values())[1:6])
    s+='|'+t+'|'+'|'.join('/'.join(map(str,n)) for n in nums)+'|\n'
 return s
print('coverage',sum(len(x['missing']) for x in coverage.values()),len(rows))
for g in groups:print(matrix(g))
print(historical(six),historical(same))
write(P('EVALUATION.json'),dict(stats=stats,judgments=rows,reference_check={s:seen.get(s,'未报争议' if x['disputed'] else '漏报') for s,x in ref.items() if x['kind']!='转折'},process=coverage,history=history,case_review=review))
hsh=digest(P("PROMPT_M3.md"))
files=load('analysis')
method="""参考先于推理封存，依据 [20 条逐步路径](REFERENCE/REF.json)、[原六条](REFERENCE/BEFORE.md) 和 [边界](REFERENCE/STANDARD.md)。Codex 逐条判读，没有真人独立复标。以下是这份定向参考下的事件匹配，不能当作总体或训练指标。

- 信用只数事件表。P 按已锚定候选的独立需求拆分，E/O 按独立责任，W 按实际行动。对同一行动的解释只计一次。转折、过程评价及未列事件的说明不混入。只在过程表提过的参考信用不当作正式报告。
- 同一轨迹、需求与行为依据相符且位置正确计命中。错位只列一次，不再记漏报，但严格定位的精确率分母含错位，召回率分母包含所有确定参考。F1 为两倍命中数除以确定预测与确定参考之和。待核验为输出侧争议，不进分母。无确定正例的召回和 F1 留空，无预测时精确率留空。W 子类在 W 之下单列，不能相加两次。
- 参考把确认归于真实生成。没有证据不能单独证明错误，已落实的明显证据误归仍可定 E。完整候选条件和部分定位分开。对同一段材料若能支持局部关系，按局部需求计。争议正例未命中不作确定漏报。"""
def source(i):return f'[输入](INPUTS/new20c_{i}.md) · [实际作答](OUTPUTS/new20c_{i}.md)'
def case(i):return f"\n### {i} · "+source(i)+"\n\n"+review[i]['process']+"\n\n"+review[i]['summary']+"\n"
qual='# 逐事件与逐轨迹核对\n\n'+method+'\n'
for i in allids:
 qual+=case(i)+'\n|输出行|类型|位置与对象或参考编号|判读|核验依据|\n|---:|---|---|---|---|\n'
 for z in rows:
    if z['id']==i:
        qual+=f"|[L{z['line']}](OUTPUTS/new20c_{i}.md#L{z['line']})|{z['subtype'] or z['kind']}|{z['reference'] or z['focus']}|{z['decision']}|{z['reason']}|\n"
 qual+='\n**参考反查**\n\n'
 for s,x in ref.items():
    if s[:2]!=i:continue
    verdict=seen.get(s,'参考转折，见过程核对' if x['kind']=='转折' else '争议，未列为正式事件' if x['disputed'] else '漏报')
    qual+=f"- {s} · {x['stage']} {x['subtype'] or x['kind']} {x['need']} {x['candidate']} · {verdict}。{x['basis']}。\n"
 qual+='\n'
P('QUALITY.md').write_text(qual)
cmp="""# 历史六条 · 三轮对应比较

[Pilot-01](https://github.com/slyfeness/ledgercredit-private-review/tree/b470194eb7a97a97e7d801126598c1a8e4dc1318/experiments/m3-pilot-01-20261213/) · [Pilot-02](https://github.com/slyfeness/ledgercredit-private-review/tree/bec749a5ba5b1f4f4324be389a4005596c974e39/experiments/m3-pilot-02-20261213/) · [逐字差异](INPUT_AUDIT.md)

01、02、15、18 的用户消息与两轮原请求逐字一致。05 S3 少了旧轮另行补入的片段截止句，13 S16 写旧材料重现而非仅返回引用。这两条保留原参考，只做描述性比较。第三轮增加了批次规模，墙钟不可与前批直接作性能对比。未固定采样种子。

## 同输入四条
"""+historical(same)+'\n## 六条合计（含两条输入差异）\n'+historical(six)+'\n'+files['six']+'\n'
for i in six:cmp+=case(i)
cmp+='\n## 逐项对照\n\n|原编号|01|02|03|\n|---|---|---|---|\n'
for u in prior[0]['reference_ids']:cmp+='|'+u+'|'+'|'.join(history[u])+'|\n'
cmp+='\n## 三轮误报明细\n\n|轮次|轨迹与输出行|类别|判读依据|\n|---|---|---|---|\n'
for j,zz in enumerate([a['judgments'] for a in prior]+[rows],1):
 for z in zz:
    if z['id'] in six and z['decision']=='误报' and z['kind'] in kinds[:5]:
        cmp+=f"|{j}|{z['id']} L{z['line']}|{z['kind']}|{z['reason']}|\n"
P('COMPARISON.md').write_text(cmp)
tot=lambda ids:[sum(c['new20c_'+i][field] for i in ids) for field in ['input','reasoning','content','completion','boundary_estimate','truncated','empty','marker_anomaly']]
def totals(g):return '|'.join(map(str,tot(g)))
def units(idlist):
 a=[(i,z) for i in idlist for z in coverage[i]['expected']]
 b=[(i,z) for i,z in a if z in coverage[i]['rows']]
 tool=lambda seq:sum(z!='F' and (i,z)!=('15','S2') for i,z in seq)
 return f'搜索行 {tool(b)}/{tool(a)}，终局或未完成单元 {len(b)-tool(b)}/{len(a)-tool(a)}'
def dist(t):return sum(1 for k in c if h[k]['steps']>=15 and c[k][t])
report=f"""# M3-Pilot-03 · 以信息需求为中心的判别

{files['summary']}

## 本轮做了什么

每条一次，20 条、173 次搜索，14 次正式提交，1 个纯生成尾段，5 条上下文终止后没有后续生成。仅用哈希 3778b26c…7d4db 的完整原稿，核对其中 129 条证据、128 条认知。去掉需求预算、独立账本和回查提示，按固定原始记录恢复提交正文。[输入核对](INPUT_AUDIT.md) · [运行前封存](SEAL.json) · [请求指纹](REQUEST_SEAL.json)。新系统消息逐字取自分隔行之间，SHA-256 为 {hsh}。

沿用 02 的 Qwen3.8-27B、vLLM 0.19.1、双 TP2、每副本并发 3、MTP 关闭，思考开启，预算 8192，温度 0.6，top_p 0.95，不传 seed。沿用 qwen3 及结束符 `</think>` 加两个换行，生成上限为 98304 减实际模板输入。比较两次服务启动的 TP 及其后参数，逐项回查实际请求。保留原六条副本和缓存盐命名方式，新十四条按长度分派，每个副本各十条，无语义重试。

## 判别结果

{method}

{matrix('全部20条')}
{matrix('历史六条')}
{matrix('严格同输入四条')}
{matrix('新增14条')}

## 历史六条

{historical(six)}

{files['six']}

[三轮对应与全部误报](COMPARISON.md) · [逐项核验](QUALITY.md) · [事件明细](EVALUATION.json)

## 新增十四条

{files['new']}

## 行动覆盖、转折与终止

{units(allids)}。新增十四条中{units(new)}。按第一张表真实位置栏检查，覆盖只说明出现，是否读对另行核验。

{files['process']}

## 主要错误与成因边界

{files['errors']}

## 成本

|轨迹|输入|思考|正文|总生成|秒|触及预算|首结束偏移|finish_reason|
|---|---:|---:|---:|---:|---:|---|---:|---|
"""
for i in allids:
 a=c['new20c_'+i]
 report+=f"|[{i}](OUTPUTS/new20c_{i}.md)|{a['input']}|{a['reasoning']}|{a['content']}|{a['completion']}|{a['elapsed_s']:.2f}|{int(a['boundary_estimate'])}|{a['markers']}|{a['finish']}|\n"
report+=f"""
|子集|输入|思考|正文|生成|预算边界|截断|空正文|结束异常|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""
for g,ids in groups.items():report+='|'+g+'|'+totals(ids)+'|\n'
report+=f"""
服务就绪用时 {cost['service_start_to_ready_s']:.2f} 秒，分词与在线预备 {cost['prepare_online_s']:.2f} 秒。推理墙钟 {cost['judge_wall_s']:.2f} 秒，从首次发送到末次返回。思考与正文分别重分词，总生成取 usage，差额包括控制标记。模板带前导换行，以 8191/8192 的结束标记偏移估计触及预算。接口异常 0，重试 0。{files['parse']}

{files['cost']}

## 是否冻结

{files['decision']}

服务步 {cost['allocation']}.{cost['step']} 已结束。停服显存 {', '.join(x[3].strip() for x in load('GPU_IDLE')['hardware'])} MiB。仅释放本轮副本，保留常驻作业。无训练、无后续实验。

[全部实际作答](OUTPUTS/) · [原始请求及响应](RAW/) · [成本](COST.json) · [配置](CONFIG.json) · [原样提示词](PROMPT_M3.md) · [清单](SHA256SUMS)
"""
P('REPORT.md').write_text(report)
print(units(allids),tot(allids),tot(six),tot(same),cost['judge_wall_s'])
