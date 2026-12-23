from pathlib import Path as P
import json,sys,hashlib,html,re,os,collections,shutil,statistics
from collections import Counter,defaultdict
sys.path.insert(0,str(P('ledgercredit').resolve()))
from pipeline import extract,read,save,digest
def get(p):return read(P(p))
def write(p,obj):save(P(p),obj)
def text(p):return P(p).read_bytes().decode()
def js(o):return json.dumps(o,ensure_ascii=False,indent=2)
def block(s):
 if s is None:return '（无记录）'
 s=str(s)
 fence='~'*max([5]+[len(t)+1 for t in re.findall('~{3,}',s)])
 return fence+'text\n'+s+'\n'+fence
def table(h,lines):
 def line(r):
  assert len(r)==len(h),(r,h)
  return '| '+' | '.join(str(x).replace('|','&#124;').replace('\n','<br>') for x in r)+' |'
 return '\n'.join([line(h),line(['---']*len(h))]+[line(r) for r in lines])
def tab(h,rows):return table(h.split(),rows)
def esc(s):return html.escape(str(s),quote=False)
def fmt(p):return '\n\n'.join(p)+'\n'
def headings(raw):return re.sub(r'(?m)^(#{1,4}) ',r'##\1 ',raw)
labels='P-ret P-use E O W'.split()
m='E2E-40-01'
arm='U6T-1'
def group(k):return 'NEW20C' if k.startswith('new') else ('BCP自动' if roster[k]['auto'] else 'BCP固定')
def rawpage(k,y):
 if not y['auto']:
  return ['只获准使用固定 M3 输入。未打开原始轨迹、工具返回或测试分片。表内 R 和 e 取自固定输入，未独立核验原生记录。']
 x=get('TRAJECTORIES/'+k+'.json')
 parts=[f"[完整原始 JSON](../TRAJECTORIES/{k}.json)"]
 for r in x['rounds']:
  rn=int(r['round_id']);parts+=[f'### R{rn}']
  for field,title in [('reasoning_content','思考'),('content','正文')]:
   if r.get(field) is not None:parts.extend(['**'+title+'**',block(r[field])])
  for a in x['tool_events']:
   if int(a['round_id'])!=rn:continue
   raw=a.get('exact_arguments',a.get('arguments'))
   result=a.get('exact_result',a.get('return_text'))
   parts+=[f"#### R{rn} / e{a['event_id']} · {a['tool_name']}",block(raw if isinstance(raw,str) else js(raw)),
     '<details><summary>实际返回全文</summary>',block(result if result is None or isinstance(result,str) else js(result)),'</details>']
  if 'tool_calls' in r and r['tool_calls']:parts+=['<details><summary>生成时记录的调用对象</summary>',block(js(r['tool_calls'])),'</details>']
 submitted=get('inputs/'+k+'.json')['final']
 ans=x.get('final_answer') if 'final_answer' in x else x['metadata'].get('final_answer')
 parts+=['### 原始最终作答',block(ans if ans is not None else submitted['text'] if submitted['submitted'] else '未交卷')]
 return parts
roster=get('ROSTER.json')
audit=get('ROUND_AUDIT.json')
def geo(y,log,unit):
 if not unit:return None
 if unit in y['stage_map']:
  b=y['stage_map'][unit];return dict(R=b['R'],e=b['e'],kind='tool')
 assert unit==log['tail']
 return dict(R=y['rounds'],e=[],kind='Final' if unit=='Final' else 'partial')
def place(z):
 if not z:return '未唯一映射'
 return 'R'+str(z['R'])+(' / '+','.join('e'+str(i) for i in z['e']) if z['e'] else ' / '+z['kind'])
def signal(k,y,log,body):
 a,compat,mapped,conv=extract(body,log)
 actual=get('MAPPED_OUTPUTS/'+m+'/'+k+'.json')
 assert all(actual[t]==mapped[t] for t in ('states','events'))
 write('PARSED/'+k+'.json',dict(analysis=a,conversion=conv))
 display=list(log['rows'])
 if log['tail']:display.append(log['tail'])
 src={x['original_line']:x for x in conv['history']}
 rows={u:dict(unit=u,**geo(y,log,u),events=[],states=[]) for u in display}
 unmapped=[];notes=[];ev=[];states=[]
 for mode,source in [('events',mapped['events']),('states',[x for x in mapped['states'] if x['original_cells'][0]=='STATE'])]:
  for i,x in enumerate(source,1):
   line=x['original_line'];u=x['location']['unit'];kind,nid,cand,where,h,s,behavior,evidence,basis=x['original_cells']
   dest=geo(y,log,u)
   anchors=[a1['anchor'] for a1 in x['location']['anchors']]
   c4=any(aa.endswith('.c4') for aa in anchors)
   if c4 and dest:
    for aa in anchors:
     if not aa.endswith('.c4'):continue
     old=aa.split('.')[0]
     assert dest['R']==y['stage_map'][old]['R']+1,(k,aa,dest)
   targets=[] if not u else [u]
   if c4 and dest and not y['auto'] and dest['kind']=='tool':
    targets=[k1 for k1,v in y['stage_map'].items() if v['R']==dest['R']]
    dest=dict(dest,e=[e for u1 in targets for e in y['stage_map'][u1]['e']])
   # A location at a whole round never claims to resolve an individual parallel call.
   entry=dict(id=('E' if mode=='events' else 'S')+str(i).zfill(3),kind=kind,need=nid,candidate=cand,position=where,h=h,s=s,behavior=behavior,evidence=evidence,basis=basis,original_line=line,raw=body.splitlines()[line-1],location=x['location'],resolved=dest,display_targets=targets,history=src.get(line))
   if dest and len(targets)>1:
    notes.append([line,'C4 只定位到下一真实生成轮，未指定并行调用。'])
   if u:rows[u][mode].append(entry)
   else:unmapped.append(entry)
   (ev if mode=='events' else states).append(entry)
   if x['location']['issues']:notes.append([line,' / '.join(x['location']['issues'])])
 for x in conv['issues']:notes.append([x.get('original_line','—'),x['code']])
 checks=get('EVENTS.json')[m]['issues'][k]
 for x in checks['unparsed']:notes.append([x['line'],x['kind']+' '+x['raw']])
 for alert in a['summary']['alerts']:notes.append([alert.get('line','—'),alert['code']])
 for f in ('missing','duplicate','nonexistent','possible_non_table'):
  if a['summary'][f]:notes.append(['—',f+' '+str(a['summary'][f])])
 if not a['summary']['terminal_body']:notes.append(['—','未识别独立终局正文'])
 assert sum(len(r['events'])+len(r['states']) for r in rows.values())+len(unmapped)==len(ev)+len(states)
 return dict(key=k,group=group(k),events=ev,states=states,units=list(rows.values()),unmapped=unmapped,unparsed=checks['unparsed'],issues=notes,analysis=a['summary'])
if __name__=='__main__':
 print(len(roster))
