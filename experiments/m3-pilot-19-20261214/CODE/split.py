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
def moment(loc,log):
    """Generation before call, tool call, then delivery. C4 aliases next generation."""
    if loc['issues'] or not loc['unit']:return None
    times=set()
    for anchor in loc['anchors']:
        point=anchor['anchor']
        m=re.fullmatch(r'S(\d+)\.c([1234])',point)
        if m:
            row,col=map(int,m.groups())
            times.add((row, col) if col<4 else (row+1,1))
        else:
            times.add((log['steps']+1,1) if loc['unit']==log['tail'] else (int(loc['unit'][1:]),1))
    return next(iter(times)) if len(times)==1 else None

def resolve(lines,log,issues,projections):
    import unicodedata
    from itertools import groupby
    def warn(r,code,**kw):issues.append(dict(line=r['line'],code=code,**kw))
    pending=[];seen_names={};highest={}
    for r in lines:
        if 'location' not in r:continue
        kind,need,obj,where,h,s,*_=r['cells']
        if kind not in STATES|EVENTS:continue
        loc=r['location']
        time=moment(loc,log)
        if loc['unit'] and time is None:warn(r,'multiple_moments')
        if not time and not loc['issues'] and not loc['unit']:warn(r,'missing_unit')
        key=(need,obj)
        valid=all(x not in ('','-','—') for x in key)
        if not valid:warn(r,'missing_state_key')
        if valid:
            # Warnings only. No normalization is used to look up a state.
            fingerprint=need,''.join(unicodedata.normalize('NFKC',obj).casefold().split())
            first=seen_names.setdefault(fingerprint,(obj,r['line']))
            if first[0]!=obj:warn(r,'candidate_identifier_variation',previous=first[1])
        if kind in STATES and time and valid:
            if key in highest and time<highest[key][0]:warn(r,'state_order_conflict',previous=highest[key][1])
            highest[key]=max(highest.get(key,(time,r['line'])),(time,r['line']))
        pending.append((time,key,valid,r))
    current={};credits={};history=[]
    pending.sort(key=lambda t:(t[0] is None,t[0],t[3]['line']))
    for tm,items in groupby(pending,key=lambda t:t[0]):
        batch=list(items)
        # Simultaneous, contradictory explicit changes cannot be ordered by guesswork.
        explicit={};p_events={}
        for _,key,valid,r in batch:
            kind,_,_,_,h,s,*_=r['cells']
            if tm and valid:
                if kind=='STATE':explicit.setdefault(key,set()).add((h,s))
                if kind in ('P-ret','P-use'):p_events.setdefault(key,set()).add(kind)
        for time,key,valid,r in batch:
            kind,need,obj,where,h,s,*_=r['cells']
            before=current.get(key,('0','0')) if time and valid else None
            after=before
            applied=False
            if before is not None and kind in STATES:
                if kind in ('P-ret','P-use'):
                    old=credits.setdefault((key,kind),r['line'])
                    if old!=r['line']:warn(r,'duplicate_contribution',previous=old)
                    if kind=='P-ret' and (key,'P-use') in credits:warn(r,'ret_after_use')
                ex=explicit.get(key,set())
                pe=p_events.get(key,set())
                conflict=len(ex)>1 or any((pe and a!='1') or ('P-use' in pe and b!='1') for a,b in ex)
                if conflict:
                    warn(r,'conflicting_state_at_same_time')
                elif kind=='STATE':
                    if h in ('0','1','未知') and s in ('0','1','未知') and (h,s)!=('0','1'):
                        after=(h,s);applied=True
                        if after==before:warn(r,'unchanged_state')
                else:
                    after=('1',before[1] if kind=='P-ret' else '1');applied=True
                if applied:current[key]=after
            def pair(value):return dict(h=value[0],s=value[1]) if value is not None else None
            entry=dict(line=r['line'],raw=r['raw'],kind=kind,need=need,candidate=obj,where=where,
                       unit=r['location']['unit'],time=list(time) if time else None,
                       before=pair(before),after=pair(after),applied=applied)
            r['transition']=entry
            history.append(entry)
            if kind in STATES:
                cells=[r['cells'][j] for j in FIELDS['states'][1]]
                if applied:cells[3:5]=after
                elif kind!='STATE':cells[3:5]=['-','-']
                projections['states'].append((r,cells))
    for r in history:r['issues']=[e['code'] for e in issues if e['line']==r['line']]
    return history

def convert(body,log):
    lines=[];issues=[];headers=[]
    projections={s:[] for s in FIELDS}
    exact={};by_slot={}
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
        if kind=='STATE':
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
        if kind in EVENTS:projections['events'].append((record,[cells[j] for j in FIELDS['events'][1]]))
    history=resolve(lines,log,issues,projections)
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
    return text,mapped,dict(history=history,rows=lines,headers=headers,issues=issues,counts=dict(Counter(x['code'] for x in issues)),projected={k:len(v) for k,v in projections.items()})


