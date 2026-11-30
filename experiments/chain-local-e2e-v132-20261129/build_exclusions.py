"""Collect explicit historical trajectory, question ID and question-text identities."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
HOME = ROOT.parent
PROV = ROOT/'PROVENANCE'


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open('rb') as handle:
        from hashlib import file_digest
        return file_digest(handle,'sha256').hexdigest()


def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8',newline='\n')


def question_hash(question):
    text=' '.join(unicodedata.normalize('NFKC',question).casefold().split())
    return sha256(text.encode('utf-8')).hexdigest()


def group(name):
    return {'V31':'BCP','BCP10':'BCP','SAGE7':'SAGE','DSW7':'DSW'}.get(name,name)


def qid(tid):
    return tid.split('__rep',1)[0]


def identity(g,tid,q=None,h=None,source_ids=()):
    g=group(g)
    assert g in {'BCP','SAGE','DSW'},g
    result={f'trajectory:{g}:{tid}',f'question_id:{g}:{q or qid(tid)}'}
    result.update(f'source_id:{g}:{x}' for x in source_ids)
    if h:
        assert re.fullmatch(r'[a-f0-9]{64}',h)
        result.add('question_sha256:'+h)
    return result


def main():
    sources={}
    sets={}
    def tracked(p):
        sources[p.relative_to(HOME).as_posix()]=sha(p)
        return p
    def load(rel):
        return read(tracked(HOME/rel))
    def add(name,records,expected=None):
        records=list(records)
        if expected is not None:
            assert len(records)==expected,(name,len(records),expected)
        assert records
        ids=set().union(*records)
        sets[name]=dict(consumed_rows=len(records),identities=sorted(ids),
                        sha256=sha256(('\n'.join(sorted(ids))+'\n').encode('utf-8')).hexdigest())

    old=load('chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json')
    assert sources['chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json']=='09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f'
    look={}
    for g, cohort in old.items():
        for t,row in cohort.items():
            look['old50',g,t]=identity(g,t,h=question_hash(row['question']))
    add('M2_old50',look.values(),50)
    for batch,rel,expected in (
        ('prior60','chain-m2freeze-blind-20261127/blind_run/BLIND_COHORT_MANIFEST.json',60),
        ('dev50_new','chain-m21-reverify-20261127/blind50_run/BLIND50_COHORT_MANIFEST.json',50)):
        m=load(rel)
        assert len(m['roster'])==expected and all(v==0 for v in m['overlap'].values())
        for r in m['roster']:
            look[batch,r['group'],r['trajectory_id']]=identity(r['group'],r['trajectory_id'],r['qid'],r['question_sha256'],r['source_ids'])
        add('M2_'+batch,(v for (b,_,_),v in look.items() if b==batch),expected)
    assert len(look)==160
    z=tracked(HOME/'chain-m22-groundtruth-20261128/calibration/design_archives.zip')
    with ZipFile(z) as archive:
        names={tuple(m.groups()) for name in archive.namelist()
               if (m:=re.fullmatch(r'archive/([^/]+)/V1/results/([^/]+)/([^/]+)/[ab]\.jsonl',name))}
    assert names==set(look),(len(names),len(look),sorted(names-set(look))[:2])
    add('M22_design_archive',(look[x] for x in names),160)
    m22=load('chain-m22-groundtruth-20261128/M22_STATUS.json')
    m222=load('chain-m222-dualroute-20261128/M222_STATUS.json')
    assert m22['stage2'] is None and m222['holdout'] is None

    audit='chain-m223-holdout-cpu-20261128'
    m=load(audit+'/HOLDOUT_MANIFEST.json')
    assert m['base_pool']==150 and m['audited_triggers']==271
    assert {b:n for b,n in m['base_by_batch'].items()}=={'old50':40,'prior60':60,'dev50_new':50}
    add('manual_excluded',(look[tuple(x)] for x in m['manual_excluded']),20)
    add('ideal_excluded',(look[tuple(x)] for x in m['ideal_excluded']),10)
    assert len(m['recall'])==10 and len(old['BCP10'])==10
    add('e2e_used20', [*(look['old50','BCP10',a] for a in old['BCP10']),
                      *(look[r['batch'],r['group'],r['trajectory_id']] for r in m['recall'])],20)
    for name,filename in (('holdout_precision_audit','holdout_precision_audit/EXAMPLES.json'),
                          ('holdout_p_audit','holdout_p_audit/P_EXAMPLES.json')):
        rows=load(audit+'/'+filename)
        add(name,(look[r['batch'],r['group'],r['trajectory_id']]|
                   identity(r['group'],r['trajectory_id'],h=question_hash(r['question'])) for r in rows),
            143 if name=='holdout_precision_audit' else 20)
    header=re.compile(r'^## (.+)-(\d+) \| (old50|prior60|dev50_new)/([^/]+)/([^ ]+) s(\d+) \|',re.M)
    for version in ('chain-m221-holdout-20261128','chain-m222-dualroute-20261128',audit):
        root=HOME/version/'audit'
        with tracked(root/'judgments.tsv').open(encoding='utf-8-sig',newline='') as handle:
            wanted={(r['mech'],int(r['id'])) for r in csv.DictReader(handle,delimiter='\t')}
        locations={}
        for path in sorted(root.glob('*.md')):
            hits=header.findall(path.read_text(encoding='utf-8-sig'))
            if hits:
                tracked(path)
            for mech,number,b,g,t,_ in hits:
                key=(mech,int(number))
                assert key not in locations
                locations[key]=look[b,g,t]
        assert len(wanted)==271 and set(locations)==wanted
        add('audited_triggers_'+version,locations.values(),271)

    prior=load('chain-v131-scale-20261125/SELECTION_v13.json')
    add('legacy_v13_calibration',(identity('BCP',r.get('trajectory_id',r['query_id']),r['query_id'])
                                  for r in prior['selected']+prior['skipped']),100)
    round4=tracked(PROV/'M2_V61_TRAJECTORY_INDEX.jsonl')
    with round4.open(encoding='utf-8') as handle:
        rows=[json.loads(line) for line in handle if line.strip()]
    add('legacy_M2_v61_round4',(identity('BCP',r['trajectory_id'],str(r['question_id'])) for r in rows),399)
    adoption=read(tracked(PROV/'ADOPTION100_SOURCE_IDS.json'))
    add('legacy_BCP100_adoption',(identity('BCP',str(q),str(q)) for q in adoption),100)

    pilot=read(tracked(PROV/'DSW_TRAIN_PILOT_INDEX.json'))
    proof=read(tracked(PROV/'DSW_SPLIT_AUDIT.json'))
    assert len(pilot)==proof['pilot_questions']==16 and proof['sources']['test_v1.jsonl']['rows']==377
    dsw_questions={v for r in look.values() for v in r if v.startswith('question_id:DSW:')}
    assert {f'question_id:DSW:{r["id"]}' for r in pilot}<=dsw_questions
    save(ROOT/'EXCLUSION_INDEX.json',dict(sets=sets,source_sha256=sources,
         design_trajectories=len(look),dsw_pilot=dict(approved_questions=len(pilot),unseen_questions=0),
         m22_holdout_launched=False,m222_holdout_launched=False))
    print(f'{len(sets)} historical exclusion sets, {len(look)} M2 design trajectories, 0 unseen DSW questions in the approved pilot.')


if __name__=='__main__':
    main()
