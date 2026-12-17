"""Paired first-attempt CW D measurements and official retry outcome for the original."""
from cw_replay9 import *
import numpy as np
from jstats import tail,dist,repeated
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def compare(label,i):
    base=root/label/'CW-GRPO-9B/attempt-1'
    events={(x['reward_batch_row'],x['round_index']):x for x in map(json.loads,(base/'judge-events.jsonl').open()) if x['step']==i}
    t1=raw/f't1-{label}-{i}.jsonl'
    if not t1.exists():return None
    replay=[json.loads(x) for x in t1.open() if x.endswith('}\n')]
    if len(replay)<len(events):return None
    assert len({(x['reward_batch_row'],x['round_index']) for x in replay})==len(events)==len(replay)
    vals={'T0':[],'T1':[]};joint=[];decisions=[];special=None
    missing=[]
    for x in replay:
        k=(x['reward_batch_row'],x['round_index'])
        e=events[k]
        assert x['trace_sha256']==e['trace_sha256']
        pair=[]
        for side,it in zip(vals,[e['attempts'][0],x]):
            q=it.get('response',{}).get('choices')
            r=dict(sec=it['seconds'],start=it['start'],status='transport',tokens=None)
            score=None
            if q:
                c=q[0];ids=c['token_ids']
                body,info=from_choice(c,parse)
                score=parse(body) if body else None
                r.update(status=info['status'],end=tok.token_to_id('</think>') in ids,tokens=len(ids),
                        rep4=tail(ids),rep128=repeated(ids)['128'],finish=c['finish_reason'])
                if side=='T0':assert info['status']==it['D']['status']
            vals[side].append(r);pair.append(score)
        if vals['T1'][-1].get('end') is False:missing.append(dict(row=k[0],round=k[1],**vals['T1'][-1]))
        if all(pair):joint.append(pair)
        if pair[1] and e['final_parsed']:decisions.append([e['final_parsed'],pair[1]])
        if vals['T0'][-1]['tokens']==21913:special={q:v[-1] for q,v in vals.items()}
    def statsTail(s):
        finish=sorted(x['start']+x['sec'] for x in s)
        longest=max(s,key=lambda x:x["sec"])
        release=finish[-1]-min(x['start'] for x in s)
        return dict(p95_to_end=finish[-1]-float(np.percentile(finish,95)),last_gap=finish[-1]-finish[-2],
                 latest_arrival=max(x['start'] for x in s)-min(x['start'] for x in s),
                 longest_tokens=longest['tokens'],longest_finish_gap=finish[-1]-longest['start']-longest['sec'],
                 total_generated=sum(x['tokens'] or 0 for x in s))
    def outcome(a):
        return dict(n=len(a),**{k:sum(x[k]==y[k] for x,y in a) for k in ('retrieval_reward','thinking_reward')})
    out=dict(n=len(events),t1_missing=missing,paired=outcome(joint),vs_original_final=outcome(decisions),sha256=sha(t1),special=special)
    for side,s in vals.items():
        counts=Counter(x['status'] for x in s)
        durations=[x['sec'] for x in s]
        out[side]=dict(tail=statsTail(s),status=counts,parsed=counts['ok'],length=dist([x['tokens'] for x in s if x['tokens'] is not None]),
                     no_end=sum(x.get('end') is False for x in s),dup128=sum(bool(x.get('rep128')) for x in s),
                     longest=max(durations),wall=max(x['start']+x['sec'] for x in s)-min(x['start'] for x in s))
    return out
o={}
for label in ('cw9four','cycle-cw9'):
    for i in [1,2]:
        r=compare(label,i)
        if r:
            o[f'{label}-{i}']=r
            print(label,i,r['paired'],r['T1'])
(p/'REPLAY_TEMP.json').write_text(json.dumps(o,indent=1)+'\n')
