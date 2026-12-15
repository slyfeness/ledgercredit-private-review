"""CPU-only. No network, keys, training data, weights or index."""
import contextlib, io, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace as NS
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
W=Path(os.environ['w'])
CW=W/'work/CW-GRPO'
ROOT=CW/'examples/sglang_multiturn/search_r1_like'
SHELL=ROOT/'run_qwen3-8b_search_multiturn_cw-grpo.sh'
SERVER=ROOT/'local_dense_retriever/retrieval_server.py'
JUDGE=CW/'verl/workers/reward_manager/llm_judge.py'
sys.path.insert(0,str(W/'work/verl-agent'))
def load_file(f):
    import importlib.util
    spec=importlib.util.spec_from_file_location('probe_'+f.stem, f)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
class Guard(unittest.TestCase):
    def test_guard(self):
        self.assertIn('CPU_INTEGRATION_ONLY','\n'.join(SHELL.read_text().splitlines()[:10]))
        for url in (None,'','   ','http://127.0.0.1:18001/v1'):
            env={'PATH':os.environ['PATH']}
            if url is not None: env['CW_JUDGE_URL']=url
            p=subprocess.run(['bash',str(SHELL)],env=env,capture_output=True,text=True)
            if url and url.strip():
                self.assertEqual(p.returncode,64)
                self.assertIn('CPU_INTEGRATION_ONLY',p.stderr)
            else:
                self.assertNotEqual(p.returncode,0)
                self.assertIn('CW_JUDGE_URL',p.stderr)
                self.assertNotIn('CPU_INTEGRATION_ONLY',p.stderr)
class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fastapi.testclient import TestClient
        from agent_system.environments.env_package.search.third_party.skyrl_gym.tools import search
        cls.native=search
        file=Path(os.environ.get('SERVER_UNDER_TEST',SERVER))
        cls.api=load_file(file)
        cls.calls=[]
        def backend(query_list,num,return_score):
            cls.calls.append((query_list,num,return_score))
            docs=[[{'contents':q+str(i)} for i in range(num)] for q in query_list]
            return (docs,[[0.5]*num for _ in query_list]) if return_score else docs
        cls.api.config=NS(retrieval_topk=3)
        cls.api.retriever=NS(batch_search=backend)
        cls.http=TestClient(cls.api.app)
    def test_native_roundtrip(self):
        data,err=self.native.call_search_api('/retrieve','a',topk=2,session=self.http,log_requests=False)
        self.assertIsNone(err)
        self.assertEqual(self.calls[-1],(['a'],2,True))
        self.assertEqual(self.native._passages2string(data['result'][0]),'Doc 1: a0\nDoc 2: a1\n')
        self.assertEqual(data['result'][0][0]['score'],0.5)
    def test_batch(self):
        data=self.http.post('/retrieve',json={'queries':['a','b'],'topk':1,'return_scores':True}).json()
        self.assertEqual(data['result'],[[{'document':{'contents':q+'0'},'score':0.5}] for q in ('a','b')])
    def test_without_scores(self):
        for body in ({'queries':['a']},{'query':'a'}):
            data=self.http.post('/retrieve',json=body)
            self.assertEqual(data.json(),{'result':[[{'contents':'a'+str(i)} for i in range(3)]]})
    def test_invalid(self):
        before=len(self.calls)
        for payload in ({},{'query':42},{'query':['a']},{'query':'a','queries':['b']}):
            self.assertEqual(self.http.post('/retrieve',json=payload).status_code,422)
        self.assertEqual(len(self.calls),before)
class Judge(unittest.TestCase):
    def test_mixed(self):
        import judge_audit as audit
        with patch.dict(os.environ,{'CW_JUDGE_URL':'http://127.0.0.1:18001/v1'}):
            mod=load_file(JUDGE)
        from threading import local
        state=local()
        def fake(**kwargs):
            mode=next(state.script)
            if mode=='r':raise ConnectionError('synthetic')
            text='invalid'
            if mode in ('z','s'):
                text=chr(96)*3+'json\n'+json.dumps(dict(analysis='',retrieval_reward=int(mode=='s'),thinking_reward=0))+'\n'+chr(96)*3
            return NS(choices=[NS(message=NS(content=text))])
        mod.client=NS(chat=NS(completions=NS(create=fake)))
        with tempfile.TemporaryDirectory(dir=W/'tmp') as tmp:
            f=Path(tmp)/'events.jsonl'
            def worker(item):
                k,script=item
                state.script=iter(script)
                out=audit.observe(mod.llm_judge,[{'content':'synthetic'}],str(k),f)
                self.assertIsNone(sys.getprofile())
                return out['retrieval_reward']
            with contextlib.redirect_stdout(io.StringIO()), ThreadPoolExecutor(max_workers=3) as pool:
                self.assertEqual(list(pool.map(worker,enumerate(['s','z','rps','rrr','ppp','prp']))),[1,0,1,0,0,0])
            result=audit.summarize(f,expected=6)
            self.assertEqual([result[k] for k in ('tasks','requests','request_failed','parse_failed','fallback_zero','parsed')],[6,14,5,6,3,3])
            with self.assertRaises(ValueError):audit.summarize(f,expected=7)
            self.assertNotIn('synthetic',f.read_text())
            with f.open('a') as log:
                log.write(f.read_text().splitlines()[0]+'\n')
            with self.assertRaises(ValueError):audit.summarize(f,expected=7)
            def valid_zero(**kwargs):
                state.script=iter('z')
                return fake(**kwargs)
            mod.client.chat.completions.create=valid_zero
            with patch.dict(sys.modules,{'verl.workers.reward_manager.llm_judge':mod}), patch.dict(os.environ,{'CW_JUDGE_URL':'http://127.0.0.1:18001/v1'}):
                results,counts=audit.run_batch([[{'content':'synthetic'}]],Path(tmp)/'valid.jsonl',1)
                self.assertEqual(counts['fallback_zero'],0)
                self.assertEqual(counts['parsed'],1)
                self.assertEqual(results[0]['retrieval_reward'],0)
            print('SYNTHETIC_LOG_TOTALS',json.dumps(result,sort_keys=True))
if __name__=='__main__':
    unittest.main(verbosity=2)
