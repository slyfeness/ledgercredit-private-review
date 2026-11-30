"""Run the frozen three-cohort description matrix with the R45 inference backend."""
from pathlib import Path

from prepare_v12 import digest,read,write
import run_r45 as base
import run_r451

ROOT=Path(__file__).resolve().parent
HOME=ROOT.parent
R45=HOME/'chain-local-e2e-v134-r45-20261129'
R451=HOME/'chain-local-e2e-v135-r451-20261130'
PROMPT='PROMPT_V13_R46_DESCRIBE.json'
FINGERPRINTS={
 HOME/'chain-e2e-v136-plan-20261130'/PROMPT:'62d28fd8be20482fe5b0ecb8bb5e410225f74c01574661e6bbef515168bf4a63',
 HOME/'chain-e2e-v135-plan-20261130/PROMPT_V13_R451_DESCRIBE.json':'f732c522b6a0004c5d8d4d3a52bf911e9325d2f39814fc7a7869f19258b202b4',
 HOME/'chain-e2e-v134-plan-20261129/PROMPT_V13_R45_LOCATE.json':'105b802a34b5301d74a7031af1a7268c1b77334311d4cf5d773eb53059688ecb',
 HOME/'chain-e2e-v136-review-20261130/PREREG_R46.md':'7922051787bbc479cdcc8b61f578bddaa0568288ec113f960880c334047397d1',
}
COHORTS={
 'new20c':dict(run_r451.COHORTS['new20c'],prior='r451',locate_root=R451,root=R451,input_key='new20c_r451_describe'),
 'new20b':dict(run_r451.COHORTS['new20b'],prior='r451',locate_root=R45,root=R45,input_key='NEW20B_INPUTS_V12_NOGOLD'),
 'new20':dict(base.COHORTS['new20'],source=run_r451.PRIOR.parent/'chain-local-e2e-v133-gen20-20261129',
              prior='r45',locate_root=R45,root=R45,input_key='NEW20_INPUTS_V12_NOGOLD')
}
OLD_BUILD=base.build_payload
parse=base.parse

def read_seal(root):
    return {n:h for line in (root/'SHA256SUMS').read_text(encoding='ascii').splitlines() for h,n in [line.split('  ',1)]}

def frozen_file(root,path,seal):
    assert digest(root/path)==seal[path],path
    return read(root/path)

def validate_assets():
    for p,h in FINGERPRINTS.items():
        if digest(p)!=h:
            raise ValueError(f'Frozen fingerprint differs: {p}')
    assert digest(ROOT/PROMPT)==next(iter(FINGERPRINTS.values()))
    validated={}
    for c,spec in COHORTS.items():
        root=spec['root']
        name=c.upper()+'_INPUTS_V12_NOGOLD'
        folder=root/name
        seal=read_seal(root)
        matrix='R451_MATRIX.json' if root==R451 else 'R45_MATRIX.json'
        matrix=frozen_file(root,matrix,seal)
        side=folder/'SHA256SUMS'
        assert digest(side)==seal[name+'/SHA256SUMS']
        actual={n:h for line in side.read_text(encoding='ascii').splitlines() for h,n in [line.split('  ',1)]}
        original=matrix['input_sha256'][spec['input_key']]
        assert len(actual)==20 and actual=={a+'.md':v for a,v in original.items()}
        assert actual.keys()=={p.name for p in folder.iterdir() if p!=side}
        for n,h in actual.items():
            assert digest(folder/n)==seal[name+'/'+n]==h
        validated[c]=dict(folder=str(folder),sha256=digest(side),inputs=original)
    return dict(fingerprints={p.name:v for p,v in FINGERPRINTS.items()},directories=validated)

def freeze():
    validated=validate_assets()
    groups=[]
    for c,info in validated['directories'].items():
        m=read(COHORTS[c]['manifest'])
        cases={a:r['steps'] for a,r in m['roster'].items()}
        assert set(info['inputs'])==set(cases) and not any(m['overlap'].values())
        for p in (1,2):
            groups.append(dict(name=f'{c}_r46_describe_pass{p}',cohort=c,version='describe',pass_id=p,folder=info['folder'],cases=cases))
    write(ROOT/'FROZEN_INPUTS_R46.json',validated)
    write(ROOT/'R46_MATRIX.json',dict(groups=groups,assets_sha256=digest(ROOT/'FROZEN_INPUTS_R46.json')))

def verify():
    cfg=read(ROOT/'R46_MATRIX.json')
    p=ROOT/'FROZEN_INPUTS_R46.json'
    assert digest(p)==cfg['assets_sha256'] and read(p)==validate_assets()
    assert len(cfg['groups'])==6 and sum(len(g['cases']) for g in cfg['groups'])==120
    return cfg['groups']

def messages(root,g,a,n):
    return make_messages((Path(g['folder'])/f'{a}.md').read_bytes().decode('utf-8'),n)

def make_messages(raw,n):
    prompt=read(ROOT/PROMPT)
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=raw))]

def build_payload(name,msg,tokens):
    body=OLD_BUILD(name,msg,tokens)
    body['cache_salt']='ledger-e2e-r46-20261130-'+name
    return body

def check(raw,n,k):
    if not isinstance(raw,dict):
        return ['missing JSON object']
    issues=[]
    conditions=raw.get('conditions')
    if not isinstance(conditions,list) or any(not isinstance(x,dict) or
        not all(isinstance(x.get(f),str) and x[f].strip() for f in ('id','text','meaning')) for x in conditions):
        issues.append('conditions: malformed list')
    elif len({x['id'] for x in conditions})!=len(conditions):
        issues.append('conditions: duplicated id')
    steps=raw.get('steps')
    if not isinstance(steps,list):
        issues.append('steps: missing list')
    else:
        numbers=[x['step'] for x in steps if isinstance(x,dict) and type(x.get('step')) is int]
        if sorted(numbers)!=list(range(1,n+1)) or len(steps)!=len(numbers):
            issues.append('steps: incorrect coverage')
        fields={'step','want','got','turn','claims','dropped','reading','holding','same_as'}
        for i,s in enumerate(steps,1):
            if not isinstance(s,dict) or set(s)!=fields or not all(isinstance(s[k],str) for k in ('want','got','turn','holding')):
                issues.append(f'steps[{i}]: malformed fields')
                continue
            j=s['same_as']
            if j is not None and (type(j) is not int or type(s['step']) is not int or not 1<=j<s['step']):
                issues.append(f'steps[{i}]: invalid same_as')
            for field,keys in [('claims',('quote','source')),('dropped',('candidate','reason_quote')),
                               ('reading',('condition','agent_quote','type'))]:
                a=s[field]
                if not isinstance(a,list) or any(not isinstance(x,dict) or
                        not all(isinstance(x.get(key),str) and x[key].strip() for key in keys) for x in a):
                    issues.append(f'steps[{i}]: invalid {field}')
                elif field=='claims' and len(a)>4:
                    issues.append(f'steps[{i}]: too many claims')
                elif field=='reading' and any(x['type'] not in ('收窄','换了意思') for x in a):
                    issues.append(f'steps[{i}]: invalid reading type')
    if not isinstance(raw.get('ending'),str):
        issues.append('ending: expected string')
    return issues

def execute(root,g,case,n,endpoint,key,cache):
    return base.execute(root,g,case,n,endpoint,key,cache)

def use_request(fn):
    base.request=fn
    base.messages=messages
    base.build_payload=build_payload
    base.check=check

if __name__=='__main__':
    freeze()
    print('Frozen files and exact prior input bytes verified; requests',sum(len(g['cases']) for g in verify()))
