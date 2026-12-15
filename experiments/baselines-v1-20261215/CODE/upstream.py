"""Use pinned definitions without importing training runtimes or registering plugins."""
import ast, os, functools, subprocess
from pathlib import Path
pins={'CW-GRPO':'7c149aefbec844f5a374f6d0b3a0e09ac6b92994',
'verl-agent':'20bd331bdbc9026a5668e11362178e10ab7400c8',
'Search-R1-for-DeepRAG':'bbf47bbd8ce60b8cc683195b135fa0bcc79847b5',
'DeepRAG':'1665780b7b6317375d56e71c3ddc52d6f706c380'}
@functools.cache
def root(name):
 path=Path(os.environ['u'])/name
 assert subprocess.check_output(['git','-C',path,'rev-parse','HEAD']).decode().strip()==pins[name]
 return path
def definitions(name,filename,funcs,scope,constants=()):
 path=root(name)/filename
 source=path.read_bytes()
 assert source==subprocess.check_output(['git','-C',root(name),'show','HEAD:'+filename])
 nodes=[]
 for x in ast.parse(source).body:
  if isinstance(x,ast.FunctionDef) and x.name in funcs:
   x.decorator_list=[]
   nodes.append(x)
  elif isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None) in constants:nodes.append(x)
 import __future__
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec',flags=__future__.annotations.compiler_flag),scope)
 assert all(k in scope for k in list(funcs)+list(constants))
 return scope
