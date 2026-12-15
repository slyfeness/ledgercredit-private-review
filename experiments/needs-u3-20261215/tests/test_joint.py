import unittest, tempfile
from pipeline import *
import live
from unittest.mock import patch
class Local:
    def request(self,url,q,timeout=None):
        assert 'thinking_token_budget' not in q and 'seed' not in q
        assert q['max_tokens']==98304-19 and q['chat_template_kwargs']['enable_thinking']
        body='{"needs":[{"id":"C1","text":"a"}]}'
        return dict(choices=[dict(token_ids=[101,248069,120],finish_reason='stop',message=dict(content=body,reasoning='yes'))],usage=dict(prompt_tokens=19,completion_tokens=3))
class Echo(Local):
    def request(self,url,q,timeout=None):
        if url.endswith('tokenize'):return dict(count=1)
        return super().request(url,q,timeout)
class Telemetry:
    def __init__(self,r):pass
    def __enter__(self):return self
    def __exit__(self,*a):pass
class Stages(unittest.TestCase):
    def test_parse(self):
        for bad in ('invalid','[]','{}','{"needs":[null]}','{"needs":[{"id":"C3","text":"a"}]}'):
            self.assertIsNotNone(live.parse_needs(bad,'q')[1])
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            save(d/'LOCATIONS.json',{'key':{}})
            save(d/'inputs/key.json',dict(question='question'))
            save(d/'RENDERED/key.md','different user')
            save(d/'prompt.md','system\n')
            save(d/'needs.md','needs\n')
            cfg=dict(judge=['one','two'],auto=['three','four'],prompt='prompt.md',needs_prompt='needs.md',context=98304,model='m',timeout_s=30,group_timeout_s=60,per_replica_limit=2)
            save(d/'config.json',cfg)
            with patch.multiple(live,ready=lambda *a:Echo(),tokenize=lambda *a:19,idle=lambda x:None,measure=lambda *a:{},Telemetry=Telemetry),patch.object(live.b,'ENDPOINTS',['x','y']):
                live.joint(d,cfg,None,'joint')
                hashes=[digest(p) for p in files(d/'RAW')]
                live.joint(d,cfg,None,'joint')
                self.assertEqual(hashes,[digest(p) for p in files(d/'RAW')])
            self.assertEqual(len(hashes),4)
            for g in cfg['auto']+cfg['judge']:
                q=read(d/'REQUESTS'/g/'key.json')
                self.assertEqual(q['messages'][1]['content'],'question' if g in cfg['auto'] else 'different user')
            self.assertEqual(read(d/'AUTO/three/key.json')['needs'][0]['budget'],'1/1')

    def test_mapping_counts_do_not_add_lists(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            save(p/'LOCATIONS.json',{k:{} for k in ('first','second')})
            for k in ('first','second'):save(p/'OUTPUTS/arm'/(k+'.md'),'')
            with patch('pipeline.mapped',return_value=({'events':[],'states':[]},{'failed':1,'locations':[],'unparsed':[]})):
                mapping(p,{'judge':['arm']})
            self.assertEqual(read(p/'EVENTS.json')['arm']['counts'],{'STATE':0,'failed':2})

