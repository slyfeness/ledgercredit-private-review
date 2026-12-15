import json,re
def inspect(body,question):
    result=dict(json_ok=False,format_ok=False,items=[],errors=[])
    clean=body.strip()
    fenced=clean.startswith('```') and clean.endswith('```')
    if fenced:clean=re.sub(r'^```(?:json)?\s*','',clean[:-3],flags=re.I)
    result['bare_json']=False
    try: obj=json.loads(clean)
    except ValueError as e:
        result['errors'].append(str(e))
        return result
    result['bare_json']=not fenced
    result['json_ok']=True
    rows=obj.get('needs') if isinstance(obj,dict) else None
    if not isinstance(rows,list) or not rows:
        result['errors'].append('missing or empty needs')
        return result
    for i,raw in enumerate(rows,1):
        row=raw if isinstance(raw,dict) else {}
        errors=[]
        if row.get('id')!='C'+str(i):errors.append('id')
        for k in ['quote','text']:
            if not isinstance(row.get(k),str) or not row[k].strip():errors.append(k)
        s=row.get('quote') if 'quote' not in errors else ''
        hit=dict(exact=bool(s) and s in question,trim=bool(s) and s.strip() in question,
                 casefold=bool(s) and s.casefold() in question.casefold(),
                 both=bool(s) and s.strip().casefold() in question.casefold())
        result['items'].append(dict(raw=raw,budget='1/'+str(len(rows)),match=hit,errors=errors))
    result['format_ok']=not any(x['errors'] for x in result['items'])
    return result
