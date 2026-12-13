from prepare import *
import random
def sample(data):
    rows=[]
    for num in range(1,21):
        ps=1+(num%2)
        possible=[(key,y) for key,y in data.items() if key.startswith(f'new20c_{num:02d}/') and all(z['items'] for v,z in y['outputs'].items() if v.endswith(str(ps)))]
        if not possible:continue
        rng=random.Random(20261212+num)
        key,row=rng.choice(possible)
        for v,x in row['outputs'].items():
            if not v.endswith(str(ps)):continue
            pick=rng.randrange(len(x['items']))
            it=x['items'][pick]
            rows.append(dict(job_id=key,pass_id=ps,arm=v[:-1],index=pick+1,doc_id=it['doc_id'],item=it['information']))
    return rows
if __name__=='__main__':write(R/'SPOT_CHECKS.json',sample(read(R/'review.local.json')))
