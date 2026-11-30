import json,glob,random,math,collections,os
C="C:/Users/24413/.codex/"
SRC={"prior60":(C+"chain-m2freeze-blind-20261127/blind_run/",C+"chain-m211-cpupatch-20261128/dev_replay/prior60/V1/results/"),
     "dev50_new":(C+"chain-m21-reverify-20261127/blind50_run/",C+"chain-m211-cpupatch-20261128/dev_replay/dev50_new/V1/results/")}
OUT="C:/Users/24413/AppData/Local/Temp/claude/91bc64029ca88fb6/b3e0b710-c0d1-4a1f-a190-bc997fdd0c43/scratchpad/audit/"
occ=collections.defaultdict(list); data={}
for sub,(inp,res) in SRC.items():
    I=json.load(open(inp+"INPUTS.internal.json",encoding="utf-8"))
    R0={(x["group"],x["qid"]):x for x in json.load(open(inp+"Q0_R0_ROSTER.json",encoding="utf-8"))}
    G={}
    for x in json.load(open(inp+"G_LABELS.json",encoding="utf-8")):
        if x["scope"][2]=="a": G[(x["scope"][0],x["scope"][1],x["step"],x["fact_id"])]=(x.get("label") or {}).get("answer_relation")
    GOLD=json.load(open(inp+"GOLD.internal.json",encoding="utf-8"))
    for f in sorted(glob.glob(res+"*/*/a.jsonl")):
        p=f.replace("\\","/").split("/"); g,t=p[-3],p[-2]
        rows=[json.loads(l) for l in open(f,encoding="utf-8")]
        case=I[g][t]; qid=t.split("__")[0]
        data[(sub,g,t)]=dict(rows=rows,case=case,r0=R0.get((g,qid)) or next((v for k,v in R0.items() if k[1]==qid),None),G=G,gold=GOLD.get(g,{}).get(t) if isinstance(GOLD.get(g),dict) else GOLD.get(t))
        for r in rows:
            for m in set(r["mechanisms"]): occ[m].append((sub,g,t,r["step"]))
rng=random.Random(20261128); samp={}
for m,L in occ.items():
    k=max(1,math.ceil(len(L)/4)); samp[m]=sorted(rng.sample(L,k))
def cut(s,n): s=" ".join(str(s).split()); return s if len(s)<=n else s[:n]+"…"
for m,S in samp.items():
    lines=[f"# {m}  抽 {len(S)}/{len(occ[m])}\n"]
    for i,(sub,g,t,s) in enumerate(S,1):
        D=data[(sub,g,t)]; rows=D["rows"]; r=rows[s-1]; case=D["case"]
        st={x["step"]:x for x in case["steps"]}
        ev=[e for e in r["mechanism_evidence"] if e["mechanism"]==m]
        lines.append(f"## {m}-{i:02d} | {sub}/{g}/{t} s{s} | 答案={cut(D['gold'],40)} | 交卷={cut(case.get('final_answer'),50)}")
        lines.append(f"题: {cut(case['question'],260)}")
        if m in ("自加限定","沿限定走","无效排除","知错不改","重复核实","有进展","改正","坚持无据候选") and D["r0"]:
            lines.append("条件: "+" | ".join(f"{c['id']}[{c.get('role')}]:{cut(c['text'],70)}" for c in D["r0"]["conditions"]))
        prev=[f"s{x['step']}:{cut(' / '.join(map(str,x['query'])),90)}" for x in case["steps"] if s-3<=x["step"]<s]
        lines.append("前几步查询: "+" ‖ ".join(prev))
        lines.append(f"本步查询: {cut(' / '.join(map(str,st[s]['query'])),160)}")
        lines.append(f"思考: {cut(' '.join(x['text'] for x in st[s].get('after',[])),650)}")
        lines.append(f"规则: {json.dumps(ev,ensure_ascii=False)[:420]}")
        lines.append(f"账本: bet={r['bet']} grounded={r['bet_grounded']} 前提={[p.get('terms') for p in r['premises_active']][:4]} 冲突={[(c.get('object'),c.get('condition'),cut(c.get('quote') or c.get('text') or '',60)) for c in r['conflicts_open']][:3]}")
        fid=set(x for e in ev for x in (e.get("facts") or []))
        for fct in r["facts"]:
            if fct["id"] in fid:
                lines.append(f"  事实{fct['id']} {fct['object']}[{fct.get('role')}] {[(c['id'],c['effect']) for c in fct['conditions']]} G={D['G'].get((g,t,s,fct['id']))}: {cut(fct['quote'],200)}")
        lines.append("")
    open(OUT+f"{m}.md","w",encoding="utf-8").write("\n".join(lines))
print({m:f"{len(S)}/{len(occ[m])}" for m,S in samp.items()})
