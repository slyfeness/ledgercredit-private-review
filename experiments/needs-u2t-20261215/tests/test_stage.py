import unittest
from stage import extract,labels
from split import render,HEADER
L=dict(steps=2,rows={'S1':dict(c1='S1',c2='S1',c3='S1',c4='S2'),'S2':dict(c1='S2',c2='S2',c3='S2',c4='Final')},tail='Final')
def stage(n,body='无'):
    return f'## Stage {n}\n'+''.join(f'### {i} {x}\n示意\n' for i,x in zip('①②③④⑤',labels))+'### ⑥ '+labels[-1]+'\n'+body+'\n'
def table(t,p):
    return render(HEADER)+'\n'+render(['---']*9)+'\n'+render([t,'d','示例',p,'-','-','动作','S1','依据'])
end='## 终局与遗漏机会核验\n无'
class Check(unittest.TestCase):
    def test_sections(self):
        s=stage(1,table('P-ret','S1-C3'))+stage(2,table('P-use','S1 C4'))+end+'\n'+table('O','S2 col4')
        a,txt,m,c=extract(s,L)
        self.assertEqual(a['summary']['complete_five'],2)
        self.assertEqual([r['location']['unit'] for r in m['events']],['S1','S2','Final'])
        self.assertEqual(c['history'][1]['after'],dict(h='1',s='1'))
        self.assertEqual(len(c['headers']),1)
        self.assertEqual(len(a['summary']['headers']),3)
        self.assertEqual(m['events'][-1]['original_line'],len(s.splitlines()))
    def test_absence(self):
        a,_,m,c=extract(stage(1)+stage(2)+end,L)
        self.assertFalse(m['events'] or m['states'])
        self.assertTrue(a['summary']['terminal_body'])
    def test_bad_numbering(self):
        a=extract(stage(1)+stage(1)+stage(5),L)[0]['summary']
        self.assertEqual((a['duplicate'],a['missing'],a['nonexistent']),([1],[2],[5]))
        self.assertFalse(a['terminal_body'])
    def test_five(self):
        a=extract(stage(1).replace('### ③ 实际行动分析\n示意','### ③ 实际行动分析')+stage(2)+end,L)[0]
        self.assertEqual(a['summary']['complete_five'],1)
    def test_malformed(self):
        a,_,m,c=extract(stage(1,'| W | d |')+stage(2)+end,L)
        self.assertTrue(a['summary']['unparsed'])
        self.assertEqual(m['events'],[])
    def test_bad_target(self):
        a,_,m,c=extract(stage(1,table('E','S77-C4'))+stage(2)+end,L)
        self.assertTrue(m['events'][0]['location']['issues'])
    def test_no_invention(self):
        a,_,m,c=extract(stage(1,'| 无 | - | - | - | - | - | - | - | - |')+stage(2)+end,L)
        self.assertEqual((c['history'],m['events']),([],[]))
    def test_unclosed(self):
        a=extract(stage(1)+stage(2)+'## 终局与遗漏机会核验\n',L)[0]
        self.assertFalse(a['summary']['terminal_body'])
    def test_raw(self):
        s=('引言\n'+stage(1)+stage(2)+end).replace('\n','\r\n')
        a=extract(s,L)[0]
        self.assertEqual(a['preamble']+''.join(z['raw'] for z in a['sections']),s)
if __name__=='__main__':unittest.main()
