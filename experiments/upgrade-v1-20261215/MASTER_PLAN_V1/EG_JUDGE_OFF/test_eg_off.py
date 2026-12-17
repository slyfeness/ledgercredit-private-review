import json,os,inspect,ast
from pathlib import Path
from unittest.mock import patch
import eg_outcome as eg
from judge_d import tokenizer
os.environ.update(CW_JUDGE_URL='http://127.0.0.1:18613/v1',CW_JUDGE_MODEL=eg.MODEL,GO2_FAST_PROFILE='master-v1/bench/test')
tok=tokenizer()
def trial(txt,stop='stop',evidence=False):
    with patch.object(eg,'HTTPConnection') as http:
        res=http.return_value.getresponse.return_value
        res.status=200
        res.read.return_value=json.dumps({'choices':[dict(message={},finish_reason=stop,token_ids=tok.encode(txt,add_special_tokens=False).ids)]})
        if evidence:
            from eg_evidence import evidence_client
            body=evidence_client(1)('unit')
        else:body=eg.local_client()('unit')
        payload=json.loads(http.return_value.request.call_args.args[2])
        assert payload.get('chat_template_kwargs')==dict(enable_thinking=False), 'EG thinking switch'
        assert http.call_args.kwargs['timeout'] is None
        assert payload['temperature']==0 and payload['return_token_ids'] and payload['messages']==[{'role':'user','content':'unit'}]
        return body
assert eg.parse(trial('correct: yes<|im_end|>'))==1
assert eg.parse(trial('analysis</think>\ncorrect: no'))==0
assert not trial('correct: yes','length')
assert eg.parse(trial('correct: yes\ncorrect: no')) is None
assert trial('{"E1":[1]}',evidence=True)=='{"E1":[1]}'
assert eg.WORKERS==32
assert eg.ask('sample',lambda prompt:'invalid')==(None,['parse']*4)
from eg_evidence import score
ev=Path(os.environ['EVC'])
old=next(a for a in ast.parse((ev/'ev_off.py').read_text()).body if getattr(a,'name','')=='score')
assert ast.dump(old)==ast.dump(ast.parse(inspect.getsource(score)).body[0])
pairs=json.loads((ev/'THINK_PAIRS.json').read_text())['off']
assert len(pairs)==128
for i,r in enumerate(pairs):
    ch=json.loads((ev/'private/no_think'/('%03d.json'%i)).read_bytes())['choices'][0]
    got=score(eg.reply(ch,lambda txt: score(txt,2)),2)
    assert (None if got is None else [got['E1'],got['E2']])==r['lists']
print('EG CPU OK; 128 archived evidence replies identical; native D fallback; full nonthinking; 32 workers; no read timeout; retries unchanged')
