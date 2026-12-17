"""Compare full-step measurements for four-rank runs including service waits."""
import os,json,sys,datetime as dt
from pathlib import Path
from collections import Counter,defaultdict
from d_analysis import summary
y=Path(os.environ["OUT"])
exec((y/'stats9.py').read_text().split("allstats={}")[0])
trial,method,size=sys.argv[1:]
parent=d/trial/(method+'-'+size)
case=sorted(parent.glob('attempt-*'))[-1]
root=y/('four' if trial=='cw9four' else trial+'-'+size)
cfg=read(case/'LAUNCH.json')['overrides']
assert int(cfg['trainer.n_gpus_per_node'])==4
obj=stats(case,method)
obj.update(label=trial,size=size)
if method=='CW-GRPO':
    obj['parse']=summary(case/'judge-events.jsonl')
    events=lines(case/'judge-events.jsonl')
    for z in obj['steps']:
        a=[a for x in events if x['step']==z['measured']['step'] for a in x['attempts']]
        j=max(a,key=lambda x:x['seconds'])
        z['cw']['longest']={**j['D'],'seconds':j['seconds'],'completion_tokens':j['response']['usage']['completion_tokens'],'finish':j['response']['choices'][0]['finish_reason']}
if method in ('CW-GRPO','EG-GRPO'):
    obj['switch']=lines(case/'judge-switch.jsonl')
    obj['lifecycle']=lines(case/'cycle.jsonl')
    for i,z in enumerate(obj['steps'],1):
        z.pop('proc_mib',None)
        if trial=='cw9four':
            z['release']=read(case/f'turn-{i}-released')
        m=z['measured']
        launch,close=[x['seconds'] for x in obj['switch'] if x['step']==i]
        tr=z['transfer']
        z['worker_max']={a:max(x['to_cpu_wall_s'] for x in tr if a==x['phase']) for a in set(x['phase'] for x in tr)}
        t=m['timings']
        z['controller_wait_s']=launch+close
        z['wall_minus_switch_s']=t['step']-launch-close
        if method=='CW-GRPO':
            z['reward_minus_launch_s']=t['reward']-launch
            assert len(z['cw']['adv_phases'])==1
        else:z['reward_minus_launch_s']=z['eg']['seconds']
        print(i,'step,wait,judge,old,update,adv',*[round(v,3) for v in (t['step'],launch+close,z['reward_minus_launch_s'],t['old_log_prob'],t['update_actor'],t['adv'])])
        print('B',z['check_b']['max_adv'],z['check_b']['max_return'],'peak',z['peak_mib'])
save(root/'RUNTIME.json',obj)
