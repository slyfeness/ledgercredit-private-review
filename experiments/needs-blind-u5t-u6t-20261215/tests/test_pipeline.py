import unittest
from pipeline import *
class Test(unittest.TestCase):
 def test_escape(self):
    items=['a；b|\\','<br>','a','a','b\nc\r\n|',"",'\tX &amp;']
    self.assertEqual(unpack(pack(items)),items)
    self.assertNotIn('|',pack(items))
 def test_needs(self):
    x=validate({'needs':[dict(id='C1',text='a'),dict(id='C2',text='b')]},'q')
    self.assertEqual(x['needs'][0]['budget'],'1/2')
    for row in [[],[dict(id='C2',text='x')],[dict(id='C1',text=' ')]]:
        with self.assertRaises(ValueError):validate(dict(needs=row),'q')
 def test_log(self):
    t=dict(id='abc',question='q',stages=[dict(before='T0',queries=['a','b'],documents=[dict(id='x',title='x',text='txt')],after='T1'),dict(before='T1',queries=['q'],documents=[],after='')],answer=None,stop='stop')
    for aft,answer,tail in [('','a','Final'),('x',None,'S3'),('',None,None)]:
        t['stages'][-1]['after']=aft
        t['answer']=answer
        d=adapt_json(t)
        loc=locations(d,'hash',t)
        self.assertEqual(loc['tail'],tail)
        self.assertEqual(loc['rows']['S1']['c4'],'S2')
        self.assertEqual(d['stages'][0]['queries'],['a','b'])
        self.assertEqual(m.fragment(d,4,2)[0] is None,tail is None)
    t['stages'][1]['before']='different'
    with self.assertRaises(ValueError):adapt_json(t)
 def test_ledger_separate(self):
    cols=[['a|b','a|b'],['q'],['c\np'],['T']]
    text,cov=table('q',dict(needs=[dict(id='C1',text='one')]),[cols],dict(rows=dict(S1=dict(c4='Final'))),'end')
    self.assertEqual(cov['items'],5)
    self.assertIn('（F）',text)
    self.assertEqual(text.count('a&#124;b'),2)
    self.assertTrue(text.endswith('end'))
 def test_log_old_content(self):
    doc=dict(id="251",text="recent")
    t=dict(id='ab',question='q',stages=[dict(before='pre',queries=['a'],documents=[doc],after='next'),dict(before='next',queries=['b'],documents=[doc],after='')],answer=None,stop='end')
    with self.assertRaises(ValueError):adapt_json(t)
    t['stages'][1]['documents']=[dict(id='251',first_step=1,text='')]
    self.assertNotIn('recent',m.fragment(adapt_json(t),3,2)[0])
    t['stages'][1]['documents']=[dict(id='251@2',text='other')]
    self.assertIn('other',m.fragment(adapt_json(t),3,2)[0])
 def test_auto_not_in_main(self):
    import live
    self.assertIsNone(live.parse_needs('{"needs":[{"id":"C3","text":"bad"}]}','q')[0])
 def test_width(self):
    with self.assertRaises(ValueError):parse('x',0)
    self.assertEqual(len(parse('| E | x | x | S1 | text | why |',6)['events']),1)
    self.assertEqual(len(parse('| E | x | x | S1 | text | why |',9)['failed']),1)

