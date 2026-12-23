from pathlib import Path as P
import json,os,re,hashlib,collections
L=P(os.environ['L']);E=P(os.environ['e'])
B=next((P(os.environ['b'])/'reports').glob('bcp100x4-github-*/deliverables'))
A=L/'m3-bcpnew20-20261214'
train=set(json.load(open(L/'chain-v11-20261124-89561ca1/split.json'))['train'])
def get(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def getbc():
 for p in sorted((A/'INPUTS').glob('BCPNEW20_*.md')):
  s=p.read_text()
  k=p.stem
  rid=s.splitlines()[0].split()[-1];qid=rid.split('__')[0]
  if qid in train:
   yield k,rid,s,get(B/'trajectories'/qid/(rid+'.json'))
  else:
   assert qid in ['78','317','92'];yield k,rid,s,None
