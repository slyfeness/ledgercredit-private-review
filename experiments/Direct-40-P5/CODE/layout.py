"""Offline lossless representation for a combined location cell. Never used for inference."""
from bridge import cells, bare, parse, re, drefs
def normalize_layout(data,phase):
    if phase!='A': return data
    issues=[]; rows=data['rows'][:]
    for x in data['issues']:
        v=cells(x.get('raw',''))
        if (x['code']=='unparsed' and len(v)==6 and bare(v[1]) in ('P-ret','W')
            and re.fullmatch('S[0-9]{3}',bare(v[0])) and re.match(r'^Q\d+[/；]',v[4])
            and (drefs(v[4]) or (bare(v[1])=='W' and re.search(r'[；/][TQX][0-9]+',v[4])))):
            row=parse('| '+' | '.join(v[:5]+['—',v[5]])+' |','A')['rows'][0]
            row.update(line=x['line'],raw=x['raw'],combined_fields=v)
            rows.append(row)
            issues.append(dict(x,code='combined_location',stage=row['stage']))
        else:issues.append(x)
    return dict(data,rows=sorted(rows,key=lambda r:r['line']),issues=issues)
