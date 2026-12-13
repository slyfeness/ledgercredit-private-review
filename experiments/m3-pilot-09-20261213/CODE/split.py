"""Lossless row log plus literal projections into the two Pilot-08 tables."""
import re
from collections import Counter
from mapping import locate,tables
HEADER='记录类型 需求ID 候选或关系 真实发生位置 h s 具体行为或变化 证据及历史位置 成立依据'.split()
EVENTS={'P-ret','P-use','E','O','W'}
STATES={'P-ret','P-use','STATE'}
FIELDS={'events':('标签 需求ID 候选或关系 具体行为 行为所在行及列 相关证据或历史行动位置 成立理由'.split(),(0,1,2,6,3,7,8)),
        'states':('需求ID 候选或关系 对应行及列 充分依据h 有据确认s 变化依据'.split(),(1,2,3,4,5,8))}
def render(cells):
    return '| '+' | '.join(cells)+' |'
def convert(body,log):
    lines=[];issues=[];headers=[]
    projections={s:[] for s in FIELDS}
    exact={};by_slot={};by_state={}
    def flag(code,**detail):
        issues.append(dict(line=i,code=code,**detail))
    for i,line in enumerate(body.splitlines(),1):
        s=line.strip()
        if not s:continue
        record=dict(line=i,raw=line)
        lines.append(record)
        if '|' not in s:
            flag('outside_table')
            continue
        cells=[x.strip() for x in re.split(r'(?<!\\)\|',s.removeprefix('|').removesuffix('|'))]
        record['cells']=cells
        if all(re.fullmatch(r':?-+:?',x) for x in cells):
            if len(cells)!=9:flag('separator_width')
            continue
        if cells[0]=='记录类型':
            headers.append(i)
            if cells!=HEADER:flag('header_mismatch')
            if len(headers)>1:flag('multiple_headers')
            continue
        if len(cells)!=9:
            flag('missing_fields' if len(cells)<9 else 'extra_fields',width=len(cells))
            continue
        kind,need,obj,where,h,st,behavior,history,reason=cells
        missing=[k for k,v in zip(HEADER,cells) if not v]
        if missing:flag('blank_fields',fields=missing)
        if kind not in EVENTS|STATES:flag('invalid_type')
        if kind in STATES:
            if h not in ('0','1','未知') or st not in ('0','1','未知'):flag('invalid_state')
            if h=='0' and st=='1':flag('inconsistent_state')
        elif kind in EVENTS and (h,st)!=('-','-'):flag('invalid_nonstate_fields')
        loc=locate(where,log)
        record['location']=loc
        for issue in loc['issues']:flag(issue)
        key=tuple(cells)
        if key in exact:flag('duplicate_record',previous=exact[key])
        exact.setdefault(key,i)
        if loc['unit']:
            slot=(kind,need,obj,loc['unit'],behavior)
            if slot in by_slot and by_slot[slot][1]!=key:flag('repeated_slot',previous=by_slot[slot][0])
            by_slot.setdefault(slot,(i,key))
            if kind in STATES:
                state_key=(need,obj,loc['unit'])
                old=by_state.setdefault(state_key,(i,h,st,kind))
                if (h,st)!=old[1:3]:flag('different_states_same_unit',previous=old[0])
                elif old[0]!=i:flag('repeated_state_same_unit',previous=old[0])
        for section,keep in [('events',EVENTS),('states',STATES)]:
            if kind in keep:
                projections[section].append((record,[cells[j] for j in FIELDS[section][1]]))
    if not headers:issues.append(dict(line=None,code='missing_header'))
    md=[]
    for section,title in [('events','信用事件表'),('states','需求状态表')]:
        labels=FIELDS[section][0]
        md.extend(['## '+title,'',render(labels),render(['---']*len(labels))])
        for rec,cells in projections[section]:
            md.append(render(cells))
            rec[section+'_line']=len(md)
        md.append('')
    text='\n'.join(md)+'\n'
    mapped=tables(text,log)
    for section in FIELDS:
        index={r[section+'_line']:(r,c) for r,c in projections[section]}
        for item in mapped[section]:
            origin,expected=index[item['line']]
            assert item['cells']==expected and item['location']==origin['location']
            item.update(source_line=origin['line'],original_cells=origin['cells'])
        if len(mapped[section])!=len(index):
            issues.append(dict(code='compat_readback',line=None,section=section))
    return text,mapped,dict(rows=lines,headers=headers,issues=issues,counts=dict(Counter(x['code'] for x in issues)),projected={k:len(v) for k,v in projections.items()})

