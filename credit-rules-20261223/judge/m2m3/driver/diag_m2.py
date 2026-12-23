from common import *
from pipeline import m as frozen
errors={};stats=Counter();tags=[];voices=Counter();badline=Counter()
for f in sorted(P('LEDGERS').glob('*.json')):
 k=f.stem
 t=get(P('inputs')/f.name)
 led=get(f);bad=[]
 for a in led['evidence']:
  good=[d['id'] for d in t['stages'][a['stage']-1]['docs']]
  d=a['doc_id']
  if d in good:continue
  matches=[b for b in good if d and frozen.sc.doc_key(b)==frozen.sc.doc_key(d)]
  kind='missing' if not d else 'base_unique' if len(matches)==1 else 'base_multiple' if matches else 'other'
  stats[kind]+=1
  bad.append(dict(evidence=a['id'],stage=a['stage'],actual=d,stage_ids=good,base_matches=matches,kind=kind))
 if bad:errors[k]=bad
for f in sorted(P('run/RAW_M2IND/pass1').glob('*/*.json')):
 a=get(f);q=a['raw_response']['choices'][0]
 if a['job_id'].endswith(('_c3','_c4')):
  pos=[i for i,x in enumerate(q['token_ids']) if x==248069]
  if len(pos)!=1 or pos[0]>a['request']['thinking_token_budget'] or re.search(r'</?think>',a['content']):
   tags.append(dict(key=a['job_id'],end_marker_offsets=pos,body_has_tag=bool(re.search(r'</?think>',a['content'])),finish=q['finish_reason'],valid=a['valid']))
assert sum(stats.values())==get('STRUCTURE.json')['counts']['C3_bad_doc']
write('COST/M2_EXCEPTIONS.json',dict(by_type=stats,doc_id=errors,think=tags))
write('M2_EXCEPTIONS.md',fmt(['## 工程异常 · M2 文档号和思考标记',
f"按冻结后处理，{len(errors)} 条轨迹中有 {sum(stats.values())} 条证据的文档号没有逐字出现在该 Stage 的文档列表。下列检查只对照编号，不推断文档内容，不回填。按 stage_chain.doc_key 去掉命名空间和 @ 后缀后，在本行对应一个编号的有 {stats['base_unique']} 条，对应多个的有 {stats['base_multiple']} 条，文档号为空 {stats['missing']} 条，其他不匹配 {stats['other']} 条。逐条见 [文档编号原值和候选清单](COST/M2_EXCEPTIONS.json)。",
tab('题目 不匹配条数',[[f'[{k}](READ/{k}.md)',len(v)] for k,v in errors.items()]),
'以下请求满足冻结有效请求条件，同时触发思考标记检查。正文按服务返回保存，未改动或重发。',
tab('请求 结束标记下标（从0计） 正文含标签 停止原因',[[t['key'],t['end_marker_offsets'],t['body_has_tag'],t['finish']] for t in tags])]))
print(stats,tags)
