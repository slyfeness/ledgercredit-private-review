import re
def parse(stage,text,ids):
    items,exceptions=[],[]
    ids=set(map(str,ids))
    lines=text.splitlines()
    if text.strip().strip('“”。')=='无相关信息':
        return [],[],True
    if not text.strip(): exceptions.append(dict(reason='empty',raw=text))
    for i,line in enumerate(lines,1):
        if not line.strip():continue
        a=re.fullmatch(r'\s*(?:[-*+•]|\d+[.、)])?\s*[\[【]([^\]】]+)[\]】]\s*(.+?)\s*',line)
        ident,body=(a[1].strip(),a[2]) if a else (None,line)
        record=dict(id=f'E{stage}.{len(items)+1}',stage=stage,doc_id=ident,information=body)
        items.append(record)
        if not a or ident not in ids or not re.fullmatch(r'\s*- \[[^\]]+\] .+',line):
            exceptions.append(dict(line=i,id=record['id'],raw=line,reason='unparsed' if not a else 'doc_not_in_stage' if ident not in ids else 'format'))
    return items,exceptions,False
def test():
    rows,errs,none=parse(1,'\n'.join('- [7] 内容'+str(i) for i in range(101)),[7])
    assert len(rows)==101 and not errs and not none and rows[100]['information']=='内容100'
    rows,errs,none=parse(2,'- [2] 甲\n- [2] 乙\n- [3] 丙\n续行\n* 【2】 丁',[2])
    assert len(rows)==5 and rows[3]['information']=='续行' and [q['reason'] for q in errs]==['doc_not_in_stage','unparsed','format']
    assert parse(1,'无相关信息。',[])==([],[],True)
    assert parse(1,'',[])[1][0]['reason']=='empty'
    print('Parser PASS: unlimited, same ID, wrong ID, malformed, none, empty')
if __name__=='__main__': test()
