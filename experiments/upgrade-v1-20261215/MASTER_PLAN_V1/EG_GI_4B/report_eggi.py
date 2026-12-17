"""Summarize measured receipts only. No model calls."""
import json,hashlib,os,re,datetime
from pathlib import Path
out=Path(os.environ['OUT'])
def obj(p):return json.loads(p.read_text())
def read(f):return obj(out/f)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def records(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
root=Path.cwd()
eg=read('EG-GRPO.json');gi=read('GiGPO.json')
runtime={}
for run,which,trial in [(eg,'eg','eg-d'),(gi,'gi','gi-effect')]:
    logfiles=sorted(out.glob('bench-'+which+'-*.log'))
    runs={}
    for log in logfiles:
        n=log.stem.split('-')[-1]
        events=[x for x in log.read_text().splitlines() if re.match(r'^20\d\d-\d\d-\d\dT.*?Z (RETRIEVE_READY|JUDGE_READY|CASE_START|CASE_END|RETRIEVE_ENDED|JUDGE_ENDED|BENCH_EXIT)',x)]
        idle=root/'logs'/('gpu-idle-bench-'+n+'.json')
        runs[n]={'events':events,'post_mib':obj(idle) if idle.is_file() else None}
    dd=root/'cases/fast/master-v1/bench'/trial/(run['method']+'-4B')/('attempt-'+str(len(run['attempts'])))
    t=dd/'train.raw'
    files=[f for f in dd.glob('*.json*') if f.name.startswith(('metrics.','delta','eg-outcome-','eg-phases.','rollout-receipts.','gi-shape.','gi-accumulation-','cw-worker-transfers-','sync-','retrieval-residency.','real-update-mini-','DUMP_DONE.','STATUS.'))]
    files += [f for f in (t, dd/'gpu.csv',dd/'RESOLVED_CONFIG.yaml') if f.exists()]
    info={'controllers':runs,'artifacts':{f.name:sha(f) for f in sorted(files)},'directory':str(dd.relative_to(root))}
    if t.exists():
        info['bad_query_list_log_lines']=t.read_text(errors='replace').count("Error: 'query_list' is missing, empty, or not a list")
    if (dd/'retrieval-residency.jsonl').exists():info['index']=records(dd/'retrieval-residency.jsonl')
    if (dd/'DUMP_DONE.json').exists():
        info['dump']=obj(dd/'DUMP_DONE.json')
        info['private_trajectories']={f.name:sha(f) for f in sorted(dd.glob('trajectory-*.json'))}
    runtime[which]=info
runtime['judge_stop_request']=(out/'judge-stop.txt').read_text().strip()
runtime['integrity']={str(p):sha(p) for p in map(Path,['code/eg_sampling_shadow.py','code/eg_outcome.py','code/judge_d.py','code/eg_edges.py','code/cw_adv_phases.py','code/gi_adapter.py','code/gi_loss.py','code/gi_config.py','code/position_audit.py','code/gate.py'])}
(out/'RUNTIME.json').write_text(json.dumps(runtime,indent=2)+'\n')
def t(r,k):return r['metrics']['timings'].get(k,0)
def step_time(x):return t(x['steps'][-1],'step')
def table(cols,rows):
    return '\n'.join(['| '+' | '.join(map(str,row))+' |' for row in [cols,['---']*len(cols),*rows]])
both=[(m['method'],s) for m in [eg,gi] for s in m['steps'] if 'metrics' in s]
text=[]
add=text.append
add(f"EG-GRPO 4B 跑完两步，第二步 {step_time(eg):.2f} 秒，两步 256 次结局判定均成功。GiGPO 4B 在首步第二轮构造提示时遇到 5,331 token，按约定停止，未更新参数。")
add("## 实测耗时（秒）")
add(table(['方法','步','整步','采样','旧策略','参考','优势','更新','导出','峰值 MiB（GPU 1/2/3/7）'],
   [[n,s['step']]+[('—' if k=='ref' and n=='EG-GRPO' else f"{t(s,k):.3f}") for k in ['step','gen','old_log_prob','ref','adv','update_actor','export_probe']]+[' / '.join(str(s['peak_mib'].get(str(i),'—')) for i in (1,2,3,7))] for n,s in both]))
add("按计时器原值报告。整步另含检索索引切换、奖励等，进程启动不计入。峰值按整步内显存采样取最大值，包括同卡其他组件。EG 仅占位验证，不能用于正式效果比较。EG 在 GPU 1、2 上训练，3、7 为临时 Judge。GiGPO 分配四卡，无 Judge。")
add("## 检查 A")
add(table(['方法','步','采样 ID 匹配 / 总数','位置错位 / 有效位置','原始均值 / P95','检查均值 / P95 / 最大','到达单次上限'],
[[n,s['step'],f"{s['receipt']['matched_ids']} / {s['receipt']['native_ids']}",f"0 / {s['receipt']['position']['valid_tokens']}", ' / '.join(f"{s['all']['raw'][k]:.6f}" for k in ('mean','p95')) if n=='EG-GRPO' else '同检查值',' / '.join(f"{s['gate'][k]:.6f}" for k in ('mean','p95','max')),s['receipt']['at_generation_cap']] for n,s in both]))
add("EG 按调用重置重复 token 集合，只在检查副本上复现 presence penalty 1.1 和采样器返回概率的归一化时点。保留原始策略 logprob 用于 PPO。详见[采样对照](../EG_SAMPLER_AUDIT/REPORT.md)。GiGPO 在整批检查前停止。")
add("## EG 结局判定与贡献计算")
add(table(['步','判定秒','请求','解析失败','重试','剔除（超时 / 工具 / Judge）','占位构造秒','奖励写入秒','优势函数秒'],
[[s['step'],f"{s['judge']['seconds']:.4f}",s['judge']['attempts'],s['judge']['error_counts'].get('parse',0),s['judge']['attempts']-128,' / '.join(str(s['judge']['causes'].get(k,0)) for k in ('timeout','tool_failure','judge_unrecoverable')),f"{s['judge']['placeholder_s']:.5f}",f"{s['phases']['apply_reward']:.5f}",f"{s['phases']['apply_edge']:.5f}"] for s in eg['steps']]))
add(f"证据清单为 PLACEHOLDER。两步均未启用证据匹配 Judge，各 0 次请求、0 次解析失败、0 秒。结局使用附录 F 和 Qwen3.8-27B，按 D 逐个核验闭标签之后的候选，冲突或无结果才重试。原生 SearchTool 有 {runtime['eg']['bad_query_list_log_lines']} 条 query_list 无效日志，工具在发起服务请求之前返回空指标，计入原生动作记录，未记为服务故障。")
add("两种方法均不构造 CW 的 contribution_tensor。下表为每个阶段各卡现有输出转 CPU 的耗时，单卡多次调用先累加再取最慢卡。传输已在各段内，不再加到整步。")
add(table(['方法','步','生成回传秒','旧策略回传秒','参考回传秒'],[[n,s['step']]+[f"{s['transfer_critical_s'][k]:.6f}" if k in s['transfer_critical_s'] else '—' for k in ['generate_sequences','compute_log_prob','compute_ref_log_prob']] for n,s in both]))
add("## GiGPO 停止原因")
add(table(["位置","样本","最短","中位","P95","最长"],[[title,a['count'],a['min'],a['median'],a['p95'],a['max']] for title,a in [('旧 8 条预检，各轮',read('GI_STOP.json')['prior_prompts']),('本次 128 条，首轮',read('GI_STOP.json')['first_round_prompts'])]]))
add("作业步 227951.2009 完成 128 条首轮生成，共 512,576 个 token，117 条以 im_end 收尾，11 条到达 10,000 上限。原生 projection 提取 122 个非空动作，64 个有效。构造下一轮时记录首个超长提示 5,331，超 1,235。该条不曾送进模型。只保存了 kind 和 tokens，没有超长行的题号、行号或文本。循环遇首个超长即抛出，无法推算全批超限率，也无法确认该行是否已经结束。详见[原始计数](GI_STOP.json)。")
add("实际路径为 verl-agent 的 agent_system/environments/env_manager.py 67–78、96–114 行，保存解析动作与 observation 并重建提示。prompts/search.py 27–32 行将题目放在交互历史前。agent_system/multi_turn_rollout/rollout_loop.py 162–166、216–223、336–339 行在逐行检查时抛出异常。CW 的 verl/utils/torch_functional.py 364–367 行在 left 模式保留末尾 4,096 个 token。按当前模板，截掉前 1,235 个 token 会丢失开头的题目。这个差异出现在历史加入之后，独立于旧策略的数值精度。无法从现存汇总分开计算查询和返回各占多少。")
add("建议待确认后只提高 GiGPO 的提示容量，保留原模板与全历史、单次上限 10,000 和上下文 65,536。可从 8,192 开始并保留超限停止检查，8,192 只保证能容纳此次已知的 5,331，不保证后续轮次。未擅自实施。整批尚未进入补行、优势或旧策略重算，因而没有每卡实际缩放、整步耗时或检查 A 结论。")
add("预定补行到 4 的倍数，复制行参加统计和训练。微批 1，按每卡本 mini 每 16 行重建一次 token 平均，除以实际组数。CPU 模拟 132 行、22,935 个有效 token，位置错位 0。模拟结果仅用于接入检查。")
add("### GiGPO 环境重试")
add("首次在 SGLang 初始化 _verify_config 时收到 Invalid SGLang multi-turn generation limit。未生成轨迹或更新参数。GiGPO 在环境侧逐步调用，CW 多轮开关已关，模板仍传入多轮专用的 max_assistant_new_tokens。用相同配置在 CPU 复现后只清空这个未启用的字段。Hydra 合并和采样器均保留 response_length=10000、max_model_len=65536。见 [初始化适配](gi_init.patch)，按 GI_ENGINE.patch 再 gi_init.patch 的顺序应用。原始控制器对两次终止均记录为 unclassified，依据首个异常分别归为配置冲突、提示超长。")
add("## DEVIATION_TABLE")
add(table(['范围','本次处理','证据'],[
['共用','Qwen3.5-4B，16×8，开思考，每次上限 10,000，上下文 65,536。parse=native、stop=fixed、setting=per_method。每个方法只测速两步。','[运行记录](RUNTIME.json) · [保护哈希](HASHES.json)'],
['EG','结局 Judge 使用 D，证据占位，保留原生采样参数和 seq-mean-token-mean，不用 KL。','[步骤](EG-GRPO.json) · [计时改动](timing.patch)'],
['GiGPO','用户 12-17 定照官方设置下的实际效果，减少重复补行并恢复梯度尺度。保留 token-mean 与低方差 KL。','[步骤](GiGPO.json) · [补丁](GI_ENGINE.patch) · [文件哈希](gi_files.json)']]))
add("沿用[现有离线对照](../CW_JUDGE_V1_V4/REPORT.md)，A、B、C 共 558 份最终回复，B 直接读全文。V1 解析成功 460 份，V2 成功 468 份。仅作历史对照，本轮没有为选择解析器新增任何请求。")
add("EG 更新前的 128 条原始导出留在集群。此目录提供逐文件 SHA-256 和汇总，不公开题目、答案或原始轨迹。Ray 监控导出器连接告警单独记录，计时来自进程内日志和分卡采样。")
add("仅使用 227951 现有分配。临时 Judge 在 EG 第二步判定后单独停止。控制器结束时再次核实退出。作业步与释放记录见 [RUNTIME.json](RUNTIME.json)。")
(out/'REPORT.md').write_text('\n\n'.join(text)+'\n')
