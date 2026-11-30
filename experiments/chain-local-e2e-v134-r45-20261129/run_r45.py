"""Render sealed R45 input variants and execute requests using the frozen service."""
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import json
import re
import shutil
from time import monotonic,sleep
from urllib.error import HTTPError

from prepare_v12 import read,write,digest
from run_v12 import summarize_response
from run_r4 import check_r4
from render_r45 import seal_folder

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT.parent/'chain-local-e2e-v133-gen20-20261129'
PLAN=ROOT.parent/'chain-e2e-v134-plan-20261129'
HASHES={
    'r44':('PROMPT_V13_R44.json','b81db50092ed2091d8328d86a57c4af50ce1ab08dbb9ce969515ad8ab6616ded'),
    'describe':('PROMPT_V13_R45_DESCRIBE.json','e4cbb07fb9335b6deb66b19b1fe95e8b245989823de5eba66fcfcbd3a12ae058'),
    'locate':('PROMPT_V13_R45_LOCATE.json','105b802a34b5301d74a7031af1a7268c1b77334311d4cf5d773eb53059688ecb'),
}
SEALED=ROOT.parent/'chain-e2e-v134-review-20261129/PREREG_R45.md'
SEALED_SHA='974e7b3bda2e295688a26f339c75b3fd4a2e63749a2c72bd53f77c4bc546acc7'
INPUT_DIR={
    ('new20b','r44'):'NEW20B_INPUTS_V11',
    ('new20b','describe'):'NEW20B_INPUTS_V12_NOGOLD',
    ('new20b','locate'):'NEW20B_INPUTS_V12',
    ('new20','describe'):'NEW20_INPUTS_V12_NOGOLD',
    ('new20','locate'):'NEW20_INPUTS_V12',
}
COHORTS={
    'new20b':dict(manifest=ROOT/'NEW20B_MANIFEST.json',v11=ROOT/'NEW20B_INPUTS_V11',
                  meta=ROOT/'NEW20B_INPUTS_V11/NEW20B_INPUTS_META.json'),
    'new20':dict(manifest=PRIOR/'NEW20_MANIFEST.json',v11=PRIOR/'NEW20_INPUTS',
                 meta=PRIOR/'NEW20_INPUTS/NEW20_INPUTS_META.json')
}
GROUPS={(c,k):f'{c}_r44' if k=='r44' else f'{c}_r45_{k}' for c,k in INPUT_DIR}
STEP=re.compile(rb'(?m)^## \xe6\xad\xa5 (\d+)\r?$')
QUERY='查询: '.encode('utf-8')
GOLD='标准答案: '.encode('utf-8')

def label(n):
    return f'查询（第 {n-1} 步调用后思考末尾发出）: '.encode('utf-8')

def step_queries(raw,expected,target=False):
    steps=list(STEP.finditer(raw))
    assert [int(x[1]) for x in steps]==list(range(1,expected+1))
    touched=[]
    for i,step in enumerate(steps,1):
        stop=steps[i].start() if i<expected else len(raw)
        section=raw[step.end():stop]
        boundary=section.index(b'\n'+'返回:'.encode('utf-8'))
        prefix=label(i) if target and i>=2 else QUERY
        expression=re.compile(rb'(?m)^'+re.escape(prefix))
        match=expression.search(section[:boundary])
        assert match,i
        touched.append((step.end()+match.start(),step.end()+match.end(),i))
    return touched

def stitch(v11,expected):
    before=step_queries(v11,expected)
    v12=v11
    for a,b,n in reversed(before[1:]):
        v12=v12[:a]+label(n)+v12[b:]
    after=step_queries(v12,expected,target=True)
    roundtrip=v12
    for a,b,n in reversed(after[1:]):
        roundtrip=roundtrip[:a]+QUERY+roundtrip[b:]
    assert roundtrip==v11
    header=v12[:STEP.search(v12).start()]
    gold=list(re.finditer(rb'(?m)^'+re.escape(GOLD)+rb'[^\r\n]*(?:\r?\n)',header))
    assert len(gold)==1
    a,b=gold[0].span()
    nogold=v12[:a]+v12[b:]
    assert nogold[:a]+gold[0][0]+nogold[a:]==v12
    assert b'\n'+GOLD not in nogold[:STEP.search(nogold).start()]
    return v12,nogold,len(before)-1

def freeze():
    assert digest(SEALED)==SEALED_SHA
    for k,(n,h) in HASHES.items():
        origin=(ROOT.parent/'chain-e2e-v133-plan-20261129' if k=='r44' else PLAN)/n
        assert digest(ROOT/n)==digest(origin)==h
    groups=[]
    entries={}
    all_manifest={}
    changes=[]
    for c,paths in COHORTS.items():
        m=read(paths['manifest'])
        all_manifest[c]=m
        assert not any(m['overlap'].values()) and len(m['roster'])==20
        v11=paths['v11']
        v12=ROOT/(c.upper()+'_INPUTS_V12')
        nogold=ROOT/(c.upper()+'_INPUTS_V12_NOGOLD')
        v12.mkdir(exist_ok=True)
        nogold.mkdir(exist_ok=True)
        names=set()
        for a,r in m['roster'].items():
            n=r['steps']; filename=a+'.md'; names.add(filename)
            p=v11/filename
            assert digest(p)==r['unmarked_sha256'],a
            raw,nog,change=stitch(p.read_bytes(),n)
            for data,dest in ((raw,v12),(nog,nogold)):
                (dest/filename).write_bytes(data)
            changes.append(dict(case=a,cohort=c,steps=n,changed_query_labels=change,
                gold_header_lines_removed=1,v11_sha256=digest(p),
                v12_sha256=digest(v12/filename),nogold_sha256=digest(nogold/filename),
                byte_comparison='passed'))
        for d in (v12,nogold):
            seal_folder(d,names)
        if c=='new20':
            full=ROOT/'NEW20_FULLDOCS'
            full.mkdir(exist_ok=True)
            for a,r in m['roster'].items():
                src=PRIOR/'NEW20_FULLDOCS'/f'{a}.md'
                assert digest(src)==r['fulldocs_sha256']
                shutil.copyfile(src,full/src.name)
            seal_folder(full,names)
    assert not {r['question_sha256'] for r in all_manifest['new20']['roster'].values()} & {
        r['question_sha256'] for r in all_manifest['new20b']['roster'].values()}
    for (c,k),folder in INPUT_DIR.items():
        cases={a:x['steps'] for a,x in all_manifest[c]['roster'].items()}
        entries[folder]={a:digest(ROOT/folder/f'{a}.md') for a in cases}
        for i in (1,2):
            groups.append(dict(name=f'{GROUPS[c,k]}_pass{i}',cohort=c,version=k,pass_id=i,folder=folder,cases=cases))
    write(ROOT/'INPUT_VALIDATION_R45.json',dict(total_cases=len(changes),per_case=changes,
        labels_changed=sum(r['changed_query_labels'] for r in changes),byte_mismatches=0,
        gold_headers_removed=len(changes),seal_checked_without_inspecting_content=True))
    write(ROOT/'R45_MATRIX.json',dict(groups=groups,input_sha256=entries,prereg_sha256=SEALED_SHA,
        prompt_sha256={k:v for k,(_,v) in HASHES.items()},
        cohort_manifest_sha256={c:digest(p['manifest']) for c,p in COHORTS.items()}))

def verify():
    r=read(ROOT/'R45_MATRIX.json')
    assert digest(SEALED)==SEALED_SHA==r['prereg_sha256']
    for k,(n,h) in HASHES.items():
        assert digest(ROOT/n)==r['prompt_sha256'][k]==h
    for p,a in r['input_sha256'].items():
        assert all(digest(ROOT/p/f'{id}.md')==h for id,h in a.items())
    assert all(digest(COHORTS[c]['manifest'])==h for c,h in r['cohort_manifest_sha256'].items())
    assert len(r['groups'])==10 and sum(len(g['cases']) for g in r['groups'])==200
    return r['groups']

def make_messages(version,raw,n):
    prompt=read(ROOT/HASHES[version][0])
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=raw))]

def messages(root,group,case,n):
    return make_messages(group['version'],(root/group['folder']/f'{case}.md').read_bytes().decode('utf-8'),n)

def build_payload(name,msg,tokens):
    cap=min(32768,98304-tokens-512)
    assert cap>0
    return dict(model='Qwen3.5-27B',messages=msg,max_tokens=cap,temperature=.6,top_p=.95,
                chat_template_kwargs={'enable_thinking':True},cache_salt='ledger-e2e-r45-20261129-'+name)

def strict_object(text):
    value=json.loads(text)
    if not isinstance(value,dict):
        raise ValueError('Not a JSON object')
    return value

def parse(text):
    if not isinstance(text,str) or '{' not in text or '}' not in text:
        return dict(parsed=None,repaired=False,escaped_quote_count=0,error='no_object')
    value=text[text.index('{'):text.rindex('}')+1]
    try:
        return dict(parsed=strict_object(value),repaired=False,escaped_quote_count=0)
    except ValueError:
        pass
    inside=False
    escaped=False
    count=0
    chars=[]
    for i,ch in enumerate(value):
        if inside and escaped:
            escaped=False
        elif inside and ch=='\\':
            escaped=True
        elif ch=='"':
            if not inside:
                inside=True
            else:
                j=i+1
                while j<len(value) and value[j].isspace():
                    j+=1
                if j<len(value) and value[j] in ',}]:':
                    inside=False
                else:
                    chars.append('\\')
                    count+=1
        chars.append(ch)
    try:
        return dict(parsed=strict_object(''.join(chars)),repaired=True,escaped_quote_count=count)
    except ValueError:
        return dict(parsed=None,repaired=False,escaped_quote_count=count,error='JSONDecodeError_after_repair')

def check(raw,n,k):
    if raw is None:
        return ['missing JSON object']
    if k=='r44':
        root=PRIOR/'R44_ADDON'
        # Preserve the historical treatment of ordinary fields and independently audit directions.
        errors=check_r4(raw,n)
        directions=raw.get('directions')
        if not isinstance(directions,list):
            return [*errors,'directions: missing list']
        for i,x in enumerate(directions,1):
            if not isinstance(x,dict) or not isinstance(x.get('what'),str) or not x['what'].strip() \
                or not isinstance(x.get('yield'),str) or x.get('kind') not in ('候选','方向','限定') \
                or x.get('is_gold') not in ('是','否','不适用') or type(x.get('from_step')) is not int \
                or type(x.get('to_step')) is not int or not 1<=x['from_step']<=x['to_step']<=n:
                errors.append(f'directions[{i}]: invalid fields')
        return errors
    if k=='locate':
        return [f'{key}: missing list' for key in ('answer_hits','agent_mentions','path_facts')
                if not isinstance(raw.get(key),list)]
    issues=[]
    steps=raw.get('steps')
    if not isinstance(steps,list):
        issues.append('steps: missing list')
    else:
        numbers=[s['step'] for s in steps if isinstance(s,dict) and type(s.get('step')) is int]
        if sorted(numbers)!=list(range(1,n+1)) or len(steps)!=len(numbers):
            issues.append('steps: incorrect coverage')
        for i,s in enumerate(steps,1):
            fields={'step','want','got','turn','holding','same_as','narrowing'}
            if not isinstance(s,dict) or set(s)!=fields or not all(isinstance(s[k],str) for k in ('want','got','turn','holding')):
                issues.append(f'steps[{i}]: malformed fields')
                continue
            earlier=s['same_as']
            if earlier is not None and (type(earlier) is not int or not 1<=earlier<i):
                issues.append(f'steps[{i}]: invalid same_as')
            narrower=s['narrowing']
            if narrower is not None and (not isinstance(narrower,dict) or set(narrower)!={'question','agent'}
                    or not all(isinstance(x,str) and x.strip() for x in narrower.values())):
                issues.append(f'steps[{i}]: invalid narrowing')
    if not isinstance(raw.get('ending'),str):
        issues.append('ending: expected string')
    return issues

def execute(root,g,case,n,endpoint,key,table):
    dst=root/'RAW'/g['name']/f'{case}.json'
    assert not dst.exists()
    msg=messages(root,g,case,n)
    payload=build_payload(g['name'],msg,table[g['name']][case])
    start=monotonic()
    output=[]
    for i in range(4):
        begin=monotonic()
        item=dict(attempt=i+1,parsed=None)
        try:
            item.update(summarize_response(request(endpoint+'/v1/chat/completions',payload,timeout=3600)))
            item.update(parse(item.get('content')))
        except HTTPError as err:
            item.update(http_status=err.code,error='HTTPError')
            err.close()
        except (OSError,ValueError,KeyError,TypeError) as err:
            item['error']=type(err).__name__
        item['elapsed']=round(monotonic()-begin,3)
        if item.get('reasoning_content') is not None and item.get('reasoning_tokens') is None:
            try:
                item['reasoning_tokens']=request(endpoint+'/tokenize',dict(model=payload['model'],
                    prompt=item['reasoning_content'],add_special_tokens=False),timeout=180)['count']
                item['reasoning_token_source']='retokenized_text_no_special_tokens'
            except (OSError,ValueError,KeyError):
                item['reasoning_token_count_error']=True
        output.append(item)
        if item['parsed'] is not None or i==3:
            break
        sleep(i+1)
    row=dict(output[-1],group=g['name'],version=g['version'],trajectory_id=case,expected_steps=n,
        requested_model=payload['model'],request_prompt_tokens=table[g['name']][case],max_tokens=payload['max_tokens'],
        cache_isolation=payload['cache_salt'],retries=len(output)-1,attempts=output,
        completed_utc=datetime.now(timezone.utc).isoformat(),elapsed=round(monotonic()-start,3))
    row['format_errors']=check(row['parsed'],n,g['version'])
    write(dst,row)
    return row

def old_repair():
    src=PRIOR/'R44_ADDON/RAW/new20_qwen27b_r44_pass2/new20_01.json'
    old=read(src)
    assert old['parsed'] is None and len(old['attempts'])==4
    write(ROOT/'OLD_R44_NEW20_01_REPAIR.json',dict(source_sha256=digest(src),trajectory_id='new20_01',
        checks=[dict(attempt=x['attempt'],finish_reason=x.get('finish_reason'),**parse(x.get('content'))) for x in old['attempts']]))

if __name__=='__main__':
    old_repair()
    freeze()
    print('Byte validation passed; 200 requests sealed.',len(verify()))
