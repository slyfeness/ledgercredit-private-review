"""Index each manual-reference step and emit blind-review worksheets."""
import csv, hashlib,json,re
from pathlib import Path
from design import ROOT,A0,OLD,sha,write
import m2ind as m
from assemble import receipt,read_specs
ref=Path('REF20_CHAINS.local.md')
assert sha(ref)=='6d41dbeeA82132597c85761f2f0b9c9a19fa3b5bb1910886030dc51646db9f3b'.lower()
ref_steps={}
for segment in re.split(r'(?m)^## (?=new20c_)',ref.read_text())[1:]:
    tid=segment.splitlines()[0].strip()
    for line in segment.splitlines():
        if not re.match(r'^\| \d+ \|',line):continue
        cells=line.strip('|').split(' | ')
        assert len(cells)==5,(tid,cells[0],len(cells))
        k=int(cells[0])
        ref_steps[tid,k]=cells[3:5]
assert len(ref_steps)==173 and {t for t,k in ref_steps}==set(m.CASES)
def fmt(s):
    return str(s).replace('\n',' ').replace('\t',' ')
def refs_only():
    checks=[]
    for (tid,k),rows in ref_steps.items():
        tr=m.load_traj('inputs',tid)
        assert len(rows)==2 and 1<=k<=len(tr['stages'])
        checks.append(dict(tid=tid,stage=k,c3_bytes=len(rows[0].encode()),c4_bytes=len(rows[1].encode())))
    write(ROOT/'REFERENCE_COVERAGE.json',dict(reference_digest=sha(ref),stages=len(ref_steps),trajectories=len(m.CASES),checked=checks))
def build_packet():
    table={}
    secret={}
    base={ (j['pass'],j['tid'],j['stage_n'],j['column']):j for j in read_specs(A0/'JOBS.jsonl')}
    csv_path=ROOT/'SEMANTIC_ANNOTATION_TEMPLATE.tsv'
    with csv_path.open('w',encoding='utf-8',newline='') as fp:
        w=csv.writer(fp,delimiter='\t')
        w.writerow(['token','trajectory','stage','column','reference_item_id','output_item_id','verdict','match_kind','source_span','reason'])
        for (tid,k),fields in sorted(ref_steps.items()):
            tr=m.load_traj('inputs',tid)
            st=tr['stages'][k-1]
            for c in (3,4):
                cases=[]
                ids=[]
                for ps in ('pass1','pass2'):
                    j=base[ps,tid,k,c]
                    if j['skip']:continue
                    for arm in ('M2IND','A0',f'A1-C{c}'):
                        t=hashlib.sha256(f'm2a1-blind|{tid}|{k}|{c}|{ps}|{arm}'.encode()).hexdigest()[:14]
                        cases.append(dict(token=t,content=json.loads(receipt(arm,j).read_bytes())['content']))
                        ids.append(t)
                        secret[t]=dict(tid=tid,stage=k,column=c,pass_id=ps,arm=arm)
                        w.writerow([t,tid,k,c,'','','','','',''])
                source=m.fragment(tr,c,k)[0]
                table.setdefault(tid,[]).append(dict(stage=k,column=c,reference=fields[c-3],source=source,variants=sorted(cases,key=lambda v:v['token'])))
    private=ROOT/'LOCAL_REVIEW'
    private.mkdir(exist_ok=True)
    for tid,rows in table.items():
        write(private/f'{tid}.json',rows)
    write(private/'KEY.json',secret)
    write(ROOT/'SEMANTIC_REVIEW_COVERAGE.json',dict(assembled=173,columns=346,requests=len(secret),reference_sha256=sha(ref)))
if __name__=='__main__':
    import sys
    refs_only()
    if 'reference-only' not in sys.argv:build_packet()

