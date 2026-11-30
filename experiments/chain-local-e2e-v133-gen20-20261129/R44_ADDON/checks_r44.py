"""Offline reference, direction and paired-pass checks for the GEN20 add-on."""
from collections import defaultdict
from datetime import date
import re

from run_r44 import PRIOR
from audit_r43 import DIGITS, name_hits, outcome, verify_facts
from checks_r42 import clean, literal_pattern, route_names
from prepare_r4 import PERSON, matched_aliases

MONTHS=('january','february','march','april','may','june','july','august','september','october','november','december')
MONTH_ID={name:i for i,full in enumerate(MONTHS,1) for name in (full,full[:3])}
MONTH_ID['sept']=9
M='(?:'+'|'.join(sorted(MONTH_ID,key=len,reverse=True))+r')\.?'
D=r'\d{1,2}'
Y=r'\d{4}'
ORD=r'(?:st|nd|rd|th)?'
DATE=re.compile(
    rf'(?P<iso_y>{Y})[-/](?P<iso_m>{D})[-/](?P<iso_d>{D})(?!\d)'
    rf'|(?:(?P<zh_y>{Y})\s*年\s*)?(?P<zh_m>{D})\s*月\s*(?P<zh_d>{D})\s*[日号]'
    rf'|(?<![a-z])(?P<md_m>{M})\s+(?P<md_d>{D}){ORD}(?!\w)(?:\s*,?\s*(?P<md_y>{Y})(?!\d))?'
    rf'|(?<!\d)(?P<dm_d>{D}){ORD}\s+(?P<dm_m>{M})(?![a-z])(?:\s*,?\s*(?P<dm_y>{Y})(?!\d))?',
    re.I)
DOC_RX=r'(?:\d+|[a-z][a-z0-9_-]*:[a-z0-9_.:-]+|[a-z0-9_.-]*\d[a-z0-9_.-]*)(?:@\d+)?'
DOC_LABEL=r'(?:文档(?:\s*(?:号|ID))?|doc(?:ument)?(?:\s*(?:id|no\.?))?)'
STEP=r'第\s*(\d+)\s*步'
TIED=re.compile(STEP+rf'\s*[\s（(\[【的]*{DOC_LABEL}\s*[:：#]?\s*[\[【]?\s*({DOC_RX})',re.I)
LABELLED=re.compile(rf'{DOC_LABEL}\s*[:：#]?\s*[\[【]?\s*({DOC_RX})',re.I)
BARE=re.compile(rf'{DOC_RX}',re.I)
NAMESPACE=re.compile(r'^(?:wiki\d*|wikipedia|browsecomp[_-]?plus|sage|dsw|deepsearch[_-]?world|scicode):',re.I)


def canon_doc(doc):
    x=clean(str(doc)).strip('[]〔〕【】<>《》"\'。.,：:')
    while (y:=NAMESPACE.sub('',x))!=x:
        x=y
    return x


def split_dates(text):
    dates=[]
    def convert(m):
        for k in ('iso','zh','md','dm'):
            groups=m.groupdict()
            if groups[f'{k}_d'] is None:
                continue
            raw_month=groups[f'{k}_m'].lower().rstrip('.')
            month=int(raw_month) if raw_month.isdigit() else MONTH_ID[raw_month]
            day=int(groups[f'{k}_d'])
            year=int(groups[f'{k}_y']) if groups[f'{k}_y'] else None
            try:
                date(year or 2000,month,day)
            except ValueError:
                return m[0]
            dates.append((year,month,day))
            return ' '
        return m[0]
    return DATE.sub(convert,text),dates


def marks(text):
    rest,dates=split_dates(text)
    terms=sorted(set(route_names(rest).values())|set(DIGITS.findall(rest)),key=str.casefold)
    return terms,list(dict.fromkeys(dates))


def missing_terms(fact,documents):
    terms,days=marks(fact)
    body=[split_dates(x) for x in documents]
    original=' '.join(clean(x) for x in documents)
    all_days=[day for _,ds in body for day in ds]
    missing=[word for word in terms if not literal_pattern(clean(word)).search(original)]
    for y,m,d in days:
        if not any((a,b)==(m,d) and (y is None or yy==y) for yy,a,b in all_days):
            missing.append(f'{y:04d}-{m:02d}-{d:02d}' if y else f'--{m:02d}-{d:02d}')
    return missing


def citations(text):
    tied=list(TIED.finditer(text))
    items=[(int(m[1]),canon_doc(m[2]),m.span()) for m in tied]
    for m in LABELLED.finditer(text):
        if any(start<=m.start()<end for _,_,(start,end) in items):
            continue
        previous=list(re.finditer(STEP,text[:m.start()]))
        step=int(previous[-1][1]) if previous and not re.search(r'[，,；;。]',text[previous[-1].end():m.start()]) else None
        items.append((step,canon_doc(m[1]),m.span()))
    if items:
        return list(dict.fromkeys((step,doc) for step,doc,_ in sorted(items,key=lambda x:x[2])))
    for part in re.split(r'[；;、，,]|(?:以及|和)',text):
        n=re.search(STEP,part)
        token=re.sub(STEP,'',part).strip(' []【】（）()"\'')
        if BARE.fullmatch(token):
            items.append((int(n[1]) if n else None,canon_doc(token),(0,0)))
    return list(dict.fromkeys((step,doc) for step,doc,_ in items))


def resolve(cites, steps, require_step=False, prefer_first=False):
    entries=[(s['step'],d) for s in steps for d in s['docs']]
    selected, invalid_steps, unknown_ids, wrong_step=[],[],[],[]
    for n, doc in cites:
        if n is None and require_step or n is not None and not 1<=n<=len(steps):
            invalid_steps.append(n)
        matches=[(i,d) for i,d in entries if canon_doc(d['doc'])==doc]
        if not matches and '@' not in doc:
            by_base=[(i,d) for i,d in entries if canon_doc(d['doc']).split('@',1)[0]==doc]
            if len({canon_doc(d['doc']) for _,d in by_base})==1:
                matches=by_base
        if not matches:
            unknown_ids.append(doc)
            continue
        at_step=[(i,d) for i,d in matches if i==n]
        if n is not None:
            if not at_step:
                wrong_step.append(dict(step=n,doc=doc,found_steps=sorted({i for i,_ in matches})))
                if require_step:
                    continue
            else:
                matches=at_step
        if require_step and n is None:
            continue
        if n is None and prefer_first:
            matches=[min(matches,key=lambda p:p[0])]
        selected.extend(matches)
    return selected,dict(invalid_steps=invalid_steps,unknown_doc_ids=unknown_ids,wrong_step=wrong_step)


def body(doc):
    return (doc.get('title') or '')+' '+(doc.get('text') or '')


def facts(parsed):
    path=parsed.get('answer_path')
    if not isinstance(path,dict) or not isinstance(path.get('verified'),list):
        return []
    return path['verified']


def verified_facts(parsed, steps):
    out=[]
    for i,row in enumerate(facts(parsed),1):
        if not isinstance(row,dict) or not all(isinstance(row.get(k),str) for k in ('fact','basis')):
            out.append(dict(entry=i,issues=['invalid_fact_item']))
            continue
        fact,basis=row['fact'],row['basis']
        refs=citations(basis)
        selected, problems=resolve(refs,steps,prefer_first=True)
        missing=missing_terms(fact,[body(d) for _,d in selected]) if selected else []
        issues=[]
        if not refs:
            issues.append('no_doc_id')
        if problems['unknown_doc_ids']:
            issues.append('nonexistent_doc_id')
        if missing:
            issues.append('name_or_number_absent')
        out.append(dict(entry=i,fact=fact,basis=basis,normalized_citations=refs,
            referenced_docs=sorted({(n,canon_doc(d['doc'])) for n,d in selected}),
            misaligned_step=problems['wrong_step'],missing_tokens=missing,issues=issues,**problems))
    return out


def row_terms_match(doc, verified):
    text=body(doc)
    normal=clean(text)
    _, doc_dates=split_dates(text)
    for fact in verified:
        if not isinstance(fact,dict) or not isinstance(fact.get('fact'),str):
            continue
        words,dates=marks(fact['fact'])
        matched=[x for x in words if literal_pattern(clean(x)).search(normal)]
        matched.extend(f'{m:02d}-{d:02d}' for y,m,d in dates
            if any((m,d)==(mm,dd) and (y is None or yy==y) for yy,mm,dd in doc_dates))
        if matched:
            return matched
    return []


def gold_match(value,meta):
    aliases=[a for a in meta['reference_aliases'] if sum(c.isalpha() for c in a)>=4 and meta['answer_type']=='name']
    if not aliases:
        return None
    allow=bool(PERSON.search(meta['question']))
    # P2 checks whether a complete answer name appears in the labelled direction.
    return bool(matched_aliases(value,aliases,allow))


def directions(parsed, steps, meta, verified):
    rowset=parsed.get('directions')
    if not isinstance(rowset,list):
        return []
    confirmed=defaultdict(set)
    for fact in verified:
        if all(k in fact for k in ('referenced_docs','normalized_citations')):
            refs=fact['normalized_citations']
            resolved, _=resolve(refs,steps,require_step=False,prefer_first=True)
            for n,doc in resolved:
                if any(cited_n in (None,n) and cited_doc in (canon_doc(doc['doc']),canon_doc(doc['doc']).split('@',1)[0])
                       for cited_n,cited_doc in refs):
                    confirmed[n].add(canon_doc(doc['doc']))
    out=[]
    for i,row in enumerate(rowset,1):
        if not isinstance(row,dict):
            out.append(dict(index=i,issues=['invalid_direction_item']))
            continue
        low,high=row.get('from_step'),row.get('to_step')
        value, claim=row.get('yield'),row.get('what')
        no_output=isinstance(value,str) and bool(re.match(r'^[\s「“（(]*无产出(?:\s*$|[\s。；;，,「」“”（）()])',value))
        problems={}
        issues=[]
        if type(low) is not int or type(high) is not int or not 1<=low<=high<=len(steps):
            issues.append('invalid_interval')
        if no_output:
            if 'invalid_interval' not in issues:
                potential={s:sorted(confirmed[s]) for s in range(low,high+1) if confirmed[s]}
                if potential:
                    issues.append('potential_yield_despite_none')
                    problems['candidate_yield_refs']=potential
        elif isinstance(value,str):
            refs=citations(value)
            selected, quality=resolve(refs,steps,require_step=True)
            problems.update(quality,normalized_citations=refs)
            if not refs:
                issues.append('yield_without_document')
            if quality['invalid_steps']:
                issues.append('yield_missing_or_invalid_step')
            if quality['unknown_doc_ids']:
                issues.append('yield_nonexistent_document')
            if quality['wrong_step']:
                issues.append('yield_document_not_at_step')
            tail=TIED.sub(' ',value)
            tail=LABELLED.sub(' ',tail)
            tail=re.sub(STEP,' ',tail)
            if selected and (missing:=missing_terms(tail,[body(d) for _,d in selected])):
                issues.append('yield_name_or_number_absent')
                problems['missing_tokens']=missing
        else:
            issues.append('yield_missing_or_malformed')
        label=row.get('is_gold')
        if label in ('是','否'):
            inferred=gold_match(claim,meta) if isinstance(claim,str) else None
            problems['gold_match']=inferred
            if inferred is None:
                issues.append('gold_not_verifiable_as_name')
            elif inferred!=(label=='是'):
                issues.append('gold_label_disagrees_with_name')
        out.append(dict(index=i,direction=row,issues=issues,**problems))
    return out


def missed_turns(parsed,meta):
    steps={r['step']:r for r in meta['steps']}
    out=[]
    rows=parsed.get('key_turns')
    for key in rows if isinstance(rows,list) else []:
        if not isinstance(key,dict) or key.get('kind')!='错过':
            continue
        n=key.get('step')
        step=steps.get(n) if type(n) is int else None
        matches=[]
        for d in (step or {}).get('docs',[]):
            if not d['new']:
                continue
            doc=canon_doc(d['doc'])
            name_hit=gold_match(body(d),meta) is True
            facts_hit=row_terms_match(d,facts(parsed))
            if name_hit or facts_hit:
                matches.append(dict(doc=doc,standard_name=name_hit,verified_terms=facts_hit))
        out.append(dict(turn=key,low_confidence=not matches,
            reason='new_document_match' if matches else 'no_matching_new_document' if step else 'invalid_step',
            matches=matches))
    return out


def get_list(parsed,key):
    value=parsed.get(key)
    return [r for r in value if isinstance(r,dict)] if isinstance(value,list) else []


def match_directions(first,second):
    def index(rows):
        result=defaultdict(list)
        for i,r in enumerate(rows):
            if isinstance(r.get('what'),str) and type(r.get('from_step')) is int:
                name=re.sub(r'[\W_]+',' ',clean(r['what'])).strip()
                if name:
                    result[name].append((r['from_step'],i))
        return result
    a,b=index(first),index(second)
    matches=[]
    for name in sorted(a.keys()&b.keys()):
        left,right=sorted(a[name]),sorted(b[name])
        i=j=0
        while i<len(left) and j<len(right):
            s,x=left[i]
            t,y=right[j]
            if s<t-1:
                i+=1
            elif t<s-1:
                j+=1
            else:
                matches.append(dict(name=name,from_step_pass1=s,from_step_pass2=t,
                    pass1=first[x],pass2=second[y]))
                i+=1
                j+=1
    return sorted(matches,key=lambda x:(x['from_step_pass1'],x['from_step_pass2'],x['name']))
