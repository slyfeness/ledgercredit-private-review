from parse_simple import *
experiments=[('m3-simple-01-20261214','1203a7bb8330b1a70b33e84ce4eeb666a3759187'),('m3-pilot-12-20261214','ecbb97a601bebca8968f8ad4352cfe1e1674595d')]
stem=P.cwd().name
fix=read('POSITION_AUDIT.json')
r=read('STATS.json')
p12='S1' not in groups
def fmt(h):
    return f"{h['p']:.2%} ({h['n']}/{h['d']})" if h and h['d'] else '—'
def line(*v):return render(list(map(str,v)))
def table(*v):return [line(*v),line(*['---' for _ in v])]
p=r['jaccard'];b=r['before_same20'];first=list(p)[0]
rem=fix['remaining'];diff=fix['changes']
g0,g1=groups
prev=P('../original',stem,'REPORT.md').read_text()
url='https://github.com/slyfeness/ledgercredit-private-review/blob/'+dict(experiments)[stem]+'/experiments/'+stem+'/REPORT.md'
out=[f"{g0} 和 {g1} 的 20 条轨迹重新映射后，未定位事件从 {sum(r['prior_events'][g]['unmapped'] for g in groups)} 行降到 {len(rem)} 行，两遍事件键一致度从 {b[first]['overall']['p']:.2%} 变为 {p[first]['overall']['p']:.2%}。",'',
'# '+('M3-Pilot-12' if p12 else 'M3-SIMPLE-01')+' · 位置解析修订','',
'只用原请求和作答做 CPU 复算，未调用模型。提示词、原始输出、事件字段及计数口径不变。未定位事件计入事件总数，不进入事件键交并集。','',
'[原报告]('+url+') · [逐行变更及文件指纹](POSITION_AUDIT.json) · [并排对照](OUT/SIDE_BY_SIDE/) · [统计明细](STATS.json)','',
'## 一致度','',*table('20 条对照','原解析总体','新解析总体',*TYPES)]
for name,m in p.items():out.append(line(name,fmt(b[name]['overall']),fmt(m['overall']),*[fmt(m.get(k)) for k in TYPES]))
out+=['','在单条轨迹内，按（标签、原样需求 ID、真实生成单元）取集合。Jaccard 为各轨迹交集数之和除以并集数之和。与 A0 比较时两边剔除 O。此指标只反映事件键重合。','']
if p12:
    out+=['S2 已补齐 new20c_04。上表修复前、后均为完整 20 条。原报告 P12-2 对 S2 的 '+fmt(r['prior_19'])+' 仅覆盖 19 条。旧 SIMPLE_AUDIT.json、SIMPLE_COST.json 保留当时的 19 条 S2 快照，完整对照以 POSITION_AUDIT.json 和 STATS.json 为准。','']
else:
    out+=['不含 04 的 19 条 S1/S2 为 '+fmt(r['without04']['overall'])+'。完整 20 条去掉 O 后为 '+fmt(r['paired_without_o']['overall'])+'。逐行组 M3-DIAG-01 A1/A2 为 '+fmt(r['diag01_ref']['overall'])+'，仅作参照。','']
out+=['## 位置变化','',*table('组','原未定位','新增定位','已有归属变更','仍未定位','多个单元','无独立终局生成')]
for g in groups:
    d=[i for i in diff if i['group']==g]
    left=[i for i in rem if i['group']==g]
    out.append(line(g,r['prior_events'][g]['unmapped'],sum(not i['before'] for i in d),sum(bool(i['before']) for i in d),len(left),sum(i['reason']=='多个生成单元' for i in left),sum(i['reason']=='无独立终局生成' for i in left)))
out+=['','- 支持括号列号、冒号列号、行号列表、连续行和共享列范围。明确以“结合”“见”等引出的括注作辅助引用，主位置单独映射。','- 核对原表头“次”及四个内容列。同份作答同时使用第 4、5 列且所有编号与含序号的表格一致时，按物理第 2–5 列对应内容 C1–C4 处理。这是对列号约定的推定。孤立的第 5 列需要明确列名才能映射。逐行变更见下表。','- 归属以 LOCATIONS.json 为准。多个坐标须落在同一生成单元。无独立终局生成时，不将“终局”强行归到最后一次搜索。即使同时列有一个可定位的普通坐标，也保留缺失的终局锚点。','',
'## 剩余异常明细','','保留每行原文。候选单元仅用于排查，不额外计入事件。','',*table('组','轨迹','原正文行','发生位置原文','原因','候选单元')]
def coord(i):
    k=i['trajectory'];g=i['group'];j=i['line']
    return [g,k,f'[L{j}](OUTPUTS/{g}/{k}.md#L{j})',chr(96)+i['position']+chr(96)]
def sort(i):return (i['group'],i['trajectory'],i['line'])
for i in sorted(rem,key=sort):out.append(line(*coord(i),i['reason'],'、'.join(sorted(i['candidates'],key=lambda x:int(x[1:]) if x.startswith('S') else 999)) or '—'))
out+=['','## 逐行修复记录','',*table('组','轨迹','原正文行','发生位置原文','旧单元','新单元','解析规则')]
for i in sorted(diff,key=sort):out.append(line(*coord(i),i['before'] or '—',i['after'],'、'.join(i['rules'])))
out+=['','## 事件与解析计数','',*table('组',*TYPES,'总数','重复记功','解析失败','非法标签','表外行','未定位')]
for g,v in r['events'].items():
    out.append(line(g,*v['counts'].values(),v['total'],v['extra'],v['failed'],v['invalid'],v['outside'],v['unmapped']))
out+=['','重复记功仅计同一轨迹内同一 P 类型、需求 ID、候选原文超过首次的出现次数。没有增加、删除或合并 Judge 事件。','',
'## 核验与复算','','每个实验复核 40 组请求、RAW 与 OUTPUTS，逐条核对返回正文和原始事件字段，独立重算交并集。两个实验共用同一解析器，单测各 14 项通过。','',
'复算入口为 python -B CODE/replay_positions.py。两个实验与 Pilot-11 放在同一父目录，修订前两个实验的目录保留在同级 original/ 下。先执行 SIMPLE-01 再执行 Pilot-12。原始运行脚本、配置和当时的快照仅供追溯。','',
'## 原始推理成本','','本次新增推理消耗为 0。S2 的累计耗时包括旧规则中断与一次补发，原中断未收到用量。S2 的 token 只计已返回的 20 条。','',*table('组','返回数','墙钟秒','输入','思考','正文','总生成','中位秒','MTP 接受率','KV 峰值','抢占','补发')]
for g in r['events']:
    a=r['costs'][g]
    out.append(line(g,a['n'],round(a['wall'],2),a['input'],a['reasoning'],a['content'],a['completion'],round(a['median_s'],2),f"{a['accept']:.2%}" if a['accept']!=None else '—',' / '.join(f'{z:.2%}' for z in a['peak_kv']) if a['peak_kv'] else '—',a['preempt'] if a['preempt']!=None else '—',a['resends']))
if not p12:out+=['',prev[prev.index('### S2 中断和补发'):prev.index('## 请求核验与服务配置')]]
out+=['','## 逐轨迹一致度','',*table('轨迹',*p)]
for k in sorted(logs):out.append(line(f'[{k}](OUT/SIDE_BY_SIDE/{k}.md)',*[fmt(x['by_trajectory'][k]['overall']) for x in p.values()]))
write('REPORT.md','\n'.join(out)+'\n')

