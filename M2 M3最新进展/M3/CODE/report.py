from build import *
from parse import TYPES
s=read('STATS.json');e=s['events'];z=s['cost'];cfg=read('CONFIG.json')
def line(*x):return '| '+' | '.join('—' if v is None else str(v) for v in x)+' |'
def table(*x):return ['',line(*x),line(*['---']*len(x))]
def pc(v):return '—' if v is None else f'{v:.2%}'
ns=[str(e[g]['total']) for g in groups]
out=[f"Pilot-20 在 BCPNEW20 两遍分别记录 {ns[0]}、{ns[1]} 条事件，在 NEW20C 两遍分别记录 {ns[2]}、{ns[3]} 条，80 条请求合并用时 {z['wall']:.2f} 秒。",
*table('组',*TYPES,'事件合计','独立 STATE','解析失败','非法标签','未映射事件','未映射 STATE')]
prior=json.loads(verified('STATS.json'))['events']
for g in groups:
    prev=g.replace('20','19')
    v=prior[prev]
    out.append(line(prev,*[v['counts'][t] for t in TYPES],*[v[t] for t in ('total','states','failed','invalid','unmapped','unmapped_state')]))
    v=e[g]
    out.append(line(g,*[v['counts'][t] for t in TYPES],*[v[t] for t in ('total','states','failed','invalid','unmapped','unmapped_state')]))
out+=['','B20 复用 Pilot-19 B19 九列表解析器，只保留展示位置。C20 复用 Pilot-19 C19 解析器与 Pilot-11 位置表。未映射事件仍计入事件数，独立 STATE 另列。两遍未合并。']
if any(e[g]['issues'] for g in groups):
    out+=table('组','轨迹','异常','原文行号')
    for g in groups:
        issues={}
        for v in e[g]['issues']:issues.setdefault((v['key'],v['problem']),[]).append(v['line'])
        for (k,typ),ls in issues.items():out.append(line(g,k,typ,', '.join(map(str,ls))))
out+=table('请求数含重发','思考 token','正文 token','总生成 token','单条中位秒','MTP 接受率','两副本 KV 峰值','抢占')
out.append(line(z['n'],z['reasoning'],z['content'],z['completion'],round(z['median_s'],2),pc(z['acceptance']),' / '.join(map(pc,z['kv'])),z['preempt']))
out+=table('截断','空正文','标记异常','重发','长生成')
out.append(line(*[z[k] for k in ('truncated','empty','marker_anomaly','resends','long')]))
if z['issues']:
    out+=table('组','轨迹','尝试','结束原因','思考 token','正文 token','标记数','秒','异常')
    for a in z['issues']:
        out.append(line(a['group'],a['key'],a['attempt'],a['finish'],a['reasoning'],a['content'],len(a['markers']),round(a['elapsed_s'],2),','.join(a['issues']) or '—'))
out+=['',f"默认配置＝M3-ENG-01 B，本轮每副本 40 条，四组分别用盐，同时发出。作业步 214928.{cfg['step']}，停服后四卡 {cfg['gpu_idle_mib']} MiB。墙钟不含加载，思考和正文分别分词，总生成采用服务返回的计数。",'',
'两套输入分别与历史请求逐字节一致。BCPNEW20_09、16、17 对应的 78、92、317 不在训练名单内，仅按授权用于 M3 Judge 评测。','',
'[提示词](PROMPT_M3_PILOT20.md) · [差异](PROMPT_DIFF_P19_P20.txt) · [输入核验](INPUT_AUDIT.json) · [请求核验](REQUEST_AUDIT.json) · [统计及异常原文](STATS.json) · [逐条成本](METRICS/COST.json)']
P('REPORT.md').write_text('\n'.join(out)+'\n',encoding='utf-8')
print(out[0])

