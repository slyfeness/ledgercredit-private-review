"""Render aggregate numbers from verified two-step receipts. Synthetic tests remain separate."""
import json, sys
from pathlib import Path
base=Path('staging/master_plan_v1')
origin=(base/'code/pad_report.md').read_text()
runs=[]
for f in sorted(base.glob('BENCH-*.json')):
    a=json.loads(f.read_text())
    if a['result']['status']!='completed' or len(a['stats'])!=2: continue
    runs.append((f,a))
order=['GRPO','CW-GRPO','EG-GRPO','GiGPO']
runs.sort(key=lambda x:(x[1]['profile'], x[1]['method'][-2:], order.index(x[1]['method'][:-3])))
def cell(x,d=2):
    return '—' if x is None else f'{x:.{d}f}'
def table(headers,rows):
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers),*rows])
speed=[]
shapes=[]
judge=[]
for f,a in runs:
    for t in a['stats']:
        name='[{} · {}]({})'.format(a['method'],a['profile'],f.name)
        if a['method'].startswith('EG-'): name+=' PLACEHOLDER'
        st=t['step']
        z=t['timings']
        p=t['position']
        q=t['logprob']
        nj=None
        if 'judge_counts' in t:
            m=t['judge_counts']
            nj=m.get('wall_seconds')
            judge.append([name,st,m['requests'],m['request_errors'],m['parse_failures'],m['fallback'],'—',cell(nj)])
        if 'outcome_judge' in t:
            m=t['outcome_judge']
            nj=m['seconds']
            judge.append([name,st,m['attempts'],m['errors'].get('request_or_schema',0),m['errors'].get('parse',0),'—',m['causes'] or 0,cell(nj)])
        speed.append([name,st,*[cell(z.get(k)) for k in ('step','gen','old_log_prob','ref','adv','update_actor')],cell(nj),
            '/'.join(str(t['peak_device_mib_sampled'].get(x,'—')) for x in ['1','2','3','7']),
            str(p['misaligned_tokens'])+'/'+str(p['valid_tokens']),f"{t['matched_ids']}/{t['total_ids']}",
            '/'.join(cell(q[x],5) for x in ('mean','p95','max'))])
        if 'shape' in t:
            v=t['shape']
            scales='/'.join(cell(a['actual_scale'],6) for a in t['accumulation'])
            shapes.append([name,st,v['real'],v['added'],v['padded'],cell(v['share']*100),v['per_rank'],str(t['accumulation'][0]['group_sizes']),scales,
                    v['upstream_added'],cell(v['upstream_share']*100),v['upstream_scale'][0]])
lines=['# 四种方法的复现与测速','',f"截至本次提交，已有 {len(runs)} 组实测完成两步并通过检查 A。比较使用第 2 步，EG 的证据仍为 PLACEHOLDER，只检查通路。",'',
'parse=native，stop=fixed，setting=per_method。16 题 × 8 条。时间单位为秒。四卡显存按物理卡 1、2、3、7 列出采样峰值，单位 MiB，含同时运行的临时 Judge 及检索。采样时间已含权重同步。第 1 步含首次编译及批次导出。','',
table(['配置','步','总计','采样','旧策略','ref','优势','更新','Judge','峰值','位置错位/有效','ID 匹配/总数','Δlogp 均值/P95/最大'],speed)]
if judge:
    lines+=['','## 临时 Judge','','CW 统计从首次请求发出到最后一次返回的墙钟，失败次数按尝试计，回落按评分计。EG 统计整个结局判定过程，失败样本按原因排除，不用 EM 代替。','',table(['配置','步','请求','请求异常','解析失败','回落 0','剔除','秒'],judge)]
if shapes:
    lines+=['','## GiGPO 每步行数与分母','','按卡数补齐后参与优势和更新。复制占比按复制数除以补齐后行数。后 3 列仅为同一批次恢复官方 128 倍数和固定分母 8 后的算术对照。','',
        table(['配置','步','原始行','复制','补后','复制 %','行/卡','虚拟组行数','四卡实际缩放','官方补行','官方复制 %','官方缩放'],shapes)]
tools=[]
for fn,f in runs:
    if 'call_totals' not in f:continue
    c=f['call_totals']
    tools.append([f['method'],f['profile'],c['recognized'],c['decode_failed'],c['named'],c['unregistered'],cell(100*c['unregistered_share'] if c['named'] else None,3)])
if tools:lines+=['','## 工具名统计','','两步合计。比例分母为参数解码成功的调用，未注册名由原兼容分支记录并跳过。','',table(['方法','配置','识别','解码失败','已解码','未注册','未注册 %'],tools)]
lines+=['',"""## CW-GRPO 4B 环境异常

- 作业步 227951.1244 初始化端口冲突，未产生样本。后续重试使用专用端口区段。
- 227951.1368 第一步生成 723 轮，116,493 个生成 ID 全部匹配，537,218 个有效位置错位 0，Δlogp 为 0.01100 / 0.07312 / 0.47492，未达 10,000 的轮次上限。检查 A 之后，优势计算前，NumPy 2.2.6 在 ray_trainer.py 原第 1267 行把各轨迹长度不同的 judge_results 解释为矩阵时抛出 ValueError。未更新，不纳入整步测速。临时 Judge 227951.1331 随后关闭，四卡 0 MiB。
- [兼容补丁](CW_METADATA.patch) 仅将该字段存成长度为轨迹数的一维对象数组，每个对象保留原列表，不填充也不重排。原版固定提交 7c149aef 的 ray_trainer.py:1226 同样直接使用 np.array(v)。[复现测试](CW_METADATA_CPU.json) 复用了 41 行的 199 份真实评分，另外 87 行用合成的零分占位。重新排列 128 行后用原函数提取两类分值，变长与等长用例逐值一致。18 项哈希未变。
""",'','## 运行记录','','CW-GRPO 4B 首次临时 Judge 预热超出启动等待时间，尚未训练。预热缓存复用后，227951.1244 在采样器初始化时报告 EADDRINUSE，端口 42617 落在节点临时端口区间 32768–60999。临时服务清理后四卡占用均为 0 MiB。一次服务重启后控制器未进入训练即退出，经只读检查确认重试分支可达后再次启动。[重试只改端口选取及重试入口](PORT.patch)。','','## CW-GRPO 4B 评分与计时','','两步 359 个评分，408 次请求均返回 stop。38 次正文为空，19 次原解析器拿到正文但未解析，8 个评分在原重试用尽后记 0，约占 2.23%。因此成功完成更新不表示每一个前缀都得到可解析判定。第 2 步 191.00 秒为直接观测到的 Judge 窗口，不能把与 GRPO 的整步差全归因于它。CW-GRPO 只用两张卡训练，GRPO 用四张，优势函数也不同。临时 Judge 227951.1407 于 04:30:58 UTC 关闭，随后四卡显存均为 0 MiB。首步 128 条更新前记录留在集群。','','## GiGPO 累积复核','','[CPU 训练入口复核](ACTOR_CPU.json) 用 [测试脚本](code/joint_actor.py) 在内存中叠加 EG 与 GiGPO 补丁，调用 update_policy 的实际函数体，替换设备和模型前向，用合成输入与同一批按 16 行计算的上游损失比较。33、58、66、67、128 行的分母依次为 3、4、5、5、8。含策略、KL 和非零熵项的梯度最大相对误差 1.43×10⁻¹⁵。该误差衡量同一个实际分母下两种实现的差异，不能用来说明改分母前后结果不变。','','## 预检与实现细节','',origin[origin.index('[实测及两次 mini 更新记录]'):]]
(base/'REPORT.md').write_text('\n'.join(lines)+'\n')
