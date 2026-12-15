import os,unittest,json,tempfile
from pathlib import Path
import pyarrow.parquet as pq
from unittest.mock import patch

class Interface(unittest.TestCase):
    def setUp(self):
        import importlib.util
        self.assertIsNotNone(importlib.util.find_spec('interface'), 'configurable interface required')
        import interface
        self.api=interface
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out=Path(self.tmp.name)
        self.cfg=interface.load('CONFIG.example.json')
        self.rows=interface.read_rows(Path('FIXTURES/questions.jsonl'))
    def test_data(self):
        self.assertEqual(len(self.rows),5)
        self.assertEqual(len(set(r['id'] for r in self.rows)),5)
        from prepare_train import prepare
        files=prepare(self.cfg,self.out,self.rows)
        self.assertEqual(len(files),3)
        for name,p in files.items():
            table=pq.read_table(p).to_pylist()
            self.assertEqual(len(table),5)
            for i,(got,src) in enumerate(zip(table,self.rows)):
                self.assertEqual(got['reward_model']['ground_truth']['target'],src['answers'])
                self.assertEqual(got['metadata']['id'],src['id'])
                self.assertEqual(got['extra_info']['index'],i)
                self.assertIn(src['question'],got['prompt'][-1]['content'])
                self.assertIn('env_kwargs',got) if name=='verl-agent' else None
    def test_reject(self):
        one=self.rows[0]
        for rs in [[one,one],[dict(one,answers=[])],[dict(one,answers='abc')],[dict(one,claims=[])] ]:
            f=self.out/'bad.jsonl'
            f.write_text(''.join(json.dumps(x)+'\n' for x in rs))
            with self.assertRaises(ValueError):self.api.read_rows(f)
        with self.assertRaises(ValueError):self.api.claims({'id':one['id'],'answers':[]})
        with self.assertRaises(ValueError):self.api.claims({'id':one['id'],'claims':'bad'})
    def test_custom(self):
        src=self.out/'mock_model'
        src.mkdir()
        (src/'tokenizer_config.json').write_text('{"chat_template":"old","other":1}')
        (src/'chat_template.jinja').write_text('old')
        (src/'config.json').write_text('{}')
        custom=self.out/'custom.jinja'
        custom.write_text('{{ messages }}')
        self.cfg['model']=dict(path=str(src),chat_template=str(custom))
        self.cfg['retrieval'].update(url='http://127.0.0.1:9134/custom',top_k=7,corpus_dir='/other/corpus')
        from integrate import build
        manifest=build(self.cfg,self.out)
        self.assertEqual(len(manifest['methods']),5)
        for name,info in manifest['methods'].items():
            model=Path(info['model'])
            self.assertEqual((model/'chat_template.jinja').read_bytes(),custom.read_bytes())
            self.assertEqual(json.loads((model/'tokenizer_config.json').read_text()),dict(chat_template='{{ messages }}',other=1))
            self.assertTrue((model/'config.json').samefile(src/'config.json'))
            script=Path(info['script']).read_text()
            self.assertIn(str(model),script)
            self.assertIn(info['train'],script)
            if name in ('GRPO','CW-GRPO','EG-GRPO'):
                import yaml
                tool=yaml.safe_load(Path(info['tool']).read_text())['tools'][0]['config']
                self.assertEqual(tool['retrieval_service_url'],'http://127.0.0.1:9134/custom')
                self.assertEqual(tool['topk'],7)
            else:
                self.assertIn('http://127.0.0.1:9134/custom',script)
                self.assertIn('topk=7',script)
        self.assertEqual((src/'chat_template.jinja').read_text(),'old')
        args=manifest['retriever']
        for flag,value in [('--port','9134'),('--topk','7'),('--index_path','/other/corpus/e5_Flat.index'),('--corpus_path','/other/corpus/wiki-18.jsonl')]:
            self.assertEqual(args[args.index(flag)+1],value)
    def test_invalid_config(self):
        for name,value in [('url','http://u:p@localhost:1234/a'),('url','http://localhost/a;exit'),('top_k',False),('top_k',0)]:
            with self.assertRaises(ValueError):self.api.validate_retrieval(dict(self.cfg['retrieval'],**{name:value}))
