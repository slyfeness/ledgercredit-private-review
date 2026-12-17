from pathlib import Path
import os,json
p=Path(os.environ['OUT'])
def read(k):return json.loads((p/k).read_text())
addon=(p.parent/'code/two9.md').read_text().strip()
extra=['TWO_CARD_OOM.json','CW2-1-B.json','oom9.py','process_monitor.patch','notes.md','timed9.py','d_analysis.py','add9.py','four/four9.py','four/switch.patch','four/switch9.py']
cases=[('four','CW-GRPO','9B','逐步启停')]
for f in sorted(p.glob('cycle-*/RUNTIME.json')):
 r=read(f)
 if r["method"] not in ("CW-GRPO","EG-GRPO"):continue
 cases.append((f.parent.name,r['method'],r['size'],r['label']))
body=['## 四卡训练与临时 TP2 Judge','','Actor 始终为 4 卡 FSDP。采样结束后检索索引换出，Judge 在其中两卡评分，随后再用 4 卡重算和更新。使用独立调度层，保持采样和奖励规则不变。控制等待按训练进程计时，包含跨节点信号传递、服务启停和显存核实。Judge 列为 CW 请求覆盖的时间段或 EG 结局判定用时。它们已计入整步。','','| 运行 | 步 | 整步 s | 采样 | 旧策略 | 参考 | 更新 | Judge | 等待启动或恢复 | 等待释放 | 优势 | 逐 token 导出 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
audit=['','| 运行 | 步 | ID 一致数 | 位置错位 | Δlogp 均值/P95/最大 | 优势/回报最大误差 | 掩码多/漏/pad/采样 −1 | 卡 1/2/3/7 峰值 MiB |','|---|---:|---:|---:|---:|---:|---:|---:|']
details=[]
for sub,method,size,kind in cases:
 name=f'{method} {size} {kind}'
 s=read(sub+'/RUNTIME.json')
 extra.append(sub+'/RUNTIME.json')
 details.extend(['',f'### [{name}]({sub}/RUNTIME.json)',''])
 for z in s['steps']:
    m=z['measured']; i=m['step']; t=m['timings']; b=z['check_b']; c=b['counts']
    extra.append(sub+f'/{method}-{i}-B.json')
    assert int(s['config']['trainer.n_gpus_per_node'])==4
    wait=[a['seconds'] for a in s['switch'] if a['step']==i]
    judge=z['cw']['judge_span_s'] if 'cw' in z else z['eg']['seconds']
    vals=[t['step'],t['gen'],t['old_log_prob'],t.get('ref'),t['update_actor'],judge,*wait,t['adv'],t['export_probe']]
    body.append(f'| {name} | {i} | '+' | '.join('—' if u==None else f'{u:.2f}' for u in vals)+' |')
    dl='/'.join(f"{m['logprob'][k]:.5f}" for k in ['mean','p95','max'])
    audit.append(f"| {name} | {i} | {m['matched_ids']}/{m['total_ids']} | {z['rollout']['position']['misaligned_tokens']} | {dl} | {b['max_adv']:.3g}/{b['max_return']:.3g} | {c['extra']}/{c['missing']}/{c['pad']}/{c['sampled_minus1']} | "+'/'.join(map(str,z['peak_mib'].values()))+' |')
    trs=z['worker_max']
    tx='/'.join(f"{trs[k]:.4f}" for k in ['generate_sequences','compute_log_prob','compute_ref_log_prob'] if k in trs)
    line=f"- [第 {i} 步核验]({sub}/{method}-{i}-B.json)。回传按阶段取较慢卡，采样、旧策略和参考（如启用）分别为 {tx} 秒。"
    if 'cw' in z:
        j=z['cw'];a=j['adv_phases'][0]
        line+=f"评分 {j['tasks']} 项，收到 {j['responses']} 次回复，解析失败 {j['parse_failure']} 次，最终回落 {j['fallback']} 项。最长单次 {j['longest']['seconds']:.2f} 秒。贡献构造、优势函数、写回和输入存档分别为 {a['contribution_build_s']:.4f}、{a['estimator_s']:.4f}、{a['writeback_s']:.4f}、{a['archive_s']:.4f} 秒。"
    else:
        j=z['eg']
        line+=f"结局请求 {j['attempts']} 次，异常 {j['error_count']} 次，排除 {j['excluded']} 行。证据仍为 PLACEHOLDER，独立匹配结果不回写。"
    details.append(line)
 if sub=='four':details.extend(['','第 2 步服务进程启动至就绪约 159 秒。训练端从请求到放行共 240.17 秒，差额包含两端轮询和通知时间。两步关闭后，Judge 卡均回到启动前读数。'])
 if s['lifecycle']:
    for ev in s['lifecycle']:
        if ev['op'] in ('sleep','wake'):
            details.append(f"- 步 {ev['step']} {ev['op']} 引擎内 {ev['seconds']:.3f} 秒，调用墙钟 {ev['wall']:.3f} 秒，卡 3/7 从 {ev['before']['3']}/{ev['before']['7']} 至 {ev['after']['3']}/{ev['after']['7']} MiB。")
(p/'notes.md').write_text('\n'.join(body+audit+details)+'\n\n'+addon+'\n')
(p/'additions.txt').write_text('\n'.join(extra)+'\n')
