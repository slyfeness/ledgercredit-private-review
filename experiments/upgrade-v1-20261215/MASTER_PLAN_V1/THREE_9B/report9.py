import os,json,re,hashlib
from pathlib import Path
p=Path(os.environ['OUT'])
def read(f):return json.loads((p/f).read_text())
stats=read('STATS.json')
lines=[]
add=lines.append
def fmt(n):return '—' if n is None else f'{n:.2f}'
add('四个方法都已完成四卡分时测速。保留训练卸载和原采样显存比例。用户确定 CW Judge 沿用上游温度 0。900 份首答解析率为 96.00%，Qwen 推荐参数组为 94.44%。双 TP2 在 242 份独立评分重放中节省 199.07 秒，温度 0 的双副本完整训练结果另见[更新后的八组预算](DUAL_9B/REPORT.md)。')
add('')
add('见 [CW Judge 温度统计](JUDGE_TEMP.md)、[速度与显存分析](ANALYSIS.md)及[分项对照](SPEED.md)。表中的 CW 整步均为温度 0 的历史训练记录。')
add('')
add((p/'summary.md').read_text())
add('## 9B 不使用 Judge 的两个方法')
add('每步 16 题 × 8 条，开启策略思考，单次 10,000、上下文 65,536。parse=native、stop=fixed、setting=per_method。表内采用实际整步，含导出和检索换入换出，首步结束后等待 B 的时间在计时外。Judge 和证据重放另列，不能与已包含这些工作的阶段重复相加。')
add('')
add('| 方法 | 步 | 训练卡 | Judge 卡 | 整步 s | 采样 | 旧策略 | 参考 | 奖励 | 优势 | 更新 | 导出 | 峰值 MiB，按卡 1/2/3/7 |')
add('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
for k,v in stats.items():
    n=int(v['config']['trainer.n_gpus_per_node'])
    for z in v['steps']:
        m=z['measured'];t=m['timings']
        add(f"| {k} | {m['step']} | {n} | {4-n} | "+' | '.join(fmt(t.get(i)) for i in ('step','gen','old_log_prob','ref','reward','adv','update_actor','export_probe'))+' | '+'/'.join(map(str,z['peak_mib'].values()))+' |')
add('')
add('峰值为每 2 秒采样的整卡占用，包含检索等同卡进程。失败的两卡试验中训练使用 1、2，临时 Judge 使用 3、7。四卡复测中，3、7 与 Judge 分时复用。整步包含同步，模型加载和进程启动不计入。各方法轨迹长度、奖励路径和参考模型使用情况不同，跨方法时间差不能直接归因于卡数。')
add('')
add('## 每步检查')
add('| 方法 | 步 | 生成 ID 匹配/总数 | 位置错位/有效 | Δlogp 均值/P95/最大 | 优势最大误差 | 回报最大误差 | mask 多/漏 | pad/采样 −1/旧策略 −1 |')
add('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
for k,v in stats.items():
    for z in v['steps']:
        m=z['measured'];pos=z['rollout']['position']; b=z['check_b'];c=b['counts'];delta=m['logprob']
        add(f"| {k} | {m['step']} | {m['matched_ids']}/{m['total_ids']} | {pos['misaligned_tokens']}/{pos['valid_tokens']} | "+'/'.join(f"{delta[x]:.5f}" for x in ('mean','p95','max'))+f" | {b['max_adv']:.3g} | {b['max_return']:.3g} | {c.get('extra',c.get('outside'))}/{c['missing']} | {c['pad']}/{c.get('sampled_minus1',c.get('minus1'))}/{c['old_minus1']} |")
add('')
add('检查 A 用生成位置的绝对差。检查 B 在更新前保存两步张量，按真实分组用指定 v2 参考实现独立复算，逐 token 对比，首步通过后再放行下一步。GiGPO 沿用[同一套框架的 9B 逐步核验](../MASK_B/REPORT.md)，含补行及无效动作。')
add('')
add('GRPO 的 47 和 49 个非零奖励均落在最后一个生成 EOS 后一位的换行（ID 198，掩码为 0）。naive.py 第 76、107 行取有效上下文末位，core_algos.py 第 356、381 行先对整行求和，再铺到生成掩码上。复算中这些奖励都计入了，换行不参与损失。两步原生工具日志共记 '+str(stats['GRPO']['query_list_errors'])+' 条 query_list 缺失、空或类型错误消息，未替模型改写请求。')
add('')
add('配置、逐阶段计时、分卡峰值和原始文件指纹见 [STATS.json](STATS.json)，18 项算法保护校验见 [HASHES.json](HASHES.json)。原始批次含训练文本和逐 token 内容，留在集群。公开仓库仅提供核验脚本、去标识化统计和摘要。')
if (p/'notes.md').exists():add('\n'+(p/'notes.md').read_text())
(p/'REPORT.md').write_text('\n'.join(lines)+'\n')
files=sorted(p/f for f in ('REPORT.md STATS.json HASHES.json three_check.py three_dump.py grpo9.py fast_final_hooks.py.patch go2_measure.py.patch stats9.py check18.py report9.py').split())
for k in stats:
    if k!='GiGPO':files.extend(p/f'{k}-{i}-B.json' for i in (1,2))
if (p/'additions.txt').exists():files.extend(p/f for f in (p/'additions.txt').read_text().split())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'SHA256SUMS'
s.write_text(''.join(sha(f)+'  '+str(f.relative_to(p))+'\n' for f in files))
payload={}
for f in [*files,s]:
    data=f.read_text()
    assert len(data.encode())<50000000 and not f.is_symlink()
    assert not re.search(r's[k]-|h[f]_|gh[p]_|github[_]pat_|api[_]key|Authorization[:] Bearer',data,re.I),f.name
    payload['THREE_9B/'+str(f.relative_to(p))]=data
(p/'manifest_transfer.json').write_text(json.dumps(payload,ensure_ascii=False))
print('verified',len(payload),'scan=0')
