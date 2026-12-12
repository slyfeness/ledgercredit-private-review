from pathlib import Path
import sys,json,re
sys.path.insert(0,'A')
import m2ind as M
rows=[]
for t in M.CASES:
 tr=M.load_traj('A/inputs',t)
 seg=M.N.segments(tr)
 for k,s in enumerate(tr['stages'],1):
    v=dict(t=t,k=k,pre_mismatch=bool(s['pre'] and M.N.clean(s['pre']).strip()!=seg[f'T{k-1}'].strip()),closing_content_chars=len(re.sub(r'<tool_call>.*?</tool_call>','',s['after'].partition('</tool_call>')[2],flags=re.S).strip()),tool_markup=s['after'].count('<tool_call>'),pre_tool_markup=s['pre'].count('<tool_call>'))
    rows.append(v)
print({k:sum(x[k] for x in rows) for k in v if k!='t'})
print([(x['t'],x['k']) for x in rows if x['pre_mismatch'] or x['closing_content_chars']][:20])
Path('RAW_BOUNDARY.json').write_text(json.dumps(rows,indent=1)+'\n')

