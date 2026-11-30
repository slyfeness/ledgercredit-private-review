"""Literal audits for R42 routes, unquoted passages, and two explicit turn markers."""
import re
import unicodedata

from score_v12 import IGNORED

QUOTED=re.compile(r'《([^《》\n]+)》|「([^「」\n]+)」|『([^『』\n]+)』|“([^“”\n]+)”|"([^"\n]+)"'
                  r'|‘([^‘’\n]+)’|(?<![A-Za-z])\'([^\'\n]+)\'(?![A-Za-z])')
LETTER=r'[A-Z\u00c0-\u00d6\u00d8-\u00de][A-Za-z\u00c0-\u024f0-9]*(?:[-’\'][A-Za-z\u00c0-\u024f0-9]+)*'
JOIN=r'(?:of|the|for|in|on|at|and|de|del|della|la|le|van|von|di|da|du)'
CAPITALS=re.compile(rf'(?<![A-Za-z0-9]){LETTER}(?:(?:[ \t]+{JOIN}){{0,2}}[ \t]+{LETTER})*(?![A-Za-z0-9])')
SCAFFOLD={s.casefold() for s in IGNORED}|{
    'from','as','after','before','between','by','via','using','first','then','there','which','what','where','who',
    'when','according','although','since','how','another','for','while','whose','its','their','true','false','yes',
    'would','could','should','based','if','since','wrong','right','correct','answer','q','s','t','c','r','no','ok',
    'page','source','searches','evidence','english','document','step','tool','agent',
}
MEMORY=re.compile(r'凭记忆\s*[，,、:：]?\s*文档未证')
RESTRICT=re.compile(r'(?:自加|自设|自行\s*(?:加上?|增设|增加|加入|设定|设下|假设|限定)|'
                    r'自己\s*(?:加上?|增加|加入|设定|设下|设了?|设立|引入|限定|预设|给|施加)|'
                    r'擅自\s*(?:加上?|增加|加入|设定|假设|限定|加入)?|'
                    r'额外\s*(?:加上?|增加|加入|加入了|设定|设下|限定|限制)?|凭空\s*(?:加上?|加入|设定)?)'
                    r'[^。；！？\n]{0,16}?(?:限定|限制|条件|筛选|范围)')
QUESTION_MISSING=re.compile(r'题(?:目|干)(?:中|里|本身|原文)?(?:并)?(?:没(?:有)?|未|不曾)'
                            r'(?:明确)?(?:要求|规定|限定|限制|提到|指定|给出|说明|提出)')
AGENT_ACTION=re.compile(r'(?:只(?:搜|查|找|看|考虑|关注|选|限于|查看|接受)|缩小|限定|限制|'
                        r'预设|擅自|只把|只搜索|锁定在|排除了?其他|额外)')
NEGATIVE=re.compile(r'(?:没有|没|并未|未|无|不再|不曾)\s*(?:再|任何|明显|主动|实际|自行)?\s*$')


def clean(text):
    dash=str.maketrans('’‘“”–—', "''\"\"--")
    return ' '.join(unicodedata.normalize('NFKC',text).translate(dash).casefold().split())


def route_names(route):
    named={}
    spans=[]
    for m in QUOTED.finditer(route):
        phrase=next(x for x in m.groups() if x is not None).strip()
        key=clean(phrase)
        if not 2<=len(phrase)<=120 or key in SCAFFOLD or not any(c.isalpha() for c in phrase):
            continue
        if any(c in '。！？；' for c in phrase) or key=='不明':
            continue
        named.setdefault(key,phrase)
        spans.append(m.span())
    for m in CAPITALS.finditer(route):
        if any(a<=m.start() and m.end()<=b for a,b in spans):
            continue
        tokens=m[0].split()
        while tokens and tokens[0].casefold() in SCAFFOLD:
            tokens.pop(0)
        while tokens and tokens[-1].casefold() in SCAFFOLD:
            tokens.pop()
        name=' '.join(tokens)
        if len(name)>=2 and any(c.isalpha() for c in name):
            named.setdefault(clean(name),name)
    return named


def literal_pattern(text):
    left=r'(?<![A-Za-z0-9])' if text and text[0].isascii() and text[0].isalnum() else ''
    right=r'(?![A-Za-z0-9])' if text and text[-1].isascii() and text[-1].isalnum() else ''
    return re.compile(left+re.escape(text)+right)


def route_sources(route,answers,refs,before):
    gold=[clean(x) for x in answers if isinstance(x,str)]
    thinking=[(i,k,clean(t)) for i,s in enumerate(refs,1)
              for k,t in (('before',before[i-1]),('after',s['after'])) if t]
    docs=[(s['step'],d['doc'],clean(d.get('text') or ''),clean(d.get('title') or ''))
          for s in refs for d in s['docs']]
    found=[]
    for key,name in route_names(route).items():
        hit=literal_pattern(key).search
        row=dict(name=name,normalized=key)
        if any(hit(x) for x in gold):
            row['source']='gold'
        else:
            document=next(((i,d,'body') for i,d,body,_ in docs if hit(body)),None)
            if document is None:
                document=next(((i,d,'title') for i,d,_,title in docs if hit(title)),None)
            if document:
                row.update(source='document',stage=document[0],docid=document[1],document_field=document[2])
            else:
                memory=next(((i,k) for i,k,t in thinking if hit(t)),None)
                if memory:
                    row.update(source='thought_only',stage=memory[0],thought_field=memory[1])
                else:
                    row['source']='nowhere'
        found.append(row)
    return found


def unquoted_span(turn,after):
    if not isinstance(turn,str) or re.search(r'「[^「」]*」',turn):
        return None
    t=' '.join(turn.split())
    a=' '.join(after.split())
    if min(len(t),len(a))<40:
        return None
    for i in range(len(t)-39):
        portion=t[i:i+40]
        if portion in a:
            j=i+40
            while j<len(t) and t[i:j+1] in a:
                j+=1
            return t[i:j]
    return None


def restriction_spans(turn):
    if not isinstance(turn,str):
        return []
    hits=[]
    for clause in re.split(r'[。；！？\n]+',turn):
        direct=any(not NEGATIVE.search(clause[max(0,m.start()-8):m.start()]) for m in RESTRICT.finditer(clause))
        narrowed=any(not NEGATIVE.search(clause[max(0,m.start()-8):m.start()]) for m in AGENT_ACTION.finditer(clause))
        if direct or (QUESTION_MISSING.search(clause) and narrowed):
            hits.append(clause.strip())
    return hits

