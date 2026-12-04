"""Contract tests for the binary-needs framework; all examples are synthetic."""
import copy
import importlib.util
import math
import unittest
from pathlib import Path


class FrameworkContract(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.find_spec('ledger_grpo.framework')
        self.assertIsNotNone(spec, 'M1–M7 framework package must exist')
        try:
            from ledger_grpo.framework import core
        except ImportError:
            self.fail('M4–M7 core is not implemented yet')
        self.c = core

    def trace(self, final=True):
        return self.c.build_trace('q', 't', [
            dict(prompt_ids=[1], completion_ids=[2, 3], vllm_logprobs=[-1., -2.],
                 text='search item', calls=[dict(id='a', name='search', arguments={'query':'item'},
                 returned='item is blue', return_ids=[4, 5], delivered=True, doc_ids=['d'])]),
            dict(prompt_ids=[1,2,3,4,5], completion_ids=[6], vllm_logprobs=[-1.],
                 text='item is blue', calls=[], answer='item' if final else None)
        ], outcome={'correct':final,'submitted':final,'status':'valid'}, policy_id='p')

    def config(self):
        return self.c.Config.demo()

    def event(self, kind='P', phase='ret', stage=1, **kw):
        return dict(id=kw.pop('id',kind+phase+str(stage)), behavior_id=kw.pop('behavior_id',kind+phase+str(stage)),
                    kind=kind, phase=phase, status='founded', stage_id=stage, need_id='c1', candidate_id='x',
                    fact_ids=['f'], **kw)

    def semantic(self, events=None, states=None):
        return dict(source='mock', needs=[dict(id='c1',text='color',question_quote='color')],
                    events=events or [], states=states or [])

    def test_stage_native_coordinates_and_observations(self):
        t=self.trace(); self.assertEqual([s['type'] for s in t['stages']], ['stage','final'])
        self.assertEqual(t['layout']['response_mask'],[1,1,0,0,1])
        self.assertEqual([(s['start'],s['end']) for s in t['stages']],[(0,2),(4,5)])
        self.assertEqual(self.c.token_advantages(t,[.4,.2]),[.4,.4,0,0,.2])

    def test_no_phantom_final_after_tool_return(self):
        t=self.trace(); r=t['rounds'][:1]
        t=self.c.build_trace('q','x',r,outcome={'correct':False,'submitted':False,'status':'valid'},policy_id='p')
        self.assertEqual(len(t['stages']),1);self.assertEqual(t['stages'][0]['type'],'stage')

    def test_unfinished_generation_retained(self):
        self.assertEqual(self.trace(False)['stages'][-1]['type'],'unfinished')

    def test_parallel_calls_one_stage(self):
        t=self.trace(); r=t['rounds']; r[0]['calls'].append(dict(r[0]['calls'][0],id='b'))
        t=self.c.build_trace('q','t',r,outcome=t['outcome'],policy_id='p')
        self.assertEqual(len(t['stages']),2);self.assertTrue(t['stages'][0]['parallel'])

    def test_reject_missing_logprobs(self):
        t=self.trace();r=t['rounds'];r[0]['vllm_logprobs']=[]
        with self.assertRaises(ValueError): self.c.build_trace('q','t',r,outcome=t['outcome'],policy_id='p')

    def test_binary_progress_shared_candidate_budget(self):
        ev=[self.event(),self.event(phase='use',stage=2),self.event(id='again',candidate_id_override='y')]
        result=self.c.settle(self.trace(),self.semantic(ev),self.config())
        self.assertEqual([s['P'] for s in result['stages']],[.5,.5])
        self.assertAlmostEqual(result['total_P'],1)

    def test_revocation_does_not_reset_paid(self):
        st=[dict(stage_id=1,candidate_id='x',need_id='c1',h=True,s=True),
            dict(stage_id=2,candidate_id='x',need_id='c1',h=False,s=False)]
        r=self.c.settle(self.trace(),self.semantic([self.event(phase='use',stage=1),self.event(phase='use',stage=2)],st),self.config())
        self.assertEqual(r['progress'],[1,0]);self.assertEqual(r['total_P'],.5)

    def test_candidates_do_not_merge(self):
        s=self.semantic(states=[dict(stage_id=1,candidate_id='x',need_id='c1',h=True,s=True),
                                dict(stage_id=1,candidate_id='y',need_id='c2',h=True,s=True)])
        s['needs'].append(dict(id='c2',text='size',question_quote='size'))
        self.assertEqual(self.c.settle(self.trace(),s,self.config())['progress'],[.5,.5])

    def test_unknown_is_not_zero_verification(self):
        s=self.semantic([dict(self.event(),status='unknown')])
        r=self.c.settle(self.trace(),s,self.config());self.assertEqual(r['total_P'],0)
        self.assertEqual(r['audit'][0]['reason'],'unknown')

    def test_duplicate_behavior_not_double_error(self):
        ev=[self.event('E',id='e1',behavior_id='same',damage=.2),self.event('O',id='e2',behavior_id='same',budget=.3,opportunity_id='o',available_stage=1)]
        r=self.c.settle(self.trace(),self.semantic(ev),self.config())
        self.assertEqual(sum(s['E']+s['O'] for s in r['stages']),.2)

    def test_omission_decay_and_late_adoption_protection(self):
        e=[self.event('O',stage=1,budget=.125,opportunity_id='o',available_stage=1),self.event('O',stage=2,budget=.125,opportunity_id='o',available_stage=1)]
        r=self.c.settle(self.trace(),self.semantic(e),self.config())
        self.assertEqual([s['O'] for s in r['stages']],[.0625,.03125])
        for x in e:x['later_adopted']=True
        self.assertEqual(sum(s['O'] for s in self.c.settle(self.trace(),self.semantic(e),self.config())['stages']),0)

    def test_inherited_errors_and_protected_waste_not_paid(self):
        e=[self.event('E',inherited_from='old',damage=.1),self.event('W',protected=True,unnecessary=True)]
        r=self.c.settle(self.trace(),self.semantic(e),self.config())
        self.assertEqual(sum(s['r'] for s in r['stages']),0)

    def test_e_o_missing_strategy_refused(self):
        cfg=self.c.Config()
        with self.assertRaises(ValueError):self.c.settle(self.trace(),self.semantic([self.event('E')]),cfg)

    def test_progress_area_fixed_horizon(self):
        self.assertAlmostEqual(self.c.progress_area([0,0,0,1],20),.85)
        self.assertAlmostEqual(self.c.progress_area([0]*7+[1],20),.65)
        self.assertEqual(self.c.progress_area([1,0],20),.05)

    def test_loo_zero_sum_and_exact(self):
        u=[1.0,0,0,0,0,0,0,0];a=self.c.leave_one_out(u)
        self.assertEqual(a[0],1);self.assertAlmostEqual(a[1],-1/7);self.assertAlmostEqual(sum(a),0)

    def test_utility_retains_success_and_submission_separately(self):
        cfg=self.config()
        self.assertAlmostEqual(self.c.utility(True,True,1,.5,cfg)['U'],1.1)
        self.assertAlmostEqual(self.c.utility(False,False,1,0,cfg)['U'],.1)

    def weights(self, fail=False):
        if fail:return [dict(P=.5,E=0,O=0,W=0,pi=.5,r=0)]*2+[dict(P=0,E=0,O=.03125,W=0,pi=0,r=.03125),dict(P=0,E=0,O=0,W=.05,pi=0,r=.005),dict(P=0,E=0,O=0,W=0,pi=0,r=0)]
        return [dict(P=p,E=0,O=0,W=w,pi=p,r=w) for p,w in [(1,0),(0,.1),(0,.1),(1,0),(0,0)]]

    def credit(self, fail=False, counts=None):
        stages=[dict(id=i+1,type='final' if i==4 else 'stage',n_gen=n) for i,n in enumerate(counts or [100]*5)]
        return self.c.allocate(stages,self.weights(fail),-.2 if fail else .2,not fail,self.config())

    def test_success_example_and_final(self):
        self.assertEqual(self.credit()['advantages'],[.4,0,0,.4,.2])

    def test_failure_example_cap_redistribution(self):
        out=self.credit(True);self.assertAlmostEqual(out['advantages'][2],-.6)
        self.assertAlmostEqual(out['advantages'][3],-.2);self.assertAlmostEqual(out['discarded'],0)

    def test_capacity_shortfall_recorded(self):
        r=self.credit(counts=[1,100,100,1,10]);self.assertGreater(r['discarded'],0)
        self.assertTrue(all(abs(a)<=.6+1e-10 for a in r['advantages']))

    def test_mixed_and_p_plus_w_roles(self):
        self.assertEqual(self.c.role(dict(P=1,E=.1,O=0,W=0)),'mixed')
        self.assertEqual(self.c.role(dict(P=1,E=0,O=0,W=1)),'contribution')

    def test_unconfigured_mismatch_rejected_demo_fallback_explicit(self):
        s=[dict(id=1,type='stage',n_gen=1)]
        with self.assertRaises(ValueError):self.c.allocate(s,self.weights()[:1],-.1,True,self.c.Config())
        self.assertEqual(self.c.allocate(s,self.weights()[:1],-.1,True,self.config())['route'],'explicit_demo_identity')

    def test_zero_advantage_stays_zero(self):
        r=self.c.allocate([dict(id=1,type='stage',n_gen=1)],self.weights()[:1],0,True,self.config())
        self.assertEqual(r['advantages'],[0])

    def test_masked_ppo_uses_sampled_not_current_old(self):
        import torch
        from ledger_grpo.framework.training import ppo_loss
        current=torch.tensor([math.log(1.5),math.log(.5),100.],requires_grad=True)
        old=torch.zeros(3);adv=torch.tensor([1.,-1.,2.],requires_grad=True)
        r=ppo_loss(current,old,adv,torch.tensor([True,True,False]),global_token_count=2,world_size=1,loss_denominator=2)
        self.assertAlmostEqual(r['loss'].item(),-.2,places=6);r['loss'].backward()
        self.assertEqual(current.grad[2],0);self.assertIsNone(adv.grad)

    def test_provider_replay_exact_request_binding(self):
        from ledger_grpo.framework.semantic import RecordedProvider, request_key
        req={'question':'color'};key=request_key('needs',req)
        p=RecordedProvider({key:{'needs':[]}},source='replay')
        self.assertEqual(p.call('needs',req),{'needs':[]})
        with self.assertRaises(KeyError):p.call('needs',{'question':'other'})

    def test_quoted_future_evidence_rejected(self):
        from ledger_grpo.framework.semantic import verify_quote
        with self.assertRaises(ValueError):verify_quote(self.trace(),dict(stage_id=2,field='generation',text='item is blue'),visible_through=1)

    def test_train_split_and_overlap_guard(self):
        from ledger_grpo.framework.rollout import validate_task
        q=dict(query_id='q',dataset='synthetic',split='train',question='color',split_proof='synthetic')
        validate_task(q,{'q'},set())
        with self.assertRaises(ValueError):validate_task(dict(q,split='test'),{'q'},set())
        with self.assertRaises(ValueError):validate_task(q,{'q'},{'q'})

    def test_unknown_state_blocks_reward(self):
        s=self.semantic(states=[dict(stage_id=1,candidate_id='x',need_id='c1',h=None,s=None)])
        with self.assertRaises(ValueError):self.c.settle(self.trace(),s,self.config())

    def test_same_omission_opportunity_only_once_per_generation(self):
        e=[self.event('O',id='a',behavior_id='a',budget=.125,opportunity_id='o',available_stage=1),
           self.event('O',id='b',behavior_id='b',budget=.125,opportunity_id='o',available_stage=1)]
        r=self.c.settle(self.trace(),self.semantic(e),self.config())
        self.assertEqual(sum(s['O'] for s in r['stages']),.0625)

    def test_scoped_waste_counts_parallel_resources_once(self):
        cfg=self.c.Config(mode='demo',waste_strategy='scoped_tokens',resource_denominator=10.)
        e=[self.event('W',id=str(i),behavior_id=str(i),unnecessary=True,call_ids=['a'],gen_spans=[[0,1]]) for i in range(2)]
        r=self.c.settle(self.trace(),self.semantic(e),cfg)
        self.assertAlmostEqual(r['W'],.015)

    def test_phantom_retrieval_in_final_rejected(self):
        with self.assertRaises(ValueError):self.c.settle(self.trace(),self.semantic([self.event(stage=2)]),self.config())

    def test_excluded_candidate_no_longer_provides_coverage(self):
        s=self.semantic([self.event(phase='use',stage=1)],states=[dict(stage_id=2,candidate_id='x',excluded=True)])
        r=self.c.settle(self.trace(),s,self.config());self.assertEqual(r['progress'],[1,0]);self.assertEqual(r['total_P'],.5)

    def test_dynamic_need_cannot_mint_progress(self):
        with self.assertRaises(ValueError):self.c.settle(self.trace(),self.semantic([dict(self.event(),need_id='new')]),self.config())

    def test_group_rejects_unknown_correctness(self):
        cfg=self.config();traces=[dict(self.trace(),id=str(i)) for i in range(8)]
        traces[0]['outcome']=dict(correct=None,submitted=True,status='unknown')
        with self.assertRaises(ValueError):self.c.score_group(traces,[self.semantic() for _ in traces],cfg)

    def test_no_receiver_production_rejected(self):
        with self.assertRaises(ValueError):self.c.allocate([dict(id=1,type='stage',n_gen=1)],self.weights()[:1],-.1,False,self.c.Config())

    def test_zero_token_stage_does_not_divide(self):
        r=self.c.allocate([dict(id=1,type='stage',n_gen=0)],self.weights()[:1],.1,True,self.config())
        self.assertTrue(math.isfinite(r['advantages'][0]));self.assertEqual(r['budget'],0)

    def test_real_update_and_checkpoint(self):
        import tempfile
        from ledger_grpo.framework.demo import run
        with tempfile.TemporaryDirectory() as directory:
            r=run(Path(directory)/'smoke')
        self.assertEqual(r['update']['optimizer_steps_this_batch'],1)
        self.assertTrue(r['update']['full_parameter_state_changed'])
        self.assertTrue(r['checkpoint_reload_equal']);self.assertEqual(r['tool_loss_tokens'],0)

    def test_reference_policy_is_not_old_policy(self):
        import torch
        from ledger_grpo.framework.training import ppo_loss
        c=torch.tensor([-.5],requires_grad=True);old=torch.tensor([-.5],requires_grad=True)
        ref=torch.tensor([-1.],requires_grad=True)
        r=ppo_loss(c,old,torch.tensor([1.]),torch.tensor([1]),global_token_count=1,world_size=1,reference_logprobs=ref,kl_coefficient=.1)
        r['loss'].backward();self.assertIsNone(old.grad);self.assertIsNone(ref.grad)
        self.assertEqual(r['ratio'].item(),1.);self.assertGreater(r['reference_kl'].item(),0.)

    def test_stale_model_snapshot_cannot_update(self):
        import tempfile
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        from ledger_grpo.framework.training import update
        torch.manual_seed(11);model=TinyPolicy();traces,semantics,pid=synthetic_group(model,self.config())
        scores=self.c.score_group(traces,semantics,self.config())
        with torch.no_grad():next(model.parameters()).add_(.01)
        optimizer=torch.optim.AdamW(model.parameters(),lr=1e-6)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):update(traces,scores,model,optimizer,self.config(),output=Path(d)/'update',policy_id=pid)

    def test_group_order_does_not_change_credit(self):
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        torch.manual_seed(12);traces,semantics,_=synthetic_group(TinyPolicy(),self.config())
        a=self.c.score_group(traces,semantics,self.config());b=self.c.score_group(traces[::-1],semantics[::-1],self.config())
        for x,y in zip(a['Ahat'],b['Ahat'][::-1]):self.assertAlmostEqual(x,y)

    def test_hf_adapter_matches_causal_action_logprobs(self):
        import torch
        from types import SimpleNamespace
        from ledger_grpo.framework.demo import TinyPolicy
        from ledger_grpo.framework.hf_backend import HFCausalAdapter
        class LocalHF(torch.nn.Module):
            def __init__(self):super().__init__();self.inner=TinyPolicy()
            def forward(self,input_ids,use_cache=False):return SimpleNamespace(logits=self.inner.logits(input_ids))
        hf=LocalHF().eval();ids=torch.tensor([[1,2,3,4]]);pos=torch.tensor([1,3])
        expected=hf.inner(ids,pos)[0];actual=HFCausalAdapter(hf)(ids,pos)[0]
        self.assertTrue(torch.allclose(expected,actual))

    def test_scores_cannot_be_swapped_between_trajectories(self):
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        from ledger_grpo.framework.training import native_records
        torch.manual_seed(13);traces,semantics,_=synthetic_group(TinyPolicy(),self.config())
        scores=self.c.score_group(traces,semantics,self.config())
        with self.assertRaises(ValueError):native_records(traces[::-1],scores,512)

    def test_batch_groups_compare_only_same_question(self):
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        torch.manual_seed(14);traces,semantics,_=synthetic_group(TinyPolicy(),self.config())
        other=copy.deepcopy(traces)
        for t in other:t['query_id']='q2';t['id']='other-'+t['id']
        second=copy.deepcopy(semantics)
        for s in second:s.update(query_id='q2',trajectory_id='other-'+s['trajectory_id'])
        result=self.c.score_batch(traces+other,semantics+second,self.config())
        self.assertEqual(len(result['M5']),16)
        self.assertAlmostEqual(sum(result['Ahat'][:8]),0)
        self.assertEqual(result['Ahat'][:8],result['Ahat'][8:])

    def test_equal_utility_group_exact_zero(self):
        self.assertEqual(self.c.leave_one_out([.1,.1,.1]),[0.,0.,0.])

    def test_zero_damage_error_still_makes_mixed_role(self):
        ev=[self.event(),self.event('E',damage=0)]
        r=self.c.settle(self.trace(),self.semantic(ev),self.config())
        self.assertEqual(self.c.role(r['stages'][0]),'mixed')

    def test_positive_sampled_logprob_rejected(self):
        t=self.trace();t['rounds'][0]['vllm_logprobs'][0]=.1
        with self.assertRaises(ValueError):self.c.build_trace('q','t',t['rounds'],outcome=t['outcome'],policy_id='p')

    def test_native_cached_coordinates_cannot_be_forged(self):
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        from ledger_grpo.framework.training import native_records
        torch.manual_seed(15);traces,semantics,_=synthetic_group(TinyPolicy(),self.config())
        scores=self.c.score_group(traces,semantics,self.config())
        traces[0]['layout']['spans'][0]['vllm_logprobs'][0]=-.01
        with self.assertRaises(ValueError):native_records(traces,scores,512)

    def test_semantics_bound_to_trajectory_not_list_position(self):
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        torch.manual_seed(16);traces,semantics,_=synthetic_group(TinyPolicy(),self.config())
        with self.assertRaises(ValueError):self.c.score_group(traces,semantics[::-1],self.config())

    def test_missing_stage_verification_does_not_mean_zero_progress(self):
        import torch
        from ledger_grpo.framework.demo import TinyPolicy,synthetic_group
        torch.manual_seed(17);traces,semantics,_=synthetic_group(TinyPolicy(),self.config())
        for s in semantics:s['source']='live';s.pop('stage_verification',None)
        with self.assertRaisesRegex(ValueError,'verification'):self.c.score_group(traces,semantics,self.c.Config())

    def test_question_evidence_can_support_confirmation_without_retrieval(self):
        from ledger_grpo.framework.semantic import validate_semantics
        t=self.trace();s=self.semantic([self.event(phase='use',stage=1)])
        s['facts']=[dict(id='f',need_id='c1',candidate_id='x',source='question',arrival_stage=0,
                        quote=dict(field='question',text='color'))]
        s['events'][0]['quote']=dict(stage_id=1,field='generation',text='search item')
        validate_semantics(t,s,'color')


if __name__=='__main__':unittest.main()
