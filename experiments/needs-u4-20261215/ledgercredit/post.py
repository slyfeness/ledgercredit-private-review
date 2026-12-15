"""Offline syntax normalization. Do not infer missing citations."""
from c3 import parse as strict
import re
def parse(stage,text,ids):
    plain=text.strip()
    if re.fullmatch(r'-\s*无相关信息。?',plain):
        return [],[dict(reason='bulleted_none',raw=text)],True
    records,err,no=strict(stage,text,ids)
    if no or not records:return records,err,no
    raw={e['id']:e for e in err}
    for r in records:
        code=r['doc_id']
        if code:
            r['doc_id']=re.sub(r'^文档(?:编号)?\s*[:：]?\s*','',code)
            if code!=r['doc_id'] and r['doc_id'] in ids:raw[r['id']]['reason']='doc_prefix'
        else:
            pair=re.fullmatch(r'\s*-\s*(?:\[文档\s+)?([\w:.-]+)\s+(.+)',r['information'])
            if pair and pair[1] in ids:
                r['doc_id'],r['information']=pair.groups()
                raw[r['id']]['reason']='explicit_unbracketed_id'
    return records,err,no
if __name__=='__main__':
    ids=['333','wiki25:12']
    r,e,n=parse(2,'- [文档 333] xx\n- [文档编号 wiki25:12] yy\n- [文档 123] zz\n- 333 nn\n- 999 foo\n末行',ids)
    assert [a['doc_id'] for a in r]==['333','wiki25:12','123','333',None,None]
    assert len(e)==len(r) and r[-1]['information']=='末行'
    assert parse(2,'- 无相关信息',ids)[2]
    print('POST PARSER PASS')
