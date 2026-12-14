from parse5 import align
import re
def attach(qs,text):
    strict,issues=align(qs,text)
    if not issues:return strict,[],[]
    def clean(s):
        m=re.match(r'^\s*[-*•]?\s*(?:\[调用\s*)?(\d+)(?:\.\s*|\s+)(?:\[调用\1\]\s*)?((?:搜索|打开).*)$',s)
        return f'- [调用{m[1]}] {m[2]}' if m else s
    x,e=align(qs,'\n'.join(clean(s) for s in text.splitlines()))
    for item in x:
        for v in item['match']:v['raw']=text.splitlines()[v['line']-1]
    return x,issues,e

