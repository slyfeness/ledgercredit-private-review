import unittest
from prepare_r4 import answer_policy, matched_aliases, annotate, schedule
from run_r4 import build_payload, check_r4

class R4Tests(unittest.TestCase):
    def test_matching(self):
        aliases, _ = answer_policy(['Yes', '1,300', 'Ana Sky Reid'], 'Who won?')
        self.assertEqual(aliases, ['Ana Sky Reid'])
        self.assertTrue(matched_aliases('Ana Reid won', aliases, True))
        self.assertFalse(matched_aliases('XAna Reidman', aliases, True))
        self.assertFalse(matched_aliases('Reid alone', aliases, True))
        self.assertFalse(matched_aliases('Ana Reid', aliases, False))
    def test_marker(self):
        source = '# test\n## 步 1\n### 文档 d1 Reid （新文档）\nAna Reid won\n### 文档 d2 Ana Reid （新文档）\nA person\n### 文档 d3 Title （第1步已返回，内容略）\n'
        docs = [dict(doc=i,title=t,text=b,new=n,first_step=1) for i,t,b,n in [
                ('d1','Reid','Ana Reid won',True),('d2','Ana Reid','A person',True),('d3','Title','Ana Reid',False)]]
        marked, hits = annotate(source, [dict(step=1,docs=docs)], ['Ana Sky Reid'], True)
        self.assertEqual([(x['step'],x['docid']) for x in hits], [(1,'d1')])
        self.assertEqual(marked.replace('（含标准答案字样）',''),source)
    def test_schedule(self):
        cases={'fresh':dict.fromkeys(range(10),5),'orig':dict.fromkeys(range(20),10)}
        matrix=schedule(cases)
        self.assertEqual(sum(len(g['cases']) for g in matrix if g['backend']=='qwen27b'),90)
        self.assertEqual(sum(len(g['cases']) for g in matrix if g['backend']=='deepseek'),10)
        self.assertEqual(len({g['name'] for g in matrix}),8)
    def test_configuration_and_shape(self):
        a=build_payload('qwen27b','a',[],80000)
        self.assertEqual((a['max_tokens'],a['temperature'],a['top_p']),(17792,0.6,0.95))
        self.assertTrue(a['chat_template_kwargs']['enable_thinking'])
        self.assertNotEqual(a['cache_salt'],build_payload('qwen27b','b',[],80000)['cache_salt'])
        raw=dict(answer_path={'route':'路线','answer_seen':[]},steps=[dict(step=1,want='想做',got='无',turn='无')],key_turns=[],final_outcome='结束')
        self.assertEqual(check_r4(raw,1),[])
        raw['steps'][0]['mechanisms']=[]
        self.assertTrue(check_r4(raw,1))
if __name__=='__main__':
    unittest.main()