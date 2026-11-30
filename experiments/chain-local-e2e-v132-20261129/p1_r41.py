"""R41 loose quote matching with source attribution and original-character offsets."""
import re

DROP=set('*_'+chr(96)+"'\"‘’“”")
QUOTES=re.compile(r'「([^「」]*?)」')
ELLIPSIS=re.compile(r'(?:\.\.\.|…)+')
CJK=re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')


def normalize(text):
    return ' '.join(text.translate(dict.fromkeys(map(ord,DROP))).lower().split())


def normalize_offsets(text):
    chars, offsets=[],[]
    first_space=None
    for index,char in enumerate(text):
        if char in DROP:
            continue
        if char.isspace():
            if chars and first_space is None:
                first_space=index
            continue
        if first_space is not None:
            chars.append(' ')
            offsets.append(first_space)
            first_space=None
        chars.extend(char.lower())
        offsets.extend([index]*len(char.lower()))
    return ''.join(chars),offsets


def fragments(quote):
    pieces=[normalize(p).strip(' .,;:') for p in ELLIPSIS.split(quote)]
    return [s for s in pieces if len(s)>=8]


def mainly_chinese(quote):
    letters=sum(c.isalpha() for c in quote)
    return bool(letters) and len(CJK.findall(quote))*2>letters


def attribution(turn,after,other_afters,elsewhere):
    text,offsets=normalize_offsets(after)
    quoted=QUOTES.findall(turn) if isinstance(turn,str) else []
    chunks=[fragments(q) for q in quoted]
    first=chunks[0][0] if chunks and chunks[0] else None
    position=text.find(first) if first and all(p in text for p in chunks[0]) else -1
    base=dict(first_quote_offset=offsets[position] if position>=0 else None, quotes=quoted,fragments=chunks,
              short_only=bool(quoted) and not any(chunks))
    if not isinstance(turn,str):
        return dict(base,category='not_found')
    if not quoted:
        return dict(base,category='no_quote' if text else 'ok')
    failures=[(q,[p for p in cs if p not in text]) for q,cs in zip(quoted,chunks)]
    failures=[(q,x) for q,x in failures if x]
    if not failures:
        return dict(base,category='ok')
    other=[normalize(p) for p in other_afters if p]
    elsewhere=[normalize(p) for p in elsewhere if p]
    sources=[('other_step',other),('elsewhere',elsewhere)]
    for category,source in sources:
        if any(any(all(p in ref for p in failed) for ref in source) for _,failed in failures):
            return dict(base,category=category)
    if any(mainly_chinese(q) for q,_ in failures):
        return dict(base,category='translated')
    return dict(base,category='not_found')

