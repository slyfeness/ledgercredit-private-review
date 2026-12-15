"""Isolated, synthetic checks for error/omission pricing and missing bindings."""
import copy,unittest
from test_smoke import Contracts as _Contracts
from smoke_bridge import adapt
from ledger_grpo.framework import core
fixture=_Contracts().fixture
del _Contracts

class Bindings(unittest.TestCase):
    def fixture(self):
        t,o,p=fixture()
        for line,kind in [(7,'E'),(8,'O')]:
            row=copy.deepcopy(o['events'][-1])
            row['original_cells'][0]=kind
            row['original_line']=line
            o['events'].append(row)
            extra=dict(independent=True,damage=.25) if kind=='E' else dict(opportunity_id='x',available_stage=1,later_adopted=False,budget=.5)
            p['binding'][str(line)]=dict(behavior_id='synthetic-'+kind,quote=dict(stage_id=1,field='generation',text='seek'),**extra)
        return t,o,p
    def test_unpriced(self):
        t,o,p=self.fixture()
        with self.assertRaisesRegex(ValueError,'missing D_e'):
            core.settle(t,adapt(t,o,p),core.Config())
        for line,field in [('7','damage'),('8','opportunity_id'),('8','later_adopted')]:
            incomplete=copy.deepcopy(p)
            del incomplete['binding'][line][field]
            with self.assertRaises(ValueError):
                adapt(t,o,incomplete)
    def test_explicit(self):
        t,o,p=self.fixture()
        cfg=core.Config(error_strategy='explicit_verified',omission_strategy='explicit_verified',waste_strategy='fixed_stage')
        s=core.settle(t,adapt(t,o,p),cfg)['stages'][0]
        self.assertEqual((s['E'],s['O']),(.25,.25))
        p['binding']['8']['behavior_id']=p['binding']['7']['behavior_id']
        s=core.settle(t,adapt(t,o,p),cfg)['stages'][0]
        self.assertEqual((s['E'],s['O']),(.25,0.))
