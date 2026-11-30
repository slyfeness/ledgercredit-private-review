import unittest
from checks_r42 import route_names,route_sources,unquoted_span,restriction_spans,MEMORY
from audit_r42 import source_record
from run_r42 import verify
from freeze_r42 import COHORTS
from prepare_v12 import read


class Checks(unittest.TestCase):
    def test_sources(self):
        route='从「Alex Roe」到 Northern Isles，再到《蓝色河流》和 Hidden Valley。Norway 出现在文档里。'
        steps=[dict(step=1,after='',docs=[dict(doc='d1',title='Norway',text='The Northern Isles are visited')])]
        observed={x['name']:x['source'] for x in route_sources(route,['Alex Roe'],steps,['Visited Hidden Valley.'])}
        self.assertEqual(observed,{'Alex Roe':'gold','Northern Isles':'document','蓝色河流':'nowhere',
                                   'Hidden Valley':'thought_only','Norway':'document'})

    def test_unquoted(self):
        sentence='I found the product but could not corroborate the exact year.'
        self.assertEqual(unquoted_span('agent 写 '+sentence,sentence),sentence)
        self.assertIsNone(unquoted_span('「'+sentence+'」',sentence))
        self.assertIsNone(unquoted_span('too short', 'too short'))

    def test_markers(self):
        self.assertTrue(MEMORY.search('这只是凭记忆，文档未证。'))
        self.assertTrue(restriction_spans('它自行增加了一个地域限定。'))
        self.assertTrue(restriction_spans('它只搜索加州，但题目没有要求。'))
        self.assertFalse(restriction_spans('没有自加限定，继续探索。'))

    def test_inputs(self):
        groups=verify()
        self.assertEqual([len(x['cases']) for x in groups],[10,10,10,10,10,20])
        for cohort,(_,meta) in COHORTS.items():
            for alias,row in read(meta).items():
                self.assertEqual(len(source_record(cohort,alias,row)['before']),len(row['steps']))


if __name__=='__main__':
    unittest.main()

