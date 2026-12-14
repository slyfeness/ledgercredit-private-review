from audit import *
end=read(R/'END.json')
cfg=read(R/'CONFIG.json')
idle=read(R/'GPU_IDLE.json')
assert idle['four_idle'] and idle['model_stopped'] and idle['step']==cfg['step']
gs=end['groups']
base=[f'R{i}' for i in range(5)]
stats={g:read((prev if g in base else R)/g/'METRICS.json') for g in base+gs}
s1=read(prev/'STRUCTURE.json')
s2=read(R/'STRUCTURE.json')
assert s1['A6']['counts']==s2['A6']['counts']
c0=stats['E0']['wall'];old=stats['R4']['wall']
diff=abs(old-c0)
pick=end['fastest']
decision=dict(reference_commit='7c5113a098c1dc1f356348f878b00b4e8f1f167c',r4_s=old,e0_s=c0,gap_s=diff,fastest_eligible=pick,conditions=end)
if pick:
    w=stats[pick]['wall']
    save=c0-w
    pct=100*save/c0
    beyond=save>diff
    cc=stats[pick]['concurrency']
    decision.update(seconds_saved=save,percent_saved=pct,exceeds_observed_variation=beyond,concurrency=cc,estimated_two_pass_s=2*w)
    first=f"推荐每副本并发 {cc}（{pick}），比本轮并发 48 节省 {save:.2f} 秒（{pct:.2f}%），两遍 1,374 次预计 {int(round(2*w))//60} 分 {int(round(2*w))%60:02d} 秒。"
    explain=f"在无效、截断、空正文均为零的实测档中，{pick} 最快。相对 E0 节省 {save:.2f} 秒，{'超过' if beyond else '没有超过'}同配置的两次实测差距。两遍按 {w:.2f} 秒乘二估算，未跑第二遍，不含加载服务、组间等待、核对及交付。"
else:
    first="本轮没有满足有效性条件的档位，无法推荐并发或估算全量时间。"
    explain="本轮没有合格组。"
if pick=='E0' and 'E1' in gs:
    other=stats['E1']
    loss=other['wall']-c0
    first=f"推荐保持每副本 48 并发，两遍 1,374 次预计 {int(round(2*w))//60} 分 {int(round(2*w))%60:02d} 秒，升到 96 没有省时，反而每遍慢 {loss:.2f} 秒（{100*loss/c0:.2f}%）。"
    explain=f"在无效、截断、空正文均为零的实测档中，E0 最快，相对 48 的节省为零。96 的耗时增幅 {loss:.2f} 秒超过两次 48 的实测差距 {diff:.2f} 秒。两遍按 E0 单遍墙钟乘二估算共 {2*w:.2f} 秒，未跑第二遍，不含加载、核对和交付。"
    decision.update(e1_extra_s=loss,e1_extra_pct=100*loss/c0,e1_slowdown_beyond_gap=loss>diff)
write(R/'DECISION.json',decision)
reason={'preemption':'出现抢占','kv':'KV 峰值超过 90%','wall':'墙钟比上一档更长','invalid/empty/truncated':'有无效、截断或空正文'}
why='、'.join(reason[k] for k in end['stop'])
stop=f"{gs[-1]} 触发停止条件（{why}）。" if why else "已完成全部五档，未触发提前停止。"
if end['not_run']:stop+='按规则未运行 '+'、'.join(end['not_run'])+'。推荐仅覆盖实测档。'
lines=[first,'','# M2ENG2 · 每副本高并发对照','',explain,'',f"上轮 R4 为 {old:.2f} 秒，E0 为 {c0:.2f} 秒，绝对差 {diff:.2f} 秒（以 R4 为分母 {100*diff/old:.2f}%）。只有两次 48 并发读数，差距仅作运行波动参照，不能据此推断统计显著性。温度固定为 0.6，采样会改变总生成量。",'',stop]
def table(title,header,records):
    lines.extend(['','## '+title,'','| '+' | '.join(header.split())+' |','|'+'---|'*len(header.split())])
    for row in records:
        assert len(row)==len(header.split()),row
        lines.append('| '+' | '.join(f'{v:.2f}' if isinstance(v,float) else str(v) for v in row)+' |')
def pair(t,pattern):
    return '/'.join(format(v,pattern) for v in t)
def overview(g):
    a=stats[g];m=a['metrics']
    return [g,a['concurrency'],pair(m['running_peak'],'d'),pair(m['running_mean'],'.2f'),m['running_sum_peak'],a['wall'],a['total'],a['tps'],a['mean'],a['median'],a['p95'],a['maximum'],a['tail']]
table('墙钟与请求耗时（秒）','组 并发 running峰值 running均值 同时合计峰值 墙钟 生成Token token/s 均值 中位 P95 最长 尾等',map(overview,gs))
lines+=['','每副本并发是客户端上限。双副本读数按副本 0/1 排列，合计峰值以同一轮采样的和取最大值。running 是 vLLM 的 num_requests_running，均值包含首尾空闲采样。峰值低于并发时只能说采样没有观察到用满。P95 及尾等按第 653 条计算。墙钟从首发到最后一次返回。']
for g in gs:
    x=stats[g];m=x['metrics']
    hit=sum(a>=x['concurrency'] for a in m['running_peak'])
    lines.append(f"- {g} 有 {hit}/2 个副本的实测 running 峰值达到设定上限。")
lines+=['','## 为什么 96 的整批时间更长','']
for g in gs:
    a=stats[g]
    arrivals=[]
    for job in order:
        r=read(R/g/'RAW_M2IND'/(job+'.json'))
        arrivals.append((r['completed_at'],job,r['elapsed'],r['usage']['completion_tokens']))
    arrivals.sort()
    finish,job,duration,tokens=arrivals[-1]
    lines.append(f"- {g} 在第 {a['wall']-a['tail']:.2f} 秒完成 653 条，余下 34 条又等了 {a['tail']:.2f} 秒。最后返回的是 {job}，单请求耗时 {duration:.2f} 秒，生成 {tokens} Token。倒数两条完成时间相差 {finish-arrivals[-2][0]:.2f} 秒。")
if 'E1' in gs:
    f=stats['E0'];g=stats['E1']
    delta=g['tail']-f['tail']
    lines+=['',f"96 比 48 提前 {delta-(g['wall']-f['wall']):.2f} 秒完成前 653 条，但尾等增加 {delta:.2f} 秒，抵消了此前的领先。两组均无抢占，96 的总生成量还少 {f['total']-g['total']} Token。以上时间分解可以定位差异集中在哪个阶段，无法单独区分解码调度和采样波动对慢请求的贡献。"]
def memory(g):
    m=stats[g]['metrics']
    return [g,m['telemetry_samples'],m['telemetry_failures'],pair(m['mean_kv_fraction'],'.2%'),pair(m['peak_kv_fraction'],'.2%'),m['preemptions'],sum(m['prefix_cache_hits_total']),sum(m['prefix_cache_queries_total']),format(m['cache_ratio'],'.2%')]
table('缓存与抢占','组 采样 缺采 KV均值 KV峰值 抢占 缓存命中 缓存查询 命中率',map(memory,gs))
lines+=['','每 2 秒发起采样，并保留首尾读数。命中率按两副本 prefix_cache_hits_total 增量之和除以 prefix_cache_queries_total 增量之和。抢占按 num_preemptions_total 差值之和。']
def engineering(g):
    x=stats[g]
    return [g,x['valid'],x['invalid'],x['truncated'],x['empty'],x['retries'],len(x['marker_errors']),x['pre_hashes_matched'],x['post_hashes_matched']]+[x['columns'][k]['mean_s'] for k in ('C1','C2','C3','C4')]
table('工程检查与各列平均请求秒数','组 有效 无效 截断 空正文 重试 标记异常 发前匹配 落盘匹配 C1 C2 C3 C4',map(engineering,gs))
lines+=['','无效含截断及空正文，三者不可累加。结束标记异常单列，按 A6 检查思考开启的两列，含标记缺失、多次出现、位置越界或正式输出出现思考标签。']
def structure(g):
    c=(s1 if g in base else s2)[g]['counts']
    return [g]+[c[k] for k in ['alerts','prompted','C2_alert','C2_remaining','C3_alert','C3_bad_doc','C4_alert','dup_lines','repeat80','end_errors']]
table('同一脚本核对结构','组 提示数 涉及请求 C2 C2剩余 C3 C3文号不匹配 C4 重行 连续重复 标记异常',map(structure,base+gs))
lines+=['','[M2ENG 固定结果](https://github.com/slyfeness/ledgercredit-private-review/tree/7c5113a098c1dc1f356348f878b00b4e8f1f167c/experiments/chain-local-m2eng-20261213/)的 R0–R4 读取历史 STRUCTURE.json，未重跑。C1 保留正文，C2 对齐查询，C3 核对文号和分点，C4 检查分区。重行及连续三次重复的 80–400 字符片段另列。解析提示不等同于无效响应。本轮只核对结构。','','## 控制与复核','',
'服务使用 Qwen3.8-27B、vLLM 0.19.1、A6 sep，双 TP2，前缀缓存开启，CUDA Graph 512，无 MTP，思考结束串为 </think> 加两个换行。max_num_seqs 1024 → 1024，max_num_batched_tokens 8192 → 8192，均不会将调度上限压到 256 以下，无需调整。前者按安装源码 engine/arg_utils.py 对 A800 80GB 的 OpenAI API Server 默认分支核对，后者另经两副本启动日志确认。除端口外启动命令与 R4 相同。',
'','所有组使用同一次启动的两个实例，每组开始前和结束后核实两副本 running 与 waiting 均为零。每组内共享盐，跨组独立。顺序逐项核对 R4 的 ORDER.json，先 C3 按输入 Token 降序，再 C4、C1、C2，依次交替分发。C1、C2 关思考，C3、C4 思考预算 4096、1024，top_p 0.95，最大输出 98304 减输入。每组只跑 pass1，四列分别 173、173、173、168 次。C4 跳过 5 个无后续位置。仅改变并发及隔离盐。','','原始请求从 A5 和 A6 收据读取，发前与落盘后按 UTF-8 紧凑 JSON 核验每条 messages SHA-256。结构脚本还逐条核对除盐以外的完整请求。详见 [配置](CONFIG.json)、[冻结指纹](FREEZE.json)、[提示明细](STRUCTURE.json) 与 [停止判定](END.json)。各组目录含 RAW_M2IND、ORDER、METRICS、SAMPLES。','',f"服务作业步 {cfg['job']}.{cfg['step']} 已退出，常驻分配保留。停服后各卡显存 {'/'.join(str(int(x[-1])) for x in idle['hardware'])} MiB。见[释放记录](GPU_IDLE.json)。"]
(R/'REPORT.md').write_text('\n'.join(lines)+'\n')
print(first,stop,explain)
for g in gs:print(overview(g),memory(g),engineering(g),structure(g))

