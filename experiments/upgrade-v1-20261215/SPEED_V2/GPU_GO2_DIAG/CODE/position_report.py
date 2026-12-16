from pathlib import Path
import json,torch
from exact_tokens import read, selected, folder
out=Path('delivery/SPEED_V2/GPU_GO2_DIAG')
tracks=json.loads((out/'SAMPLES.json').read_text())
order=json.loads((folder/'selection.json').read_text())['order']
alignment=json.loads(Path('proof/ALIGNMENT.json').read_text())
source={}
for r in tracks:
    k=r['index']
    sample,ids,pos,prompt,ix=read(k)
    mask=sample['response_mask'].bool()
    vals={'A':sample['sampled_inference_log_probs'][mask],'C':sample['old_log_probs'][mask]}
    for key in ['B_off','B_on','D','E']:
        vals[key]=torch.load(folder/f'{k}.{key}.pt',map_location='cpu',weights_only=True)['logp']
    shifted=(pos[:,ix]!=ix).any(dim=0)
    rec=alignment[order[k]]
    assert rec['raw_index']==order[k] and rec['mismatched_generated']==int(shifted.sum()) and rec['generated']==len(ix)
    assert rec['prompt_valid'] and rec['exact_left_pad_reconstruction']
    source[k]=(vals,shifted)
allvals={k:torch.cat([v[k].double() for v,m in source.values()]) for k in vals}
sel=torch.cat([m for v,m in source.values()])
lines=['|样本或位置分组|生成数|位置错位数|A|B 关|B 开|C|E|','|---|---:|---:|---:|---:|---:|---:|---:|']
def line(name,vals,m):
    arr=[str(name),str(len(m)),str(int(m.sum()))]+[f"{(vals[k].double()-vals['D'].double()).abs().mean():.7f}" for k in ['A','B_off','B_on','C','E']]
    lines.append('|'+'|'.join(arr)+'|')
for k,(vals,m) in source.items():line(k,vals,m)
for name,mask in [('位置一致',~sel),('位置错位',sel)]:
    line(name,{k:v[mask] for k,v in allvals.items()},sel[mask])
(out/'BY_POSITION.md').write_text('# 按位置张量分组\n\n数值为相对 D 的平均绝对差。错位指去 padding 后任意一轴位置不同于该 token 在完整有效序列中的零起始下标。表中分组按目标 token 所在位置统计。轨迹 112 是唯一位置完全一致的样本，差异也受轨迹内容影响。\n\n'+'\n'.join(lines)+'\n')
print(*lines,sep='\n')
