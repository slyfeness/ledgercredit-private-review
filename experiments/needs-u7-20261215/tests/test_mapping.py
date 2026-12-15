import unittest
from mapping import locate,tables
log=dict(rows={'S1':dict(c1='S1',c2='S1',c3='S1',c4='S2'),'S2':dict(c1='S2',c2='S2',c3='S2',c4='Final')},tail='Final',steps=2)
class TestMapping(unittest.TestCase):
    def test_compact_columns(self):
        for raw,canonical in [('S1 C4','S1第四列'),('S1 col4','S1第四列'),
                              ('S1-C3','S1第三列'),('S1 C2-C3','S1第二、三列'),
                              ('Stage 1.COL2','S1第二列'),('S2-D4(F)','S2第四列(F)'),
                              ('S1 C3/C4','S1第三、四列'),('S1 C4 + S2 col2','S1第四列 + S2第二列')]:
            with self.subTest(raw=raw):
                expected=locate(canonical,log)
                self.assertEqual(locate(raw,log),dict(expected,raw=raw))
    def test_compact_guardrails(self):
        for raw in ('C4','col4','S1-C40','S1需求C4','S1-D3','S1col5','S9-C3','S1-D4(F)','S1 C3-C4'):
            with self.subTest(raw=raw):
                self.assertIsNone(locate(raw,log)['unit'])
        end=dict(log,tail=None,rows={**log['rows'],'S2':dict(log['rows']['S2'],c4=None)})
        self.assertIn('no_following_generation',locate('S2 col4',end)['issues'])
        self.assertIn('terminal_not_present',locate('S2-D4(F)',end)['issues'])
    def test_coordinates(self):
        for string,unit in [('S1第一列','S1'),('S1 第 2 列','S1'),('S1·第三列','S1'),('S1行第四列','S2'),('第2步第4列','Final'),('S2 第四列（F）','Final'),('S2第一列及S1第四列','S2'),('S1第四列（归属S2）','S2'),('Final 正式交卷','Final'),('S1 第1、2列','S1'),('S1第四列 → S2 第二列','S2')]:
            with self.subTest(s=string):
                self.assertEqual(locate(string,log)['unit'],unit)
    def test_ambiguous(self):
        for string in ('S1','S9第三列','S1第四列/S1第一列','S1第三、四列','S1第四列（实际归属Final）','S1–S2 第三列','无','S1 第二列 + S2 第三列'):
            with self.subTest(s=string):
                x=locate(string,log);self.assertTrue(x['issues']);self.assertIsNone(x['unit']);self.assertEqual(x['raw'],string)
    def test_ranges(self):
        x=locate('S1，第2-3列',log)
        self.assertEqual([a['anchor'] for a in x['anchors']],['S1.c2','S1.c3'])
        self.assertEqual(x['unit'],'S1')
        self.assertEqual(locate('S1，第3–4列',log)['candidates'],['S1','S2'])
        self.assertEqual(locate('S1—S2第三列',log)['candidates'],['S1','S2'])
        self.assertEqual(locate('S2 第四列、终局',log)['unit'],'Final')
    def test_shared_columns(self):
        self.assertEqual(locate('S1 第四列（S2）',log)['unit'],'S2')
        x=locate('S1、S2 第三列/第四列',log)
        self.assertEqual(len(x['anchors']),4)
        self.assertEqual(x['issues'],['multiple_units'])
        self.assertIsNone(x['unit'])
    def test_terminal(self):
        for end in ('S3',None):
            d=dict(log,tail=end,rows={**log['rows'],'S2':dict(log['rows']['S2'],c4=end)})
            self.assertEqual(locate('S2 第四列',d)['unit'],end)
            self.assertIsNone(locate('Final',d)['unit'])
            self.assertEqual(locate('Partial',d)['unit'],end)
            self.assertEqual(locate('S3',d)['unit'],end)
    def test_separation(self):
        body='| 标签 | 需求ID | 候选或关系 | 具体行为 | 行为所在行及列 | 相关证据或历史行动位置 | 成立理由 |\n|---|---|---|---|---|---|---|\n| P-use | C1 | X | X | S1第四列 | S1第三列 | x |\n| 需求ID | 候选或关系 | 对应行及列 | 充分依据h | 有据确认s | 变化依据 |\n| C1 | X | S2第一列 | 1 | 1 | x |'
        out=tables(body,log)
        self.assertEqual(out['events'][0]['location']['unit'],'S2')
        self.assertEqual(out['events'][0]['source_raw'],'S1第三列')
        self.assertEqual(out['states'][0]['location']['unit'],'S2')
        for label in ['W','O','P-ret','E']:
            self.assertEqual(tables(body.replace('P-use',label),log)['events'][0]['location']['unit'],'S2')
if __name__=='__main__':unittest.main(verbosity=2)

