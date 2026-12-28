from parse_events import cells,refs,bare
from prepare import P,read,sha,dump,for_a
import re,json,unicodedata,collections

def drefs(text):
    return list(dict.fromkeys(x for x in refs(text) if x.startswith('D')))

def parse(src,side):
    width=7 if side=='A' else 8
    allow={'P-ret','W','J','无'} if side=='A' else {'P-use','E','待核','无'}
    rows=[]; issues=[]; headers=[]; prev=''; seen={}
    def issue(c):issues.append(dict(code=c,line=i,raw=line))
    for i,line in enumerate(src.splitlines(),1):
        if not line.strip():continue
        v=cells(line)
        if len(v)==width and ('Stage' in v[0] or '阶段' in v[0]) and '类型' in v[width-6]:
            if headers:issue('repeated_header')
            headers.append(i);continue
        if len(v)==width and all(re.fullmatch(':?-+:?',x.replace(' ','')) for x in v):continue
        if len(v)!=width:
            issue('unparsed');continue
        sid=bare(v[0])
        if re.fullmatch('S[0-9]+',sid):sid='S'+sid[1:].zfill(3)
        if not re.fullmatch('S[0-9]{3}',sid):issue('invalid_stage')
        if prev and prev>sid:issue('stage_order')
        prev=sid
        if line in seen:issue('duplicate')
        seen[line]=i
        label=bare(v[-6])
        if label not in allow:issue('invalid_type')
        rows.append(dict(stage=sid,jid=bare(v[1]) if side=='B' else None,kind=label,
                         need=v[-5],claim=v[-4],where=v[-3],evidence=v[-2],reason=v[-1],
                         fields=v,raw=line,line=i))
    if not headers:issues.append(dict(code='no_header',line=0))
    return dict(rows=rows,issues=issues,header_lines=headers)

def build(n,parsed):
    loc=read('LOCATIONS/'+n+'.json')
    src=P('RENDERED/'+n+'.md').read_text()
    stages=[x['display'] for x in loc]
    docs={}; first={}; events=collections.defaultdict(list); behavior={}
    def cut(x):return src[x['begin']:x['end']]
    for stage in loc:
        sid=stage['display']
        for p in stage['pieces']:
            k=p['display']
            if p['kind']=='doc':
                text=cut(p)
                snippet=text.split('\n',1)[1].rsplit('\n原始分数 ',1)[0]
                h=sha(snippet.encode())
                lead=first.setdefault(h,k)
                title=re.search(r'(?mi)^title:[ \t]*(.*)$',snippet)
                docs[k]=dict(id=k,stage=sid,query='Q'+p['event_id'],docid=str(p['docid']),
                             first=lead,first_stage=docs[lead]['stage'] if lead!=k else sid,
                             title=title[1].strip() if title else '（无标题字段）',sha256=h,
                             source=[p['begin'],p['end']],score=p['score'])
            elif p['kind']!='unseen':behavior[k]=cut(p)
    selected=collections.defaultdict(list)
    invalid=[]
    def collect(text,source):
        for key in drefs(text):
            if key in docs:selected[key].append(source)
            else:invalid.append([source,key])
        for k,d in docs.items():
            ident=d['docid']
            if re.search(r'(?i)(?:doc(?:ument)?[ _-]*id|文档(?:编号|号|ID)?|来源|引用|[\[【｜])[\s=:：#"\x27]*'+re.escape(ident)+r'(?!\w)',text):
                selected[k].append(source)
            elif d['title']!='（无标题字段）' and len(d['title'])>=8 and d['title'].casefold() in text.casefold():
                selected[k].append(source)
    for key,value in behavior.items():
        if key[0] in 'TXF':collect(value,'agent:'+key)
    js=[]
    for r in parsed['rows']:
        if r['kind'] not in ('J','P-ret'):continue
        collect(r['raw'],r['kind']+':'+str(r['line']))
        if r['kind']=='J':
            j=dict(id='J%03d'%(len(js)+1),stage=r['stage'],line=r['line'],
                   **{k:r[k] for k in ['need','claim','where','evidence','reason']})
            js.append(j)
            events[j['stage']].append(j)
    required={docs[k]['first'] for k in selected}
    out=src[:loc[0]['begin']].replace('# 完整解题轨迹','# 完整行为轨迹')
    def append(s):
        nonlocal out
        out+='\n\n'+s
        return [len(out)-len(s),len(out)]
    copied={}
    def judgments(items):
        append('### 辅助判断 J（编号｜需求｜实际判断｜责任位置｜证据及历史位置｜用途）\n'+
               '\n'.join('｜'.join(j[k] for k in ('id','need','claim','where','evidence','reason')) for j in items))
    for stage in loc:
        sid=stage['display']
        append('## Stage '+sid)
        for p in stage['pieces']:
            k=p['display']
            if p['kind'] not in ('unseen','doc'):copied[k]=append(cut(p))
        if events[sid]:judgments(events[sid])
        lastq=''
        for p in stage['pieces']:
            if p['kind'] not in ('doc','unseen'):continue
            q='Q'+p['event_id']
            if q!=lastq:
                append('### '+q+' 工具返回')
                lastq=q
            k=p['display']
            if p['kind']=='unseen':
                append(cut(p));continue
            d=docs[k];lead=d['first']
            if k in required:
                d['mode']='full';s=cut(p)
            else:
                d['mode']='alias' if lead in required else 'index'
                s=f"[{k}｜{d['docid']}] "+d['title']
                if lead in required:s+=f"（与 {lead} 正文一致，原始分数 {d['score']}）"
                else:s+='（仅索引）'
            d['target']=append(s)
    for key,items in events.items():
        if key not in stages:
            append('### 原阶段编号无法匹配 '+key);judgments(items)
    append(for_a(src)[loc[-1]['end']:].lstrip('\n'))
    assert list(copied)==list(behavior)
    assert all(out[l:r]==behavior[k] for k,(l,r) in copied.items())
    for k in selected:
        d=docs[docs[k]['first']]
        l,r=d['target'];a,b=d['source']
        assert out[l:r]==src[a:b] and d['stage']<=docs[k]['stage']
    return out,js,dict(selected=dict(selected),docs=docs,unmatched=invalid,behavior=copied,
                       behavior_ok=True,original=len(docs),full=len(required),unique=len(first),
                       per_stage={s:len(events[s]) for s in stages})

