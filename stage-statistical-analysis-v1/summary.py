"""Generate the numerical appendix, including question counts, from the anonymous tables."""
from pathlib import Path
import pandas as pd,numpy as np
p=Path(__file__).resolve().parent
def get(k):
 return pd.read_csv(next((p/('data' if k[:1]=='0' or k.startswith(('recheck','interventions'))else 'results')).glob(k+'.csv')),low_memory=False,keep_default_na=False,na_values=[''])
m,d,s,a,e,g,qz,w=[get(f'0{i}_'+k)for i,k in enumerate(['stage_master','evidence_state','search_action','rollout_outcome','error_source','error_action_edges','review_queue','review_progress'],1)]
b=get('bootstrap');r=get('3A_roots');ss=get('2A_actions');K=get('2B_control');k=K[K.action==1]
out=['# 统计附录','数值由匿名输入和指定程序生成。所有题数在本行内去重。跨行的题可能重复。空格以 — 表示，独立单位少于两题时不报告区间。']
def ac(title):out.append('## '+title)
def note(msg):out.append(msg)
def table(head,vals):
 head=head.split('|')
 def row(xs):
  assert len(xs)==len(head)
  return '| '+' | '.join(str(x) for x in xs)+' |'
 out.append('\n'.join([row(head),row(['---']*len(head))]+[row(v)for v in vals]))
def sub(f):
 yield '全部',f
 for (gg,dd),v in f.groupby(['gen','ds']):yield gg+' '+dd,v
def n(x):return x.q.nunique()
def raw(x):return f'{len(x)} / {n(x)}'
def rate(y):
 z=y.dropna();return f'{int(z.sum())}/{len(z)} · {z.mean():.1%}'if len(z)else'—'
def f(v):return '—'if pd.isna(v)else f'{v:,.2f}'
def desc(x):
 x=x.dropna()
 return '—'if not len(x)else ' / '.join(f(t)for t in [x.mean(),*x.quantile([.25,.5,.75,.95]),x.max()])
def ci(test,met,scale=1,mode='unit'):
 t=b[(b.test==test)&(b.metric==met)&(b.weight==mode)]
 if t.empty:return '—'
 t=t.iloc[0]
 if pd.isna(t.delta):return '—'
 return f(t.delta*scale)+' ['+f(t.lo*scale)+', '+f(t.hi*scale)+']'
ac('00　分母及复核')
note('I 逻辑阶段，II 工具步骤。第 2 批是第一批之内的窗口复核。严格定位为 map 与 audit，同段另含 both。')
table('代际与库|阶段 / 题|原轨迹|复核|同段|严格|检索步骤|删除支 / 有效|保留支 / 有效',
[(l,raw(t),t.traj.nunique(),t.review.count(),t['align'].isin(['map','audit','both']).sum(),t['align'].isin(['map','audit']).sum(),t.action.sum(),*[f'{len(x)} / {x.valid.sum()}'for x in [a[a.sid.isin(t.sid)&(a.arm==aa)]for aa in 'ZK']])for l,t in sub(m)])
table('实验 · 字段|总行 / 题|结构复用|文字提取|原文新增|计算|来源不明|未定标记|新增涉及轨迹',[(str(j)+' · '+z,raw(t),*[(t.origin==c).sum()for c in ['EXISTING_STRUCTURED','EXISTING_TEXT','NEW_REVIEW','COMPUTED','UNKNOWN']],t.unresolved.sum(),t[t.origin=='NEW_REVIEW'].traj.nunique())for(j,z),t in w.groupby(['exp','field'])])
t=w[['exp','traj']].drop_duplicates().traj.value_counts()
note(f'有 {len(qz)} 条轨迹进入最初待查队列。三项分析的字段表合计涉及 {t.sum()} 个实验×轨迹组合，去重 {len(t)} 条，{(t>1).sum()} 条在至少两个实验中出现。复用同一份材料可避免 {t.sum()-len(t)} 次重复建索引。该数不估计节约的人工阅读量。')
qa=pd.concat([get('recheck'),get('recheck_ext')])
table('复读项|记录 / 题|一致|一致率|不一致的首次→复读编码',[(key,raw(t),t.agree.sum(),f'{t.agree.mean():.1%}', '、'.join(f'{a}→{b} × {len(x)}'for(a,b),x in t[t.agree==0].groupby(['y1','y2']))or '—')for key,t in qa.groupby('aspect')])
note('各组的来源列按主字段互斥。未定标记可与任一来源重叠。摘要只统计主字段，复核表及完整分布另列。')
ac('01　证据采用')
t=d[d.suff==1].copy();h=t[t['sample']=='legacy'].copy()
table('范围|需求 / 题|轨迹|立即|延迟 1|延迟 2–3|延迟 ≥4|最终未用',[(l,raw(z),z.traj.nunique(),*[rate(z.delay.eq(c))for c in ['now','one','two3','fourplus','unused']])for l,z in [*sub(h),('补充',t[t['sample']=='added'])]])
note('下表只用原计时样本。误读 E 单列，可与延迟重叠。成本六数依次为均值、P25、中位、P75、P95、最大。')
groups=[('及时',h[h.delay=='now']),('延迟',h[h.lag>0]),('未用',h[h.delay=='unused']),('误读',h[h.error=='E'])]
table('采用|需求 / 题|后缀生成|检索与打开|轮次均值|正确|未交|同需求再取调用 / 词元',[(l,raw(t),desc(t.tailL),desc(t.tailN),f(t.tailR.mean()),rate(t.outcome=='C'),rate(t.outcome=='N'),f'{int(t.reget_search.sum())} / {int(t.reget_L.sum())}') for l,t in groups])
note(f'已用需求的轮次滞后为 {desc(h.lag)}。记录含 {h.related.sum():.0f} 次同目标相关调用，另有 {h.other_goal.sum():.0f} 次其他目标调用。误读后观测到纠正 {rate(h[h.error=="E"].fix.notna())}。')
table('非立即减立即|后缀词元|后缀检索与打开|前两轮词元|前两轮检索与打开',[(l,*[ci('nonprompt_v_now_'+k,c)for c in ['tailL','tailN','w2L','w2N']])for l,k in [('全体','all'),('去 H','without_H'),('均有两轮','equal_exposure')]])
table('按观察范围|切点 / 题|正确率差 pp|未交差 pp|词元差|工具差',[(k,raw(t),*[ci('paired_'+k,c,100 if c in ['C','N']else 1) for c in ['C','N','L','T']])for k,t in pd.concat([get('1B_cuts'),get('2B_natural')]).groupby('view')])
note('legacy 等行为组为采用减未采用。first_decision 为另有首决策标注的可比切点。natural 行是至少一次取证减零取证且已提交，未标明是直接提交还是先回读。')
ac('02　前态、恢复与保留对照')
note('重做率为已知分支内求比例再等权平均。F 与 S 分别是完整重做和同产物，跨代合看仅作近似。3+、4 表示同一条件至少三支、四支均成立。')
table('状态|阶段 / 题|恢复率 % [95%]|恢复 3+ / 4|不重做且答对 3+ / 4|答对且双降 3+ / 4|再限未重做 3+ / 4|再限支持完整 3+ / 4',
 [(name,raw(t),ci('drop_'+name,'re',100),*[rate(t[c+'3'])+' 及 '+str(int(t[c+'4'].sum()))for c in ['rest','skip','win','joint','strict']]) for name,t in ss.groupby('state')])
Z=a[(a.arm=='Z')&(a.valid==1)].merge(s[['sid','state']],on='sid')
table('代·状态|有效支 / 题|完整 F|部分 P|替代 T|未见 N|同产物 S|异产物 D|未定 U',[(i+' '+j,raw(t),*[rate(t.recovery==c) for c in 'FPTNSDU'])for(i,j),t in Z.groupby(['gen','state'])])
table('复现标签|阶段 / 题|旧计引导|生成不含引导|只数 Search|原词元上界',[(l,raw(v),*[rate(v[c])for c in ['winG3','win3','winS3','winUpper3']])for l,v in get('2_history').groupby('legacy')])
table('同 345 中可确认取证前态|阶段 / 题|正确且双降 3+|再限未重做 3+',[(l,raw(v),rate(v.win3),rate(v.joint3))for l,v in ss[ss.legacy.notna()].groupby('state')])
table('保留减删除|切点 / 题|两侧有效支 K / Z|正确率差 pp|生成差|检索与打开差|计入引导后生成差',
 [(l,raw(v),f'{int(v.Kn.sum())} / {int(v.Zn.sum())}',ci(nm,'dC',100),ci(nm,'dL'),ci(nm,'dfetch'),f(v.dLG.mean())) for l,nm,v in [('全部','keep',k)]+[(j,'keep_'+j,v)for j,v in k.groupby('ds')]+[(j,'keep_'+j,v)for j,v in k.groupby('state')]])
table('正确率 × 成本|增且贵|增且省|平且贵|平且省|降且贵|降且省|持平成本或不定',[(nm,*[raw(k[k[c]==v]) for v in ['up_costlier','up_cheaper','flat_costlier','flat_cheaper','down_costlier','down_cheaper','?']])for nm,c in [('生成','cellL'),('取证','cellfetch')]])
note('正确率持平细分（切点 / 题）　'+'　'.join(l+' '+raw(v)for l,v in k[k.dC==0].groupby('tie')))
tests=['S1_v_S0','S2_v_S1','S2_v_S0','i_v_2','v_v_r']
table('前者减后者|阶段 / 题，各组|恢复差 pp|删后正确率差 pp|少生成差|少取证差|完整支持可见支数',[(l,raw(t)+' 与 '+raw(u),ci('drop_'+l,'re',100),ci('drop_'+l,'C',100),ci('drop_'+l,'low'),ci('drop_'+l,'savedN'),str(Z[Z.sid.isin(t.sid)].full_support.count())+' 与 '+str(Z[Z.sid.isin(u.sid)].full_support.count()))for l in tests for z1,z2 in [l.split('_v_')]for key in ['state'if l.startswith('S')else 'vote']for t,u in [(ss[ss[key]==z1],ss[ss[key]==z2])]])
note('i 对 2 为已采用且有核验目标对一般再确认。v 对 r 为缺证时换路对再试。正的“少生成差”表示前者删除后相对原后缀节省更多。')
table('留题验证|切点 / 题|位置|历史|完全重复|三者|再加已获|再加采用|再加需求|最后一步误差变化 [95%]',[(a1+' '+j, str(t.n.iloc[0])+' / '+str(t.q.iloc[0]),*[f'{z:.5f}'for z in t.MAE],ci('cv_'+a1+'_'+j+'_need_v_adoption','loss_diff',100 if j in ['re','dC'] else 1))for(a1,j),t in get('2C_scores').groupby(['arm','y'])])
note('前七个误差列均为原单位 MAE。最后一列 re 与 dC 用百分点。各模型均含库、代际及操作类别。')

ac('03　来源与关联行动')
table('来源|独立来源 / 题|后续可见|可见但无信号|仅部分|明确依赖|跨阶段|错误方向|已纠正|同轮纠正|原 C / W / N',[(j,raw(t),rate(t.opportunity),rate(t.obs_none),rate((t.broad==1)&(t.signal==0)),rate(t.signal),rate(t.cross),rate(t.deviation),rate(t.fix_verified),rate(t.same_fix),' / '.join(str(t.outcome.eq(c).sum()) for c in 'CWN'))for j,t in r.groupby('kind')])
table('范围|来源 / 题|E 明确 / 来源|H 明确 / 来源|错误方向行动|纠错行动',[(l,raw(t),rate(t[t.kind=='E'].signal),rate(t[t.kind=='H'].signal),int(t.drift.sum()),int(t.repair.sum())) for l,t in sub(r)])
table('来源|判断词元可量 / 题|判断长度|错误方向关联轮总量|纠错关联轮总量|方向超过判断|关联超过判断',[(l,raw(t.dropna(subset=['srcL'])),desc(t.srcL),desc(t.drift_L),desc(t.repair_L),rate(t.above),rate(t.above_link))for l,t in [('全部',r),('明确依赖',r[r.signal==1]),('错误方向',r[r.drift>0])]])
table('明确依赖的距离|同轮或同段|1|2–3|4–6|≥7|缺口',[(k,*[raw(v[v[k]==z])for z in ['0','1','2-3','4-6','7+']],raw(v[v[k].isna()]))for k in ['first_bin','last_bin','firstS_bin','lastS_bin','fix_gap_bin','fix_stage_bin']for v in [r[r.signal==1]if k[:3]!='fix'else r[r.fix_verified==1]]])
note('上表 first、last 从判断到首个、最后一个明确行动，S 指阶段，未带 S 指生成轮。fix 两行只统计已确认纠正的来源。')
ct=get('3B_concentration')
table('开销|题数|总计|最大题|前五题合计|去最大题余量',[(i+' '+j,len(t),t.x.sum(),f'{t.x.max()} · {t.share.max():.1%}',f'{t.x.nlargest(5).sum()} · {t.share.nlargest(5).sum():.1%}',t.x.sum()-t.x.max())for(i,j),t in ct[ct.scope=='ALL'].groupby(['view','cost'])])
iv=get('interventions')
table('干预池|来源 / 题|有保留|同边界|静态输入|实际续跑',[(l,raw(t),t.control.sum(),t.same_boundary.sum(),t.inputs.sum(),t.runs.sum())for l,t in iv.groupby('pool')])
it=get('3C_history')
table('历史整段|来源|有效支 / 题|正确|未提交|平均词元|平均取证',[(l+' '+j,t.sid.nunique(),raw(t),rate(t.C),rate(t.N),f(t.L.mean()),f(t.fetch.mean()))for(l,j),t in it[it.valid==1].groupby(['pool','arm'])])
ac('04　稳健性')
table('口径|恢复率差 S2−S0 · pp|题目等权 · pp',[(j,ci(l,'re',100),ci(l,'re',100,'question')) for j,l in [('主结果','drop_S2_v_S0'),('同题','drop_S2_v_S0_question'),('相近位置入选','drop_S2_v_S0_eligible_pos'),('同题且相近位置','drop_S2_v_S0_both')]+[(k,'drop_'+k+'_S2v0')for k in ['I','II','exact_window','strict','clean_guide','no_disputed','single','known4','four_valid','trim_top']]])
table('口径|E 明确依赖 %|H 明确依赖 %|E 方向偏移 %|H 方向偏移 %',[(j,*[ci('sources_'+j+'_kind='+t,c,100) for c in ['signal','deviation'] for t in 'EH'])for j in ['all','strict','follow','later','complete','trim_tool','trim_L','no_dispute']])
table('指标|单位等权|题目等权',[(t+' '+v,ci(t,v,scale),ci(t,v,scale,'question'))for t,v,scale in [('delay_legacy','miss',100),('paired_legacy','C',100),('paired_legacy','L',1),('keep','dC',100),('keep','dL',1),('keep','dfetch',1),('E_minus_H','signal',100)]])
note('差值区间均为 95% 问题聚类百分位区间。原始分子、分母、有效抽样次数与问题数见 results/bootstrap.csv。各方向均保留零和反例。')
(p/'TABLES.md').write_text('\n\n'.join(out)+'\n',encoding='utf8')

