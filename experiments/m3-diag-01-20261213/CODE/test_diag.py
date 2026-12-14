from statistics_diag import *
from split import HEADER,render as table
import unittest
class Check(unittest.TestCase):
    def test_a0(self):
        d={k:{'A0':assemble('A0',k)} for k in logs}
        assert sum(len(v) for q in d.values() for v in q['A0']['records'].values())==131
        assert sum(len(v) for q in d.values() for v in q['A0']['analyses'].values())==519
        a=pairscores(d,'A0','A0')
        assert a['overall']['p']==1 and a['presence']['n']==173
    def test_prefix(self):
        for key in logs:
            for k in range(1,logs[key]['steps']+1):
                msg=prompt(key,k,'B')
                audit(key,k,'B',msg)
                for needle in ('| S999 |','extra'):
                    fake=[msg[0],dict(role='user',content=needle+msg[1]['content'])]
                    with self.assertRaises(AssertionError):audit(key,k,'B',fake)
    def test_flags(self):
        a=signature('new20c_01','S4 S19 最终提交',1)
        assert a['later_ids']==[4,19] and a['terminal_words']
    def test_mapping(self):
        src='## Stage S1\n'+''.join('### '+x+'\n占位\n' for x in '①②③④⑤⑥')+table(HEADER)+'\n'+table(['E','d','x','S1 C4','-','-','a','b','c'])
        log=dict(steps=2,tail=None,rows=dict(S1=dict(c1='S1',c2='S1',c3='S1',c4='S2')))
        z,h,m,c=parse_one(src,1,log)
        assert not z['parse_failed'] and m['events'][0]['location']['unit']=='S2'
if __name__=='__main__':unittest.main()
