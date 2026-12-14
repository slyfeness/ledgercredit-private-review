import unittest
from split import convert,render,HEADER
class Split(unittest.TestCase):
    def call(self,*rows):
        idx={'steps':2,'tail':None,'rows':{'S1':dict(c1='S1',c2='S1',c3='S1',c4='S2'),'S2':dict(c1='S2',c2='S2',c3='S2',c4=None)}}
        text,m,a=convert(render(HEADER)+'\n'+'\n'.join(rows),idx)
        self.log=a
        self.codes=set(a['counts'])
        return m['events'],m['states']
    def r(self,k='P-ret',w='S1 第三列',h='-',s='-',b='变化',obj='候选',need='X'):
        return render([k,need,obj,w,h,s,b,'S1','原句'])
    def test_projection(self):
        e,s=self.call(self.r(),self.r('P-use','S1 第四列'),self.r('STATE','S2 第一列','未知','0'),*[self.r(k,h='-',s='-') for k in 'EOW'])
        self.assertEqual([i['cells'][0] for i in e],['P-ret','P-use','E','O','W'])
        self.assertEqual([i['source_line'] for i in s],[2,3,4])
        self.assertEqual(s[1]['location']['unit'],'S2')
        self.assertEqual(e[1]['cells'][5],'S1')
    def test_unknown_state(self):
        e,s=self.call(self.r('STATE',h='未知',s='未知'))
        self.assertEqual((len(e),len(s),self.codes),(0,1,set()))
    def test_bad_state_preserved(self):
        e,s=self.call(self.r('STATE',h='2',s='0'),self.r('STATE',w='S1 第4列',h='0',s='1'),self.r('W',h='1'))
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
    def test_reversed_uses_chronology(self):
        e,s=self.call(self.r('P-use','S1 C4'),self.r())
        self.assertEqual([x['source_line'] for x in s],[3,2])
        self.assertEqual([x['cells'][3:5] for x in s],[['1','0'],['1','1']])
        self.assertIn('state_order_conflict',self.codes)
        self.assertEqual([x['source_line'] for x in e],[2,3])
    def test_distinct_phases_one_unit(self):
        e,s=self.call(self.r('STATE','S2 第3列','0','0'),self.r('P-use','S1 第4列'))
        self.assertEqual([x['location']['unit'] for x in s],['S2','S2'])
        self.assertEqual([x['time'] for x in self.log['history']],[[2,1],[2,3]])
        self.assertEqual([x['cells'][3:5] for x in s],[['1','1'],['0','0']])
        self.assertEqual(len(e),1)
    def test_keep_unknown(self):
        e,s=self.call(self.r('STATE','S1 第1列','未知','未知'),self.r())
        self.assertEqual(s[-1]['cells'][3:5],['1','未知'])
        self.assertEqual(self.log['history'][-1]['before'],{'h':'未知','s':'未知'})
    def test_exact_keys(self):
        e,s=self.call(self.r('P-use','S1 C1',obj='Vela'),self.r(obj='VELA'),self.r(obj='Vela',need='Y'))
        self.assertIn('candidate_identifier_variation',self.codes)
        self.assertEqual([x['cells'][3:5] for x in s],[['1','1'],['1','0'],['1','0']])
    def test_no_invented_events(self):
        e,s=self.call(self.r('STATE','S1 C3','1','1'),*[self.r(k,w='S1 C4') for k in 'EOW'])
        self.assertEqual([x['cells'][0] for x in e],list('EOW'))
        self.assertEqual(len(s),1)
        for x in self.log['history'][1:]:
            self.assertEqual(x['before'],x['after'])
            self.assertFalse(x['applied'])
    def test_no_backdating(self):
        e,s=self.call(self.r(),self.r('P-use','S1 C4'))
        self.assertEqual(s[0]['cells'][3:5],['1','0'])
        self.assertEqual(s[1]['cells'][3:5],['1','1'])
        self.assertFalse(self.codes)
    def test_repeated_credit_after_reset(self):
        e,s=self.call(self.r(),self.r('STATE','S1 C4','0','0'),self.r(w='S2 C3'))
        self.assertIn('duplicate_contribution',self.codes)
        self.assertEqual(len(e),2)
        self.assertEqual(len(s),3)
    def test_ambiguous_no_transition(self):
        e,s=self.call(self.r('P-use','S1 C3/C4'),self.r())
        self.assertEqual(s[0]['cells'][3:5],['1','0'])
        self.assertEqual(s[1]['cells'][3:5],['-','-'])
        self.assertIsNone(self.log['history'][-1]['after'])
    def test_conflicting_updates(self):
        e,s=self.call(self.r('STATE','S1 C4','1','1'),self.r('STATE','S2 C1','0','0'),self.r(w='S2 C3'))
        self.assertIn('conflicting_state_at_same_time',self.codes)
        self.assertEqual([x['applied'] for x in self.log['history']],[False,False,True])
        self.assertEqual(s[-1]['cells'][3:5],['1','0'])
    def test_invalid_state_no_update(self):
        e,s=self.call(self.r('STATE','S1 C1','0','1'),self.r())
        self.assertFalse(self.log['history'][0]['applied'])
        self.assertEqual(s[-1]['cells'][3:5],['1','0'])
    def test_marker_and_missing_key(self):
        e,s=self.call(self.r('P-ret',obj='-'),self.r('P-use','S1 C4','0','0'))
        self.assertIn('invalid_nonstate_fields',self.codes)
        self.assertIn('missing_state_key',self.codes)
        self.assertEqual(s[1]['cells'][3:5],['1','1'])
        self.assertEqual(e[1]['original_cells'][4:6],['0','0'])
if __name__=='__main__':unittest.main(verbosity=2)


