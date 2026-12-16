import torch
from types import SimpleNamespace as Obj
from gate import diagnostics
ids=torch.tensor([[10,11,12,13,14,15],[20,21,22,23,24,25]])
m=torch.tensor([[1,1,0,0,1,1],[1,0,0,1,1,1]])
old=torch.tensor([[-1.,-2.,-99.,-90.,-3.,-4.],[-1.,-91.,-95.,-5.,-6.,-7.]])
audit=[{'request_id':'a','rounds':[{'offset':0,'sampled':2},{'offset':4,'sampled':2}],'tool_segments':[{'end':3}],'unknown':1,'named':2},
       {'request_id':'b','rounds':[{'offset':0,'sampled':1},{'offset':3,'sampled':3}],'tool_segments':[{'end':3}],'unknown':0,'named':1}]
b=Obj(batch=dict(response_mask=m,old_log_probs=old,responses=ids,sampled_inference_log_probs=torch.zeros_like(old)))
t=Obj(decode=lambda a,**kw:str(a[0]))
r=diagnostics(b,audit,t)
assert r['generated']==8 and r['max']==7 and r['mean']==29/8 and len(r['top20'])==8
assert r['top20'][0]['round']==2 and r['top20'][0]['pos']==3 and r['top20'][0]['distance']==3
assert r['top20'][3]['distance']==3 and r['top20'][-1]['distance'] is None
assert not r['accepted'] and r['unknown']==1 and r['named']==3
b.batch['old_log_probs']*=.001
assert diagnostics(b,audit,t)['accepted']
print('GATE_FIXTURE_OK')
