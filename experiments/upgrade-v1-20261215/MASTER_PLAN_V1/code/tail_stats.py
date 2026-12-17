"""Read-only structural diagnostics on the raw sampled token stream."""
def metrics(ids):
    t=list(ids[-200:])
    return {'tail_tokens':len(t),
            'closing_token_indices_0':[j for j,v in enumerate(ids) if v==248069],
            'im_end_token_indices_0':[j for j,v in enumerate(ids) if v==248046],
            'repeat_fraction':{str(n):1-len(set(zip(*(t[k:] for k in range(n)))))/(len(t)-n+1)
                               for n in (2,3,4,5,8) if len(t)>=n}}

if __name__=='__main__':
    assert metrics(list(range(10000)))['repeat_fraction']['4']==0
    assert metrics([248046,248069]+[256]*200)['repeat_fraction']['4']==1-1/197
    assert metrics([248046,248069]+[256]*200)['closing_token_indices_0']==[1]
