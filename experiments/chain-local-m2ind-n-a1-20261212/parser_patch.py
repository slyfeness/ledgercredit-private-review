"""Normalize explicitly cited and in-scope document headings for an offline parser comparison."""
import re
HEADER = re.compile(r'^\s*#{1,6}\s+(?:\*\*)?(?:文档(?:编号)?|Document|Doc)(?:\s*[：:]\s*|\s+)(?:\*\*)?(.+?)\s*$',re.I)
def repair(text, document_ids):
    ids=sorted(set(document_ids),key=lambda x:(-len(x),x))
    lines=[]
    edits=[]
    source=(text or '').splitlines()
    for n,line in enumerate(source,1):
        h=HEADER.match(line)
        seen=None
        if h:
            value=h[1].lstrip(' \t[【(（')
            for doc in ids:
                if re.match(re.escape(doc)+r'(?=$|[\s：:\]】)）*，,])',value):
                    seen=doc
                    break
        if seen:
            following=next((x for x in source[n:] if x.strip()),'')
            explicit=re.sub(r'^[\s>*•-]+|\*\*','',following)
            if explicit.startswith(('文档编号：','文档编号:')):
                lines.append(line)
                continue
            edits.append(dict(line=n,doc_id=seen,original=line))
            lines.append('- 文档编号：'+seen)
        else:
            lines.append(line)
    return '\n'.join(lines),edits

