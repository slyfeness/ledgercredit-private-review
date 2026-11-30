"""R45 deterministic answer, citation, credit-label and source-evidence checks."""
from collections import Counter,defaultdict
from datetime import date
from decimal import Decimal
from itertools import groupby
import re
import unicodedata

from checks_r42 import route_names, MEMORY
from prepare_r4 import PERSON
from audit_r4 import quote_audit
from audit_r43 import unmarked_span
from p1_r41 import attribution
from score_v12 import unsupported

ORDINALS={
 'first':1,'second':2,'third':3,'fourth':4,'fifth':5,'sixth':6,'seventh':7,'eighth':8,'ninth':9,'tenth':10,
 'eleventh':11,'twelfth':12,'thirteenth':13,'fourteenth':14,'fifteenth':15,'sixteenth':16,'seventeenth':17,
 'eighteenth':18,'nineteenth':19,'twentieth':20,'thirtieth':30,'fortieth':40,'fiftieth':50,'sixtieth':60,
 'seventieth':70,'eightieth':80,'ninetieth':90,'hundredth':100,
}
TENS={'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
ORDINAL=r'(?:'+ '|'.join(sorted(ORDINALS,key=len,reverse=True))+r')'
TENS_RX=r'(?:'+'|'.join(TENS)+r')'
ORD_RE=re.compile(rf'\b(?:(?P<tens>{TENS_RX})[- ](?P<unit>{ORDINAL})|(?P<ord>{ORDINAL})|(?P<num>\d+)(?:st|nd|rd|th))\b',re.I)
MONTHS=('january','february','march','april','may','june','july','august','september','october','november','december')
MONTH_ID={name:i for i,full in enumerate(MONTHS,1) for name in (full,full[:3])}
MONTH_ID['sept']=9
M='(?:'+'|'.join(sorted(MONTH_ID,key=len,reverse=True))+r')\.?'
D=r'\d{1,2}'
Y=r'\d{4}'
DATE=re.compile(
    rf'(?<!\d)(?P<iso_y>{Y})[-/](?P<iso_m>{D})[-/](?P<iso_d>{D})(?!\d)'
    rf'|(?:(?P<zh_y>{Y})\s*年\s*)?(?P<zh_m>{D})\s*月\s*(?P<zh_d>{D})\s*[日号]'
    rf'|(?<![a-z])(?P<md_m>{M})\s+(?P<md_d>{D})(?:st|nd|rd|th)?(?!\w)(?:\s*,?\s*(?P<md_y>{Y})(?!\d))?'
    rf'|(?<!\d)(?P<dm_d>{D})(?:st|nd|rd|th)?\s+(?P<dm_m>{M})(?![a-z])(?:\s*,?\s*(?P<dm_y>{Y})(?!\d))?',
    re.I)
NUM=re.compile(r'(?<!\d)(?P<value>[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?![\d.,]\d)')
UNIT=re.compile(r'(?:%|‰|[\wµμ²³°/.\-]+(?:\s+[\wµμ²³°/.\-]+){0,3})?',re.UNICODE)
NAMESPACE=re.compile(r'^(?:wiki\d*|wikipedia|browsecomp[_-]?plus|sage|dsw|deepsearch[_-]?world|scicode):',re.I)
QUOTES=re.compile(r'「([^「」]+)」')
MISREAD=re.compile(r'误读|误判|幻觉|编造')
FIELDS=('answer_hits','agent_mentions','path_facts')
TAG_NAMES=('L1','L2','L3','L4_explicit','L4_unheld','L5','L6','L7','L8','L9','L9_bad_question','L11')

def fold(text):
    text=unicodedata.normalize('NFKD',text).casefold()
    text=''.join(c for c in text if not unicodedata.combining(c))
    return text.replace('−','-').replace('×','x')

def ordinal(text):
    def value(m):
        if m['num']:
            return m['num']
        if m['tens']:
            return str(TENS[m['tens'].lower()]+ORDINALS[m['unit'].lower()])
        return str(ORDINALS[m['ord'].lower()])
    return ORD_RE.sub(value,text)

def word_tokens(text):
    value=re.sub(r"(?<=\w)['’](?=\w)",'',ordinal(fold(text)))
    return tuple(x for x in re.findall(r'[^\W_]+',value,re.UNICODE) if x!='the')

def normalized(text):
    return ' '.join(word_tokens(text))

def phrase_in(a,b):
    x,y=normalized(a),normalized(b)
    return bool(x and y and (' '+x+' ') in (' '+y+' '))

def normalized_ws(text):
    return ' '.join(text.split())

def quote_in(quote,text):
    q=normalized_ws(quote)
    return bool(q and q in normalized_ws(text))

def canon_doc(doc):
    value=fold(str(doc)).strip().strip(' []"\'（）')
    while (new:=NAMESPACE.sub('',value))!=value:
        value=new
    return value

def dates(text):
    text=fold(text)
    out=[]
    for match in DATE.finditer(text):
        for k in ('iso','zh','md','dm'):
            if match[f'{k}_d'] is None:
                continue
            y,m,d=[match[f'{k}_{c}'] for c in ('y','m','d')]
            month=int(m) if m.isdigit() else MONTH_ID[m.rstrip('.')]
            day=int(d)
            year=int(y) if y else None
            try:
                date(year or 2000,month,day)
            except ValueError:
                break
            out.append((year,month,day))
            break
    for m in re.finditer(r'(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)',text):
        a,b,y=map(int,m.groups())
        if (a>12)==(b>12):
            continue
        month,day=(b,a) if a>12 else (a,b)
        try:
            date(y,month,day)
        except ValueError:
            continue
        out.append((y,month,day))
    return set(out)

def date_equal(a,b):
    return a[1:]==b[1:] and (a[0] is None or a[0]==b[0])

def numeric_text(text):
    value=ordinal(fold(text))
    return re.sub(r'(?<![\d.,])\d{1,3}(?: \d{3})+(?!\d)',lambda m:m[0].replace(' ',''),value)

def number_values(text):
    text=numeric_text(text)
    return {Decimal(m['value'].replace(',','')) for m in NUM.finditer(text)}

def numeric_alias(text):
    s=numeric_text(text).strip()
    s=re.sub(r'^(?:[€$£¥₹₩]|(?:usd|eur|gbp|cad|aud)\s+)\s*','',s)
    m=NUM.match(s)
    if not m or not UNIT.fullmatch(s[m.end():].strip()) or re.search(r'\d',s[m.end():]):
        return None
    return Decimal(m['value'].replace(',',''))

def aliases_in(text,meta):
    if not isinstance(text,str) or not text:
        return []
    kind=meta['answer_type']
    names=meta['reference_aliases']
    outcomes=[]
    seen_dates=dates(text) if kind=='date' else set()
    seen_num=number_values(text) if kind in ('numeric','short') else set()
    for a in names:
        if not isinstance(a,str) or not a.strip():
            continue
        if kind=='name':
            words=word_tokens(a)
            allows=bool(PERSON.search(meta['question']))
            ok=sum(c.isalpha() for c in a)>=4 and (phrase_in(a,text) or
                allows and len(words)>2 and phrase_in(words[0]+' '+words[-1],text))
        elif kind=='date':
            gold=dates(a)
            ok=any(date_equal(x,y) for x in gold for y in seen_dates) if gold else phrase_in(a,text)
        elif kind in ('numeric','short'):
            value=numeric_alias(a)
            ok=value in seen_num if value is not None else phrase_in(a,text)
        else:
            ok=phrase_in(a,text)
        if ok and a not in outcomes:
            outcomes.append(a)
    return outcomes

def is_holding_gold(value,meta):
    if not isinstance(value,str) or not value.strip() or normalized(value) in {'无候选','无','none','null','unknown'}:
        return False
    if aliases_in(value,meta):
        return True
    got=normalized(value)
    if meta['answer_type']!='name':
        return False
    for a in meta['reference_aliases']:
        if sum(c.isalpha() for c in value)>=4 and phrase_in(got,a):
            return True
    return False

def holding_signature(value):
    if not isinstance(value,str):
        return None
    parts=[x.strip() for x in re.split(r'\s*/\s*|\s*[、;；]\s*',value) if x.strip()]
    signature=[]
    for part in parts:
        d=dates(part)
        n=numeric_alias(part)
        if len(d)==1:
            y,m,day=next(iter(d))
            signature.append(f'{y or 0:04d}-{m:02d}-{day:02d}')
        elif n is not None:
            signature.append(str(n.normalize()))
        else:
            signature.append(normalized(part))
    return tuple(sorted(set(signature)))

def candidate_agrees(a,b):
    x,y=holding_signature(a),holding_signature(b)
    if x is None or y is None:
        return False
    if x==y:
        return True
    return any(len(s)>=4 and len(t)>=4 and (phrase_in(s,t) or phrase_in(t,s))
               for s in x for t in y)

def docbody(d):
    return (d.get('title') or '')+'\n'+(d.get('text') or '')

def references(parsed,meta):
    kept={k:[] for k in FIELDS}
    denied=[]
    issues=[]
    for key in FIELDS:
        items=(parsed or {}).get(key)
        if not isinstance(items,list):
            issues.append(key)
            continue
        for index,item in enumerate(items,1):
            fail=None
            doc=None
            if not isinstance(item,dict):
                fail='not_object'
            elif type(n:=item.get('step')) is not int or not 1<=n<=len(meta['steps']):
                fail='invalid_step'
            elif not isinstance(q:=item.get('quote'),str) or not q.strip():
                fail='missing_quote'
            else:
                step=meta['steps'][n-1]
                if key=='agent_mentions':
                    if item.get('stance') not in ('押它','提到但没押','明确排除'):
                        fail='invalid_stance'
                    elif not quote_in(q,step['after']):
                        fail='quote_not_in_after'
                else:
                    ref=item.get('doc')
                    if type(ref) not in (str,int):
                        fail='invalid_document'
                    else:
                        requested=canon_doc(ref)
                        seen=[d for d in step['docs'] if d['new'] and (canon_doc(d['doc'])==requested or
                            '@' not in requested and canon_doc(d['doc']).split('@',1)[0]==requested)]
                        if not seen:
                            fail='not_new_document_at_step'
                        else:
                            exact={(canon_doc(d['doc']),normalized_ws(docbody(d))):d
                                   for d in seen if quote_in(q,docbody(d))}
                            if len(exact)!=1:
                                fail='ambiguous_document_quote' if exact else 'quote_not_in_document'
                            else:
                                doc=next(iter(exact))[0]
                    if not fail and key=='path_facts':
                        cond=item.get('condition')
                        if not isinstance(cond,str) or not cond or cond not in meta['question']:
                            fail='condition_not_verbatim_in_question'
            if fail:
                denied.append(dict(field=key,index=index,reason=fail,original=item))
            else:
                kept[key].append(dict(item,**({'normalized_doc':doc} if doc is not None else {})))
    return dict(verified=kept,rejected=denied,missing_or_invalid_arrays=issues,
                parsed_available=parsed is not None)

def program_match(meta):
    docs=[]
    thoughts=[]
    for step in meta['steps']:
        n=step['step']
        for doc in step['docs']:
            if doc['new'] and (hits:=aliases_in(docbody(doc),meta)):
                docs.append(dict(step=n,doc=canon_doc(doc['doc']),aliases=hits))
        if hits:=aliases_in(step['after'],meta):
            thoughts.append(dict(step=n,aliases=hits))
    return dict(answer_hits=docs,agent_mentions=thoughts)

def locate_differences(check,program):
    kept=check['verified']
    learned={(x['step'],x['normalized_doc']) for x in kept['answer_hits']}
    computed={(x['step'],x['doc']) for x in program['answer_hits']}
    learned_after={x['step'] for x in kept['agent_mentions']}
    computed_after={x['step'] for x in program['agent_mentions']}
    return dict(doc_locate_only=sorted(learned-computed),doc_program_only=sorted(computed-learned),
                thought_locate_only=sorted(learned_after-computed_after),thought_program_only=sorted(computed_after-learned_after),
                locate_available=check['parsed_available'])

def contiguous(values):
    values=sorted(set(values))
    if not values:
        return []
    return [entries for _,g in groupby(enumerate(values),lambda row:row[1]-row[0])
            if len(entries:=[n for _,n in g])>=2]

def labels(mapped,checked,program,meta,truth):
    loc=checked['verified']
    d=sorted({a['step'] for a in loc['answer_hits']+program['answer_hits']})
    t=sorted({a['step'] for a in loc['agent_mentions']+program['agent_mentions']})
    n=len(meta['steps'])
    holding={i:r['holding'] for i,r in mapped.items() if isinstance(r.get('holding'),str)}
    h=[i for i in sorted(holding) if is_holding_gold(holding[i],meta)]
    miss=[i for i in d if i not in t and i+1 not in t]
    rejects=[dict(step=x['step'],quote=x['quote']) for x in loc['agent_mentions'] if x['stance']=='明确排除']
    unheld=[i for i in t if i in holding and i not in h]
    repeated={i:r['same_as'] for i,r in mapped.items() if type(r.get('same_as')) is int and 1<=r['same_as']<i}
    memory=[i for i,r in mapped.items() if isinstance(r.get('turn'),str) and MEMORY.search(r['turn'])]
    narrower={i:r.get('narrowing') for i,r in mapped.items() if r.get('narrowing') is not None}
    absent=[i for i,r in narrower.items() if not isinstance(r,dict) or not isinstance(r.get('question'),str)
            or not r['question'] or r['question'] not in meta['question']]
    submitting=truth['submission']['step'] if truth['submission'] else None
    empty=[s['step'] for s in meta['steps'] if not s['docs'] and not s['has_new_doc']]
    return dict(L1=d,L2=t,L3=miss,L4_explicit=sorted({r['step'] for r in rejects}),L4_unheld=unheld,
        L5=list(range(h[0],n+1)) if h and truth['outcome']!='C' else [],
        L6=list(range(h[0]+1,submitting)) if h and truth['outcome']=='C' and submitting is not None else [],
        L7=sorted(repeated),L8=sorted(memory),L9=sorted(narrower),L9_bad_question=sorted(absent),
        L10=truth['outcome'],L11=empty,
        details=dict(first_holding_gold=h[0] if h else None,holding_gold=h,explicit_exclusions=rejects,
                     repeat_targets=repeated,repeat_segments=contiguous(repeated),narrowings=narrower,
                     neutral_steps_for_credit=empty))

def quote_names(text):
    result=[]
    for item in route_names(text).values():
        target=normalized(item)
        if len(target)>1 and target not in {normalized(x) for x in result}:
            result.append(item)
    return result

def show_source(raw,meta,mode):
    pieces=[meta['question'],*raw['before']]
    for s in meta['steps']:
        pieces.extend([s['after'],*(docbody(d) for d in s['docs'])])
    if mode=='r44':
        pieces.extend(meta['reference_aliases'])
    return ' '+normalized('\n'.join(pieces))+' '

def extract_unknown(text,source):
    return [item for item in quote_names(text) if (' '+normalized(item)+' ') not in source]

def evidence_audit(mapped,parsed,raw,meta,version):
    reports={k:[] for k in ('P1','P3','P12','P13','P14')}
    p1=Counter()
    target=show_source(raw,meta,version)
    additional=['ending'] if version=='describe' else ['final_outcome']
    for k in additional:
        text=parsed.get(k)
        if isinstance(text,str):
            names=extract_unknown(text,target)
            if names:
                reports['P12'].append(dict(field=k,missing_names=names,text=text))
    if version=='r44':
        for r in parsed['key_turns'] if isinstance(parsed.get('key_turns'),list) else []:
            if not isinstance(r,dict):
                continue
            for k in ('what','why'):
                x=r.get(k)
                if isinstance(x,str) and (names:=extract_unknown(x,target)):
                    reports['P12'].append(dict(field='key_turns.'+k,step=r.get('step'),missing_names=names,text=x))
    history=[]
    elsewhere=raw['before']+[d.get('text','') for s in meta['steps'] for d in s['docs']]
    for i,u in enumerate(meta['steps'],1):
        history.extend(docbody(d) for d in u['docs'])
        unit=mapped.get(i,{})
        turn,got=unit.get('turn'),unit.get('got')
        strict=quote_audit(turn,u['after'])
        loose=attribution(turn,u['after'],
            [s['after'] for s in meta['steps'] if s['step']!=i],elsewhere)
        unquoted=unmarked_span(turn,u['after'])
        p1.update(dict(n=1,strict=strict['passed'],loose=loose['category']=='ok',unquoted40=bool(unquoted)))
        p1[loose['category']]+=1
        if loose['category']!='ok' or not strict['passed'] or unquoted:
            reports['P1'].append(dict(step=i,loose=loose['category'],strict=strict['passed'],
                                     unquoted40=unquoted,quotes=loose['quotes']))
        if isinstance(got,str):
            reports['P3'].extend(dict(step=i,got=got,**x) for x in unsupported(got,u))
        if not isinstance(turn,str):
            continue
        if '——' in turn:
            tail=turn.split('——',1)[1]
            if names:=extract_unknown(tail,target):
                reports['P12'].append(dict(field='turn_after_dash',step=i,missing_names=names,text=tail))
        quoted=QUOTES.findall(turn)
        if MEMORY.search(turn):
            agent=[q for q in quoted if quote_in(q,u['after'])]
            selected=agent or quoted[:1]
            spoken_dates=sorted({d for q in selected for d in dates(q)},key=lambda x:(x[0] or 0,x[1],x[2]))
            statement=[DATE.sub(' ',fold(q)) if dates(q) else q for q in selected]
            # Extract names from original capitalization after removing known written dates.
            raw_without_dates=[DATE.sub(' ',q) for q in selected]
            names=list(dict.fromkeys(n for q in raw_without_dates for n in quote_names(q)))
            num=sorted({n for q in statement for n in number_values(q)})
            nums=[str(n) for n in num]
            if nums:
                corpus_numbers={n for doc in history for n in number_values(doc)}
            else:
                corpus_numbers=set()
            corpora=[' '+normalized(doc)+' ' for doc in history]
            missing=[name for name in names if not any((' '+normalized(name)+' ') in corpus for corpus in corpora)]
            missing.extend(str(number) for number in num if number not in corpus_numbers)
            seen_dates={value for doc in history for value in dates(doc)} if spoken_dates else set()
            missing.extend(f'{y or 0:04d}-{m:02d}-{d:02d}' for y,m,d in spoken_dates
                           if not any(date_equal((y,m,d),seen) for seen in seen_dates))
            reports['P13'].append(dict(step=i,possible_document_basis=bool(names or nums or spoken_dates) and not missing,
                quotes=selected,quote_verbatim_in_after=bool(agent),names=names,numbers=nums,dates=spoken_dates,missing_terms=missing))
        if MISREAD.search(turn):
            doc_quotes=[q for q in quoted if any(quote_in(q,d) for d in history)]
            reports['P14'].append(dict(step=i,pass_check=len(quoted)>=2 and bool(doc_quotes),
                quote_count=len(quoted),document_quotes=doc_quotes,turn=turn))
    return dict(P1_counts=dict(p1),**reports)

def verified_key(kind,row):
    quote=normalized_ws(row['quote'])
    return (row['step'],row['stance'],quote) if kind=='agent_mentions' else (
        row['step'],row['normalized_doc'],quote,row.get('condition',''))

def paired_locate(left,right):
    result={}
    for kind in FIELDS:
        x,y=({verified_key(kind,r) for r in v['verified'][kind]} for v in (left,right))
        result[kind]=dict(pass1=len(x),pass2=len(y),intersection=sorted(x&y),union=sorted(x|y))
    return result
