import unittest
from split import convert,render,HEADER
class Split(unittest.TestCase):
    def call(self,*rows):
        idx={'steps':2,'tail':None,'rows':{'S1':dict(c1='S1',c2='S1',c3='S1',c4='S2'),'S2':dict(c1='S2',c2='S2',c3='S2',c4=None)}}
        text,m,a=convert(render(HEADER)+'\n'+'\n'.join(rows),idx)
        self.log=a
        self.codes=set(a['counts'])
        return m['events'],m['states']
    def r(self,k='P-ret',w='S1 第三列',h='1',s='0',b='变化'):
        return render([k,'X','候选',w,h,s,b,'S1','原句'])
    def test_projection(self):
        e,s=self.call(self.r(),self.r('P-use','S1 第四列','1','1'),self.r('STATE','S2 第一列','未知','0'),*[self.r(k,h='-',s='-') for k in 'EOW'])
        self.assertEqual([i['cells'][0] for i in e],['P-ret','P-use','E','O','W'])
        self.assertEqual([i['source_line'] for i in s],[2,3,4])
        self.assertEqual(s[1]['location']['unit'],'S2')
        self.assertEqual(e[1]['cells'][5],'S1')
    def test_unknown_state(self):
        e,s=self.call(self.r('STATE',h='未知',s='未知'))
        self.assertEqual((len(e),len(s),self.codes),(0,1,set()))
    def test_bad_state_preserved(self):
        e,s=self.call(self.r(h='2'),self.r('STATE',h='0',s='1'),self.r('W'))
        self.assertTrue({'invalid_state','inconsistent_state','invalid_nonstate_fields'}<=self.codes)
        self.assertEqual(s[0]['cells'][3],'2')
    def test_conflict(self):
        e,s=self.call(self.r(w='S1 第三列/第四列'),self.r(w='S2 第四列'),self.r(w='Final'),self.r(w='S5 第一列'))
        self.assertTrue({'multiple_units','no_following_generation','terminal_not_present','no_such_stage'}<=self.codes)
        self.assertTrue(all(x['location']['unit'] is None for x in e+s))
    def test_duplicate(self):
        e,s=self.call(self.r(),self.r())
        self.assertEqual((len(e),len(s)),(2,2))
        self.assertIn('duplicate_record',self.codes)
    def test_missing(self):
        e,s=self.call('|a|b|',self.r('bad'),self.r(b=''),'plain')
        self.assertTrue({'missing_fields','outside_table','invalid_type','blank_fields'}<=self.codes)
        self.assertEqual(self.log['rows'][1]['raw'],'|a|b|')
    def test_escape(self):
        e,s=self.call(self.r(b=r'x\|y'))
        self.assertEqual(e[0]['cells'][3],r'x\|y')
        self.assertFalse(self.codes)
if __name__=='__main__':unittest.main(verbosity=2)

