from common import *
from tokenizers import Tokenizer
tok=Tokenizer.from_file(os.environ['b']+'/models/Qwen3.8-27B/tokenizer.json')
prev=P(os.environ['e'])/'data'
t=P(os.environ['t'])/'dist'
def analyze(root,g,k,details=False):
 path=root/'RAW'/g/(k+'.json') if g!='M2' else root/'run/RAW_M2IND/pass1/new20c_03/S02_c4.json'
 o=get(path)
 c=o['raw_response']['choices'][0]
 msg=c['message'];body=msg.get('content') or ''
 ids=c['token_ids'];us=o['raw_response']['usage']
 mp=get(root/'MAPPED_OUTPUTS'/g/(k+'.json')) if g!='M2' else dict(events=[],states=[])
 assert len(ids)==us['completion_tokens']
 data=dict(source=str(path),sha256=digest(path),name=g,key=k,input=us['prompt_tokens'],max_tokens=o['request']['max_tokens'],completion=len(ids),finish=c['finish_reason'],elapsed=o['elapsed'],end_think_count=ids.count(248069),body_chars=len(body),reasoning_chars=len(msg.get('reasoning') or msg.get('reasoning_content') or ''),events=len(mp['events']),states=sum(a['original_cells'][0]=='STATE' for a in mp['states']),parse=get(root/'EVENTS.json')[g]['issues'][k]['failed'] if g!='M2' else None)
 def rep(x,n):
  hist=Counter(zip(*(x[i:] for i in range(n))))
  total=sum(hist.values())
  return dict(total=total,unique=len(hist),most=max(hist.values()),repeat=(total-len(hist))/total)
 if details:
  window=ids[-20000:]
  data['tail_length']=len(window)
  data['ngrams']={n:rep(window,n) for n in [4,8,16,32,64]}
  data['head8']=rep(ids[:len(window)],8)
  data['tail_period']=next((i for i in range(1,len(window)//2+1) if window[i:]==window[:-i]),None)
  period=data['tail_period']
  excerpts=[]
  for off in [0,len(window)//2,len(window)-64]:
   for shift in range(10):
    pos=off+shift
    s=tok.decode(window[pos:pos+52],skip_special_tokens=False)
    if s and any(s in (msg.get(k0) or '') for k0 in ['reasoning','reasoning_content','content']):
     excerpts.append(dict(start=len(ids)-len(window)+pos+1,end=len(ids)-len(window)+pos+52,text=s))
     break
  data['excerpts']=excerpts
 return data
old='U6T-E2E-01';q='new20c_01'
baseline=[analyze(t,g,q) for g in ('E2E-1','E2E-2')]+[analyze(prev,old,q,True)]
new=[]
if P('EVENTS.json').exists():
 for x in get('COST/m3.json')['attempts']:
  if x['long']:new.append(analyze(P.cwd(),m,x['key'],True))
extra=analyze(P.cwd(),'M2','new20c_03 S2 C4',True)
rec=get('run/RAW_M2IND/pass1/new20c_03/S02_c4.json')
ans=rec['content']
extra['content_tokens']=len(tok.encode(ans,add_special_tokens=False).ids)
extra['content_lines']=len(ans.splitlines())
extra['unique_lines']=len(set(ans.splitlines()))
extra['nonblank_lines']=sum(bool(z.strip()) for z in ans.splitlines())
extra['nonblank_unique']=len({z for z in ans.splitlines() if z.strip()})
write('COST/LENGTH_DIAG.json',dict(history=baseline,current=new,M2_example=extra))
def longreport(x):
 d=x['ngrams'];h=x['tail_length'];p=x['tail_period']
 return ['### '+x['name']+' · '+x['key'],(f"输入 {x['input']:,}，生成 {x['completion']:,}/{x['max_tokens']:,}，finish_reason={x['finish']}。正文 {x['body_chars']:,} 字符，思考结束标记 {x['end_think_count']} 个。冻结解析器读出事件 {x['events']} 行和独立 STATE {x['states']} 行。"+('未返回正式正文，无法形成事件表。解析失败行数为零只说明没有行可解析。' if not x['body_chars'] else '正文按实存档，未补写。')) if x['name']!='M2' else f"该请求 {x['elapsed']:.1f} 秒后正常 stop。输入 {x['input']:,}，生成 {x['completion']:,}，未达到上限 {x['max_tokens']:,}。按同一分词器重算正文 {x['content_tokens']:,} token，{x['body_chars']:,} 字符。非空行 {x['nonblank_lines']}，逐字不同的非空行 {x['nonblank_unique']}。生成不足 20,000，窗口为整段，首尾统计重合。未修改，未重发。",
 f"首 {h:,} 个 token 的 8-gram 重复率 {x['head8']['repeat']:.2%}。末 {h:,} 个 token "+(f"存在精确周期 {p:,}，错开一个周期的 {h-p:,} 个 token 全部相同。" if p else '没有找到覆盖整个尾窗且不超过半窗的精确周期。'),
 tab('n 窗口数 不同窗口 最高出现次数 重复率',[[n,a['total'],a['unique'],a['most'],f"{a['repeat']:.2%}"] for n,a in d.items()]),
 '尾窗起点、中部及末端附近的原文摘录。序号从生成首个 token 计 1，首尾均包含。',*['生成 token '+str(ex['start'])+'–'+str(ex['end'])+'\n\n'+block(ex['text']) for ex in x['excerpts']]]
sections=['## 工程异常 · M3 用满上下文',
'历史记录只供对照，未纳入本轮事件或成本。以下按服务返回的原始 token ID 滑窗，重复率为（窗口总数 − 不同窗口数）/ 窗口总数，重叠窗口也计入。各次保留首次原始响应，达到上限不重发。详见 [逐条记录](COST/LENGTH_DIAG.json)。',
tab('历史实验 题目 输入 生成 总计 结束 正文字符 事件 STATE',[[x['name'],x['key'],x['input'],x['completion'],x['input']+x['completion'],x['finish'],x['body_chars'],x['events'],x['states']] for x in baseline]),
*longreport(baseline[-1]),'### 本轮 E2E-40-01',f'本轮用满上限 {len(new)} 条。']
for o in new:sections+=longreport(o)
sections+=['## 工程异常 · C4 长正文',*longreport(extra)]
print('M2',extra['ngrams'],extra['tail_period'],extra['nonblank_lines'],extra['nonblank_unique'])
write('LENGTH.md',fmt(sections))
x=baseline[-1];print(x['ngrams'][8],x['tail_period'],len(x['excerpts']),len(new))
