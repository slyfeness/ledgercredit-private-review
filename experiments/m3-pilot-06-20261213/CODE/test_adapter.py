from test_convert import document,change,schema,fixture,adopt,neg
from adapter import convert,parse,normalize
import unittest
from copy import deepcopy
class FormatTest(unittest.TestCase):
    def test_combined(self):
        x=change('S1:3')
        x[1][0]='d/e'
        x[1][3]='k: supported; t: missing'
        facts=parse(document([(1,['d','k','j']),(1,['e','t','m']),x]),schema)
        unchanged=deepcopy(facts)
        ev,st,mp,c=convert(facts,fixture)
        self.assertEqual(facts,unchanged)
        self.assertEqual(len(mp),1)
        self.assertEqual([s['h'] for s in st],[1,0])
        self.assertEqual(ev[0]['position'],'S1:3')
    def test_alias(self):
        self.assertEqual(normalize('S1:4（实际归属S2:1）',fixture),'S1第四列')
        self.assertEqual(normalize('S3:4（实际归属F）',fixture),'S3第四列')
        s='S2:4（实际归属S1:1）'
        self.assertEqual(normalize(s,fixture),s)
    def test_hyphen(self):
        self.assertEqual(normalize('S1-3',fixture),'S1第3列')
        self.assertEqual(normalize('S1-S3',fixture),'S1-S3')
        self.assertEqual(normalize('S1-8',fixture),'S1-8')
        ev,st,mp,_=convert(parse(document([(1,['d','k','x']),change('S1-3')]),schema),fixture)
        self.assertEqual(ev[0]['unit'],'S1')
        self.assertEqual(mp[0]['location']['raw'],'S1-3')
    def test_blank(self):
        f=parse(document([(4,['']*11)]),schema)
        e,st,mp,l=convert(f,fixture)
        self.assertFalse(e or st or mp)
        self.assertEqual(l['issues'][0]['kind'],'blank_table_row')
    def test_unknown_group(self):
        x=change('S1:3')
        x[1][0]='d/e'
        ev,st,mp,log=convert(parse(document([(1,['d','k','x']),x]),schema),fixture)
        self.assertFalse(ev)
        self.assertTrue(any(q['kind']=='no_condition_definition' for q in log['issues']))
if __name__=='__main__':unittest.main(verbosity=2)

