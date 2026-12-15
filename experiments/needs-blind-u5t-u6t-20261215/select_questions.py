from pathlib import Path
import json,re
proj=Path.cwd().parent
indices=[proj/'chain-local-e2e-v13-20261129'/j for j in ('EXCLUSION_INDEX.json','FRESH10_MANIFEST.json')]+sorted(proj.glob('chain-local-e2e-v13*-20261129/NEW*SELECTION*.json'))+[proj/'chain-local-e2e-v135-r451-20261130/NEW20C_SOURCE_SELECTION.json']
import hashlib
sha=lambda b:hashlib.sha256(b).hexdigest()
split=proj/'chain-v11-20261124-89561ca1/split.json'
b=split.read_bytes()
assert sha(b)=='f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67'
arr=re.search(rb'"train"\s*:\s*(\[[0-9",\s]*\])',b)[1]
assert sha(arr)=='6c7052dcf85c16102cb2b636c56c6d41d8db841f36c336ebf473eab6e0761fda'
train=set(map(str,json.loads(arr)));assert len(train)==664
old=json.loads(indices[0].read_bytes())['sets']
used={k:{s.split(':')[-1] for s in v['identities'] if s.startswith('question_id:BCP:')} for k,v in old.items()}
for p in indices[1:]:used[p.name]={str(v['qid']) for v in json.loads(p.read_bytes())['roster'].values() if v['dataset']=='BCP'}
used['BCPNEW20']=set(json.loads((proj/'m3-bcpnew20-20261214/SPLIT_AUDIT.json').read_bytes())['checked'])
prep=proj/'probe_m1m2/m1m2_impl/m2-v61-full-prep-192982'
metadata=json.loads((prep/'PREP.json').read_bytes())
assert metadata['train']==664 and metadata['heldout_decoded']==0 and metadata['split_sha256']==sha(b)
source=prep/'questions.json'
assert sha(source.read_bytes())==metadata['question_sha256']=='14004a35c3914a1165a0ba4545c661ada3b5ca394ae7727a631ef97650d61fa4'
db=json.loads(source.read_bytes())

import random,unicodedata,sys,secrets,datetime
assert set(db)==train and all(str(r['id'])==i for i,r in db.items())
questions={i:r['question'] for i,r in db.items()}
del db
assert len(indices)==7
root=Path.cwd()
dest=root/'blind76/frozen'
assert not dest.exists()
def write(n,v):
 p=dest/n;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
finger=lambda s:sha(norm(s).encode())
dirs=[root/'inputs',proj/'ledgercredit-m2m3-v1-20261214/dist/inputs']+[proj/('ledgercredit-needs-v%d-20261214/inputs'%j) for j in [2,3]]+[proj/('needs-v%d-20261215/inputs'%j) for j in [2,3,4]]+[root/'runs'/('needs-u%s-20261215/inputs'%v) for v in ['1','2','2t','3','4','5','6','7']]
previous=set();history={}
for d in dirs:
 files=sorted(d.glob('new20c_*.json'));assert len(files)==20,d
 exact={f.stem:sha(json.loads(f.read_bytes())['question'].encode()) for f in files}
 previous.update(finger(json.loads(f.read_bytes())['question']) for f in files)
 history[str(d.relative_to(proj))]=sha(json.dumps(exact,sort_keys=True).encode())
used['NEEDS_text_match']={i for i,t in questions.items() if finger(t) in previous}
used['round4_ids']=set(metadata['round4_ids'])
assert len(used['NEEDS_text_match'])>=10
blocked=train&set.union(*used.values())
seen=previous|{finger(questions[i]) for i in blocked}
eligible=[];duplicate=[]
for i in sorted(train-blocked,key=int):
 f=finger(questions[i])
 if f in seen:duplicate.append(i);continue
 seen.add(f);eligible.append(i)
assert len(eligible)>20
draw=random.Random(42).sample(eligible,20)
assert not set(draw)&blocked and all(finger(questions[i]) not in previous for i in draw)
assert len({finger(questions[i]) for i in draw})==20
sample={}
mapping={}
rng=secrets.SystemRandom()
for j,i in enumerate(draw,1):
 k='BCP_%02d'%j
 text=questions[i]
 assert isinstance(text,str) and text.strip()
 sample[k]=dict(query_id=i,question=text,sha256=sha(text.encode()))
 groups=['U5T-1','U5T-2','U6T-1','U6T-2'];rng.shuffle(groups)
 mapping[k]=dict(zip('ABCD',groups))
write('QUESTIONS.json',sample)
write('BLIND_KEY.json',mapping)
write('SELECTION.json',dict(seed=42,python=sys.version,algorithm='random.Random(42).sample(sorted(eligible,key=int),20)',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),split=str(split),split_sha256=sha(b),train_array_sha256=sha(arr),source=str(source),source_sha256=sha(source.read_bytes()),train_count=len(train),excluded_count=len(blocked),duplicate_ids=duplicate,exclusion_sets={k:sorted(train&v,key=int) for k,v in used.items()},history_inputs=history,history_unique_normalized_count=len(previous),index_sha256={str(p.relative_to(proj)):sha(p.read_bytes()) for p in indices+[proj/'m3-bcpnew20-20261214/SPLIT_AUDIT.json',prep/'PREP.json']},candidate_count=len(eligible),candidate_ids=eligible,draw=draw,overlap={k:len(v&set(draw)) for k,v in used.items()},question_file_sha256=sha((dest/'QUESTIONS.json').read_bytes()),key_sha256=sha((dest/'BLIND_KEY.json').read_bytes())))
print('pool,blocked,duplicates,eligible,history,NEEDS overlap in pool',len(train),len(blocked),len(duplicate),len(eligible),len(previous),len(used['NEEDS_text_match']))
print(draw,sha((dest/'SELECTION.json').read_bytes()))
