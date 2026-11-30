"""Run the frozen v12.3 Q1–Q5 protocol with v13.4 voting and per-document broad annotations."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from time import monotonic

local_v113 = Path(__file__).resolve().parent.parent / "chain-v113-holdout-20261124"
if local_v113.is_dir():
    sys.path.append(str(local_v113))
from v113_runner import (atomic, chain_names, digest, dump, endpoints,
                         materialize, prepare_returns, WIRE)
from v122_inputs import load_cases
from v113_cache import prefix_snapshot, prefix_delta
from v121_filters import ground_answer
from v122_rules import select_all_new
from v131_checked import checked, checked_q3
from v131_rules import prior_candidates
import ledger_v134 as ledger
from v134_rules import Q1_CONFIGS, combine_votes, check_document_facts, facts_with_broad
from v12_rules import tokens_for_claim, validate_q1, validate_q4, validate_q5, usable_dropped

def calls_of(row):
    for ballot in row["q1_votes"]["ballots"]:
        yield f"Q1.{ballot['number']}", ballot["call"]
    for phase, call in row["calls"].items():
        if phase in ("Q2", "Q5"):
            yield from ((phase, c) for c in call)
        elif phase != "Q1":
            yield phase, call


def extract_document(folder, index, doc, prompt, payload, cfg, ids, send):
    call = checked(folder, f"Q2-{index}", prompt, {**payload, "返回句子": [doc]}, cfg,
                   check_document_facts, send)
    shown = {sentence["id"] for sentence in doc["sentences"]}
    facts, rejected = facts_with_broad(call["parsed"] or {"facts": []}, ids, shown)
    return {**call, "docid": str(doc["docid"])}, facts, rejected


def finish_ledger(record, returns, metadata):
    projected = record
    if metadata["gold"]:
        for step in projected["steps"]:
            for ev in step["evidence"]:
                if ev.get("text") and not ledger.norm(ev["text"]):
                    ev["text"] = ""
    return ledger.run(projected, returns, metadata["gold"], metadata["t_belief"],
                      question_text=metadata["question"])


def dropped_candidates(q4):
    if q4["passed"]:
        return usable_dropped(q4["parsed"])
    return next((items for a in reversed(q4["attempts"])
                 if a["receipt"]["finish_reason"] != "length"
                 and (items := usable_dropped(a["receipt"].get("parsed")))), [])


def execute(work, case, metadata, variant, url, prompts, send, q2_pool=None, *, overlap_within_step=False):
    if overlap_within_step and q2_pool is None:
        with ThreadPoolExecutor() as pool:
            return execute(work, case, metadata, variant, url, prompts, send, pool, overlap_within_step=True)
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
        prefix = ledger.run(records, {k:v for k,v in returns_text.items() if k < t},
                            question_text=metadata["question"])
        chain = prefix["steps"][-1]["chain"] if prefix["steps"] else {"answer":None,"linked":[]}
        response_material = {**common, "下一轮思考": given["after"] or given["after_marker"]}
        if i+1 < len(steps):
            response_material["下一次查询"] = steps[i+1]["queries"]
        else:
            response_material["正式答案"] = given["final_sentences"]
        q4_prompt = (prompts["Q4"].replace("{上一步答案}", chain["answer"] or "无")
                                  .replace("{所问对象类型}", metadata["answer_type"]))
        q4_args = (folder, "Q4", q4_prompt, response_material, cfg, lambda x:validate_q4(x,ids), send)
        if overlap_within_step:
            pending_q4 = q2_pool.submit(checked, *q4_args)
        q1_body = {**common, "已出现过的对象": list(known),
                   "调用前思考": given["before"], "本次查询": given["queries"]}
        def vote(number, settings):
            tag = "Q1" if number == 1 else f"Q1-vote{number}"
            return checked(folder, tag, prompts["Q1"], q1_body, {**cfg, **settings},
                           lambda value: validate_q1(value, ids), send)

        if q2_pool is None:
            q1_calls = [vote(j, settings) for j, settings in enumerate(Q1_CONFIGS, 1)]
        else:
            pending_votes = [q2_pool.submit(vote, j, settings) for j, settings in enumerate(Q1_CONFIGS, 1)]
            q1_calls = [future.result() for future in pending_votes]
        targets, q1_votes = combine_votes(q1_calls, common["题目原文"], known)
        q1 = q1_calls[0]
        selected, selection = select_all_new(returns[t]["新文档"])
        candidates=prior_candidates(records["steps"])
        payload = {**common, "本步目标": targets, "已提到的候选": candidates}
        requests = [(folder, index, doc, prompts["Q2"], payload, cfg, ids, send)
                    for index, doc in enumerate(selected, 1)]
        if q2_pool is None:
            extracted = [extract_document(*request, send) for request in requests]
        else:
            pending_q2 = [q2_pool.submit(extract_document, *request) for request in requests]
            extracted = [future.result() for future in pending_q2]
        q2 = [call for call, _, _ in extracted]
        facts = [fact for _, rows, _ in extracted for fact in rows]
        rejected_facts = [{"docid": call["docid"], **reason}
                          for call, _, rejected in extracted for reason in rejected]
        fresh = materialize({"facts": facts}, returns[t]["citations"], t)
        for ev, source in zip(fresh, facts, strict=True):
            ev["broad"] = source["broad"]
        evidence_registry.update({r["key"]: r for r in fresh})
        fresh_ids = {r["key"] for r in fresh}
        available = {key:value for key,value in evidence_registry.items() if key not in adopted}
        q3_body = {**response_material, "事实清单":[{"id":k, "about":v["about"], "fact":v["fact"]}
                                                   for k,v in available.items()]}
        q3_args = (folder, prompts["Q3"], q3_body, cfg, set(available), send)

        def decide_drop(index, drop):
            entity = drop["object"]
            excerpts = [{"id":ev["key"],"text":ev["text"],"about":ev["about"]} for ev in evidence_registry.values()
                        if ledger.same(entity, ev["about"])]
            question = {**common,"对象":entity,"理由":drop["reason"],"证据原句":excerpts}
            return checked(folder, f"Q5-{index}", prompts["Q5"], question, cfg, lambda x:validate_q5(x,ids), send)

        if overlap_within_step:
            q4 = pending_q4.result()
            dropped = dropped_candidates(q4)
            pending_q3 = q2_pool.submit(checked_q3, *q3_args)
            pending_q5 = [q2_pool.submit(decide_drop, index, drop) for index, drop in enumerate(dropped, 1)]
            q3 = pending_q3.result()
        else:
            q3 = checked_q3(*q3_args)
        conclusions = q3["parsed"]
        words_to_verdict = {"用了":"采纳","不信":"不信","没提":"没理会"}
        verdicts = {k:{"verdict":words_to_verdict[v],"reason":""}
                    for k,v in conclusions["verdicts"].items() if k in fresh_ids}
        earlier = [k for k,v in conclusions["verdicts"].items() if k not in fresh_ids and v=="用了"]
        adopted.update(k for k,v in conclusions["verdicts"].items() if v=="用了")
        claim_rows = [{"claim":claim,"tokens":tokens_for_claim(claim),"conditions":[]}
                      for claim in conclusions["claims"]]
        if not overlap_within_step:
            q4 = checked(*q4_args)
            dropped = dropped_candidates(q4)
        q4_output=q4["parsed"]
        input_name = None if not q4["passed"] else q4_output["answer"]
        name_sources = {"thought": [r["text"] for orig in steps[:i+1] for r in orig["before"]+orig["after"]],
                        "query": [x for orig in steps[:i+2] for x in orig["queries"]],
                        "evidence": [ev["text"] for ev in evidence_registry.values()]}
        found_in = ground_answer(input_name,name_sources)
        if not q4["passed"]:
            answer_chain = None
        else:
            answer_chain = {"answer":input_name if found_in else None,"linked":q4_output["linked"]}
        q4["name_check"] = {"proposed":input_name,"matched_source":found_in,
                            "cleared":input_name is not None and found_in is None}
        q5 = ([future.result() for future in pending_q5] if overlap_within_step
              else [decide_drop(index, drop) for index, drop in enumerate(dropped, 1)])
        exclusions = []
        for drop, call in zip(dropped, q5, strict=True):
            evaluation=call["parsed"] or {"basis":None,"basis_conditions":[],"valid":"看不出"}
            exclusions.append({"object":drop["object"],"reason":drop["reason"],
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
               "selection":{"Q1_discarded_restrictions":q1_votes["ballots"][0]["rejected"],"Q2_selected":selection,
                            "Q2_discarded_facts":rejected_facts,
                            "Q3_claims_without_tokens":[r["claim"] for r in claim_rows if not r["tokens"]]}}
        row["q1_votes"] = q1_votes
        row["unjudged_q2_documents"] = [call["docid"] for call in q2 if not call["passed"]]
        row["q3_stray_keys"] = q3["q3_stray_keys"]
        row["prior_candidates_q2"] = candidates
        row["truncation_retry"] = any(call["truncation_retry"] for _,call in calls_of(row))
        row["未判"] = [p for p, call in calls_of(row) if not call["passed"]]
        rows.append(row)
    result = finish_ledger(records, returns_text, metadata)
    for row, derived in zip(rows,result["steps"],strict=True):
        row["derived"] = derived
    atomic(work/"results_v134"/"CHAIN"/tid/f"{variant}.md", ledger.render(records,result,f"{tid} · {variant}"))
    atomic(work/"results_v134"/"STATE"/tid/f"{variant}.jsonl", "".join(dump(row)+"\n" for row in rows))
    return rows
