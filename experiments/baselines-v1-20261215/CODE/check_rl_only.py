import json, os, sys, unittest
from pathlib import Path

class Scope(unittest.TestCase):
    def test_active_set(self):
        import importlib.util
        self.assertIsNotNone(importlib.util.find_spec('rl_only'), 'four-method interface missing')
        import rl_only
        self.assertEqual(set(rl_only.METHODS),{'GRPO','CW-GRPO','EG-GRPO','GiGPO'})
        self.assertEqual(len(rl_only.METHODS),4)
    def test_model_contract(self):
        import rl_only
        c=rl_only.read_config('CONFIG.example.json')
        self.assertEqual(len(rl_only.plan(c)),4)
        for item in rl_only.plan(c).values():
            self.assertEqual(item['model'],c['model']['path'])
            self.assertFalse(item['sft'])
            self.assertEqual(item['phase'],'rl')
            self.assertEqual(item['resume_mode'],'disable')
        for key,value in [('sft',True),('methods',{'GiGPO':{'path':'/other'}}),('resume_mode','auto')]:
            with self.assertRaises(ValueError):
                rl_only.plan(dict(c,**{key:value}))
        with self.assertRaises(ValueError):
            rl_only.plan(dict(c,model=dict(c['model'],adapter='/other')))
    def test_setup(self):
        import rl_only
        import tempfile
        import yaml
        from unittest.mock import patch
        import upstream
        used=set()
        def restricted(k):
            self.assertIn(k,['CW-GRPO','verl-agent'])
            used.add(k)
            return upstream.root(k)
        c=rl_only.read_config('CONFIG.example.json')
        with tempfile.TemporaryDirectory() as folder,patch.object(rl_only,'root',side_effect=restricted):
            w=Path(folder)
            src=w/'base'
            src.mkdir()
            (src/'tokenizer_config.json').write_text('{}')
            tmpl=w/'test.jinja'
            tmpl.write_text('{{messages}}')
            c['model']=dict(path=str(src),chat_template=str(tmpl))
            c['retrieval'].update(top_k=7,url='http://127.0.0.1:9123/retrieve',corpus_dir='/alt')
            m=rl_only.build(c,w)
            self.assertEqual(used,{'CW-GRPO','verl-agent'})
            self.assertEqual(len({x['model'] for x in m['methods'].values()}),1)
            for key,item in m['methods'].items():
                script=Path(item['script']).read_text()
                self.assertEqual(script.count('trainer.resume_mode=disable'),1)
                self.assertIn(item['model'],script)
                self.assertIn(item['train'],script)
                self.assertNotIn('sft',script.lower())
                self.assertTrue(script.startswith('echo CPU_INTEGRATION_ONLY >&2; exit 64'))
                self.assertEqual((Path(item['model'])/'chat_template.jinja').read_bytes(),tmpl.read_bytes())
                if key=='GiGPO':
                    self.assertIn('env.search.topk=7',script)
                    self.assertIn('http://127.0.0.1:9123/retrieve',script)
                else:
                    conf=yaml.safe_load(Path(item['tool']).read_bytes())['tools'][0]['config']
                    self.assertEqual(conf['topk'],7)
                    self.assertEqual(conf['retrieval_service_url'],'http://127.0.0.1:9123/retrieve')
            self.assertIn('/alt/e5_Flat.index',m['retriever'])
    def test_fixture(self):
        import rl_only
        from tempfile import TemporaryDirectory
        c=rl_only.read_config('CONFIG.example.json')
        with TemporaryDirectory() as path:
            fmt=rl_only.prepare(c,Path(path))
            self.assertEqual(set(fmt),{'CW-GRPO','verl-agent'})
            self.assertEqual([v['rows'] for v in fmt.values()],[5,5])
            self.assertTrue(all(v['roundtrip'] for v in fmt.values()))
if __name__=='__main__':unittest.main()
