"""Use upstream templates on the configured JSONL. No scoring."""
import argparse,os,json,functools
from pathlib import Path
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from interface import load, read_rows
from upstream import definitions
sources=['CW-GRPO','verl-agent','Search-R1-for-DeepRAG']
@functools.cache
def template(source):
 if source==sources[2]:
  return definitions(source,'scripts/data_process/deeprag.py',['make_prefix'],{})['make_prefix']
 env=definitions(source,'examples/data_preprocess/preprocess_search_r1_dataset.py',['process_single_row'],{'pd':pd},['DEFAULT_SYSTEM_CONTENT','DEFAULT_USER_CONTENT_PREFIX'])
 env.update(system_content=env['DEFAULT_SYSTEM_CONTENT'],user_content_prefix=env['DEFAULT_USER_CONTENT_PREFIX'])
 return env['process_single_row']
def convert(source,row,i,route):
 target=list(row['answers'])
 assert all(isinstance(v,str) for v in target)
 y={'style':'rule','ground_truth':{'target':target}}
 q=row['question']
 if source==sources[2]:
  q=q.strip()
  if not q.endswith('?'):q+='?'
  return dict(data_source=route,prompt=[dict(role='user',content=template(source)({'question':q},'deeprag'))],ability='fact-reasoning',reward_model=y,metadata={'id':row['id']},extra_info=dict(split='train',index=i))
 return template(source)(dict(data_source=route,question=q,ability='fact-reasoning',reward_model=y,metadata={'id':row['id']}),'train',i).to_dict()
def prepare(cfg,work,rows):
 result={}
 for source in sources:
  table=pa.Table.from_pylist([convert(source,r,i,cfg['data']['reward_route']) for i,r in enumerate(rows)])
  out=Path(work)/'private'/source/'train.parquet'
  out.parent.mkdir(parents=True,exist_ok=True)
  pq.write_table(table,out)
  if not pq.read_table(out).equals(table):raise ValueError('round trip failed')
  result[source]=out
 return result

def main():
 arg=argparse.ArgumentParser()
 arg.add_argument('--config',required=True)
 cfg=load(arg.parse_args().config)
 rows=read_rows(cfg['data']['input'])
 result=prepare(cfg,Path(os.environ['w']),rows)
 audit=dict(job=os.environ['SLURM_JOB_ID'],rows=len(rows),formats={})
 for name,file in result.items():
  data=pq.read_table(file).to_pylist()
  assert len(data)==len(rows)
  assert all(x['metadata']['id']==y['id'] and x['reward_model']['ground_truth']['target']==y['answers'] for x,y in zip(data,rows))
  audit['formats'][name]=dict(columns=list(data[0]),count=len(data),roundtrip=True)
 Path('CHECKS/conversion.json').write_text(json.dumps(audit,indent=2)+'\n')
if __name__=='__main__':main()
