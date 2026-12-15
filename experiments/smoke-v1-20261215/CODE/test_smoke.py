import os,sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['p'])/'dist/ledgercredit'))
from final_stage import extract
from split import HEADER,render
from ledger_grpo.framework import core
from smoke_bridge import adapt,sign_group,sign_allocate,project
from variants import empty_eg,deep_reward,cw_request
import torch

class Contracts(unittest.TestCase):
 def fixture(self,i=0):
    key='t'+str(i)
    rounds=[dict(prompt_ids=[1],completion_ids=[2],vllm_logprobs=[-.5],text='seek',answer=None,
                 calls=[dict(id='a',name='search',arguments={},return_ids=[3],returned='found',delivered=True)]),
            dict(prompt_ids=[1,2,3],completion_ids=[4],vllm_logprobs=[-.3],text='use',answer='reply',calls=[])]
    t=core.build_trace('q',key,rounds,outcome=dict(status='valid',submitted=True,correct=i%2==0),policy_id='v',question='where?')
    text='\n'.join(['## Stage 1',render(HEADER),render(['P-ret','C1','x','S1 第三列','-','-','a','b','c']),render(['P-use','C1','x','S1 第四列','-','-','a','b','c']),render(['STATE','C1','x','S1 第四列','1','1','a','b','c']),render(['W','C1','x','S1 第二列','-','-','a','b','c'])])
    log=dict(rows={'S1':dict(c1='S1',c2='S1',c3='S1',c4='Final')},steps=1,tail='Final')
    obj=extract(text,log)[2]
    obj.update(key=key,log_sha256='test-source',output_sha256='test-output')
    proof=dict(query_id='q',trajectory_id=key,log_sha256='test-source',output_sha256='test-output',
         source='replay',needs=[dict(id='C1',text='test',question_quote='where?')],stage_verification=[dict(stage_id=j,event_review='complete',state_review='complete') for j in [1,2]],
         facts=[dict(id='f',need_id='C1',candidate_id='x',arrival_stage=1,quote=dict(stage_id=1,field='return',call_id='a',text='found'))],
         binding={'3':dict(behavior_id='ret',fact_ids=['f']),'4':dict(behavior_id='use',fact_ids=['f'],quote=dict(stage_id=2,field='generation',text='use')),'6':dict(behavior_id='w',unnecessary=True,protected=False,quote=dict(stage_id=1,field='generation',text='seek'))})
    return t,obj,proof
 def test_real_parser(self):
    t,o,p=self.fixture()
    x=adapt(t,o,p)
    self.assertEqual([i['stage_id'] for i in x['events']],[1,2,1])
    self.assertEqual(len(x['states']),1)
    self.assertTrue(x['states'][0]['s'])
    self.assertEqual(core.settle(t,x,core.Config(waste_strategy='fixed_stage'))['total_P'],1.)
 def test_guard(self):
    t,o,p=self.fixture()
    for bad in ('facts','binding','stage_verification','needs','log_sha256'):
        obj=copy.deepcopy(p);del obj[bad]
        with self.assertRaises((ValueError,KeyError)):adapt(t,o,obj)
    p['binding']['4']['quote']['text']='invented'
    with self.assertRaises(ValueError):adapt(t,o,p)
    o['events'][0]['location']['unit']=None
    with self.assertRaises(ValueError):project(o,t)
 def test_sign(self):
    stages=[dict(id=i+1,n_gen=2,type='stage') for i in range(2)]
    rows=[dict(P=1,E=0,O=0,W=0,pi=1,r=0),dict(P=0,E=1,O=0,W=0,pi=0,r=1)]
    for a,correct,ex in [(1.,False,[2.,0.]),(-1.,True,[0.,-2.])]:
        with self.assertRaises(ValueError):core.allocate(stages,rows,a,correct,core.Config())
        y=sign_allocate(stages,rows,a,correct,core.Config())
        self.assertTrue(y['outcome_sign_conflict'])
        self.assertEqual(y['advantages'],ex)
        self.assertEqual(y['conservation_error'],0.)
 def test_score_native(self):
    batch=[self.fixture(i) for i in range(8)]
    with self.assertRaisesRegex(ValueError,'no-receiver'):
        sign_group([x[0] for x in batch],[adapt(*x) for x in batch],core.Config(waste_strategy='fixed_stage'))
    # Retain independent responsibility and contribution stages on a second synthetic path.
    for j,(t,o,p) in enumerate(batch):
        rounds=t['rounds']
        rd=copy.deepcopy(rounds[0])
        rd.update(text='retry',prompt_ids=[1,2,3],completion_ids=[5])
        rounds[-1]['prompt_ids']=[1,2,3,5,3]
        rounds.insert(1,rd)
        t=core.build_trace('q',t['id'],rounds,outcome=t['outcome'],policy_id='v',question='where?')
        p['stage_verification'].append(dict(stage_id=3,event_review='complete',state_review='complete'))
        p['binding']['4']['quote']['stage_id']=3
        p['binding']['6']['quote'].update(stage_id=2,text='retry')
        log=dict(rows={'S1':dict(c1='S1',c2='S1',c3='S1',c4='S2'),'S2':dict(c1='S2',c2='S2',c3='S2',c4='Final')},steps=2,tail='Final')
        text='\n'.join(['## Stage 1',render(HEADER),render(['P-ret','C1','x','S1 第三列','-','-','a','b','c']),render(['P-use','C1','x','S2 第四列','-','-','a','b','c']),render(['STATE','C1','x','S2 第四列','1','1','a','b','c']),render(['W','C1','x','S2 第二列','-','-','a','b','c'])])
        o.update(extract(text,log)[2])
        batch[j]=(t,o,p)
    y=sign_group([x[0] for x in batch],[adapt(*x) for x in batch],core.Config(waste_strategy='fixed_stage'))
    self.assertEqual(len(y['M6']),8)
    self.assertTrue(all(v[1]==0 for v in y['token_advantages']))
 def test_deep_on_cw(self):
    from variants import deep_on_cw
    from types import SimpleNamespace as NS
    b=NS(batch=dict(response_mask=torch.tensor([[1,0,1],[1,0,0]])),non_tensor_batch=dict(uid=['u','v']))
    x=[dict(row=i,uid=q,correct=i==0,format_ok=True,retrieval_count=2) for i,q in enumerate(['u','v'])]
    v,_=deep_on_cw(b,x)
    self.assertTrue(torch.allclose(v,torch.tensor([[0.,0.,.8],[.1,0.,0.]])))
    with self.assertRaises(ValueError):deep_on_cw(b,x[::-1])
 def test_variants(self):
    self.assertEqual([deep_reward(*x) for x in [(True,True,7),(False,True,2),(False,False,2),(True,True,2)]],[.5,.1,0,.8])
    obj=empty_eg()
    rr=[dict(qid='q',turns=2,K=0,first=[],outcome=i%2,malformed=False) for i in range(8)]
    x=obj.score(rr)
    self.assertTrue(all(a['r']==[0.,0.] and a['step']==[0.,0.] for a in x))
    self.assertEqual(cw_request('sys','trace','model')['chat_template_kwargs'],{'enable_thinking':False})

 def test_cw_format(self):
    from cw_hooks import local_judge,reply_score
    msgs=[dict(role='user',content='Question: Q?'),dict(role='assistant',content='act')]
    def local(x):
        self.assertFalse(x['chat_template_kwargs']['enable_thinking'])
        self.assertEqual(x['model'],'Qwen3.8-27B')
        self.assertIn('Question: Q?',x['messages'][1]['content'])
        return '```json\n{"retrieval_reward":1,"thinking_reward":0,"analysis":"a"}\n```'
    self.assertEqual(local_judge(msgs,transport=local)['retrieval_reward'],1)
    step=dict(role='assistant',tool_calls=[dict(function=dict(name='search'),id='s')],content='')
    answer=dict(role='assistant',content='<answer>yes</answer>')
    self.assertEqual(reply_score([msgs[0],step,dict(role='tool',content='R'),answer],['yes']),dict(correct=True,format_ok=True,retrieval_count=1))
