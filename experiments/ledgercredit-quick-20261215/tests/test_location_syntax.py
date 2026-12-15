import unittest
from mapping import locate
from final_stage import extract

log = dict(steps=2, tail='Final', rows={
    'S1': dict(c1='S1',c2='S1',c3='S1',c4='S2'),
    'S2': dict(c1='S2',c2='S2',c3='S2',c4='Final')})

class TestLocationSyntax(unittest.TestCase):
    def test_dash_column(self):
        for raw, unit, anchor in [('S1-1','S1','S1.c1'), ('S1-2','S1','S1.c2'),
                                  ('S1-3','S1','S1.c3'), ('S1-4','S2','S1.c4'),
                                  ('S1-第三列','S1','S1.c3'), ('S2-第四列','Final','S2.c4'),
                                  ('Stage 2 — 第 3 列','S2','S2.c3')]:
            with self.subTest(raw=raw):
                x=locate(raw,log)
                self.assertEqual(x['unit'],unit)
                self.assertEqual(x['anchors'],[dict(anchor=anchor,unit=unit)])
                self.assertEqual(x['raw'],raw)

    def test_terminal_guard(self):
        self.assertEqual(locate('S2 正式交卷',log)['unit'],'Final')
        self.assertIsNone(locate('S1 正式交卷',log)['unit'])
        self.assertIsNone(locate('S2 正式交卷',dict(log,tail=None))['unit'])

    def test_no_guess(self):
        for x in ['S1-0','S1-5','S1-23','S1-2-4','S1-S2 第三列','S9-1','S1 后']:
            self.assertIsNone(locate(x,log)['unit'],x)
        for x in ['S1第三列 E01 与 S1第四列','S1第三列/S1第四列','S1第三列/第四列']:
            loc=locate(x,log)
            self.assertEqual(loc['candidates'],['S1','S2'])
            self.assertIsNone(loc['unit'])
            self.assertIn('multiple_units',loc['issues'])

    def test_opportunity_table_is_preserved(self):
        aux=['| 机会来源 | 内容 | 后续处理 | 是否成立 O |','|---|---|---|---|',
             '| S1 第三列 | x | y | z |']
        event='| E | n | c | S1-2 | - | - | a | b | c |'
        malformed='| W | n | c | S1-3 |'
        body='\n'.join(['## 终局',*aux,malformed,event])
        a,_,m,_=extract(body,log)
        self.assertEqual([r['raw'] for r in a['summary']['opportunity_table']],aux)
        self.assertEqual(a['summary']['unparsed'],[5])
        self.assertEqual(m['events'][0]['original_line'],6)
        self.assertEqual(m['events'][0]['location']['unit'],'S1')
        self.assertEqual(a['sections'][0]['raw'],body)
if __name__=='__main__':unittest.main()
