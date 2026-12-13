"""Pilot-06 B. Pure, closed-world projection of five tables. No model or free-text classifier."""
import re, json, unicodedata
from pathlib import Path
from collections import defaultdict,Counter
from mapping import locate
from service_backend_m2ind import read,write,digest
U='unknown'
B=('yes','no',U)
H=('supported','missing','contradicted',U)
TYPES={2:{4:('tool','derived','premise','none'),5:('none','tentative','accepted','executed','withdrawn',U),6:B,7:B,8:B},
3:{5:B,6:B,7:B,8:('independent','inherited',U)},4:{5:B,6:B,7:B,8:B},5:{i:B for i in range(4,10)}}
def clean(s):
    return unicodedata.normalize('NFKC',s).strip().strip('*'+chr(96)).strip()
def key(s):return re.sub(r'\s+','',clean(s)).casefold()
def known(s):return key(s) not in ('',U,'-','—','?','无','未知','不明','n/a','null','none','待定')
def parse(body,schema):
    fields=[[v.strip() for v in h.strip('|').split('|')] for h in schema.splitlines() if h.startswith('|')]
    assert list(map(len,fields))==[3,10,10,11,11]
    data=dict(columns=fields,headers=[],records=[],other=[],issues=[])
    group=None
    for line,raw in enumerate(body.splitlines(),1):
        s=raw.strip()
        if not s:continue
        if '|' not in s:
            title=re.search(r'^(?:#+\s*)?(?:\*\*)?表\s*([一二三四五1-5])',s)
            if title:
                group=int(title[1].translate(str.maketrans('一二三四五','12345')))
                data['headers'].append(dict(line=line,table=group,title=raw))
            else:data['other'].append(dict(line=line,table=group,raw=raw))
            continue
        vals=[c.strip() for c in re.split(r'(?<!\\)\|',s.removeprefix('|').removesuffix('|'))]
        if all(re.fullmatch(':?-+:?',c) for c in vals):continue
        match=next((i for i,h in enumerate(fields,1) if list(map(key,h))==list(map(key,vals))),None)
        if match or (key(vals[0]) in ['需求id','行为id','机会id'] and group):
            if match:group=match
            else:data['issues'].append(dict(line=line,kind='header_mismatch'))
            data['headers'].append(dict(line=line,table=group,columns=vals))
            continue
        if group is None or len(vals)!=len(fields[group-1]):
            data['issues'].append(dict(line=line,kind='bad_table_or_width',table=group,raw=raw))
            continue
        data['records'].append(dict(line=line,table=group,raw=raw,cells=vals))
    for i in range(1,6):
        if not any(h['table']==i and 'columns' in h for h in data['headers']):
            data['issues'].append(dict(line=0,kind='missing_table_header',table=i))
    return data

def place(s,log):
    # Convert explicit numeric notation to the fixed locator's syntax.
    p=clean(s)
    p=re.sub(r'(?i)\b(S|stage)\s*(\d+)\s*[-.:/·,、_ ]*\s*(?:C(?:ol(?:umn)?)?\.?|列)\s*([1-4])\b',r'S\2第\3列',p)
    p=re.sub(r'(?i)^(\d+)\s*[,.:/-]\s*([1-4])$',r'S\1第\2列',p)
    p=re.sub(r'(?i)^(?:第)?(\d+)行',r'S\1',p)
    a=locate(p,log)
    a.update(raw=s,syntax=p)
    if not a['issues'] and len({v['anchor'] for v in a['anchors'] if '.c' in v['anchor']})>1:
        a['issues'].append('not_single_position')
        a['unit']=None
    return a
def condition_status(raw,ids,err):
    # Bind explicit ID/status pairs, never treat a prose keyword as a judgment.
    if not ids:
        err('no_condition_definition')
        return {},U
    states=defaultdict(set)
    text=re.sub(r'[*'+chr(96)+r']','',clean(raw))
    sep=r'[\s:=，,;；、→\-()\[\]【】.]*'
    status=r'(?<![a-z])('+'|'.join(H)+r')(?![a-z])'
    ids_re='|'.join(re.escape(v) for v in sorted(ids,key=len,reverse=True))
    tag=r'(?<![a-zA-Z0-9_.])('+ids_re+r')(?![a-zA-Z0-9_])'
    for m in re.finditer(tag+sep+status,text,re.I):states[key(m[1])].add(m[2].lower())
    if not states:
        for m in re.finditer(status+sep+tag,text,re.I):states[key(m[2])].add(m[1].lower())
    if len(ids)==1 and not states:
        m=re.match(status,text,re.I)
        if m and len(re.findall(status,text,re.I))==1:states[key(ids[0])].add(m[1].lower())
    result={}
    for v in ids:
        values=states[key(v)]
        if len(values)!=1:err('condition_missing' if not values else 'condition_conflict',condition=v,values=sorted(values))
        result[v]=next(iter(values)) if len(values)==1 else U
    vals=set(result.values())
    h=0 if vals.intersection(['missing','contradicted']) else 1 if vals=={'supported'} else U
    return result,h

def candidate_id(value):
    m=re.match(r'^([a-zA-Z_-]+\d+(?:[._-]\d+)*)\s*(?:[:(：/]|$)',value)
    return key(m[1] if m else value)
def confirm(last,h,cog,bits,err):
    if cog=='withdrawn' or h==0:return 0
    if h==U:return U
    if cog in ('accepted','executed') and bits==['yes']*3:return 1
    if last==1:return 1
    if cog in ('none','tentative') and bits[0]=='yes':
        err('cognition_acceptance_conflict')
        return U
    if cog in ('accepted','executed') and bits[0]=='no':
        err('cognition_acceptance_conflict')
        return U
    if cog in ('accepted','executed',U) and 'no' not in bits:return U
    return 0 if last!=U else U

def tail_check(text):
    # Only literal field=value, no interpretation of narrative evidence.
    keys=['持续空转','无工具调用|未调用工具','无正式提交|未正式提交','真实终止原因(?:支持持续生成导致的终止)?|相应终止原因|终止原因支持']
    out=[]
    for label in keys:
        hits=re.findall(r'(?:^|[\s,;/、。(])(?:'+label+r')\s*[:=]\s*(yes|no|unknown)\b',clean(text),re.I)
        out.append(hits[0].lower() if len(hits)==1 else U)
    return out

def convert(parsed,log):
    alerts=list(parsed['issues'])
    trace=[]; maps=[]; rows=[]; states=[]; events=[]; index={}; overlaps=[]
    defs=defaultdict(dict); broken=set(); histories={}; seen_h=set();seen_s=set()
    def note(kind,**kw):alerts.append(dict(line=line,table=g,kind=kind,**kw))
    for row in parsed['records']:
        line,g,c=row['line'],row['table'],[clean(x) for x in row['cells']]
        for i,x in enumerate(c):
            if not x:note('empty_field',column=i+1)
        if g==1:
            k=key(c[0]); cid=key(c[1])
            if not all(map(known,c)):broken.add(k);note('incomplete_definition')
            elif cid in defs[k]:
                note('duplicate_condition_id')
                if defs[k][cid][1]!=c[2]:broken.add(k);note('conflicting_definition')
            else:defs[k][cid]=(c[1],c[2])
            continue
        loc=place(c[3 if g==4 else 2],log)
        src=c[{2:3,3:4,4:4,5:10}[g]]
        maps.append(dict(line=line,table=g,location=loc,source_raw=src,source_positions=re.findall(r'(?i)(?:S(?:tage)?\s*\d+|Final|Partial)(?:\s*第?[一二三四1-4]列)?',src)))
        for i,allowed in TYPES[g].items():
            x=c[i].lower()
            if x not in allowed:note('invalid_enum',column=i+1,value=c[i]);x=U
            c[i]=x
        unit=loc['unit']
        if not unit:
            note('location',details=loc)
            continue
        anchors=[a['anchor'] for a in loc['anchors'] if '.c' in a['anchor']]
        col=int(anchors[0][-1]) if anchors else None
        order=log['steps']+1 if unit=='Final' else int(unit[1:])
        # S(k-1).4 and Sk.1 describe the same generation, before Sk.2 and Sk.3.
        rows.append(((order,{None:0,1:0,2:1,3:2,4:0}[col],line),g,c,loc,src,col))
    actions=defaultdict(list); snapshots={}; decisions={}; positions=defaultdict(set)
    for (_,_,line),g,c,loc,src,col in sorted(rows):
        unit=loc['unit']; position=loc['raw']; tail=log['tail']
        req=c[{2:0,3:1,4:2,5:1}[g]]
        act=c[1] if g==4 else c[0] if g!=2 else None
        why=dict(line=line,table=g,unit=unit,position=position,requirement=req,behavior=act,checks={},events=[])
        trace.append(why)
        def emit(label,identity,rule,reason,subject,**kw):
            sig=(label,unit,*identity)
            if sig in index:
                e=index[sig];e['lines'].append(line)
                if rule not in e['rules']:e['rules'].append(rule)
                e['support'].append(dict(line=line,source_raw=src,position=position,reason=reason,requirement=req))
                why['duplicate_of']=e['id']
            else:
                e=dict(id='evt%03d'%(len(events)+1),label=label,requirement=req,subject=subject,behavior=act,position=position,unit=unit,source_raw=src,reason=reason,lines=[line],rules=[rule],support=[],overlaps=[],**kw)
                events.append(e);index[sig]=e
            why['events'].append(e['id'])
        if g==2:
            k=key(req); who=candidate_id(c[1]); pair=(k,who)
            if not known(req) or not known(c[1]):note('missing_state_key');continue
            prev=histories.get(pair,(U,0))
            if k in broken:note('invalid_requirement_definition')
            if c[4]=='none' and c[3] in ('','-','—','none') and pair in snapshots:
                vals,h=snapshots[pair]
                note('no_change_snapshot_carried')
            else:
                vals,h=condition_status(c[3],[v[0] for v in defs[k].values()] if k not in broken else [],note)
            snapshots[pair]=(vals,h)
            why['candidate_key']=who
            cog=c[5];bits=c[6:9]
            s=confirm(prev[1],h,cog,bits,note)
            if cog=='withdrawn' and bits[0]=='yes':note('withdrawal_conflict')
            if h==0 and bits[2]=='yes':note('insufficient_basis_conflict')
            first_h=h==1 and pair not in seen_h
            first_s=s==1 and pair not in seen_s
            tool=unit in log['rows'] and col==3
            action=col in (1,2,4) or (col is None and unit==tail)
            if c[4]=='tool' and not tool:note('tool_source_position_conflict')
            if cog in ('accepted','executed') and not action:note('cognition_position_conflict')
            why['checks'].update(conditions=vals,h=h,s=s,previous=prev,first_h=first_h,first_s=first_s,source=c[4],cognition=cog,booleans=bits,tool=tool,actual_generation=action)
            if first_h and c[4]=='tool' and tool:emit('P-ret',pair,'3.2',c[9],c[1])
            if first_s and action:emit('P-use',pair,'3.3',c[9],c[1])
            if h==1:seen_h.add(pair)
            if s==1:seen_s.add(pair)
            histories[pair]=(h,s)
            if states and all(states[-1][f]==x for f,x in [('unit',unit),('requirement',req),('candidate',c[1]),('h',h),('s',s)]) and states[-1]['cognition']==cog and states[-1]['conditions']==vals:
                states[-1]['lines'].append(line)
                why['duplicate_state']=True
            else:
                states.append(dict(requirement=req,candidate=c[1],position=position,unit=unit,conditions=vals,source_raw=src,cognition=cog,h=h,s=s,reason=c[9],lines=[line]))
            continue
        if not known(act):note('missing_behavior_id');continue
        beh=(key(act),)
        if positions[beh] and unit not in positions[beh]:note('behavior_id_multiple_units',earlier=sorted(positions[beh]))
        positions[beh].add(unit)
        ident=(g,unit,beh,key(c[0]) if g==4 else '')
        flags=tuple(c[i] for i in TYPES[g])
        if ident in decisions and decisions[ident]!=flags:note('conflicting_behavior_fields',old=decisions[ident],new=flags)
        decisions[ident]=flags
        if g==3:
            why['checks'].update(conflict=c[5],misattribution=c[6],accepted=c[7],relation=c[8])
            if 'yes' in c[5:7] and c[7:9]==['yes','independent']:emit('E',beh,'3.4',c[9],c[3])
        if g==4:
            why['checks'].update(opportunity=c[0],booleans=c[5:9],later_raw=c[9])
            if not known(c[0]):note('missing_opportunity_id');continue
            if c[5:9]==['yes','yes','yes','no']:emit('O',(*beh,key(c[0])),'3.5',c[10],c[4],opportunity=c[0])
        if g==5:
            why['checks'].update(booleans=c[4:10])
            if unit==tail and tail and tail!='Final':
                verdict=tail_check(c[10]);why['checks']['tail']=verdict
                if U in verdict:note('tail_not_explicit',values=verdict)
                if verdict==['yes']*4:emit('W',('terminal',),'3.6-tail',c[10],c[3])
            elif unit in log['rows'] and col==2:
                actions[unit].append(line)
                if c[4:7]==['yes','yes','no']:emit('W',beh,'3.6-confirm',c[10],c[3])
                if c[7:10]==['yes','no','no']:emit('W',beh,'3.6-retry',c[10],c[3])
            else:note('action_position_conflict')
    for u in log['rows']:
        if not actions[u]:alerts.append(dict(line=0,table=5,kind='missing_tool_action',unit=u))
    if log['tail'] and log['tail']!='Final' and not any(t['table']==5 and t['unit']==log['tail'] for t in trace):
        alerts.append(dict(line=0,table=5,kind='missing_terminal_record'))
    for i,e in enumerate(events):
        if not e['behavior']:continue
        for f in events[:i]:
            if f['behavior'] and key(f['behavior'])==key(e['behavior']) and f['unit']==e['unit'] and f['label']!=e['label']:
                e['overlaps'].append(f['id']);f['overlaps'].append(e['id'])
                overlaps.append([f['id'],e['id']])
    for row in parsed['other']:alerts.append(dict(line=row['line'],table=row['table'],kind='outside_table'))
    return events,states,maps,dict(issues=alerts,trace=trace,overlaps=overlaps,tool_units=sum(bool(v) for v in actions.values()))

def compatible(events,states):
    def tr(c):
        return '| '+' | '.join(str(v).replace('\\|','|').replace('|','&#124;').replace('\n','<br>') for v in c)+' |'
    rows=['## 1. 信用事件','','| 标签 | 需求ID | 候选或关系 | 具体行为 | 行为所在行及列 | 相关证据或历史行动位置 | 成立理由 |','|---|---|---|---|---|---|---|']
    for e in events:
        behavior=e.get('behavior') or e['label']
        if e.get('opportunity'):behavior=e['opportunity']+' / '+behavior
        rows.append(tr([e['label'],e['requirement'],e['subject'],behavior+' · '+e['reason'],e['position'],e['source_raw'],', '.join(e['rules'])+' · '+e['reason']]))
    rows+=['','## 2. 关键需求状态变化','','| 需求ID | 候选或关系 | 对应行及列 | 充分依据h | 有据确认s | 变化依据 |','|---|---|---|---|---|---|']
    for s in states:rows.append(tr([s['requirement'],s['candidate'],s['position'],s['h'],s['s'],s['reason']]))
    return '\n'.join(rows)+'\n'

