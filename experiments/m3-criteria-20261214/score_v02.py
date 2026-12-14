import json,re,os,sys,glob,collections
Z,OUTDIR=sys.argv[1],sys.argv[2]   # Z=extracted zip dir, OUTDIR=dir with group subdirs of BCPNEW20_XX.md
# row -> call round
rowR={};finalR={}
for f in glob.glob(os.path.join(Z,'judge_inputs','*.md')):
    t=os.path.basename(f)[:-3]; s=open(f,encoding='utf-8').read(); m={}
    for k,r in re.findall(r'\|\s*S(\d+)\s*/\s*R(\d+)',s): m[int(k)]=int(r)
    rowR[t]=m; finalR[t]=max(m.values())+1 if m else 1
CN={'一':1,'二':2,'三':3,'四':4,'1':1,'2':2,'3':3,'4':4}
def unit(t,pos):
    p=pos.replace(' ','')
    if re.search(r'终局|末尾|Final|TERMINAL|交卷',p) and not re.match(r'S\d',p): return f'R{finalR[t]}'
    m=re.match(r'S(\d+)(?:[:：\-]?C?|第)?([一二三四1-4])?',p)
    if not m: return None
    k=int(m.group(1)); c=CN.get(m.group(2) or '',0)
    if c==0:
        c=4 if re.search(r'第四列|C4|-4',p) else (3 if re.search(r'第三列|C3|-3',p) else 2)
    if k not in rowR[t]: return None
    return f'R{rowR[t][k]+1}' if c==4 else f'S{k}'
REF=[];PEND=[]
for l in open(os.path.join(Z,'M3_reference_events.jsonl'),encoding='utf-8'):
    d=json.loads(l); t=d['trace_id']
    for lst,dst in ((d['candidate_events'],REF),(d['pending_events'],PEND)):
        for e in lst:
            if e['position']=='TERMINAL': u=f'R{finalR[t]}'
            elif str(e.get('column'))=='4': u=f"R{e['generation_round']}"
            else: u=e['m2_row']
            dst.append(dict(t=t,k=e['label'],need=e['requirement'],u=u))
LAB=('P-ret','P-use','E','O','W')
def load(g):
    out=[];bad=0
    for f in sorted(glob.glob(os.path.join(OUTDIR,g,'*.md'))):
        t=os.path.basename(f)[:-3]
        for line in open(f,encoding='utf-8'):
            if not line.startswith('|'): continue
            c=[x.strip() for x in line.strip().strip('|').split('|')]
            if not c or c[0] not in LAB: continue
            pc=next((x for x in c[2:] if re.match(r'\s*(S\d+|终局|末尾|Final|最终)',x)),None)
            u=unit(t,pc) if pc else None
            if u is None: bad+=1; u='?'
            ids=re.findall(r'C\d+',c[1]) if c[0].startswith('P') else [c[1]]
            for nd in ids or [c[1]]: out.append(dict(t=t,k=c[0],need=nd,u=u))
    seen=set();o2=[]
    for p in out:
        if p['k']=='W':
            if (p['t'],p['u']) in seen: continue
            seen.add((p['t'],p['u']))
        o2.append(p)
    X=os.environ.get('EXCL','').split(',')
    return [p for p in o2 if p['t'][-2:] not in X],bad
def match(P,R):
    used=set();hit={}
    for strict in (True,False):
        for i,r in enumerate(R):
            if i in hit: continue
            for j,p in enumerate(P):
                if j in used: continue
                if p['t']==r['t'] and p['k']==r['k'] and p['u']==r['u'] and (not strict or r['need'] in p['need'] or p['need'] in r['need']):
                    used.add(j);hit[i]=j;break
    return hit,used
groups=sys.argv[3:]
_X=os.environ.get('EXCL','').split(',');REF=[r for r in REF if r['t'][-2:] not in _X];PEND=[r for r in PEND if r['t'][-2:] not in _X]
print('参考（不含待定）:',collections.Counter(r['k'] for r in REF),' 待定:',len(PEND))
for g in groups:
    P,bad=load(g); hit,used=match(P,REF); 
    # neutral = predictions matching pending
    rest=[p for j,p in enumerate(P) if j not in used]; ph,pu=match(rest,PEND)
    neu_idx={j for j in pu}
    print(f'#### {g}  无法定位行 {bad}')
    T=[0,0,0,0]
    for k in LAB+('ALL',):
        R=[i for i,r in enumerate(REF) if k=='ALL' or r['k']==k]
        rc=sum(1 for i in R if i in hit)
        pred=[j for j,p in enumerate(P) if k=='ALL' or p['k']==k]
        tp=sum(1 for j in pred if j in used)
        rk=[j for j,p in enumerate(rest) if (k=='ALL' or p['k']==k) and j in neu_idx]
        den=len(pred)-len(rk)
        print(f'  {k:5s} 召回 {rc:3d}/{len(R):<3d}={rc/max(len(R),1):.2f}  准确率 {tp:3d}/{den:<3d}={tp/max(den,1):.2f}  (中性 {len(rk)})')
    if os.environ.get('SHOW'):
        for i,r in enumerate(REF):
            if i not in hit: print('   MISS',r['t'][-2:],r['k'],r['need'],r['u'])
        for j,p in enumerate(rest):
            if j not in neu_idx: print('   EXTRA',p['t'][-2:],p['k'],p['need'],p['u'])
if os.environ.get('AGREE'):
    def keys(g):
        P,_=load(g); return {(p['t'],p['k'],p['need'],p['u']) for p in P}
    for a,b in [('N17-1','N17-2'),('N14-1','N14-2')]:
        A,B=keys(a),keys(b)
        print(a,b,'一致度',f'{len(A&B)/len(A|B):.2f}', {k:f"{len({x for x in A&B if x[1]==k})/max(len({x for x in A|B if x[1]==k}),1):.2f}" for k in LAB})
