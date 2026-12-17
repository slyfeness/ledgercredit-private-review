"""Rehydrate only archived training requests. Refuse any SHA mismatch."""
from pathlib import Path
import os,sys,json,hashlib,re,yaml,logging
from collections import Counter
import numpy as np
from tokenizers import Tokenizer
from sglang.srt.entrypoints.openai.protocol import Tool
from sglang.srt.function_call.function_call_parser import FunctionCallParser
sys.path.insert(0,'code')
from judge_trace import restore_prefill
logging.disable(logging.CRITICAL)
t=Tokenizer.from_file(os.environ['b']+'/models/Qwen3.5-9B/tokenizer.json')
tool=yaml.safe_load(Path('code/search_master.yaml').read_text())['tools'][0]['tool_schema']
parser=FunctionCallParser([Tool.model_validate(tool)],"qwen3_coder")
def sha(l):return hashlib.sha256(json.dumps(l,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def assistant(s):
    text,calls=parser.parse_non_stream(s)
    found=[]
    for c in calls:
        if c.name!='search':continue
        args=json.loads(c.parameters)
        found.append(dict(id=str(c.tool_index),type='function',function=dict(name=c.name,arguments=args)))
        text+='<tool_call>{"name": "'+c.name+'", "arguments": '+json.dumps(args,ensure_ascii=False)+'}</tool_call>'
    return dict(role='assistant',content=text if found else s,tool_calls=found or None)
import unicodedata as uni
def unnorm(txt):
    return re.sub(r'Doc \d+ \(Title: .*?\)\\n',lambda m:uni.normalize("NFD",m.group(0)),txt)
def traces(p,step):
    src=p/f'before-{step}'
    metadata=json.loads((src/'meta.json').read_text())
    ev=[x for x in map(json.loads,(p/'judge-events.jsonl').open()) if x['step']==step]
    expected={(x['reward_batch_row'],x['round_index']):x['trace_sha256'] for x in ev}
    req={}
    errors=Counter()
    for file in sorted(src.glob('tokens-*.npz')):
        st=int(file.stem.split('-')[-1])
        with np.load(file) as tensors:
            ids=tensors['input_ids'];res=tensors['responses']
            for ix,r in enumerate(res):
                row=st+ix
                if (row,0) not in expected:continue
                prompt=t.decode(ids[ix,:-len(r)].tolist(),False)
                question=prompt.split('<|im_start|>user\n')[-1].split('<|im_end|>')[0]
                ms=[dict(role='user',content=question,tool_calls=None)]
                spans=metadata[row]['audit']['rounds']
                for n,span in enumerate(spans):
                    a=span['offset'];b=a+span['sampled']
                    vs=r[a:b].tolist()
                    while vs and vs[-1] in (248046,248044):vs.pop()
                    ms.append(assistant(t.decode(vs,False)))
                    end=spans[n+1]['offset'] if n+1<len(spans) else len(r)
                    s=t.decode(r[b:end].tolist(),False)
                    for x in re.findall(r'<tool_response>\n(.*?)\n</tool_response>',s,re.S):
                        ms.append(dict(role='tool',content=unnorm(x),tool_calls=None))
                for n,j in enumerate(range(3,len(ms)+2,2)):
                    raw=restore_prefill(ms[:j])
                    if (row,n) not in expected or sha(raw)!=expected[row,n]:
                        errors[(n,len(spans))]+=1
                        continue
                    req[row,n]=raw
    print(p.parent.name,step,len(req),len(expected),'missing', sorted(set(expected)-set(req))[:9],errors.most_common(4),flush=True)
    if set(req)==set(expected):
        dest=Path(os.environ['OUT'])/'private'/(p.parent.parent.name+f'-traces-{step}.json')
        dest.write_text(json.dumps([dict(row=k[0],rnd=k[1],trace=q) for k,q in sorted(req.items())],ensure_ascii=False))
for label in sys.argv[1:]:
    for step in (1,2):traces(Path(os.environ['DATA'])/label/'CW-GRPO-9B/attempt-1',step)
