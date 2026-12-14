from build import *
from datetime import datetime, timezone
from resume_check import k04
def old_metrics():
    assert all(sha(P(n).read_bytes())==h for n,h in read('RESUME/FROZEN.json').items())
    control=P('SLURM-214928.714.log').read_text()
    start=float(re.search(r'^START S2 mtp (\S+)',control,re.M)[1])
    stop=read('TIMEOUT.json')
    assert stop['group']=='S2' and abs(stop['t']-start-1500)<1
    pre=read('METRICS/S2/PRE.json')
    current=read('METRICS/S1/TELEMETRY.json')
    before=current['before']
    after=current['after']
    rows=[]
    for i in range(2):
        src=P(f'runtime/replica-{i}/server.log')
        samples=[];a=d=0;warn=0
        for line in src.read_text(errors='ignore').splitlines():
            t=re.search(r'(\d\d-\d\d \d\d:\d\d:\d\d)',line)
            if not t:continue
            stamp=datetime.strptime('2026-'+t[1],'%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc).timestamp()
            if stamp>stop['t']: continue
            m=re.search(r'Accepted: (\d+) tokens, Drafted: (\d+) tokens',line)
            if m:a+=int(m[1]);d+=int(m[2])
            if stamp<start:continue
            r=re.search(r'Avg generation throughput: ([\d.]+) tokens/s, Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%',line)
            if r:samples.append(dict(utc=t[1],generation_tps=float(r[1]),running=int(r[2]),waiting=int(r[3]),kv_percent=float(r[4])))
            if 'preempt' in line.lower():warn+=1
        a-=int(after[i]['spec_decode_num_accepted_tokens_total']-before[i]['spec_decode_num_accepted_tokens_total'])
        d-=int(after[i]['spec_decode_num_draft_tokens_total']-before[i]['spec_decode_num_draft_tokens_total'])
        assert 0<a<=d and samples
        rows.append(dict(replica=i,accepted_partial=a,draft_partial=d,log_peak_kv_pct=max(s['kv_percent'] for s in samples),peak_running=max(s['running'] for s in samples),log_lines_mentioning_preemption=warn,samples=samples))
    assert {z.split()[2] for z in control.splitlines() if z.startswith('saved S2 ')}==set(logs)-{k04}
    a=sum(x['accepted_partial'] for x in rows);d=sum(x['draft_partial'] for x in rows)
    info=dict(original_step='214928.714',reason='中断：超过 25 分钟（旧规则）',timeout=stop,group_start=start,active_s=stop['t']-start,group='S2',key=k04,request=pre[k04],raw_response=None,generated_tokens=None,reasoning_tokens=None,content_tokens=None,end_marker=None,returned=19,partial_log_acceptance=a/d,replicas=rows,source='S2 only. Last completed log interval before interruption, accepted and drafted total counters minus S1 deltas. No original final metrics scrape. Non-streaming request, missing body and usage unknown.')
    dump(P('METRICS/S2/INTERRUPTED.json'),info)
    print('log estimates',a,d,a/d,[s['log_peak_kv_pct'] for s in rows], [s['peak_running'] for s in rows])
    return info
if __name__=='__main__':old_metrics()
