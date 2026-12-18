"""Historic CW Judge counts and paired first-reply comparison."""
import os,json
from pathlib import Path
from collections import Counter
o=Path(os.environ['OUT'])
def read(k):return json.loads((o/k).read_text())
a=read('CW_T0.json')
files=['tempdoc.py','CW_T0.json','JUDGE_TEMP.md','jstats.py']
names={'CW9':'9B 休眠','CW9cold':'9B 逐步启停','CW4':'4B 休眠'}
table=['# CW Judge 的温度与耗时','','## 原设置','','CW 7c149aef 的 verl/workers/reward_manager/llm_judge.py 上游第 136 行、本地第 138 行指定温度 0。训练的 RESOLVED_CONFIG.yaml 将 max_llm_judge_workers 解析为 128，实际重叠请求峰值 128。未指定 max_tokens，也没有额外思考预算。每个任务可因解析失败重试，最终回落与模型实际给出零分分开计数。所有统计来自本地 27B Judge，使用 D 解析。','',
'| 运行 | 步 | 任务 | 含重试回复 | 峰值并发 | 回复 token 中位/P95/最大 | 缺结束标记 | 重复 ≥32 / ≥128 | 最终回落 | 含重试跨度 s |',
'|---|---:|---:|---:|---:|---|---:|---:|---:|---:|']
for name,v in a.items():
    if name=='source':continue
    key,i=name.rsplit('-',1)
    length=v['length']
    table.append(f"| {names[key]} | {i} | {v['tasks']} | {v['replies']} | {v['max_overlap']} | {length['p50']:g}/{length['p95']:.1f}/{length['max']} | {v['no_end']} | {v['dup_all']['32']}/{v['dup_all']['128']} | {v['fallback']} | {v['span']:.2f} |")
table+=['','按生成 token ID 统计。重复指同一回复内出现两段互不重叠且完全相同的连续 token，正常引用也可能命中。有结束标记只表示含该 ID。','',
'1,276 项任务有 1,334 份回复。只有逐步启停 9B 第 2 步的第 108 行、轮索引 2 首次回复缺少结束标记，finish_reason 为 stop，21,913 token、361.78 秒。末尾 200 token 中重复四元组占 90.86%，重试取到了分数。最终回落的 12 项均未出现这种缺标记情况，不能将它们归因于未闭合思考。','',
'## 采样依据','','本地 models/Qwen3.8-27B/generation_config.json 含 do_sample=true、temperature=1、top_p=0.95、top_k=20。模型卡 README.md 第 252、502 行 Thinking Mode 推荐同样三项，并明确 min_p=0、presence_penalty=0、repetition_penalty=1。后面三项来自模型卡。文件 SHA-256 见 [统计与来源](CW_T0.json)。','',
'EG 的结局与证据请求均保持 temperature=0、enable_thinking=false，见 code/eg_outcome.py 第 80–82 行、ev/ev_off.py 第 32 行。策略生成参数不变。']
def rate(x,n):return f'{x}/{n} ({x/n:.2%})' if n else '—'
def ratio(r):
    return ' / '.join(rate(r[k],r['n']) for k in ('retrieval_reward','thinking_reward'))
if (o/'REPLAY_TEMP.json').exists() and len(read('REPLAY_TEMP.json'))==4:
    r=read('REPLAY_TEMP.json')
    assert sum(v['n'] for v in r.values())==900
    files+=['REPLAY_TEMP.json','sumTemp.py','trace9.py','cw_replay9.py','run_replay.py']
    table+=['','## 同输入重放','','四组 9B 存档的每条 trace 均通过训练记录 SHA-256，沿用原始 llm_judge 函数构造消息。单副本 TP2、显存比例 0.78、MTP 2、并发 128。新配置每项一次，不投票也不回写。T0 与 T1 分别表示原温度 0 和推荐整组参数。比较首答对首答，同时列出与原流程重试后结果的比较。只在双方均解析成功的交集计算一致率。','',
    '| 运行 | 步 | 配置 | 解析成功 | 缺结束标记 | 重复 ≥128 | token 中位/P95/最大 | 最长请求 s | 请求跨度 s | 最后 5% s | 末两次完成间隔 s |',
    '|---|---:|---|---|---:|---:|---|---:|---:|---:|---:|']
    for name,v in r.items():
        key,i=name.rsplit('-',1)
        for side in ('T0','T1'):
            z=v[side];l=z['length'];t=z['tail']
            table.append(f"| {key} | {i} | {side} | {rate(z['parsed'],v['n'])} | {z['no_end']} | {z['dup128']} | {l['p50']:g}/{l['p95']:.1f}/{l['max']} | {z['longest']:.2f} | {z['wall']:.2f} | {t['p95_to_end']:.2f} | {t['last_gap']:.2f} |")
    first={k:sum((Counter(x[k]) for x in r.values()),Counter()) for k in ('paired','vs_original_final')}
    table+=['','| 运行 | 对原首答的检索 / 思考一致率 | 对原最终结果的检索 / 思考一致率 |','|---|---|---|']
    for k,z in list(r.items())+[('合计',first)]:
        table.append(f"| {k} | {ratio(z['paired'])} | {ratio(z['vs_original_final'])} |")
    table+=['','| 组别 | 首答成功 | 无结束标记 | 重复 ≥128 | 最长请求 s | 四段跨度合计 s |','|---|---:|---:|---:|---:|---:|']
    for side in ('T0','T1'):
        vs=[v[side] for v in r.values()]
        table.append(f"| {side} | {rate(sum(z['parsed'] for z in vs),900)} | {sum(z['no_end'] for z in vs)} | {sum(z['dup128'] for z in vs)} | {max(z['longest'] for z in vs):.2f} | {sum(z['wall'] for z in vs):.2f} |")
    sp=r['cw9four-2']['special']['T1']
    table+=['',f"对原 21,913 token 异常项，T1 输出 {sp['tokens']} token，用时 {sp['sec']:.2f} 秒，含结束标记 {sp.get('end')}，解析状态 {sp['status']}。",'',
    '请求时长包含排队。跨度从本组最早发出到最后一个首答返回，T0 期间还并行发生了重试，T1 没有。T0 取自训练时，T1 为独立重放，调度、前缀缓存和负载未配平。不能把用时差全归给温度，也不能以两份评分的一致率代替准确率。']
    table+=['','### 推荐设置下缺少结束标记的记录','','| 运行 | 行索引 | 轮索引 | token | finish_reason | 末尾四元组重复率 | 重复 ≥128 | 解析 |','|---|---:|---:|---:|---|---:|---|---|']
    for case,info in r.items():
        for m in info['t1_missing']:table.append(f"| {case} | {m['row']} | {m['round']} | {m['tokens']} | {m['finish']} | {m['rep4']:.2%} | {m['rep128']} | {m['status']} |")
    table+=['','本轮最长请求位于 cycle-cw9 第 2 步、行索引 21、轮索引 1，18,667 token、523.05 秒，正常闭合且 D 解析成功。末尾 200 token 的重复四元组比例 1.52%，未见 128 token 非重叠重复。原设置同一输入为 5,014 token、261.96 秒。未闭合和长重复需分别统计。对新设置只做单次判分，没有进行重试，不能据此报告新设置最终回落率。']
if (o/'CW_TRANSPORT.json').exists():
    assert read('CW_TRANSPORT.json')['sampling']=={'temperature':0.0}
    files+=['cw_transport.py','cw-temperature.patch','CW_TRANSPORT.json']
    table[2:2]=['用户最终决定保留温度 0。CW Judge 继续使用本地 Qwen3.8-27B 开思考，沿用 D 解析及原重试规则。客户端只指定 `temperature=0.0`，不覆盖 top_p、top_k 或其他采样参数。 [回退补丁](cw-temperature.patch) · [离线请求核验](CW_TRANSPORT.json) · [温度 1 历史补丁](https://github.com/slyfeness/ledgercredit-private-review/blob/2545a744880cbc0abda0127167cc8cc81bef9965/experiments/upgrade-v1-20261215/MASTER_PLAN_V1/THREE_9B/cw-temperature.patch)','']
(o/'JUDGE_TEMP.md').write_text('\n'.join(table)+'\n')
for name,entries in [('notes.md',['[CW 温度、重复与评分重放](JUDGE_TEMP.md)']),('additions.txt',files)]:
    target=o/name
    found=target.read_text().splitlines()
    missing=[e for e in entries if e not in found]
    if missing:
        with target.open('a') as f:f.write('\n'.join(missing)+'\n')
