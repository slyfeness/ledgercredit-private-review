"""Compare first-step batches only. Publish summaries, not training data."""
import os,sys,json,hashlib,collections,yaml
from pathlib import Path
import numpy as np
try: from orjson import loads
except ImportError: from json import loads
p=Path(os.environ['OUT'])
data=Path(os.environ['DATA'])
def stats(values):
    v=np.asarray(values,dtype=float)
    return dict(mean=float(v.mean()),median=float(np.median(v)),p95=float(np.quantile(v,.95)),maximum=float(v.max()))
def sha(b):return hashlib.sha256(b).hexdigest()
def ks(u,v):
    z=np.unique(u+v)
    return float(np.max(np.abs(np.searchsorted(sorted(u),z,side='right')/len(u)-np.searchsorted(sorted(v),z,side='right')/len(v))))
def sampling(case):
    c=yaml.safe_load((case/'RESOLVED_CONFIG.yaml').read_text())['actor_rollout_ref']['rollout']
    defaults=dict(presence_penalty=0.,frequency_penalty=0.,repetition_penalty=1.,min_p=0.)
    return {k:c.get(k,defaults.get(k)) for k in ['do_sample','temperature','top_p','top_k',*defaults]}
def lines(f):return [loads(s) for s in f.read_bytes().splitlines()]
def run(name):
    base=data/name/'GRPO-4B/attempt-1'
    b=lines(base/'rollout-receipts.jsonl')[0]
    d=loads((base/'delta-1.json').read_bytes())
    assert b['matched_ids']==b['native_ids']==d['generated'] and not b['position']['misaligned_tokens']
    assert d['mean']<=.03 and d['p95']<=.15
    if name!='01-projection':
        assert not list(base.glob('real-update-mini*')) and len(lines(base/'rollout-receipts.jsonl'))==1
    turns=collections.defaultdict(list)
    for f in base.glob('turns-*.jsonl'):
        for e in lines(f):
            if e['kind']=='round':turns[e['uid']].append(e)
    prompts=[];nll=[];counts=[];turnlens=[];allnll=[];ends=[];final=[];generations=[]
    for path in sorted(base.glob('trajectory-*.json')):
        r=loads(path.read_bytes())['rows'][0];t=r['tensors']
        l=len(t['prompts'])
        ids=np.array(t['input_ids'][:l],dtype='<i8')[np.array(t['attention_mask'][:l],bool)]
        prompts.append(sha(ids.tobytes()))
        select=np.array(t['response_mask'],bool)
        x=-np.array(t['old_log_probs'],dtype=float)[select]
        assert np.all(np.isfinite(x)) and len(x)
        counts.append(len(x));nll.append(float(x.mean()));allnll.extend(x)
        gen=np.array(t['responses'],dtype='<i8')[select]
        generations.append(sha(ids.tobytes()+gen.tobytes()))
        events=turns[r['traj_uid']]
        assert len(events)>0 and sum(e['tokens'] for e in events)==len(gen)
        for e in sorted(events,key=lambda e:e['turn']):
            turnlens.append(e['tokens']);ends.append(str(e['terminal'])+'/'+str(e['last_id']))
        final.append(ends[-1])
    assert len(counts)==128 and len(turnlens)==b['calls'] and sum(counts)==b['native_ids']
    assert sorted(collections.Counter(prompts).values())==[8]*16
    spec=[e for f in base.glob('mtp-*.jsonl') for e in lines(f) if e.get('spec_verify_ct',0)]
    mtp=None
    if spec:
        sums={k:sum(e[k] for e in spec) for k in ('spec_verify_ct','spec_accept_token_num','spec_draft_token_num','completion_tokens')}
        mtp=dict(**sums,rounds=len(spec),length=sums['completion_tokens']/sums['spec_verify_ct'],acceptance=sums['spec_accept_token_num']/sums['spec_draft_token_num'])
    agg=dict(batch=name,prompt_multiset_sha256=sha(''.join(sorted(prompts)).encode()),sampling=sampling(base),receipt=b,delta={k:d[k] for k in ('mean','p95','max')},
             tps=b['native_ids']/b['rollout_wall_s'],length=stats(counts),turn=stats(turnlens),stops=dict(collections.Counter(ends)),final_stops=dict(collections.Counter(final)),
             nll_per_trajectory=stats(nll),nll_per_token=stats(allnll),mtp=mtp)
    print(name,agg,flush=True)
    return dict(agg=agg,counts=counts,turnlens=turnlens,nll=nll,allnll=list(map(float,allnll)),generations=generations)
def read(name):
    q=p/'private'/('probe-'+name+'.json')
    if not q.is_file():
        v=run(name)
        q.write_text(json.dumps(v,allow_nan=False))
    return loads(q.read_bytes())
if __name__=='__main__' and len(sys.argv)>1:
    for name in sys.argv[1:]:read(name)
    sys.exit()
names=['01-projection','cycle-mtp-off',os.environ.get('PROBE_NAME','cycle-mtp-on3')]
runs=[read(n) for n in names]
ag=[r['agg'] for r in runs]
assert len(set(a['prompt_multiset_sha256'] for a in ag))==1
assert all(a['sampling']==ag[0]['sampling'] for a in ag)
assert ag[2]['mtp'] and all(not x['mtp'] for x in ag[:2])
configs={}
for trial,m,size,attempt in [('01-projection','GRPO',4,1),('three9','GRPO',9,1),('cycle-cw4','CW-GRPO',4,1),('cycle-cw9','CW-GRPO',9,1),('cycle-eg4','EG-GRPO',4,1),('cycle-eg9r','EG-GRPO',9,1),('gi-55536','GiGPO',4,2),('gi-b9','GiGPO',9,2)]:
    key=f'{m}-{size}B'
    configs[key]=sampling(data/trial/key/f'attempt-{attempt}')
pairs={}
for i,k in [(0,1),(0,2),(1,2)]:
    a,b=runs[i],runs[k]
    overlap=collections.Counter(a['generations']) & collections.Counter(b['generations'])
    pairs[f'{i}-{k}']=dict(ks={key:ks(a[key],b[key]) for key in ('counts','turnlens','nll','allnll')},same_generation=sum(overlap.values()),speed_ratio_wall=ag[i]['receipt']['rollout_wall_s']/ag[k]['receipt']['rollout_wall_s'],speed_ratio_tps=ag[k]['tps']/ag[i]['tps'])
out=dict(runs=ag,comparisons=pairs,settings=configs)
(p/'MTP_PROBE.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
lines=['# GRPO 4B 单批 MTP 对照','',(p/'private'/'probe-decision.md').read_text().strip(),'',
'使用同一初始策略和 16 题 × 8 条，逐条提取去除填充的初始输入 token ID，按小端 int64 求哈希后排序。三批多重集合完全相同。关闭①为原先首步，关闭②与开启均为本次采样和重算，未更新参数。四卡，单条微批，去填充，原卸载策略，关闭组静态显存比例 0.30，原生解析。采样墙钟按同一计时点，含检索，不含起服和重算。','',
'| 条件 | 采样秒 | token/s | 总生成 | 调用 | 每轨迹长度均值 / 中位 / P95 | 单轮长度均值 / 中位 / P95 | 停止类型和末 token |',
'|---|---:|---:|---:|---:|---|---|---|']
fmt=lambda d:' / '.join(f'{d[k]:.4f}' for k in ('mean','median','p95'))
labels=['关闭①','关闭②','开启']
for label,a in zip(labels,ag):
    r=a['receipt']
    lines.append(f"| {label} | {r['rollout_wall_s']:.2f} | {a['tps']:.1f} | {r['native_ids']} | {r['calls']} | {fmt(a['length'])} | {fmt(a['turn'])} | {a['stops']} |")
lines+=['','| 条件 | 训练端 NLL 每 token 平均 | 轨迹平均 NLL 的均值 / 中位 / P95 | 生成 ID 匹配 | 位置错位 | 绝对 Δlogp 均值 / P95 / 最大 |','|---|---:|---|---:|---:|---|']
for label,a in zip(labels,ag):
    r=a['receipt'];d=a['delta']
    lines.append(f"| {label} | {a['nll_per_token']['mean']:.5f} | {fmt(a['nll_per_trajectory'])} | {r['matched_ids']}/{r['native_ids']} | {r['position']['misaligned_tokens']} | {d['mean']:.5f} / {d['p95']:.5f} / {d['max']:.5f} |")
mt=ag[2]['mtp']
lines+=['',f"共 {mt['spec_verify_ct']} 次验证，接受 {mt['spec_accept_token_num']}/{mt['spec_draft_token_num']} 个草稿 token（{mt['acceptance']:.2%}）。每次验证平均输出 {mt['length']:.3f} token，按引擎 completion_tokens 与验证次数的总量之比计算。",'',
'仅取 response_mask=1 的 old_log_probs，负号后以自然对数计。下表是经验分布的最大累积概率差（KS 距离），数值越小越接近。一次关对关只提供一个随机波动参照，不能当作置信区间。','',
'| 组对 | 每轨迹长度 | 每轮长度 | 每轨迹平均 NLL | 逐 token NLL | 后组相对前组吞吐倍数 |','|---|---:|---:|---:|---:|---:|']
for label,x in zip(['关闭①与关闭②','关闭①与开启','关闭②与开启'],pairs.values()):
    lines.append('| '+label+' | '+' | '.join(f'{v:.5f}' for v in x['ks'].values())+f" | {x['speed_ratio_tps']:.3f} |")
lines+=['','## 异常定位与计时\n\n逐请求按 tokenizer_manager.py 第 1914–1933 行统计，草稿接受量按卡分别为 9、13、11、9，773 轮中 731 轮为零。SGLang 的调度日志显示约 0.33，原因是 scheduler_metrics_mixin.py 第 181、615–627 行把每次必出的目标 token 也加到分子，分母按 3 个位置计算。专看草稿则为 42/251572。扣去每轮的第一个 token，每次验证输出 (126601−773)/125786 = 1.00033。\n\n开启组从首条 prefill 日志到首条 decode 日志间隔约 78 秒，新关闭组为 2 秒。日志粒度为秒，不能断定全部是编译。即使假设能消掉额外 76 秒，仍约 121 秒，高于新关闭组 96.92 秒。日志显示四卡均加载了 Qwen3_5ForCausalLMMTP，采用 safetensors。未记录休眠唤醒前后各草稿权重、隐藏状态和逐位置候选 logits，不能仅靠日志断言是权重或缓存故障。建议先对照原生直载和训练引擎唤醒后相同前缀的草稿输出。\n\n开启组生成区最大差在 batch_index 110 第 5 轮位置 165，前 20 项分布在 18 行，与两组关闭时的行数相同。详见[分卡与日志](MTP_RANKS.json)。\n\n## 采样分布与设置','',
'4B、9B 八份 RESOLVED_CONFIG.yaml 和 sglang_rollout.py 的 _init_sampling_params 交叉核对。温度均为 1，frequency_penalty 为 0，repetition_penalty 为 1，min_p 为 0。GRPO、CW-GRPO、GiGPO 的 top_p 为 1，top_k 为 −1，presence_penalty 为 0。EG-GRPO 的对应值为 0.95、20、1.1。这里只核对策略侧。','',
'切组时外层控制器等待索引回迁 45 秒后超时，独立重启检索服务。首次 MTP 初始化时，SGLang 拒绝 no_buffer 与 radix cache 并用，尚未采样。保留 radix cache，采用 extra_buffer 和投机 V2。第二次在预留 Mamba 中间状态时中止。model_runner_kv_cache_mixin.py 第 185–201 行按并发上限 × 草稿位置数 × 每请求状态字节数预留。从关闭组 115 槽占 5.57 GiB 估算，1024 × 3 个位置需要约 149 GiB。开启时每卡按实际负载预留 32 槽，约 4.65 GiB，静态显存比例设 0.45。此处对照的是可运行配置的整体效果。采样前的服务初始化时间均不计入。','',
'引擎 SGLang 0.5.10 用 NEXTN，两步草稿，单分支，含目标共三个位置。两项接受阈值均为 1。随机验证内核不可用即退出。按[验证调用](https://github.com/sgl-project/sglang/blob/v0.5.10/python/sglang/srt/speculative/eagle_info_v2.py#L311-L377)和[CUDA 实现](https://github.com/sgl-project/sglang/blob/v0.5.10/sgl-kernel/csrc/speculative/speculative_sampling.cuh#L60-L138)，给定草稿候选 d，以目标分布 p(d) 接受，拒绝时将 d 的质量置零后重采。任意其他词 x 的总概率为 (1−p(d)) × p(x)/(1−p(d)) = p(x)。eagle_worker_v2.py 第 888–912 行从目标 logits 对接受的 ID 取 logprob。这在目标条件分布计算正确、未启用模拟接受且精确算术下保持分布，不保证相同随机种子逐 token 重现。','',
'EG 的同一草稿内不能逐 token 更新 presence 惩罚。两个等强候选的反例中，原生重复概率 0.249740，组内沿用旧惩罚时为 0.5。EG 保持关闭。策略不改为微批 2。','',
'4B 关闭 actor 参数、优化器和参考参数卸载的[另一次两步实测](SPEED.md)中，第二步旧策略、参考和更新合计由 79.25 降至 77.83 秒，整步由 189.03 增至 199.15 秒。两批生成量不同，导出开销也不同，不能据此断言卸载本身更快。保留原配置。','',
'[统计](MTP_PROBE.json) · [运行控制](mprobe.py) · [统计脚本](mtpanalysis.py) · [适配补丁](sampler.patch) · [算法哈希](HASHES.json)']
(p/'MTP_4B.md').write_text('\n'.join(lines)+'\n')
with (p/'notes.md').open('a') as f:f.write('\n[GRPO 4B 投机采样对照](MTP_4B.md)\n')
with (p/'additions.txt').open('a') as f:f.write('MTP_4B.md\nMTP_PROBE.json\nMTP_RANKS.json\nspecaudit.py\nMTP_RESTORE.json\nrestoremp.py\nmprobe.py\nmtpupd.py\nsampler.patch\nSAMPLER.json\nmtpanalysis.py\n')
print(pairs)
