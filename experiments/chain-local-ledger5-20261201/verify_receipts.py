"""Check protocol receipts only, without assessing chain contents."""
import hashlib,json
from pathlib import Path
from run_ledger5 import ROOT,RUNS,verify
from request_ledger5 import Job
from service_backend import read,write

def main():
    verify();count=attempts=0;salts=set();last_end=0;checks=[]
    for group,pas in RUNS:
        for kind in ('evid','stage','claim'):
            area=ROOT/'L5'/group/pas
            jobs={p.stem:p for p in (area/('J_'+kind.upper())).glob('*.json')}
            records={p.stem:p for p in (area/kind.upper()).glob('*.json')}
            assert jobs.keys()==records.keys()
            dispatch=read(area/f'DISPATCH_{kind}.json')['submissions']
            known=[r['input_tokens'] for r in dispatch if r['input_tokens'] is not None]
            assert known==sorted(known,reverse=True)
            assert all(r['replica']==i%2 for i,r in enumerate(dispatch))
            phase_start=[];phase_end=[]
            for name,path in jobs.items():
                msg=read(path)['messages'];r=read(records[name]);count+=1
                assert r['enable_thinking']==(group=='on')
                assert r['messages_sha256']==hashlib.sha256(json.dumps(msg,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
                if r['input_tokens'] is not None:assert r['max_tokens']==min(49152,98304-r['input_tokens']-512)
                j=Job(kind,group,pas,name,msg,r['input_tokens']);salt=j.payload(r['input_tokens'])['cache_salt'] if r['input_tokens'] else f'l5-20261201-{group}-{pas}-{kind}-{name}'
                assert salt not in salts;salts.add(salt)
                assert 1<=len(r['attempts'])<=4
                assert r['retries']==len(r['attempts'])-1
                for a in r['attempts']:
                    assert read(ROOT/'ATTEMPTS'/j.id/f"{a['attempt']}.json")==a
                    if group=='off':assert 'empty_reasoning' not in a['reasons']
                    attempts+=1
                phase_start.append(r['sent_at']);phase_end.append(r['completed_at'])
            if phase_start:
                assert min(phase_start)>=last_end
                last_end=max(phase_end)
            checks.append(dict(group=group,pass_id=pas,phase=kind,calls=len(jobs)))
    write(ROOT/'RECEIPT_VALIDATION.json',dict(calls=count,attempts=attempts,unique_cache_salts=len(salts),stage_order_verified=True,request_hashes_verified=True,caps_verified=True,attempt_checkpoints_verified=True,checks=checks))
    print('Protocol receipts verified:',count,'calls,',attempts,'attempts; no content assessment.')

if __name__=='__main__':main()
