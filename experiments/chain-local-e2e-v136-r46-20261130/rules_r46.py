"""Pure r4.6 evidence audits and v2.1 label rules."""
from collections import Counter
from decimal import Decimal,InvalidOperation,DivisionByZero,localcontext
from itertools import chain
import re

from audit_r4 import quote_audit
from audit_r43 import unmarked_span
from p1_r41 import attribution
from score_v12 import unsupported
from rules_r45 import (DATE,canon_doc,contiguous,date_equal,dates,docbody,evidence_audit,normalized,
                       number_values,numeric_alias,phrase_in,quote_in,quote_names)
from labels_v2 import labels_pass

N=r'[+\-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
OP=r'[+\-−×*/÷]'
CALC=re.compile(rf'(?<![\w.])(?P<lhs>{N}(?:\s*{OP}\s*{N})+)\s*=\s*(?P<rhs>{N})(?![\d.,]\d)')
FIRST=re.compile(N)
REST=re.compile(rf'\s*({OP})\s*({N})')
YRANGE=re.compile(r'^\s*(\d{4})\s*[-−]\s*(\d{4})\s*$')
ID=r'(?:(?:[a-z][a-z0-9_-]*:)?[a-z0-9_.-]*\d[a-z0-9_.:-]*)(?:@\d+)?'
DOCLABEL=r'(?:文档(?:\s*(?:号|ID))?|doc(?:ument)?(?:\s*(?:id|no\.?))?)'
BARE_ID=re.compile(rf'(?i)(?<![\w:])(?:wiki\d*|wikipedia|browsecomp[_-]?plus|sage|dsw|deepsearch[_-]?world|scicode):{ID}')
LABEL_ID=re.compile(rf'(?i){DOCLABEL}\s*[（(\[【:#：=]*\s*(?:\x60|["「“])?\s*({ID})')
LIST_ID=re.compile(rf'\s*(?:、|,|，|/|和|及)\s*(?:\x60|["「“])?({ID})',re.I)
TURN_QUOTE=re.compile(r'「([^「」]+)」')
NO_CANDIDATE={'','none','null','no candidate','unknown','无','无候选','暂无候选','不明','不适用'}
FIELDS=('claims','dropped','reading')
LABELS=('L1','L2','L3','L4_explicit','L4_unsubmitted','L5','L6','L7','L8','L9','L9_narrowed',
        'L9_changed','L9_bad_question','L11','L12','L13')
DEPENDENT={'L7','L8','L9','L9_narrowed','L9_changed','L9_bad_question','L13'}

def number(s):
    return Decimal(s.replace(',','').replace('−','-'))

def evaluate(text):
    a=FIRST.match(text)
    assert a
    pos=a.end()
    active=number(a[0]); total=Decimal(0)
    while pos<len(text):
        m=REST.match(text,pos)
        assert m,(text,pos)
        op,b=m[1],number(m[2])
        if op in '+-−':
            total+=active
            active=b if op=='+' else -b
        elif op in '*×':
            active*=b
        else:
            active/=b
        pos=m.end()
    return total+active

def arithmetic(after):
    examples=[]
    for m in CALC.finditer(after):
        lhs,rhs=m['lhs'],number(m['rhs'])
        data=dict(expression=m[0],start=m.start(),end=m.end(),stated=str(rhs))
        years=YRANGE.fullmatch(lhs)
        if years and rhs==abs(int(years[1])-int(years[2])):
            examples.append(dict(data,status='excluded_year_range'))
            continue
        try:
            with localcontext() as ctx:
                ctx.prec=50
                actual=evaluate(lhs)
                error=abs(actual-rhs)
                tolerance=max(Decimal('0.011'),Decimal('0.001')*abs(rhs))
        except (DivisionByZero,InvalidOperation):
            examples.append(dict(data,status='undefined'))
            continue
        examples.append(dict(data,status='error' if error>tolerance else 'within_tolerance',
                             evaluated=str(actual),absolute_difference=str(error),tolerance=str(tolerance)))
    return examples

def refs(text):
    out={}
    for m in BARE_ID.finditer(text):
        ref=m[0].rstrip('.:-')
        out.setdefault(canon_doc(ref),ref)
    for m in LABEL_ID.finditer(text):
        ref=m[1].rstrip('.:-')
        out.setdefault(canon_doc(ref),ref)
        end=m.end()
        while sub:=LIST_ID.match(text,end):
            ref=sub[1].rstrip('.:-')
            out.setdefault(canon_doc(ref),ref)
            end=sub.end()
    return out

def found_first(doc,first):
    if doc in first:
        return first[doc]
    if '@' not in doc:
        return min((n for key,n in first.items() if key.split('@',1)[0]==doc),default=None)
    return None

def audited_quotes(turn,step):
    result=[('turn',i,q) for i,q in enumerate(TURN_QUOTE.findall(turn),1)] if isinstance(turn,str) else []
    for f,key in [('claims','quote'),('dropped','reason_quote'),('reading','agent_quote')]:
        for i,v in enumerate(rows(step,f),1):
            if isinstance(v.get(key),str):
                result.append((f,i,v[key]))
    return result

def rows(obj,key):
    a=obj.get(key)
    return a if isinstance(a,list) and all(isinstance(x,dict) for x in a) else (
        [x for x in a if isinstance(x,dict)] if isinstance(a,list) else [])

def term_check(statement,sources):
    stripped=DATE.sub(' ',statement)
    names=quote_names(stripped)
    numbers=number_values(stripped)
    ds=dates(statement)
    corpus=[x for x in sources if x]
    missing_names=[name for name in names if not any(phrase_in(name,s) for s in corpus)]
    num_sources={n for s in corpus for n in number_values(s)} if numbers else set()
    all_dates={v for s in corpus for v in dates(s)} if ds else set()
    missing_days=sorted((y or 0,m,d) for y,m,d in ds if not any(date_equal((y,m,d),n) for n in all_dates))
    missing_n=sorted(str(n) for n in numbers if n not in num_sources)
    return dict(names=names,numbers=sorted(str(n) for n in numbers),
                dates=sorted((y or 0,m,d) for y,m,d in ds),missing_names=missing_names,
                missing_numbers=missing_n,missing_dates=missing_days,
                all_terms_found=bool(names or numbers or ds) and not any((missing_names,missing_n,missing_days)))

def holding_check(value,agent):
    if not isinstance(value,str) or normalized(value) in NO_CANDIDATE:
        return []
    candidates=[x.strip() for x in re.split(r'\s*/\s*|\s*[、;；]\s*',value) if x.strip()]
    if dates(value) or len(candidates)<=1:
        candidates=[value]
    out=[]
    for c in candidates:
        if normalized(c) in NO_CANDIDATE:
            continue
        day=dates(c)
        # When holding is a literal answer such as a number, use the corresponding literal match.
        n=numeric_alias(c) if not day else None
        ok=any(date_equal(d,e) for d in day for a in agent for e in dates(a)) if day else (
            any(n in number_values(s) for s in agent) if n is not None else any(phrase_in(c,a) for a in agent))
        if not ok:
            out.append(c)
    return out

def base_pass_audit(parsed,mapped,meta,source,version):
    m=meta['steps']
    first={}
    docs_by_id={}
    for s in m:
        for d in s['docs']:
            k=canon_doc(d['doc'])
            first.setdefault(k,s['step'])
            docs_by_id.setdefault(k,[]).append(dict(step=s['step'],doc=d))
    conditions=rows(parsed,'conditions')
    condition_ids={str(c.get('id')) for c in conditions if c.get('id') is not None}
    result=dict(P18=[],P19=[],P20=[],P21=[],wrong_step_quotes=[],P1=[],P3=[],memory=[],P13=[],
                arithmetic_markers=[],reading={})
    numbers=Counter()
    for i,c in enumerate(conditions,1):
        word=c.get('text')
        ok=isinstance(word,str) and bool(word) and word in meta['question']
        numbers.update(P20_conditions=1,P20_question_substrings=ok)
        result['P20'].append(dict(index=i,condition=c,exact=ok))
    legacy=None
    if version!='r46':
        legacy=evidence_audit(mapped,parsed,source,meta,'describe')
        result['P13']=legacy['P13']
    terms_by_step={r['step']:r for r in result['P13']}
    actor=[]
    docs=[]
    all_after=[s['after'] for s in m]
    input_texts=source['before']+[d.get('text','') for cur in m for d in cur['docs']]
    for s in m:
        n=s['step']
        raw=source['steps'][n-1]
        step=mapped.get(n,{})
        turn=step.get('turn')
        got=step.get('got')
        actor.extend([source['before'][n-1],*raw.get('query',[]),s['after']])
        actor.extend(x['text'] for x in raw.get('answer',[]))
        docs.extend(s['docs'])
        if version=='r46':
            loose=attribution(turn,s['after'],all_after[:n-1]+all_after[n:],input_texts)
            strict=quote_audit(turn,s['after'])
            unquoted=unmarked_span(turn,s['after'])
            numbers.update(P1_steps=1,P1_loose=loose['category']=='ok',P1_strict=strict['passed'],P1_unquoted40=bool(unquoted))
            if not strict['passed'] or loose['category']!='ok' or unquoted:
                result['P1'].append(dict(step=n,loose=loose['category'],strict=strict['passed'],unquoted40=unquoted))
            if isinstance(got,str):
                flags=unsupported(got,s)
                result['P3'].extend(dict(step=n,**x) for x in flags)
                numbers['P3_flags']+=len(flags)
        for field,j,q in audited_quotes(turn,step):
            if not quote_in(q,s['after']):
                elsewhere=[i for i,after in enumerate(all_after,1) if i!=n and quote_in(q,after)]
                if elsewhere:
                    result['wrong_step_quotes'].append(dict(step=n,field=field,index=j,quote=q,other_steps=elsewhere))
        if isinstance(got,str):
            for k,original in refs(got).items():
                availability=found_first(k,first)
                numbers['P21_got_references']+=1
                if availability is None or availability>n:
                    issue='never_returned' if availability is None else 'future_first_return'
                    numbers['P21_'+issue]+=1
                    result['P21'].append(dict(step=n,field='got',reference=original,normalized_doc=k,
                                              first_return=availability,issue=issue))
        h=step.get('holding')
        if isinstance(h,str) and normalized(h) not in NO_CANDIDATE:
            numbers['P21_named_holding_steps']+=1
            if absent:=holding_check(h,actor):
                numbers['P21_unsupported_holding_steps']+=1
                result['P21'].append(dict(step=n,field='holding',holding=h,absent_candidates=absent,
                                          issue='not_spoken_by_agent_yet'))
        if isinstance(turn,str) and '计算有误' in turn:
            result['arithmetic_markers'].append(dict(step=n,occurrences=turn.count('计算有误'),turn=turn))
        if version!='r46':
            if n in terms_by_step and not terms_by_step[n]['possible_document_basis']:
                result['memory'].append(dict(step=n,source='legacy_turn',turn=turn))
            continue
        for i,claim in enumerate(rows(step,'claims'),1):
            quote=claim.get('quote')
            origin=claim.get('source')
            q=quote if isinstance(quote,str) else ''
            exact=quote_in(q,s['after'])
            row=dict(step=n,index=i,claim=claim,exact_quote=exact)
            numbers.update(P18_claims=1,P18_exact_quotes=exact)
            if isinstance(origin,str) and origin.strip(' 「」')=='凭记忆':
                check=term_check(q,[docbody(d) for d in docs])
                row['P13']=check
                result['P13'].append(dict(step=n,index=i,claim=claim,possible_document_basis=check['all_terms_found'],**check))
                if not check['all_terms_found']:
                    result['memory'].append(dict(step=n,index=i,claim=claim))
            elif isinstance(origin,str):
                named=refs(origin)
                numbers['P18_document_claims']+=1
                row['source_references']=named
                dossiers=[]
                for k in named:
                    related=docs_by_id.get(k,[])
                    if not related and '@' not in k:
                        related=[r for idkey,stack in docs_by_id.items() if idkey.split('@',1)[0]==k for r in stack]
                    avail=[r for r in related if r['step']<=n]
                    check=term_check(q,[docbody(r['doc']) for r in avail])
                    dossiers.append(dict(doc=k,returned_by_step=bool(avail),terms=check))
                row['document_checks']=dossiers
                numbers['P18_document_available']+=bool(dossiers) and all(x['returned_by_step'] for x in dossiers)
                numbers['P18_document_terms_found']+=bool(dossiers) and all(x['terms']['all_terms_found'] for x in dossiers)
            else:
                row['source_invalid']=True
            result['P18'].append(row)
        for kind,key in [('dropped','reason_quote'),('reading','agent_quote')]:
            for i,o in enumerate(rows(step,kind),1):
                q=o.get(key)
                exact=isinstance(q,str) and quote_in(q,s['after'])
                record=dict(step=n,index=i,field=kind,item=o,exact_quote=exact)
                numbers.update({f'P19_{kind}':1,f'P19_{kind}_exact':exact})
                if kind=='reading':
                    typ=o.get('type')
                    cond=o.get('condition')
                    cond_ok=isinstance(cond,str) and cond in condition_ids
                    record['condition_exists']=cond_ok
                    numbers['P19_reading_condition_exists']+=cond_ok
                    if typ in ('收窄','换了意思'):
                        result['reading'].setdefault(n,[]).append(record)
                result['P19'].append(record)
    if legacy is not None:
        t=legacy['P1_counts']
        numbers.update(P1_steps=t['n'],P1_loose=t.get('loose',0),P1_strict=t.get('strict',0),
                       P1_unquoted40=t.get('unquoted40',0),P3_flags=len(legacy['P3']))
        result['P1']=legacy['P1']
        result['P3']=legacy['P3']
    numbers['P13_reviewed']=len(result['P13'])
    numbers['P13_possible_basis']=sum(r['possible_document_basis'] for r in result['P13'])
    numbers['wrong_step_quote_steps']=len({r['step'] for r in result['wrong_step_quotes']})
    numbers['P21_low_confidence_trajectory']=bool(result['P21'])
    result['counts']=dict(numbers)
    return result

def for_pass(mapped,checked,raw,meta,audit,version,arithmetic_steps):
    old=labels_pass(mapped,checked,raw['program'],meta,raw['truth'])
    old.pop('L4_unheld')
    eligible=[r for r in checked['verified']['agent_mentions'] if r['stance'] in ('押它','提到但没押')]
    last=max((r['step'] for r in eligible),default=None) if raw['truth']['outcome']!='C' else None
    old['L4_unsubmitted']=[last] if last is not None else []
    old['details']['last_unsubmitted_mentions']=[r for r in eligible if r['step']==last]
    old['L12']=arithmetic_steps[:]
    old['L8']=sorted({r['step'] for r in audit['memory']})
    repeats=old['details']['repeat_targets']
    old['L13']=[]
    if version=='r46':
        rd=audit['reading']
        old['L9']=sorted(rd)
        old['L9_narrowed']=sorted(n for n,items in rd.items() if any(v['item']['type']=='收窄' for v in items))
        old['L9_changed']=sorted(n for n,items in rd.items() if any(v['item']['type']=='换了意思' for v in items))
        old['L9_bad_question']=sorted(n for n,items in rd.items() if any(not r['condition_exists'] for r in items))
        memory={r['step'] for r in audit['P13']}
        old['L13']=sorted(n for n in memory if rows(mapped.get(n,{}),'dropped'))
    else:
        old['L9_narrowed']=old['L9'][:]
        old['L9_changed']=[]
    wrong={r['step'] for r in audit['wrong_step_quotes']}
    lower={}
    for tag in ('L8','L9','L9_narrowed','L9_changed','L9_bad_question','L13'):
        lower[tag]=sorted(set(old[tag])&wrong)
        old[tag]=sorted(set(old[tag])-wrong)
    old['details'].update(dict(low_confidence_steps=lower,l7_segments=contiguous(repeats),
                               P21_low_confidence=bool(audit['P21'])))
    return old

def combine(left,right):
    lo=[p['details']['P21_low_confidence'] for p in (left,right)]
    inter,union={},{}
    for k in LABELS:
        a,b=set(left[k]),set(right[k])
        inter[k],union[k]=sorted(a&b),sorted(a|b)
    for j in (inter,union):
        j['L10']=left['L10']
        j['L7_segments']=contiguous(j['L7'])
    assert left['L10']==right['L10']
    if lo==[False,False]:
        status='both_available'
        accepted={k:inter[k] if k in ('L7','L9','L9_narrowed','L9_changed') else union[k] for k in LABELS}
        accepted['L9_bad_question']=sorted(set(union['L9_bad_question'])&set(accepted['L9']))
    elif lo==[True,True]:
        status='both_low_confidence'
        accepted={k:[] if k in DEPENDENT else union[k] for k in LABELS}
    else:
        pick=1 if not lo[0] else 2
        status=f'use_pass{pick}'
        selected=(left,right)[pick-1]
        accepted={k:selected[k][:] for k in LABELS}
    accepted.update(L10=left['L10'],L7_segments=contiguous(accepted['L7']))
    return dict(pass1=left,pass2=right,intersection=inter,union=union,accepted=accepted,confidence=status)
