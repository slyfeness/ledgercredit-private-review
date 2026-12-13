from baseline import *
import statistics,math
end=read(R/'END.json')
names=end['groups']
s=read(R/'STRUCTURE.json')
data={k:read(R/k/'METRICS.json') for k in names}
idle=read(R/'GPU_IDLE.json')
assert idle['allocation']=='214928' and idle['four_idle'] and idle['model_stopped'] and idle['compute_apps']==0
write(R/'GPU_IDLE.json',idle)
for k,h in read(R/'FREEZE.json')['files'].items():assert digest(R/k)==h
def desc(r):
    return f"每副本 {r['concurrency']} 并发，"+('组内共享盐' if r['shared'] else '逐请求独立盐')+('，先发长输入 C3 再发 C4、C1、C2' if r['reorder'] else '，按原顺序')
def anomalies(r):
    return [r['calls']-r['valid'],r['truncated'],r['empty'],len(r['marker_errors'])]
def safe(a,b):
    return anomalies(a)[:3]==[0]*3 and anomalies(a)[3]<=anomalies(b)[3]
def pair(seq):return '/'.join(f'{x:.2%}' for x in seq)
def show(val):
    if type(val)==float:return f'{val:.2f}'
    return str(val)
top=end['fastest']
b=data['R0']
f=data[top]
saving=1-f['wall']/b['wall']
ok=saving>=.1 and safe(f,b)
selected=top if ok else 'R0'
pick=data[selected]
seconds=2*pick['wall']
lines=[f"最快的是 {top}（{desc(f)}），相对 R0 省 {saving:.2%}。按{'推荐配置' if ok else '保留的基准'} {selected} 估算，两遍 1,374 次约需 {seconds/60:.2f} 分钟。",'','# M2 调度与服务参数小批量验证','']
def tab(head,rows):
    lines.append('');lines.append('| '+' | '.join(head.split())+' |')
    lines.append('|'+'---|'*len(head.split()))
    for row in rows:
        assert len(row)==len(head.split())
        lines.append('| '+' | '.join(map(show,row))+' |')
    lines.append('')
if not ok:
    lines.append('最快组未达到 10% 节省线，暂不换配置。' if saving<.1 else '最快组未通过异常门槛，本轮不推荐替换 R0。')
else:lines.append('最快一组节省至少 10%，没有无效、截断或空正文，结束标记异常数不超过 R0，符合推荐标准。')
lines.extend(['',f'两遍估算为单遍实测墙钟乘二，共 {seconds:.2f} 秒。不含服务加载、离线校验、组间空闲和上传。所有组均只做 pass1，每组一次独立发送 687 条，包含 C1、C2、C3 各 173 条和 C4 的 168 条。C4 沿用 5 处跳过。','',
'## 墙钟与长尾','墙钟从第一条发出到末条返回，吞吐按实际生成 token 数除墙钟。时延单位均为秒。P95 取第 653 小的单请求时延，尾等从第 653 条完成算至末条。'])
if (R/'SKIPPED.json').exists():
    h=data['R1']['metrics']
    lines.append(f"跳过 R2。R1 抢占 {h['preemptions']} 次，KV 峰值 {max(h['peak_kv_fraction']):.2%}，满足跳过条件。")
tab('组 每副本并发 盐 顺序 墙钟 相对R0节省 生成量 token/s 均值 中位 P95 最长 尾等',([k,r['concurrency'],'共享' if r['shared'] else '独立','C3优先' if r['reorder'] else '原顺序',r['wall'],f"{1-r['wall']/b['wall']:.2%}",r['total'],r['tps'],r['mean'],r['median'],r['p95'],r['maximum'],r['tail']] for k,r in data.items()))
if 'R0_repeat' in data:
    v=end['fastest_variant']
    for suffix in ('','_repeat'):
        a=data['R0'+suffix];z=data[v+suffix]
        lines.append(f"{v+suffix} 对 R0{suffix} 节省 {1-z['wall']/a['wall']:.2%}。异常条件{'满足' if safe(z,a) else '未满足'}。")
    x=1-data[v+'_repeat']['wall']/data['R0_repeat']['wall']
    lines.append('两次都未达到 10% 的推荐线。' if x<.1 else '只有复跑达到速度线，提速未能稳定复现。')
lines+=['## 服务指标','每 2 秒采样，并包含组首尾样本，两个副本用斜线分隔。缓存率用两副本 vLLM prefix_cache_hits_total 增量之和除以 prefix_cache_queries_total 增量之和。抢占为 num_preemptions_total 增量。']
tab('组 采样数 缺采 KV均值 KV峰值 抢占 缓存命中 查询 命中率',([k,h['telemetry_samples'],h['telemetry_failures'],pair(h['mean_kv_fraction']),pair(h['peak_kv_fraction']),h['preemptions'],sum(h['prefix_cache_hits_total']),sum(h['prefix_cache_queries_total']),f"{h['cache_ratio']:.2%}"] for k,r in data.items() for h in [r['metrics']]))
lines+=['## 工程核对','无效含截断和空正文，不能相加。C3/C4 按 A6 检查思考结束标记缺失、多次出现、超过预算或正文带思考标签。C1/C2 关思考，不要求结束标记。每条有效请求都核对服务实际输入长度。']
tab('组 有效 无效 截断 空正文 结束标记异常 重试 C1数/均秒 C2数/均秒 C3数/均秒 C4数/均秒',([k,r['valid'],*anomalies(r),r['retries'],*[f"{v['count']}/{v['mean_s']:.2f}" for v in r['columns'].values()]] for k,r in data.items()))
lines+=['## 同一解析程序的提示','A6 行使用其 pass1 组合来源。C1 直接保留正文。C2 统计严格对齐提示并另列格式归一后剩余项。C3 提示含文号前缀等格式问题，C4 核对思考及答复分区。总提示数按条，涉及请求按不重复请求数。重复检查按 A6 正文连续三次的 80 至 400 字符片段。']
tab('组 提示条数 相差 涉及请求 C2 C2剩余 C3 C3未匹配文号 C4 重行 连续重复',([k,c['alerts'],c['alerts']-s['A6']['counts']['alerts'],*[c[t] for t in 'prompted C2_alert C2_remaining C3_alert C3_bad_doc C4_alert dup_lines repeat80'.split()]] for k,z in s.items() for c in [z['counts']]))
lines+=['## 控制与复核','同一个 vLLM 0.19.1 服务，Qwen3.8-27B 双 TP2，无 MTP，开启前缀缓存，CUDA 图 512，使用 A6 sep。固定温度 0.6 和 top_p 0.95，C3、C4 的思考预算为 4096 和 1024，max_tokens 等于 98304 减输入。未调整模型、模板或请求 seed。未做语义评价。抽样解码不保证逐字相同，因此同时列出总生成量。',
'',
'从 A5 和 A6 固定提交的清单核对原始文件。以 UTF-8 紧凑 JSON 计算 messages SHA-256，687 条在发送前和保存后均逐一比对。仅替换缓存盐，组名前缀互异。每组开始和结束两副本 running 和 waiting 均为零。原顺序沿用 A6 的用户文本字符数降序，再按遍号、job_id 排序，两副本交替分发。R4 先按输入 token 降序发 C3，随后 C4、C1、C2，列内保持基准顺序。','',
'组目录内 RAW_M2IND 为完整回执，ORDER 为队列，SAMPLES 是双副本采样，METRICS 有分列统计、异常位置及空闲读数。FREEZE.json 保留基线、程序和逐消息指纹。STRUCTURE.json 保存所有格式提示。只运行 214928 的作业步，四卡释放记录见 GPU_IDLE.json。']
lines+=['','服务作业步 214928.486 的两副本均已退出。关停脚本即时读到 4/4/4/4 MiB，与启动前 0/0/0/0 不等，故脚本返回 1。随后在同一常驻作业独立复查两次，均无计算进程，末次读数为 '+ '/'.join(str(int(r[-1])) for r in idle['hardware'])+' MiB。该断言发生在所有组回执落盘之后。']
for i,k in enumerate(names):
    r=data[k]
    assert r['calls']==687 and (not i or data[names[i-1]]['end']<=r['start'])
    assert all(x['num_requests_running']==x['num_requests_waiting']==0 for x in r['before']+r['after'])
    assert r['wall']<=1800
write(R/'DECISION.json',dict(recommend=ok,selected=selected,fastest=top,savings=saving,two_pass_estimate_s=seconds))
(R/'REPORT.md').write_text('\n'.join(lines)+'\n')
print(lines[0])

