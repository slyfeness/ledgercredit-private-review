from build import *
from parse import TYPES
r=read('STATS.json')
cfg=read('CONFIG.json')
gate=read('SPLIT_AUDIT.json')
def pc(x):return '—' if x is None else f'{x:.2%}'
def line(*x):return '| '+' | '.join(map(str,x))+' |'
def table(*x):return ['',line(*x),line(*['---']*len(x))]
def duo(scope):return '、'.join(pc(m['ratio']) for m in r[scope]['jaccard'].values())
s=[f"按事件键粗算，17 条训练集轨迹上 N17、N14 的两遍一致度分别为 {duo('train17')}，补入 3 条后全量分别为 {duo('all20')}。",'',
'## 样本核对','',
'固定切分文件为项目内的 '+chr(96)+'chain-v11-20261124-89561ca1/split.json'+chr(96)+'，SHA-256 为 '+chr(96)+gate['sha256']+chr(96)+'。只按 train 字段的 664 个唯一 ID 核对，和 BCP_SPLIT_INDEX.json 的文件哈希一致。使用用户给定的编号对应关系和冻结输入。未打开原始轨迹或测试分片。',
*table('输入','query_id','范围')]
for k,v in gate['outside_train'].items():s.append(line(k,v,'不在训练集名单，用户同意仅用于本次 Judge 评测'))
s+=['','## 两遍一致度与事件数',*table('样本','对照','交集','并集','粗算 Jaccard')]
for name,x in r.items():
    for pair,v in x['jaccard'].items():
        s.append(line(x['trajectories'],pair,v['n'],v['d'],pc(v['ratio'])))
s+=['','在各轨迹内按标签、需求 ID 和去掉空白的发生位置原文取集合，分别累加交集与并集，再相除。未做位置映射。事件总数保留重复记录，STATE 单列。N17 按提示词将首栏为“无”的表格行单存为占位，不计入事件和非法标签。',*table('样本','组',*TYPES,'事件合计','STATE','占位','解析失败','非法标签')]
for x in r.values():
    for g,c in x['counts'].items():
        s.append(line(x['trajectories'],g,*[c[k] for k in (*TYPES,'total','states','placeholders','failed','invalid')]))
extras=[(g,k,[x['line'] for x in read(P('PARSED',g,k+'.json'))['other_table']]) for g in groups for k in logs]
extras=[(g,k,lines) for g,k,lines in extras if lines]
for g,k,lines in extras:
    s+=['',f'{g} 的 {k} 另有一张非事件表，表头及数据行在原文 {lines} 行。已在 PARSED 中单列为 other_table，不计事件和解析失败。']
s+=['','位置写法会影响粗算结果。例如 S 序号后带有 /R…/e… 的位置与只写 S 序号和列号的位置不会自动匹配。本次未做语义核对。']
s+=['','## 运行成本',*table('样本','实际请求','墙钟秒','思考 token','正文 token','生成合计','中位秒','MTP 接受率','两副本 KV 峰值','抢占')]
for x in r.values():
    v=x['cost']
    s.append(line(x['trajectories'],v['n'],round(v['wall'],2),v['reasoning'],v['content'],v['completion'],round(v['median_s'],2),pc(v['acceptance']),' / '.join(map(pc,v['kv'])),v['preempt']))
s+=table('样本','截断','空正文','标记异常','重发','长生成')
for x in r.values():
    v=x['cost'];s.append(line(x['trajectories'],*[v[t] for t in ('truncated','empty','marker_anomaly','resends','long')]))
if v['issues']:
    s+=table('组','轨迹','请求序号','结束原因','思考 token','正文 token','标记数','耗时秒','异常')
    for a in v['issues']:
        s.append(line(a['group'],a['key'],a['attempt'],a['finish'],a['reasoning'],a['content'],len(a['markers']),round(a['elapsed_s'],2),','.join(a['issues']) or '—'))
t=cfg['telemetry']
s+=['',f"默认配置＝M3-ENG-01 B。作业步 214928.{cfg['step']} 同服先发 68 条（每副本 34），服务空闲后再发 12 条（每副本 6）。四组各用独立盐。两批墙钟分别为 {t['train17']['elapsed']:.2f}、{t['extra3']['elapsed']:.2f} 秒。全量墙钟包含两批之间的核验，均不含加载。思考与正文分开重新分词，总生成使用服务端计数。停服后四卡 {cfg['gpu_idle_mib']} MiB。",'',
'[切分核对](SPLIT_AUDIT.json) · [请求核对](REQUEST_AUDIT.json) · [解析结果](PARSED/) · [统计](STATS.json) · [配置](CONFIG.json)']
P('REPORT.md').write_text('\n'.join(s)+'\n',encoding='utf-8')
print(s[0])
