import unittest
from test_simple import get1,sample,fake
from parse_simple import map_position

class Locations(unittest.TestCase):
    def test_shorthand(self):
        for s,u in [('S1(3)','S1'),('S1（4）','S2'),('S1:4','S2'),('S2：2','S2'),('S2(4)/F','Final')]:
            with self.subTest(s=s): self.assertEqual(map_position(s,fake)['unit'],u)
    def test_explicit_titles(self):
        for s,u in [('S1 第5列（怎样理解这次返回）','S2'),('S1 第4列（搜索得到了什么）','S1')]:
            with self.subTest(s=s):self.assertEqual(map_position(s,fake)['unit'],u)
    def test_table_coordinates(self):
        o=get1(sample('S1-列4')+'\n'+sample('S1-列5'))
        self.assertEqual([e['location']['unit'] for e in o['events']],['S1','S2'])
    def test_conflicting_conventions(self):
        o=get1(sample('S1 第1列')+'\n'+sample('S2 第5列')+'\n'+sample('S1 第4列'))
        self.assertEqual([e['location']['unit'] for e in o['events']],['S1',None,'S2'])
    def test_notes(self):
        self.assertEqual(map_position('S2第3列（结合S1第3列）',fake)['unit'],'S2')
        self.assertEqual(map_position('S1-列4（具体日期见 S1-列5）',fake)['unit'],'S2')
    def test_no_fabricated_unit(self):
        for s in ['S1-列5','S1(5)','S1 第3列/第4列','S1-S2 第2-3列','S1(3)、S2(3)','S1:2/终局','S1:3/4','S3:2','S1 第1列（S2 第1列）']:
            with self.subTest(s=s):self.assertIsNone(map_position(s,fake)['unit'])
        self.assertIsNone(map_position('S2(4)',dict(fake,tail=None,rows={'S2':dict(c4=None)}))['unit'])
    def test_terminal(self):
        for tail in ('Final','S3',None):
            self.assertEqual(map_position('真实终局（S2 后）',dict(fake,tail=tail))['unit'],tail)
        self.assertIsNone(map_position('终局（S1后）',fake)['unit'])
    def test_shared_suffix(self):
        self.assertEqual(set(map_position('S1、S2 第1/2列',fake)['candidates']),{'S1','S2'})
    def test_all_columns_point_to_same_unit(self):
        self.assertEqual(map_position('S1(4) / S2:2',fake)['unit'],'S2')
if __name__=='__main__':unittest.main()
