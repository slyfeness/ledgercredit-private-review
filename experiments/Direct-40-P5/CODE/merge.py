from bridge import *
from collections import Counter,defaultdict
def is_new(s):
    return bool(re.fullmatch(r'新增[0-9]*',unicodedata.normalize('NFKC',s or '')))
def jrefs(s):
    return list(dict.fromkeys('J'+x.zfill(3) for x in re.findall(r'(?<![A-Za-z])J(\d+)(?![A-Za-z0-9])',unicodedata.normalize('NFKC',s))))
def combine(n,a,b,js,mp):
    loc=read(f'LOCATIONS/{n}.json')
    slots={x['display']:x for x in loc}
    pos={z['display']:st['display'] for st in loc for z in st['pieces']}
    pos.update({s:s for s in slots})
    needs={u['id'] for u in read(f'NEEDS/{n[:3]}.json')}
    flags=[];formal=[];pending=[];new=[];stage=[];dependencies=[]
    jmap={j['id']:j for j in js}
    links={j:[] for j in jmap}
    def flag(c,src,**kw):flags.append(dict(alias=n,code=c,**{k:src[k] for k in ('phase','stage','line','jid') if k in src},**kw))
    seen=set();by=defaultdict(list)
    for phase,v in [('A',a),('B',b)]:
        for x in v['issues']:flags.append(dict(alias=n,phase=phase,**x))
        for orig in v['rows']:
            r=dict(orig,phase=phase,alias=n)
            s=r['stage'];k=r['kind']
            r['source']=f"{phase}/OUTPUTS/{n}.md#L{r['line']}"
            r['record']=phase+str(r['line'])
            by[(s,phase)].append(r)
            if s not in slots:flag('unknown_stage',r)
            r['J_ids']=jrefs(r['jid']) if phase=='B' else []
            if phase=='B':
                if is_new(r['jid']):
                    if r['jid']!='新增':flag('numbered_new',r)
                    new.append(r)
                    flag('new_judgment',r)
                    if k=='E':flag('new_E',r)
                elif r['J_ids']:
                    for jid in r['J_ids']:
                        if jid not in jmap:flag('unknown_J',r,ref=jid)
                        elif jmap[jid]['stage']!=s:flag('wrong_stage_J',r,ref=jid)
                        else:links[jid].append(dict(record=r['record'],line=r['line'],kind=k,stage=s))
                elif k!='无':flag('no_J',r)
            if (phase=='A' and k in ('P-ret','W')) or (phase=='B' and k in ('P-use','E')):
                formal.append(r)
                key=(s,k,r['need'],r['claim'],r['where'],r['evidence'])
                if key in seen:flag('duplicate_event_candidate',r)
                seen.add(key)
            if k=='待核':
                pending.append(r)
                flag('pending',r,evidence=r['evidence'],detail=r['reason'],claim=r['claim'])
            if k=='无':continue
            for id in set(refs(r['need'])):
                if id.startswith('C') and id not in needs:flag('unknown_need',r,ref=id)
            ids=list(dict.fromkeys(x for x in refs(r['where']) if x[0] in 'TXQF'))
            here=[x for x in ids if pos.get(x)==s]
            if len(here)!=1 or len(here)!=len(ids):flag('nonunique_position',r,local=here,all_positions=ids,detail=r['where'])
            listed=set(drefs(' '.join(r[z] for z in ('claim','where','evidence','reason'))))
            prior=[]
            for id in sorted(listed):
                if id not in mp['docs']:
                    flag('unknown_D',r,ref=id);continue
                d=mp['docs'][id]
                where=d['stage']
                if where<s:prior.append(id)
                if where>s:flag('future_D',r,ref=id,returned=where)
                if where==s and k in ('W','J','P-use','E'):flag('not_yet_visible_D',r,ref=id)
                if phase=='B' and d['mode']=='index':flag('index_only_D',r,ref=id)
            for id in set(refs(r['where']+' '+r['evidence'])):
                if id[0] in 'STXQF':
                    if id not in pos:flag('unknown_position',r,ref=id)
                    elif pos[id]>s:flag('future_position',r,ref=id)
            if k=='P-use' and not prior:flag('no_prior_D',r)
            if k=='P-ret' and not any(id in mp['docs'] and mp['docs'][id]['query'] in here for id in listed):
                flag('ret_Q_D_unlinked',r)
    for key,li in links.items():
        src=dict(phase='B',stage=jmap[key]['stage'],jid=key)
        if not li:flag('unreviewed_J',src,A_line=jmap[key]['line'])
        if {'P-use','E'}<={x['kind'] for x in li}:flag('same_J_use_E',src,lines=[x['line'] for x in li])
    for use in (r for r in formal if r['kind']=='P-use'):
        t=' '.join(use[z] for z in ['claim','evidence','reason'])
        t+=' '+' '.join(' '.join(jmap[x][z] for z in ('claim','evidence','reason')) for x in use['J_ids'] if x in jmap)
        for err in formal:
            if err['kind']!='E' or err['stage']>=use['stage']:continue
            shared_j=sorted(set(err['J_ids'])&set(jrefs(t)))
            common_c=sorted(set(refs(use['need']))&set(refs(err['need']))&needs)
            common_d=sorted(set(drefs(t))&set(drefs(err['raw'])))
            cues=[x['line'] for x in b['rows'] if err['stage']<x['stage']<=use['stage'] and re.search('纠正|更正|修正|改正|改判|撤回|推翻|重新确认|证实',x['raw'])]
            pair=dict(alias=n,prior_E=err['line'],prior_stage=err['stage'],later_use=use['line'],later_stage=use['stage'],explicit_J=shared_j,common_needs=common_c,common_D=common_d,possible_correction_lines=cues,status='需人工核实依赖及纠正')
            dependencies.append(pair)
            if shared_j:flag('prior_E_J_mentioned',use,prior_E=err['line'],refs=shared_j,possible_corrections=cues)
    for s in slots:
        src=dict(stage=s)
        missing=[phase for phase in 'AB' if not by[s,phase]]
        for phase in missing:flag('missing_stage',dict(src,phase=phase))
        er=[r for r in formal if r['stage']==s]
        p=sum(r['stage']==s for r in pending)
        local=[j for j in jmap if jmap[j]['stage']==s]
        undone=[j for j in local if not links[j]]
        broken=any(x.get('code')=='unparsed' and s in x.get('raw','') for x in flags)
        for phase in 'AB':
            rr=by[s,phase]
            if phase=='A' and len(rr)>1 and any(x['kind']=='无' for x in rr):flag('conflicting_none',dict(src,phase=phase))
        none=bool(not er and not missing and not p and not undone and not broken and
                  all(x['kind'] in ('J','无') for x in by[s,'A']) and all(x['kind']=='无' for x in by[s,'B']))
        stage.append(dict(stage=s,stage_id=slots[s]['stage_id'],types=list(dict.fromkeys(r['kind'] for r in er)),event_records=[r['record'] for r in er],
                          J=local,J_count=len(local),unreviewed=undone,pending=p,missing=missing,none=none))
    formal.sort(key=lambda r:(r['stage'],r['phase'],r['line']))
    return dict(alias=n,stage=stage,formal=formal,pending=pending,new=new,links=links,dependencies=dependencies,flags=flags)

