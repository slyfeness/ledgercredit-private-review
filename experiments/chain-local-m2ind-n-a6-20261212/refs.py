from prepare import *
for p,n in [(A4,'A2-C3'),(A4,'A4'),(A5,'C4'),(A5,'C4-Think'),(A5,'C1'),(A5,'C2')]:
    a=read(p/'COST.json')[n]
    print(n,list(a.keys())[:16], [a[k]['total'] for k in ('input','reasoning','content','completion')],a['elapsed']['p95'],a.get('wall'))
for k in ('C4','C4-Think'):print(k, read(A5/'SCORES.json')[k])
import csv
from collections import Counter
for a in ['A2-C3','A4-C3-Think']:
    print(a,Counter((x['类型'],t) for x in csv.DictReader(open(A4/'JUDGMENTS_A4.tsv'),delimiter='\t') for t in x[a]))

