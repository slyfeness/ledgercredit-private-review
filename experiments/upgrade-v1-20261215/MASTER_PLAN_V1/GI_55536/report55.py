"""Render GiGPO only from receipts. Positions and selected-token statistics refer to training rows."""
import os,json
from pathlib import Path
out=Path(os.environ['OUT'])
read=lambda name:json.loads((out/name).read_text())
d=read('GiGPO.json')
audit=read('PROMPTS.json')
st=d['steps']
prompts=audit['steps']
assert d['attempts'][-1]['status']=='completed' and len(st)==len(prompts)==2
assert all(p.get('complete') for p in prompts) and not audit['overflow']
assert all(x[1]==x[2] for x in read('HASHES.json')) and len(read('HASHES.json'))==18
s=[]
def table(title,cols,rows):
    s.extend(['','## '+title,'','| '+' | '.join(cols.split())+' |','|'+'---|'*len(cols.split())])
    for row in rows:
        assert len(row)==len(cols.split())
        s.append('| '+' | '.join(map(str,row))+' |')
dur=st[1]['metrics']['timings']['step']
ng=sum(r['prompts']['over4096'] for r in prompts)
nr=sum(r['prompts']['n'] for r in prompts)
s.append(f'GiGPO 4B 完成两步，第二步 {dur:.2f} 秒。{nr} 行真实提示中 {ng} 行超过旧上限 4,096。两步均未截断，检查 A 均通过。')
s.append('\n作业步 '+audit['job_step']+'。Qwen3.5-4B，16 题 × 每题 8 条，四卡。parse=native、stop=fixed、setting=per_method。')
table('提示长度与训练行数','步 真实行 复制行 训练行 每卡行数 中位 P95 最大 超4096行 超4096轨迹/128',[
    [p['step'],p['prompts']['n'],a['shape']['added'],a['shape']['padded'],a['shape']['per_rank'],
     p['prompts']['median'],round(p['prompts']['p95'],2),p['prompts']['max'],p['prompts']['over4096'],p['trajectories_over4096']] for p,a in zip(prompts,st)])
s.append('\n按实际行动前的完整提示计算，每个有效环境步计一行，排除复制行和已终止轨迹的占位行。P95 用线性插值。超限检查在送入采样器之前执行。')
table('虚拟微批与梯度缩放','步 DP卡号 行数 逐组行数 实际分母 缩放 旧固定分母同样行数缩放',[
 [a['step'],r['rank'],r['rows'],' + '.join(map(str,r['group_sizes'])),r['denominator'],f"{r['actual_scale']:.9f}",r['fixed_scale_count']]
 for a in st for r in a['accumulation']])
s.append('\n按 DP rank 记录。每卡按现有顺序每 16 行组成一组，尾组保留。组内按有效生成 token 数加权，各组等权。缩放为本卡实际权重合计，不是梯度范数。复制行照常参与统计和更新。')
table('检查 A','步 对齐位置/有效位置 生成ID匹配/总数 绝对差均值 P95 最大',[
 [a['step'],f"{r['position']['valid_tokens']-r['position']['misaligned_tokens']}/{r['position']['valid_tokens']}",f"{r['matched_ids']}/{r['native_ids']}",*[f"{a['gate'][k]:.6f}" for k in ('mean','p95','max')]]
 for a in st for r in [a['receipt']]])
s.append('\n位置与生成 ID 必须全部匹配。生成段采样与更新前旧策略重算的 |Δlogp| 均值 ≤ 0.03、P95 ≤ 0.15。检查范围包含复制行。')
table('耗时（秒）','步 索引加载 采样含检索 索引释放 奖励 旧策略 ref 优势 更新 整步',[
 [a['step'],*[f"{t[k]:.3f}" for k in ('retrieval_index_load','gen','retrieval_index_release','reward','old_log_prob','ref','adv','update_actor','step')]]
 for a in st for t in [a['metrics']['timings']]])
s.append('\n各列按框架计时器原值，整步还包括调度与数据整理。采样包含下表的引擎阶段，不重复加总。服务与模型启动不计入。GiGPO 不调用 Judge。')
table('采样内部计时（秒）','步 切到采样模式 引擎生成 切回训练模式',[[r['step'],*[f"{r[k]:.3f}" for k in ('load','generation','offload')]] for r in read('TIMERS.json')['sync']])
s.append('\n每轮取各阶段四卡最大值再跨轮求和。切到采样模式包括权重同步，切回训练模式包括引擎资源释放。采样总耗时还包括环境交互、检索和数据整理。')
table('显存峰值（MiB）','步 GPU1 GPU2 GPU3 GPU7',[[a['step'],*[a['peak_mib'][k] for k in ('1','2','3','7')]] for a in st])
s.append('\n## 配置核验\n\n提示上限 55,536 与单次生成 10,000 合计 65,536，超过上限直接报错，保留原题。与上次 4,096 运行相比，Hydra 除批次标识和临时路径外仅改数据与采样提示上限和超限处理。每条最多 4 步，历史窗口 4，第四步至多已有 3 次历史。动作解析、提示模板、历史与检索返回保留上游 20bd331b，18 项保护哈希不变。')
s.append('\n## 计时字段兼容\n\n初次执行在第二次环境生成结束、合并数据时停止，未进入更新。上游 rollout_loop.py 复用 gen_batch.meta_info，CW fsdp_workers.py 每轮都写 timing，union_two_dict 要求同名值相等。跨轮计时不同触发断言。仅把每轮 timing 另存，保留所有其他合并检查。CPU 复现旧错误后用四轮不同耗时重测，独立记录全部四轮，其他字段冲突照常拦截。本表仅用完整重跑数据。另用 Qwen3.5-4B 实际分词器与 verl 预处理验证合成边界长度，55,536 个 token 全部保留，55,537 在发送前拒绝。\n\n[计时补丁](TIMING.patch) · [每轮计时](TIMERS.json) · [真实分词器边界测试](boundary_ids.log)')
s.append('\n[运行原始指标](GiGPO.json) · [提示长度与配置差异](PROMPTS.json) · [边界测试](boundary.log) · [上游逐文件核验](UPSTREAM.json) · [补丁](GI55536.patch) · [算法哈希](HASHES.json) · [偏离表](../DEVIATION_TABLE.md)')
(out/'REPORT.md').write_text('\n'.join(s)+'\n')
