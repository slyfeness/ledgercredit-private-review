from parse_simple import *
import unittest
fake=dict(steps=2,tail='Final',log_sha='x',rows={'S1':dict(c1='S1',c2='S1',c3='S1',c4='S2'),'S2':dict(c1='S2',c2='S2',c3='S2',c4='Final')})
def sample(pos='S1 C4',type_='P-use'):
    return render([type_,'x','y',pos,'a',r'b\|d'])
def get1(s,log=fake):
    return parse(render(HEADER)+'\n'+render(['---']*6)+'\n'+s,log,'test')[0]
class Testing(unittest.TestCase):
    def test_loc(self):
        for pos,u in [('S1第四列','S2'),('S1·怎样理解这次返回','S2'),('S2·怎样理解这次返回 / 终局','Final'),('S1-3','S1'),('S1（第1行，第4列）','S2'),('S1（第2行，第4列）',None),('S1 实际搜了什么列','S1'),('S1 第5列（怎样理解这次返回）','S2'),('S1-4','S2'),('S2-4/终局','Final'),('S1-2/4',None),('S1-S2',None),('S1-列5',None),('S1 col4','S2'),('S2-C3','S2'),('S1第二列','S1'),('S2第四列','Final'),('终局','Final'),('S3-C2',None),('S1',None),('S1 C3、S2 C2',None),('S1 C4','S2')]:
            e=get1(sample(pos))['events'][0]
            self.assertEqual(e['location']['unit'],u,pos)
            self.assertEqual(e['original_raw'],sample(pos))
            self.assertEqual(e['cells'][4],pos)
    def test_end(self):
        for tail,expected in [('S3','S3'),(None,None)]:
            self.assertEqual(get1(sample('终局'),dict(fake,tail=tail))['events'][0]['location']['unit'],expected)
    def test_malformed(self):
        a=get1(sample()+'\n'+sample(type_='X')+'\n| a | b |\n### Extra')
        self.assertEqual([len(a[z]) for z in ('events','invalid_labels','unparsed','outside')],[1]*4)
    def test_set(self):
        a=get1(sample()+'\n'+sample()+'\n'+sample('S1 C1','O'))
        b=get1(sample('S2 C1'))
        d={'x':{'S1':a,'S2':b,'A0':b}}
        self.assertEqual(events(d,'S1')['extra'],1)
        self.assertEqual(compare(d,'S1','S2')['overall']['p'],.5)
        self.assertEqual(compare(d,'S1','A0')['overall']['p'],1)
    def test_baseline(self):
        v=events({k:{'A0':get(k,'A0')} for k in logs},'A0')
        self.assertEqual(v['counts'],{'P-ret':44,'P-use':43,'E':16,'O':1,'W':27})
if __name__=='__main__':unittest.main()
