"""Produce the step-1 engineering evidence, using only completed receipts."""
from pathlib import Path
import hashlib, json, os, shutil, tarfile, re, subprocess, sys
read=lambda p:json.loads(Path(p).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
case=Path('cases/CW-GRPO-base-4B/attempt-1')
out=Path('delivery/SPEED_V2/GPU_GO2_FIX')
out.mkdir(parents=True,exist_ok=True)
def copy(src,dst=None):
    src=Path(src)
    dst=out/(dst or src)
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
for p in sorted(Path('code').glob('*')):
    if p.suffix in ('.py','.sh','.yaml') and p.name!='pack_fix.py':
        copy(p,'CODE/'+p.name)
for p in Path('patch').glob('*.patch'): copy(p,'PATCHES/'+p.name)
for p in Path('proof/ENV').glob('*.sha256'): copy(p,'ENV/'+p.name)
for name in ('SETUP.json','SEEDS.json'): copy('proof/'+name,name)
for name in ('LAUNCH.json','RESOLVED_CONFIG.yaml','rollout-receipts.jsonl','delta-1.json','STATUS.json','gpu.csv','STEP','metrics.jsonl','START'):
    if (case/name).exists(): copy(case/name,'EVIDENCE/'+name)
for p in case.glob('sync-*.jsonl'): copy(p,'EVIDENCE/'+p.name)
for name in ('job-final.txt','steps-final.txt','TERMINAL.json','lifecycle.txt','gpu-idle-final.json'):
    if (Path('logs')/name).exists(): copy('logs/'+name,'EVIDENCE/'+name)
copy('staging/LEDGER_READ_ONLY.md','LEDGER_READ_ONLY.md')
h=Path('proof/HASHES.md').read_text()
h+='\n## QWEN35-PADMASK\n\n[逐行补丁](PATCHES/QWEN35-PADMASK.patch) · [采集及验收逻辑差异](PATCHES/INSTRUMENTATION.patch)\n\n'
for item in read('patch/files.json'):
    assert sha(Path(item['path']))==item['after']
    h+=f"环境 {', '.join(item['engines'])} 共用 `{item['path']}`。\n\n|修改前 SHA-256|修改后 SHA-256|\n|---|---|\n|{item['before']}|{item['after']}|\n\n"
h+='仅去掉第 198 行的批大小限制。qwen3_5 目录中 modular 文件第 35–43 行从 Qwen3-Next 引入同名函数，无本地定义。未改 Qwen3-Next 或 LedgerCredit 自有脚本。该环境中其他使用这份 Qwen3.5 实现的进程重新导入后也会使用补丁。\n'
(out/'HASHES.md').write_text(h)
cpu=['|环境|Torch|左补齐 19，修前最大差|修后最大差|零补齐 logits 字节一致|','|---|---|---:|---:|---|']
for eng in ['cw','gi']:
    bef,post=[read('proof/'+eng+'-'+which+'/check.json') for which in ['before','after']]
    for phase in ['before','after']: copy('proof/'+eng+'-'+phase+'/check.json','CPU/'+eng+'-'+phase+'.json')
    assert post['bit_equal_zero_pad'] and post['batch_one_valid_logits_max_abs_delta']<=1e-6
    cpu.append(f"|{eng}|{post['torch']}|{bef['batch_one_valid_logits_max_abs_delta']:.9g}|{post['batch_one_valid_logits_max_abs_delta']:.9g}|是|")
r=read(case/'delta-1.json')
assert len(r['top20'])==20
top=['# CW GRPO 4B 第一步生成段绝对差最大的 20 个 token','','轨迹按 batch 下标从 0 计，轮次及轮内位置从 1 计。工具段以原始 qwen_tool_ranges 末尾的最后一个 token 为 0，其后首个 token 距离为 1，包含轮次边界和生成提示。首轮无上一工具段时记为 —。单 token 解码不完整的字节另见 JSON 中的 piece 和 token_id。','','|序|轨迹|轮|轮内位置|距工具段末|SGLang|训练|绝对差|ID|文本|','|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|']
for k,t in enumerate(r['top20'],1):
    text=json.dumps(t['text'],ensure_ascii=False).replace('|','\\u007c').replace(chr(96),'\\u0060').replace('<','\\u003c')
    top.append(f"|{k}|{t['batch_index']}|{t['round']}|{t['pos']}|{t['distance'] if t['distance'] is not None else '—'}|{t['sglang']:.9g}|{t['training']:.9g}|{t['delta']:.9g}|{t['token_id']}|"+chr(96)+text+chr(96)+'|')
(out/'TOP20.md').write_text('\n'.join(top)+'\n')
data=json.loads(subprocess.check_output([sys.executable,'code/summarize.py',os.getcwd()]))
row=data['CW-GRPO-base-4B'][0]
row.pop('log_extract',None)
(out/'MEASUREMENTS.json').write_text(json.dumps(row,indent=2)+'\n')
rec=row['rollout_receipts'][0]
assert rec['native_ids']==rec['matched_ids']==r['generated'] and rec['trajectories']==128
rate=lambda x,y:f'{x}/{y} ({100*x/y:.3f}%)' if y else '—'
assert r['accepted']==(r['mean']<=0.03 and r['p95']<=0.15)
headline='CW GRPO 4B 第一步'+('达到门槛。' if r['accepted'] else '未达到门槛，已在旧策略重算后、参数更新前停止。')
report=[headline,'','|生成 token 上的绝对差|修前|修后|门槛|','|---|---:|---:|---:|',f"|均值|0.20758611|{r['mean']:.9f}|≤0.03|",f"|P95|1.08129728|{r['p95']:.9f}|≤0.15|",f"|最大|38.76003866|{r['max']:.9f}|只记录|",'','[最大差 20 项](TOP20.md) · [完整读数](EVIDENCE/delta-1.json) · [算法及补丁哈希](HASHES.md) · [LedgerCredit 只读排查](LEDGER_READ_ONLY.md)','','## CPU 验收','',*cpu,'','使用安装版本的 Qwen3.5 小型固定权重夹具和原诊断程序，零补齐比较修前修后全部 logits 字节摘要。未将夹具读数当作真实 4B 输出。','','## GPU 验收','','同一训练池 16 题 × 8，CW 4B 使用上次四个 rank 的 SGLang 实际种子。数据加载器保持 seed=null，使用原代码创建的 torch.Generator。配置路径归一化后逐字核对，见 [SETUP](SETUP.json)。异步生成不保证得到相同轨迹。使用 GPU Flat 精确检索、1024 行分块 log-softmax。未注册工具名按原无效调用分支处理，分母为参数解码成功且进入工具名检查的调用次数。','','|指标|实测|','|---|---|',f"|作业步|{row['step']}|",f"|采样墙钟|{rec['rollout_wall_s']:.3f} 秒|",f"|原生生成 ID 一致|{rate(rec['matched_ids'],r['generated'])}|",f"|平均调用 / 平均生成 token|{rec['calls']/128:.3f} / {r['generated']/128:.2f}|",f"|到 10000 上限|{rate(rec['at_generation_cap'],rec['calls'])}|",f"|未注册工具名|{rate(r['unknown'],r['named'])}|",f"|GPU 1/2/3/7 峰值 MiB（2 秒采样，含检索）|{' / '.join(str(row['peak_mib'][str(i)]) for i in (1,2,3,7))}|",'','[实际配置](EVIDENCE/RESOLVED_CONFIG.yaml) · [采样记录](EVIDENCE/rollout-receipts.jsonl) · [作业步记录](EVIDENCE/lifecycle.txt)']
if not r['accepted']:
    report+=['','本次仅有 CW 4B 验收数据，没有第 2 步测速。未执行 9B KV 调整、GiGPO 测速、接线导出或 FAST_PIPE。常驻 Judge 未启动。']
(out/'REPORT.md').write_text('\n'.join(report)+'\n')
