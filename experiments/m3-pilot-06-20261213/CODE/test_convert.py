import unittest
from pathlib import Path
from mapping import tables
from convert import parse,convert,condition_status,place,tail_check,compatible
fixture={'steps':3,'tail':'Final','rows':{'S'+str(i):dict(c1='S'+str(i),c2='S'+str(i),c3='S'+str(i),c4='S'+str(i+1) if i<3 else 'Final') for i in range(1,4)}}
schema=Path('PROMPT_B.md').read_text().split('# 第四部分：')[1]
heads=[h for h in schema.splitlines() if h.startswith('|')]
def document(rows):
    return '\n'.join(h+'\n'+'\n'.join('| '+' | '.join(r)+' |' for i,r in rows if i==g) for g,h in enumerate(heads,1))
def run(*items,log=fixture):
    p=parse(document([(1,['d','k','x'])]+list(items)),schema)
    return convert(p,log)
def change(pos='S1第三列',h='supported',src='tool',cog='none',bits='no no no',who='X'):
    return (2,['d',who,pos,'k: '+h+' (S1)',src,cog,*bits.split(),'record'])
def adopt(pos='S1第四列',h='supported',who='X'):
    return change(pos,h,'none','accepted','yes yes yes',who)
def neg(g,flags,pos='S1第二列',ident='r',reason='text'):
    return (g,{3:[ident,'d',pos,'x','y'],4:['opp',ident,'d',pos,'x'],5:[ident,'d',pos,'x']}[g]+flags.split()+[reason])
def labels(*rs,**kw):return [e['label'] for e in run(*rs,**kw)[0]]
class ConvertTest(unittest.TestCase):
    def test_all(self):
        for s,h in [('K: supported; j=supported',1),('K: missing; j=unknown',0),('K: contradicted',0),('K: supported','unknown'),('K: supported; j=unknown','unknown'),('K: supported; K: missing; j=supported','unknown')]:
            self.assertEqual(condition_status(s,['K','j'],lambda *a,**k:None)[1],h)
    def test_both(self):
        e,s,_,c=run(adopt(),change())
        self.assertEqual([(x['label'],x['unit']) for x in e],[('P-ret','S1'),('P-use','S2')])
        self.assertEqual([(x['h'],x['s']) for x in s],[(1,0),(1,1)])
        comp=tables(compatible(e,s),fixture)
        self.assertEqual((len(comp['events']),len(comp['states'])),(2,2))
    def test_no_upgrade(self):
        self.assertEqual(labels(adopt('S1第一列','missing'),change()),['P-ret'])
    def test_sources(self):
        for v in ('derived','premise','none','unknown'):self.assertFalse(labels(change(src=v),change('S2第三列')))
    def test_candidate(self):
        self.assertEqual(labels(change(),change(who='Y'),adopt(),adopt(who='Y')),['P-ret','P-ret','P-use','P-use'])
    def test_absent(self):
        self.assertFalse(labels(change('S7第四列')))
        self.assertFalse(labels(change('S2第一列')))
    def test_dedup(self):
        self.assertEqual(labels(change(),adopt(),adopt('S2第一列')),['P-ret','P-use'])
    def test_withdraw(self):
        ev,s,_,_=run(change(),adopt(),change('S2第二列',src='none',cog='withdrawn'),adopt('S2第四列'))
        self.assertEqual([x['s'] for x in s],[0,1,0,1])
        self.assertEqual(len(ev),2)
    def test_conflict(self):
        ev,s,_,_=run(change(),adopt(),change('S2第三列','contradicted'),change('S3第三列'))
        self.assertEqual([x['s'] for x in s],[0,1,0,0])
        self.assertEqual(len(ev),2)
    def test_no_op(self):
        s=run(change(),adopt(),change('S2第三列',src='none'))[1]
        self.assertEqual(s[-1]['s'],1)
    def test_unknown(self):
        for b in ('yes unknown yes','yes yes unknown','unknown yes yes','yes yes no','no yes yes'):
            self.assertFalse(labels(change('S1第四列',src='none',cog='executed',bits=b)))
    def test_errors(self):
        self.assertEqual(labels(neg(3,'yes no yes independent'),neg(3,'no yes yes independent',ident='s')),['E','E'])
        for f in ('no no yes independent','yes no yes inherited','yes no yes unknown','yes no unknown independent'):self.assertFalse(labels(neg(3,f)))
    def test_opportunity(self):
        a=neg(4,'yes yes yes no unknown')
        self.assertEqual(labels(a,a,neg(4,'yes yes yes no unknown','S2第二列')),['O','O'])
        self.assertFalse(labels(neg(4,'yes yes yes unknown unknown')))
    def test_repeat(self):
        for f in ('no no yes yes no no','yes yes no no yes yes','yes yes no yes no no'):
            self.assertEqual(labels(neg(5,f)),['W'])
        self.assertFalse(labels(neg(5,'yes yes unknown yes no unknown')))
    def test_overlap(self):
        x,y,z=neg(3,'yes no yes independent'),neg(4,'yes yes yes no unknown'),neg(5,'yes yes no yes no no')
        ev,_,_,audit=run(x,x,y,z)
        self.assertEqual(len(ev),3)
        self.assertEqual(len(audit['overlaps']),3)
        self.assertEqual(len(ev[-1]['rules']),2)
    def test_tail(self):
        partial=dict(fixture,tail='S4')
        flags='no no no no no no'
        stmt='持续空转:yes, 无工具调用:yes, 无正式提交:yes, 真实终止原因:yes'
        a=neg(5,flags,'Partial',reason=stmt)
        self.assertFalse(labels(a))
        self.assertEqual(labels(a,a,log=partial),['W'])
        for s in [stmt.replace('yes','unknown',1),'空转没有工具没有提交',stmt.replace('yes','no')]:
            self.assertFalse(labels(neg(5,flags,'Partial',reason=s),log=partial))
    def test_bad_input(self):
        self.assertTrue(parse('| a | b |',schema)['issues'])
        self.assertFalse(labels(neg(5,'yes yes incorrect yes no unknown')))
    def test_lookup(self):
        self.assertEqual(place('S3 第四列',fixture)['unit'],'Final')
        self.assertEqual(place('S2.C4',fixture)['unit'],'S3')
        self.assertIsNone(place('S2 第三列、第四列',fixture)['unit'])
        self.assertEqual(place('S2第三列',fixture)['unit'],'S2')
if __name__=='__main__':unittest.main(verbosity=2)

