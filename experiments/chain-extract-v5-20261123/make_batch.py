from pathlib import Path
p=Path("run_v5_batch.py")
s=(Path("C:/Users/24413/.codex/chain-extract-v4-20261123")/"run_v4_batch.py").read_text(encoding="utf-8")
s=s.replace("from chain_extractor_v4 import run_case, v4_prompts",
            "from chain_extractor_v5 import extract_conditions, read_prompts, run_case")
a=s.index('CONDITIONS="')
b=s.index('FILES=',a)
s=s[:a]+s[b:]
s=s.replace('def frozen_inputs(prepared,split_path,condition_path):','def frozen_inputs(prepared,split_path):')
a=s.index('    raw=condition_path.read_bytes()')
b=s.index('    result={}',a)
s=s[:a]+s[b:]
s=s.replace('    return result,{r["query_id"]:r["conditions"] for r in rows}','    return result')
s=s.replace('def write_log(path,cfg,prompts,runs,seconds):','def write_log(path,cfg,prompts,conditions,runs,seconds,service):')
s=s.replace('    rows=[r for summary in runs.values() for r in summary["raw"]]',
'''    c_raw=[item["receipt"] for condition in conditions for item in condition["attempts"]]
    rows=[*c_raw,*(r for summary in runs.values() for r in summary["raw"])]''')
s=s.replace('    assert all(row["phase"]!="C" for row in rows)\n','')
s=s.replace('    assert set(runs)=={(g,q,r) for g in ("S","W") for q in IDS for r in ("R1","R2")}',
            '    assert set(runs)=={("S",q,r) for q in IDS for r in ("R1","R2")}')
s=s.replace('# 思维链提取 v4 运行记录','# 思维链提取 v5 运行记录').replace(
'- S、W 各有 8 条轨迹的 R1、R2，合计 32 份收尾回执。整条失败见下表。','- S 组 8 条轨迹均有 R1、R2 的收尾回执。')
s=s.replace('         "- 每条请求的推理强度参数均为 medium。逐次回执见下表。",',
'''         f"- 服务布局 {service['layout']}。{service.get('fallback') or '新服务按计划启动。'}",
         "- 拆条件及建链请求的推理强度参数均核对为 medium。逐次回执见下表。",''')
s=s.replace('- S、A1、A2、B、F、W 提示词从本轮指令原文提取。C 沿用 v3 原文。七个 SHA-256 已在运行前核对。',
            '- C、S、A1、A2、B、F 六个提示词从本轮指令原文提取。A1、A2 与 v4 字节一致。六个 SHA-256 已在运行前核对。')
s=s.replace("{os.environ['SLURM_STEP_ID']}","{os.environ.get('SLURM_STEP_ID','batch')}")
s=s.replace('         f"- 条件沿用 v3 提交 {CONDITION_COMMIT}，SHA-256 {CONDITIONS}。拆条件请求为 0。八题均核对为训练题。",',
            '         "- 八题均核对为训练题。C 先产出答案对象类型，后续各阶段使用该类型。",')
s=s.replace('         f"- W 因输出长度截断可用 {cfg[\'whole_max_tokens\']} token 重跑一次。S 条件补问使用 B 原提示，限一次。",',
            '         "- S 条件补问使用 B 原提示，限一次。",')
s=s.replace('|整条失败|W 步数及编号一致|','|整条失败|中间对象冲突|最终候选数|')
s=s.replace('|---:|---:|---|"])','|---:|---:|---:|---:|"])')
s=s.replace('        check=result["step_check"]["exact_order_and_count"] if group=="W" else None\n','')
s=s.replace('result["steps"],*counts.values(),check','result["steps"],*counts.values(),result["candidate_conflicts"],result["final_candidates"]')
s=s.replace('        totals.update({f"{group}_{k}":val for k,val in counts.items()})',
'''        totals.update({f"{group}_{k}":val for k,val in counts.items()})
        totals["checking_object_candidate_conflicts"]+=result["candidate_conflicts"]''')
a=s.index('    for (group,q,run),result in runs.items():',s.index('"", "## 每次请求的回执"') if '"", "## 每次请求的回执"' in s else s.index('"## 每次请求的回执"'))
s=s[:a]+'''    for condition in conditions:
        for item in condition["attempts"]:
            row=item["receipt"]
            log.append(markdown_row(("C",condition["query_id"],None,"C",None,item["attempt"],row["elapsed_seconds"],
                                     row["output_tokens"],row["request"]["max_tokens"],row["request"]["reasoning_effort"],
                                     row["finish_reason"],row["error"])))
'''+s[a:]
s=s.replace('"condition_requests":0','"condition_requests":len(c_raw),"condition_retries":sum(x["retried"] for x in conditions),\n                   "condition_fallbacks":sum(x["sentence_fallback"] for x in conditions)')
a=s.index("def main(")
s=s[:a]+'''def main(prepared,split,work):
    t=monotonic()
    source=Path(__file__).parent
    cfg=load(source/"config_v5.json")
    if (cfg["reasoning_effort"],cfg["model"],cfg["temperature"],cfg["max_tokens"])!=("medium","gpt-oss-120b",0,16384):
        raise ValueError("v5 request settings differ from the task")
    service=load(work/"SPEED_RECEIPT.json")
    if service["gate"] is not True:
        raise RuntimeError("service gate did not pass")
    urls=service["endpoints"]
    prompts=read_prompts(source)
    if prompt_hashes(prompts)!=load(source/"PROMPT_HASHES.json"):
        raise RuntimeError("v5 prompt text differs from the task attachment")
    data=frozen_inputs(prepared,split)
    print(encode({"validated_train_inputs":len(data),"chain_runs":16,"service_layout":service["layout"]}),flush=True)
    out=work/"delivery"
    out.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        def condition(pair):
            i,q=pair
            row=extract_conditions(data[q]["question"],prompts["C"],{**cfg,"url":urls[i%len(urls)]},
                                   work/"condition_checkpoint"/q)
            print(encode({"query":q,"phase":"C","attempts":len(row["attempts"]),
                          "fallback":row["sentence_fallback"]}),flush=True)
            return {"query_id":q,**row}
        conditions=list(pool.map(condition,enumerate(IDS)))
    by_id={x["query_id"]:x for x in conditions}
    jsonl(out/"CONDITIONS.jsonl",conditions)
    jobs=[("S",q,r) for q in IDS for r in ("R1","R2")]

    def chain(pair):
        i,(group,q,run)=pair
        replica=i%len(urls)
        rel=Path(group)/(q+"__rep1")/run
        def progress(phase,stage,attempts,error):
            print(encode({"query":q,"run":run,"phase":phase,"stage":stage,"attempts":attempts,"error":error}),flush=True)
        run_work=work/"chain_work"/rel
        result=run_case(data[q],by_id[q],prompts,{**cfg,"url":urls[replica]},run_work,progress)
        (out/rel).mkdir(parents=True,exist_ok=True)
        for name in FILES:
            (out/rel/name).write_bytes((run_work/name).read_bytes())
        print(encode({"query":q,"run":run,"chain_complete":True,"replica":replica,
                      "requests":len(result["raw"]),"conflicts":result["candidate_conflicts"]}),flush=True)
        return result

    with ThreadPoolExecutor(max_workers=16) as pool:
        results=dict(zip(jobs,pool.map(chain,enumerate(jobs))))
    (out/"SPEED_v5.md").write_bytes((work/"SPEED_v5.md").read_bytes())
    totals=write_log(out/"RUN_LOG.md",cfg,prompts,conditions,results,monotonic()-t,service)
    manifest={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob("*")) if p.is_file()}
    replace_text(work/"RESULT_HASHES.json",encode(manifest)+"\\n")
    print(encode({"result_files":len(manifest),"totals":totals}),flush=True)


if __name__=="__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
'''
p.write_text(s,encoding="utf-8",newline="\n")
