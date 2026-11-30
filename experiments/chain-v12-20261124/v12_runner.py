"""Run the frozen v12 Q1–Q5 protocol with immutable v11.2 ledger rules."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import sys
from time import monotonic

local_v112 = Path(__file__).resolve().parent.parent / "chain-v112-20261124"
if local_v112.is_dir():
    sys.path.append(str(local_v112))
from v112_runner import (atomic, chain_names, checked, digest, dump, endpoints,
                         frozen_inputs, materialize, prepare_returns, WIRE)
from v12_rules import (ledger, restriction_errors, select_sentences, tokens_for_claim, fact_rows,
                       validate_q1, validate_q4, validate_q5, normalize_q3, usable_dropped)

PHASES = ("Q1", "Q2", "Q3", "Q4", "Q5")
HASHES = {
    "prompt_v12_Q1.txt": "cf50d42d1e9c1492356c8bed0ef94486f813fa7130240be0551dd9d719df5be0",
    "prompt_v12_Q2.txt": "6323baa7d056359331fa0beba72b3b21d8653c7841fd58bef037a722ec439a9c",
    "prompt_v12_Q3.txt": "f1125bc8955e99e9b38aba9b5153e314e4afce1d0dbd3f47cbfe4f1b99b82abd",
    "prompt_v12_Q4.txt": "d4eeb8beb1b4481d0a833fa3bd237789ed01e32c007740cfdf426061af0804ec",
    "prompt_v12_Q5.txt": "e3a36224cc15c4d783cf11da514b290a149511ef9ab6512d74bd75da5ceacc2c",
    "ledger_v112.py": "64ddfe7252fbb0b46983408695e51d5ae04a306fff40edda18216bba8e6d44d8",
}


def prompts_from(root):
    for file, expected in HASHES.items():
        if digest(root/file) != expected:
            raise ValueError(f"Frozen SHA-256 mismatch: {file}")
    result = {q:(root/f"prompt_v12_{q}.txt").read_bytes().decode("utf-8") for q in PHASES}
    if result["Q4"].count("{上一步答案}") != 1:
        raise ValueError("Q4 must contain exactly one previous-candidate placeholder")
    return result


def checked_q3(folder, prompt, body, cfg, expected, send):
    merged, claims, attempts, errors = {}, [], [], []
    for number in range(1,4):
        payload = {**body, "上一次校验错误": errors} if errors else body
        parsed, error, receipts = send(folder, f"Q3.try{number}", prompt, payload, cfg, max_retries=0)
        receipt, = receipts
        if error:
            errors = [error]
        else:
            verdicts, current_claims, errors = normalize_q3(parsed, expected)
            merged.update(verdicts)
            if current_claims is not None:
                claims = current_claims
            missing = sorted(expected - merged.keys())
            if missing:
                errors.append("缺少以下证据的裁决：" + "、".join(missing))
        attempts.append({"attempt":number,"errors":errors,"receipt":receipt})
        if not errors:
            break
    return {"passed":not errors,"attempts":attempts,"parsed":{"verdicts":merged,"claims":claims},
            "unjudged_evidence":sorted(expected - merged.keys())}


def calls_of(row):
    for name, call in row["calls"].items():
        if name == "Q5":
            yield from ((name, c) for c in call)
        else:
            yield name, call


def execute(work, case, metadata, variant, url, prompts, send):
    conditions = case["conditions"]
    ids = {x["id"] for x in conditions}
    tid = case["trajectory_id"]
    records = {"query_id":case["query_id"], "group":case["group"],
               "conditions":[x["id"] for x in conditions], "steps":[]}
    common = {"题目原文":metadata["question"], "条件清单":conditions}
    cfg = {**WIRE,"url":url}
    rows, known, evidence_registry, adopted, excluded = [], {}, {}, set(), {}
    steps = case["steps"]
    returns, returns_text = prepare_returns(steps)
    for i, given in enumerate(steps):
        t = given["step"]
        folder = work/"attempts"/tid/variant/f"{t:03}"
        prefix = ledger.run(records, {k:v for k,v in returns_text.items() if k < t})
        chain = prefix["steps"][-1]["chain"] if prefix["steps"] else {"answer":None,"linked":[]}
        q1 = checked(folder, "Q1", prompts["Q1"],
                     {**common, "已出现过的对象":list(known), "调用前思考":given["before"], "本次查询":given["queries"]},
                     cfg, lambda x:validate_q1(x, ids), send)
        q1_output = q1["parsed"] or {}
        restriction_rows = q1_output.get("restrictions", [])
        rejected_restrictions = restriction_errors(restriction_rows, common["题目原文"], known)
        rejected = {r["index"] for r in rejected_restrictions}
        restriction = "；".join(r["words"].strip() for j,r in enumerate(restriction_rows) if j not in rejected)
        targets = [{"object":r["object"], "conditions":r["conditions"], "restriction":restriction}
                   for r in q1_output.get("targets", [])]
        subjects = [r["object"] for r in targets] + chain_names(chain) + list(known)
        selected, selection = select_sentences(returns[t]["新文档"], subjects, conditions)
        shown = {s["id"] for doc in selected for s in doc["sentences"]}
        q2 = checked(folder, "Q2", prompts["Q2"], {**common,"本步目标":targets,"返回句子":selected}, cfg,
                     lambda x: [] if isinstance(x,dict) and isinstance(x.get("facts"),list)
                     else ["facts 必须是数组"], send)
        facts, rejected_facts = fact_rows(q2["parsed"] or {"facts":[]}, ids, shown)
        fresh = materialize({"facts":facts}, returns[t]["citations"], t)
        evidence_registry.update({r["key"]:r for r in fresh})
        fresh_ids = {r["key"] for r in fresh}
        available = {key:value for key,value in evidence_registry.items() if key not in adopted}
        response_material = {**common,"下一轮思考":given["after"] or given["after_marker"]}
        if i+1 < len(steps):
            response_material["下一次查询"] = steps[i+1]["queries"]
        else:
            response_material["正式答案"] = given["final_sentences"]
        q3 = checked_q3(folder, prompts["Q3"],
                        {**response_material,"事实清单":[{"id":k,"about":v["about"],"fact":v["fact"]}
                                                         for k,v in available.items()]},
                        cfg, set(available), send)
        conclusions = q3["parsed"]
        words_to_verdict = {"用了":"采纳","不信":"不信","没提":"没理会"}
        verdicts = {k:{"verdict":words_to_verdict[v],"reason":""}
                    for k,v in conclusions["verdicts"].items() if k in fresh_ids}
        earlier = [k for k,v in conclusions["verdicts"].items() if k not in fresh_ids and v=="用了"]
        adopted.update(k for k,v in conclusions["verdicts"].items() if v=="用了")
        claim_rows = [{"claim":claim,"tokens":tokens_for_claim(claim),"conditions":[]}
                      for claim in conclusions["claims"]]
        q4_prompt = prompts["Q4"].replace("{上一步答案}", chain["answer"] or "无")
        q4 = checked(folder, "Q4", q4_prompt, response_material, cfg, lambda x:validate_q4(x,ids), send)
        q4_output=q4["parsed"]
        dropped = usable_dropped(q4_output)
        if not q4["passed"]:
            dropped = next((items for a in reversed(q4["attempts"])
                            if (items:=usable_dropped(a["receipt"].get("parsed")))), [])
        answer_chain = None if not q4["passed"] else {"answer":q4_output["answer"],"linked":q4_output["linked"]}
        q5, exclusions = [], []
        for index, drop in enumerate(dropped,1):
            entity = drop["object"]
            excerpts = [{"id":ev["key"],"text":ev["text"],"about":ev["about"]} for ev in evidence_registry.values()
                        if ledger.same(entity, ev["about"])]
            question = {**common,"对象":entity,"理由":drop["reason"],"证据原句":excerpts}
            call = checked(folder, f"Q5-{index}", prompts["Q5"], question, cfg, lambda x:validate_q5(x,ids), send)
            q5.append(call)
            evaluation=call["parsed"] or {"basis":None,"basis_conditions":[],"valid":"看不出"}
            exclusions.append({"object":entity,"reason":drop["reason"],
                               **{k:evaluation[k] for k in ("basis","basis_conditions","valid")}})
        known.update(dict.fromkeys(n for n in [r["object"] for r in targets] + [r["about"] for r in fresh]
                                   + (chain_names(answer_chain) if answer_chain else [])
                                   if n and n != ledger.UNKNOWN))
        excluded.update(dict.fromkeys(r["object"] for r in exclusions))
        record = {"step":t,"query":" | ".join(given["queries"]),"targets":targets,
                  "new_docs":given["new_docs"],"old_docs":given["old_docs"],"strict":given["strict"],
                  "evidence":fresh,"verdicts":verdicts,"earlier_adopted":earlier,"excluded":exclusions,
                  "answer_chain":answer_chain,"assertions":[r for r in claim_rows if r["tokens"]],
                  "unjudged_evidence":q3["unjudged_evidence"]}
        records["steps"].append(record)
        row = {"step":t,"calls":{"Q1":q1,"Q2":q2,"Q3":q3,"Q4":q4,"Q5":q5},"record":record,
               "before":{"chain":chain,"excluded":list(dict.fromkeys(
                   e["object"] for rec in records["steps"][:-1] for e in rec["excluded"]))},
               "selection":{"Q1_discarded_restrictions":rejected_restrictions,"Q2_selected":selection,
                            "Q2_discarded_facts":rejected_facts,
                            "Q3_claims_without_tokens":[r["claim"] for r in claim_rows if not r["tokens"]]}}
        row["未判"] = [p for p, call in calls_of(row) if not call["passed"]]
        rows.append(row)
    result = ledger.run(records, returns_text, metadata["gold"], metadata["t_belief"])
    for row, derived in zip(rows,result["steps"],strict=True):
        row["derived"] = derived
    atomic(work/"results"/"CHAIN"/tid/f"{variant}.md", ledger.render(records,result,f"{tid} · {variant}"))
    atomic(work/"results"/"STATE"/tid/f"{variant}.jsonl", "".join(dump(row)+"\n" for row in rows))
    return rows


def main(control, work, v112_control):
    from chain_extractor_v2 import judge
    start = monotonic()
    prompts = prompts_from(control)
    cases, meta, _ = frozen_inputs(v112_control,work)
    servers = endpoints(work)
    pending, queue = [0]*len(servers), []
    for case in sorted(cases,key=lambda x:-len(x["steps"])):
        for variant in ("a","b"):
            k = min(range(len(servers)),key=pending.__getitem__)
            pending[k] += len(case["steps"])
            queue.append((case,variant,servers[k]))
    runs = []
    with ThreadPoolExecutor(max_workers=len(queue)) as pool:
        jobs = {pool.submit(execute,work,case,meta[case["query_id"]],v,url,prompts,judge):
                (case["trajectory_id"],v) for case,v,url in queue}
        for job in as_completed(jobs):
            rows=job.result()
            runs.append(rows)
            print(*jobs[job],len(rows),flush=True)
    calls = [call for rows in runs for row in rows for _,call in calls_of(row)]
    metrics = {"runs":len(runs),"stages":sum(len(rows) for rows in runs),"model_requests":sum(len(c["attempts"]) for c in calls),
               "seconds":round(monotonic()-start,2)}
    atomic(work/"RUN_RECEIPT.json",dump(metrics)+"\n")
    print(dump(metrics),flush=True)


if __name__=="__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
