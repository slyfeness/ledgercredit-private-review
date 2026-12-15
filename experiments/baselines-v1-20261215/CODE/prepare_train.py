"""Private CPU conversion. No answer, ID or prompt values are logged."""
import hashlib,os,json,functools,io
import pandas as pd,pyarrow as pa,pyarrow.json as pj,pyarrow.parquet as pq
from pathlib import Path
from upstream import definitions
sources=['CW-GRPO','verl-agent','Search-R1-for-DeepRAG']
schema=pa.schema([('id',pa.string()),('question',pa.string()),('answer',pa.string()),('answer_aliases',pa.list_(pa.string()))])
def projection(src):
 return pj.read_json(src,parse_options=pj.ParseOptions(explicit_schema=schema,unexpected_field_behavior='ignore'))
def project(line):return projection(io.BytesIO(line+b'\n')).to_pylist()[0]
@functools.cache
def template(source):
 if source==sources[2]:
  return definitions(source,'scripts/data_process/deeprag.py',['make_prefix'],{})['make_prefix']
 env=definitions(source,'examples/data_preprocess/preprocess_search_r1_dataset.py',['process_single_row'],{'pd':pd},['DEFAULT_SYSTEM_CONTENT','DEFAULT_USER_CONTENT_PREFIX'])
 env.update(system_content=env['DEFAULT_SYSTEM_CONTENT'],user_content_prefix=env['DEFAULT_USER_CONTENT_PREFIX'])
 return env['process_single_row']
def convert(source,row,i):
 target=[row['answer'],*(row['answer_aliases'] or [])]
 assert all(isinstance(v,str) for v in target)
 y={'style':'rule','ground_truth':{'target':target}}
 q=row['question']
 if source==sources[2]:
  q=q.strip()
  if not q.endswith('?'):q+='?'
  return dict(data_source='musique',prompt=[dict(role='user',content=template(source)({'question':q},'deeprag'))],ability='fact-reasoning',reward_model=y,extra_info=dict(split='train',index=i))
 return template(source)(dict(data_source='musique',question=q,ability='fact-reasoning',reward_model=y,metadata={'id':row['id']}),'train',i).to_dict()
def main():
 src=Path(os.environ['b'])/'data/musique_ans_v1.0/musique_ans_v1.0_train.jsonl'
 with src.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 assert sha=='83a75b1e11e4e9bb8f8308e72ac40ca617ae4431b3a0d955b61cab259248490a'
 rows=projection(src).to_pylist()
 assert len(rows)==19938
 audit=dict(job=os.environ['SLURM_JOB_ID'],source=str(src),sha256=sha,rows=len(rows),unique_ids=len(set(x['id'] for x in rows)),fields=schema.names,artifacts={})
 for s in sources:
  out=Path(os.environ['w'])/'private'/s/'train.parquet'
  out.parent.mkdir(parents=True,exist_ok=True)
  table=pa.Table.from_pylist([convert(s,row,i) for i,row in enumerate(rows)])
  pq.write_table(table,out)
  assert pq.read_table(out).equals(table)
  audit['artifacts'][s]=dict(rows=table.num_rows,columns=table.column_names)
 Path('CHECKS/train.json').write_text(json.dumps(audit,indent=2)+'\n')
if __name__=='__main__':
 try:main()
 except Exception as exc:
  import traceback
  print(type(exc).__name__,[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(exc.__traceback__)])
  raise SystemExit(1) from None
