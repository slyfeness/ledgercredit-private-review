import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
import live
from pipeline import save,read
from test_joint import Telemetry
class NoThink(unittest.TestCase):
 def run_once(self,body,reason=None):
    sent=[];counts=[]
    class Relay:
        def request(self,url,q,timeout=None):
            if url.endswith('/tokenize'):
                if 'messages' in q:
                    counts.append(q['chat_template_kwargs']['enable_thinking'])
                    return dict(count=25)
                return dict(count=1)
            sent.append(q)
            return dict(choices=[dict(token_ids=[321],finish_reason='stop',message=dict(content=body,reasoning=reason))],usage=dict(prompt_tokens=25,completion_tokens=1))
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        save(d/'LOCATIONS.json',{'key':{}})
        save(d/'inputs/key.json',dict(question='Which?'))
        save(d/'sys.md','abc\n')
        cfg=dict(judge=['a','b'],auto=['x','y'],needs_prompt='sys.md',context=98304,model='m',timeout_s=10,group_timeout_s=20,per_replica_limit=2,needs_thinking=False,needs_retry=False)
        save(d/'config.json',cfg)
        with patch.multiple(live,ready=lambda *a:Relay(),idle=lambda x:None,measure=lambda *a:{},Telemetry=Telemetry),patch.object(live.b,'ENDPOINTS',['x','y']):
            live.joint(d,cfg,None,'needs')
        return sent,counts,read(d/'RAW/x/key.json')
 def test_template_and_payload(self):
    s,c,r=self.run_once('{"needs":[{"id":"C1","text":"a","quote":"Which"}]}')
    self.assertEqual(c,[False,False])
    self.assertEqual(len(s),2)
    self.assertNotEqual(s[0]['cache_salt'],s[1]['cache_salt'])
    self.assertEqual(s[0]['messages'],[dict(role='system',content='abc\n'),dict(role='user',content='Which?')])
    self.assertFalse(s[0]['chat_template_kwargs']['enable_thinking'])
    self.assertEqual(s[0]['max_tokens'],98279)
    self.assertFalse(r['marker'])
 def test_no_retry_if_empty(self):
    s,c,r=self.run_once('')
    self.assertEqual(len(s),2)
    self.assertTrue(r['empty'])
 def test_no_retry_if_unexpected_reasoning(self):
    s,c,r=self.run_once('{}','unexpected')
    self.assertEqual(len(s),2)
    self.assertTrue(r['marker'])
