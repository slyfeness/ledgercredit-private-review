import json,os,torch,collections
from pathlib import Path
from exact_tokens import read,selected,folder,exact_ids
from transformers import AutoTokenizer
from bisect import bisect_right
out=Path(os.environ['z'])/'delivery/SPEED_V2/GPU_GO2_DIAG'
out.mkdir(parents=True,exist_ok=True)
def save(path,d):
    (out/path).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
tokenizer=AutoTokenizer.from_pretrained(next((Path(os.environ['b'])/'models').glob('Qwen3.5-4B--*')),local_files_only=True)
old=json.loads((Path(os.environ['a'])/'delta-1.json').read_text())['top20']
cols=['A','B_off','B_on','C','D','E']
names=['0–1k','1–2k','2–4k','4–8k','≥8k']
bounds=[0,1024,2048,4096,8192,10**8]
allrows={}
traces=[]
for k in selected():
    sample,ids,pos,prompt,ix=read(k)
    mask=sample['response_mask'].bool()
    scores={'A':sample['sampled_inference_log_probs'][mask].double(),'C':sample['old_log_probs'][mask].double()}
    extra={}
    for col in ['B_off','B_on','D','E']:
        file=torch.load(folder/f'{k}.{col}.pt',weights_only=True,map_location='cpu')
        assert file['input_digest']==exact_ids(ids) and torch.equal(file['index'],ix) and torch.equal(file['ids'],ids[ix])
        scores[col]=file['logp'].double()
        extra[col]=file['meta']
    audit=json.loads((folder/f'{k}.audit.json').read_text())
    starts=[prompt+r['offset'] for r in audit['rounds']]
    assert ix.tolist()==[s+i for s,r in zip(starts,audit['rounds']) for i in range(r['sampled'])]
    rows=torch.stack([scores[x] for x in cols],1)
    assert torch.isfinite(rows).all()
    allrows[k]=(ids,ix,starts,rows)
    traces.append(dict(index=k,prompt=prompt,total=len(ids),generated=len(ix),turns=len(starts),input_sha256=exact_ids(ids),metadata=extra))
save('SAMPLES.json',traces)
p=torch.cat([ix for ids,ix,st,r in allrows.values()])
values=torch.cat([r for ids,ix,st,r in allrows.values()])
def overview(a,b):
    v=(values[:,cols.index(a)]-values[:,cols.index(b)]).abs()
    def mean(part):
        return float(part.mean()) if len(part) else None
    return dict(mean=mean(v),p95=float(v.quantile(.95)),max=float(v.max()),bins=[mean(v[(p>=lo)&(p<hi)]) for lo,hi in zip(bounds,bounds[1:])])
stats={a:overview(a,'D') for a in cols}
pairs={a+' vs '+b:overview(a,b) for a,b in [('A','B_off'),('A','B_on'),('B_off','B_on'),('C','E')]}
counts=[int(((p>=lo)&(p<hi)).sum()) for lo,hi in zip(bounds,bounds[1:])]
save('STATS.json',dict(n=len(p),bounds=bounds[:-1],counts=counts,vs_D=stats,other=pairs))
def at(k,i):
    ids,ix,starts,rows=allrows[k]
    x=int(ix[i]); turn=bisect_right(starts,x)
    token=int(ids[x])
    return dict(index=k,turn=turn,position=x-starts[turn-1]+1,sequence_index=x,token_id=token,text=tokenizer.decode([token],clean_up_tokenization_spaces=False),**dict(zip(cols,rows[i].tolist())))
previous=[]
for orig in old:
    k=orig['batch_index']
    item=dict(original=orig,corresponding=None)
    if k in allrows:
        ids,ix,st,r=allrows[k]
        t=orig['round']
        if t<=len(st):
            offset=st[t-1]+orig['pos']-1
            j=int(torch.searchsorted(ix,offset))
            if j<len(ix) and int(ix[j])==offset and bisect_right(st,offset)==t:
                item['corresponding']=at(k,j)
    item['status']='未入样' if k not in allrows else '轮次或位置不存在' if item['corresponding'] is None else '同坐标同 ID，原前缀未留存' if item['corresponding']['token_id']==orig['token_id'] else '同坐标 ID 不同'
    previous.append(item)
save('ORIGINAL_TOP20.json',previous)
largest=[]
for k,(ids,ix,st,r) in allrows.items():
    for i in (r[:,0]-r[:,3]).abs().topk(min(20,len(r))).indices.tolist():
        largest.append(at(k,i))
largest=sorted(largest,key=lambda r:abs(r['A']-r['C']),reverse=True)[:20]
save('REPLAY_TOP20.json',largest)
def num(v):return '—' if v is None else f'{v:.7f}'
def esc(text):return chr(96)+json.dumps(text,ensure_ascii=False).replace('|','\\u007c').replace(chr(96),'\\u0060').replace('<','\\u003c')+chr(96)
def table_data(r):
    return [esc(r['text'])]+[num(r[c]) for c in cols] if r else ['—']*7
def line(row):return '|'+'|'.join(map(str,row))+'|'
def table(rows):return '\n'.join([line(rows[0]),line(['---']*len(rows[0]))]+[line(r) for r in rows[1:]])
prior=[['原轨迹','轮','轮内','原 token','原 A','原 C','对应情况','重采 token']+cols]
for x in previous:
    orig=x['original']
    prior.append([orig['batch_index'],orig['round'],orig['pos'],esc(orig['text']),num(orig['sglang']),num(orig['training']),x['status']]+table_data(x['corresponding']))
new=[['重采轨迹','轮','轮内','序列下标','token']+cols]
for r in largest:new.append([r['index'],r['turn'],r['position'],r['sequence_index']]+table_data(r))
(out/'TOP20.md').write_text('# 原 TOP20 对照\n\n上次未保存完整 token 前缀，不能恢复原轨迹的 B、D、E。原表 A/C 保留原数值。右侧读数只属于重采样本，即便同坐标同 ID 也不证明前缀相同。轮和轮内位置从 1 计，序列和轨迹下标从 0 计。\n\n'+table(prior)+'\n\n## 本次八条内按 |A−C| 取前 20 项\n\n'+table(new)+'\n')
rows=[['相对 D','绝对差均值','P95','最大值']+names]
for k,v in stats.items():rows.append([k]+[num(v[c]) for c in ['mean','p95','max']]+list(map(num,v['bins'])))
rows.append(['token 数',len(p),'—','—']+counts)
rows2=[['配对','均值','P95','最大值']]+[[k]+[num(v[c]) for c in ['mean','p95','max']] for k,v in pairs.items()]
(out/'TABLES.md').write_text(table(rows)+'\n\n'+table(rows2)+'\n')
print(table(rows),table(rows2),collections.Counter(x['status'] for x in previous))
