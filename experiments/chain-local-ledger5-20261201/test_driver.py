import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
import unittest

class DriverTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(Path(__file__).with_name('request_ledger5.py').exists(), 'LEDGER5 client not implemented')
        import request_ledger5 as c
        self.c=c

    def job(self, group='off', pas='pass1'):
        return self.c.Job('evid', group, pas, 'fixture__1', [{'role':'user','content':'fixture'}], 60000)

    def test_payload_and_distinct_salts(self):
        jobs=[self.job('off','pass1'), self.job('off','pass2'), self.job('on','pass1')]
        self.assertEqual(len({j.payload(60000)['cache_salt'] for j in jobs}),3)
        for j in jobs:
            p=j.payload(60000)
            self.assertEqual(p['max_tokens'],37792)
            self.assertEqual(p['temperature'],.6);self.assertEqual(p['top_p'],.95)
            self.assertEqual(p['chat_template_kwargs']['enable_thinking'],j.group=='on')
            self.assertNotIn('response_format',p)
        self.assertEqual(jobs[0].payload(60000)['cache_salt'],'l5-20261201-off-pass1-evid-fixture__1')

    def run_case(self, group, replies):
        class Relay:
            def __init__(self): self.calls=[]
            def request(self,url,payload,timeout):
                self.calls.append(payload)
                r=replies[min(len(self.calls)-1,len(replies)-1)]
                if isinstance(r,Exception): raise r
                return {'choices':[{'message':{'content':r[0],'reasoning_content':r[1]},'finish_reason':r[2]}], 'usage':{'prompt_tokens':60000,'completion_tokens':3}}
        relay=Relay()
        with TemporaryDirectory() as d:
            root=Path(d); result=self.c.generate(relay,0,self.job(group),root=root)
            dest=root/'L5'/group/'pass1'/'EVID'/'fixture__1.json'
            self.assertTrue(dest.exists());self.assertEqual(json.loads(dest.read_text())['parsed'],result['parsed'])
            self.assertEqual(len(list((root/'ATTEMPTS').rglob('*.json'))),len(relay.calls))
        return result,relay.calls

    def test_off_blank_reasoning_no_retry_and_missing_fields_retained(self):
        r,c=self.run_case('off',[('{}','','stop')]);self.assertEqual(len(c),1);self.assertTrue(r['valid']);self.assertEqual(r['parsed'],{})

    def test_on_blank_reasoning_retries_only_once(self):
        r,c=self.run_case('on',[('{}','','stop')]);self.assertEqual(len(c),2);self.assertTrue(r['valid'])

    def test_http_failure_then_success(self):
        r,c=self.run_case('off',[HTTPError('local',500,'failed',None,None),('{}','','stop')]);self.assertEqual(len(c),2);self.assertTrue(r['valid'])

    def test_transport_failure_retried(self):
        r,c=self.run_case('off',[OSError('interrupted'),('{}','','stop')]);self.assertEqual(len(c),2);self.assertTrue(r['valid'])

    def test_tokenize_failure_keeps_job(self):
        from unittest.mock import patch
        import run_ledger5 as driver
        self.assertTrue(hasattr(driver,'prepare_length'),'Tokenizer failure isolation missing')
        with patch.object(driver,'tokenize',side_effect=HTTPError('local',500,'failed',None,None)):
            self.assertIsNone(driver.prepare_length(None,0,[],False))

    def test_stop_signal_even_if_metrics_fail(self):
        from unittest.mock import patch,MagicMock
        from types import SimpleNamespace
        import stop_ledger5 as stop
        commands=[]
        def remote(command):
            commands.append(command)
            if 'GPU_IDLE_AFTER_R46.json' in command:
                return SimpleNamespace(stdout=json.dumps({'model_stopped':True,'four_idle':True,'allocation':'207439','step':'9','hardware':[['0','x','81920','0'],['1','x','81920','0'],['2','x','81920','0'],['3','x','81920','0']]}))
            if 'GPU_BEFORE.csv' in command:return SimpleNamespace(stdout='0,x,81920,0\n1,x,81920,0\n2,x,81920,0\n3,x,81920,0')
            return SimpleNamespace(stdout='207439 RUNNING node deadline')
        with TemporaryDirectory() as d,patch.object(stop,'ROOT',Path(d)),patch.object(stop.b,'SERVICE_STEP','207439.9'),patch.object(stop.b,'active_steps',side_effect=[{'207439.9'},set()]),patch.object(stop.b,'Relay',MagicMock()),patch.object(stop,'idle_samples',side_effect=OSError('metrics unavailable')),patch.object(stop.b,'remote',side_effect=remote):
            stop.main()
        self.assertTrue(any('touch ' in c and 'STOP_R46' in c for c in commands))

    def test_length_exhausts_three_retries(self):
        r,c=self.run_case('off',[('{}','','length')]);self.assertEqual(len(c),4);self.assertFalse(r['valid']);self.assertIsNone(r['parsed'])

    def test_json_failure_then_repair(self):
        r,c=self.run_case('off',[('invalid','','stop'),('prefix {"x":1} suffix','','stop')]);self.assertEqual(len(c),2);self.assertEqual(r['parsed'],{'x':1})

if __name__=='__main__': unittest.main()
