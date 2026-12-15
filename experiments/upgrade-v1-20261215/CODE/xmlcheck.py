from pathlib import Path
import json,os,ast
from sglang.srt.function_call.function_call_parser import FunctionCallParser
from sglang.srt.entrypoints.openai.protocol import Tool
from transformers import AutoTokenizer
from importlib.metadata import version
import torch
root=Path(os.environ['w'])
selector=root/'work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py'
func=next(n for n in ast.parse(selector.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name=='get_tool_call_parser_type')
import __future__
exec(compile(ast.Module(body=[func],type_ignores=[]),str(selector),'exec',flags=__future__.annotations.compiler_flag))
schema={'type':'function','function':{'name':'search','description':'Search','parameters':{'type':'object','properties':{'query_list':{'type':'array','items':{'type':'string'}}},'required':['query_list']}}}
args={'query_list':['example one', 'example two']}
text='<tool_call>\n<function=search>\n<parameter=query_list>\n'+json.dumps(args['query_list'])+'\n</parameter>\n</function>\n</tool_call>'
actual={}
for kind in ['4B','9B']:
 path=next((Path(os.environ['b'])/'models').glob('Qwen3.5-'+kind+'*'))
 tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
 name=get_tool_call_parser_type(tok)
 parser=FunctionCallParser([Tool.model_validate(schema)],name)
 assert name=='qwen3_coder' and parser.has_tool_call(text)
 normal,calls=parser.parse_non_stream(text)
 assert not normal.strip() and len(calls)==1 and calls[0].name=='search'
 parsed=json.loads(calls[0].parameters)
 assert parsed==args
 actual[kind]=dict(parser=name,tool=calls[0].name,parameters=parsed)
assert not torch.cuda.is_initialized()
obj=dict(job=os.environ['SLURM_JOB_ID'],sglang=version('sglang'),input=text,actual=actual)
print(json.dumps(obj))
(root/'deliver/ENV/tool.json').write_text(json.dumps(obj,indent=2)+'\n')
