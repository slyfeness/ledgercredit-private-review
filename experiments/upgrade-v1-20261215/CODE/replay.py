"""Execute the previous four-method fixtures against the upgraded sources."""
import ast,os,sys,json,hashlib,__future__
from pathlib import Path
side=sys.argv[1]
assert side in ('cw','gi')
base=Path(os.environ['a'])
root=Path(os.environ['w'])/'work'
dest=Path(os.environ['d'])/'UNIT_IO_RERUN'
sys.path.insert(0,str(base/'CODE'))
import unit_io as old
import replay_rl_only as previous
import torch
def load(repo,path,names,scope,constants=()):
    f=root/repo/path
    picked=[]
    for node in ast.parse(f.read_bytes()).body:
        if isinstance(node,ast.FunctionDef) and node.name in names:
            node.decorator_list=[]
            picked.append(node)
        elif isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None) in constants:
            picked.append(node)
    assert set(names)=={n.name for n in picked if isinstance(n,ast.FunctionDef)}
    exec(compile(ast.Module(body=picked,type_ignores=[]),str(f),'exec',flags=__future__.annotations.compiler_flag),scope)
    return scope
previous.definitions=load
previous.METHODS=('GiGPO',) if side=='gi' else ('GRPO','CW-GRPO','EG-GRPO')
assert Path(old.eg_recipe.__file__).read_bytes()==(root/'CW-GRPO/verl/trainer/ppo/eg_recipe.py').read_bytes()
import inspect
src=inspect.getsource(previous.replay)
src=src.replace("Path('UNIT_IO',key+'.json')","(base/'UNIT_IO'/(key+'.json'))")
src=src.replace('            report[key]=', '''            path=dest/(key+'.json')
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(actual,indent=2,ensure_ascii=False,allow_nan=False)+'\\n')
            assert json.dumps(expected,sort_keys=True)==json.dumps(actual,sort_keys=True)
            report[key]=''')
scope=dict(vars(previous),base=base,dest=dest)
exec(src,scope)
report=scope['replay']()
assert len(report)==len(previous.METHODS)*3 and not torch.cuda.is_initialized()
print(json.dumps(report,indent=2))
(dest/(side+'.json')).write_text(json.dumps(dict(job=os.environ['SLURM_JOB_ID'],torch=torch.__version__,results=report),indent=2)+'\n')
