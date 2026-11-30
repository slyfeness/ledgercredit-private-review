"""Verify the universal run and render a dataset-crossed offline review."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from html import escape
import json
import re
from pathlib import Path
from statistics import median

from ledger_v192 import D_EFFECTS, NEXT_MOVES, clean_after, document_sentences, evidence_quote, key, named_segments, new_document, norm, parse_doc_meta, run_chain, same, words
from run_v192 import FORBIDDEN, KINDS, component, load_cases, read, save


def read_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def walk_keys(data):
    if isinstance(data, dict):
        yield from data
        for value in data.values():
            yield from walk_keys(value)
    elif isinstance(data, list):
        for value in data:
            yield from walk_keys(value)


def rate(a, b):
    return f"{a}/{b}（{a/b:.1%}）" if b else "无可比样本"


def load_runs(work, cases, passes):
    return {(g,q):{p:read_lines(work/"results"/component(g)/component(q)/f"{p}.jsonl") for p in passes}
            for g,q in cases}


def verify(work, cases, runs, summary, arm):
    receipts, checked = Counter(), Counter()
    request_latency = {k:[] for k in KINDS}
    output_tokens = {k:[] for k in KINDS}
    d_inputs = {}
    for path in (work/"receipts").rglob("*.json"):
        rr = read(path)
        kind = rr["kind"]
        assert kind in KINDS and 1 <= len(rr["attempts"]) <= 2
        if rr["parse_retry"]:
            first = rr["attempts"][0]
            assert len(rr["attempts"]) == 2 and first["http_status"] == 200 and first["error"] == "json_parse_failed"
        receipts["logical"] += 1
        receipts["actual"] += len(rr["attempts"])
        receipts["unjudged"] += bool(rr["error"])
        receipts["parse_retries"] += rr["parse_retry"]
        for attempt in rr["attempts"]:
            request = attempt["request"]
            assert request["temperature"] == 0 and request["seed"] == 2026112004
            assert request["response_format"] == {"type":"json_object"}
            if arm == "v191_oss":
                assert request["model"] == "gpt-oss-120b" and request["reasoning_effort"] == "medium"
                assert request["max_tokens"] == 16384
            else:
                from qwen_v192 import reasoning_checks
                assert request["model"] == "Qwen3.5-27B" and "reasoning_effort" not in request
                assert request["chat_template_kwargs"] == {"enable_thinking":arm=="think"}
                assert request["max_tokens"] == (8192 if arm=="think" else 2048) and request["presence_penalty"] == 0
                if arm=="microcot" and attempt["http_status"] == 200:
                    props = reasoning_checks(attempt)
                    assert props and all(props.values())
                    checked["verified_nothink"] += 1
            if type(attempt["output_tokens"]) is int:
                output_tokens[kind].append(attempt["output_tokens"])
            body = json.loads(request["messages"][1]["content"])
            assert not (FORBIDDEN & set(walk_keys(body)))
            request_latency[kind].append(attempt["elapsed_seconds"])
            if kind == "T":
                assert set(body) == {"conditions","queries","prior"}
                assert all(set(row) == {"step","queries","targets"} for row in body["prior"])
            elif kind == "D":
                assert set(body) == {"conditions","step_query","document"}
                assert set(body["step_query"]) == {"searches","opens"}
                assert set(body["document"]) == {"id","sentences","meta"}
                assert set(body["document"]["meta"]) == {"title","date","author"}
        if kind == "D":
            group, qid, variant, step, slot = path.relative_to(work/"receipts").parts
            by_pass = d_inputs.setdefault((group,qid,step,slot),{})
            assert variant not in by_pass
            by_pass[variant] = rr["attempts"][0]["request"]
    assert all(set(pair) == {"a","b"} and pair["a"] == pair["b"] for pair in d_inputs.values())
    checked["static_d_pairs"] = len(d_inputs)
    assert receipts["actual"] == summary["requests"]
    assert all(len(request_latency[k]) == summary["counts"][k].get("requests",0) for k in KINDS)
    assert receipts["logical"] == sum(summary["counts"][k].get("logical",0) for k in KINDS)

    for k, variants in runs.items():
        for pass_name, chain in variants.items():
            case = cases[k]
            cached, t_count, d_count = {}, 0, 0
            prior_confirmed, previous = [], []
            prior_rejected = []
            folder = work / "receipts" / component(k[0]) / component(k[1]) / pass_name
            consumed = set()
            from qwen_v192 import prompt_path
            prompts = {kind:prompt_path(Path(__file__).parent,kind,arm).read_text(encoding="utf-8")
                       for kind in KINDS}

            def replay(kind, prompt, body, slot):
                path = folder / f"{slot}.json"
                rr = read(path)
                assert path not in consumed and rr["kind"] == kind
                consumed.add(path)
                for attempt in rr["attempts"]:
                    messages = attempt["request"]["messages"]
                    assert messages[0]["content"] == prompt
                    assert json.loads(messages[1]["content"]) == body
                return rr["parsed"]

            assert chain == run_chain(case, replay, prompts)
            assert consumed == set(folder.rglob("*.json"))
            checked["requests_replayed"] += sum(len(read(path)["attempts"]) for path in consumed)
            for row, original in zip(chain, case["steps"], strict=True):
                after, cleaning = clean_after(original.get("after", []),previous)
                previous = original.get("after",[])
                st = original | {"after":after}
                assert row["input_cleaning"] == cleaning
                for k0,m in cleaning.items():
                    checked[k0] += m
                checked["cleaned_steps"] += any(cleaning.values())
                checked["original_after_segments"] += len(original.get("after",[]))
                checked["sent_after_segments"] += len(after)
                n = st["step"]
                assert n == row["step"]
                checked["rows"] += 1
                t = row["intent"]
                assert t["recheck_confirmed"] == bool(t["recheck_conditions"])
                for marker in t["recheck_conditions"]:
                    assert any(same(marker["object"],c["object"]) and marker["condition"] == c["condition"]
                               for c in prior_confirmed)
                    assert any(same(marker["object"],target["object"]) and marker["condition"] in target["conditions"]
                               for target in t["targets"])
                prior_confirmed = row["ledger_after"]["confirmed"]
                by_index = {i:d for i,d in enumerate(st["docs"],1) if new_document(d)}
                slices = {i:{s["id"]:s["text"] for s in document_sentences(d["text"])}
                          for i,d in by_index.items()}
                segments = named_segments(st)
                said = {s["id"]:s["text"] for s in segments}
                q = row["verified_q"]
                t_count += row["intent"]["action"] in {"search","mixed"}
                d_count += len(row["calls"]["D"])
                assert len(row["calls"]["D"]) == len(by_index)
                if row["intent"]["action"] == "open":
                    assert row["calls"]["T"] is None
                    rp = work / "receipts" / component(k[0]) / component(k[1]) / pass_name
                    assert not (rp / str(n) / "T.json").exists()
                for i, d in by_index.items():
                    assert "".join(slices[i].values()) == d["text"]
                    checked["documents_partitioned"] += 1
                    meta = parse_doc_meta(d["text"])
                    original = row["calls"]["D"][list(by_index).index(i)]
                    assert original["doc_meta"] == meta
                    for k0,m in meta.items():
                        checked[f"metadata_{k0}"] += m is not None
                for f in row["got"]:
                    assert f["source_step"] == n and f["id"] not in cached
                    assert f["doc"] == str(by_index[f["document_index"]]["doc"])
                    assert f["spans"] == [slices[f["document_index"]][i] for i in f["sent_ids"]]
                    meta = parse_doc_meta(by_index[f["document_index"]]["text"])
                    assert f["doc_meta"] == {k:meta[k] for k in ("title","date")}
                    assert all(c["effect"] in D_EFFECTS for c in f["conditions"])
                    assert len(f["sent_ids"]) <= 6
                    checked["facts_restored"] += 1
                returned_old = {str(d["doc"]) for d in st["docs"] if not new_document(d)}
                assert len(row["evidence"]) <= 8
                assert sum(f["old"] for f in row["evidence"]) <= 2
                assert all(f["priority"] == 2 for f in row["evidence"] if f["old"])
                assert all(len(c["facts"]) <= 5 for c in row["calls"]["D"])
                created = [e for e in row["state_changes"] if e["type"] == "冲突"]
                cleared = [e for e in row["state_changes"] if e["type"] == "冲突解除"]
                assert not any(same(a["object"],b["object"]) and a["condition"] == b["condition"]
                               for a in created for b in cleared)
                assert not any(same(a["object"],e["object"]) for a in created for e in row["state_changes"]
                               if e["type"] == "否定")
                checked["old_steps"] += any(f["old"] for f in row["evidence"])
                checked["hard_denial_conflicts"] += sum(e.get("source") == "hard_denial" for e in created)
                assert [f["eid"] for f in row["evidence"]] == [f"E{i}" for i in range(1,len(row["evidence"])+1)]
                fills = [f for f in row["evidence"] if f["single_support_fill"]]
                assert len(fills) == row["audit"]["single_support_fill"] <= 2
                if fills:
                    assert all(f["priority"] == 3 and not f["old"] for f in fills)
                    assert all(f["priority"] != 1 for f in row["evidence"])
                for f in row["evidence"]:
                    assert sum(same(f["object"],x["object"]) for x in row["evidence"]) <= 3
                    if f["priority"] == 3:
                        assert sum(same(f["object"],x["object"]) for x in row["evidence"]) <= 2
                        assert any(c["effect"] == "支持" for c in f["conditions"])
                    checked["selected_doc_date_appended"] += evidence_quote(f) != f["quote"]
                    if f["old"]:
                        assert f["doc"] in returned_old and f["source_step"] < n and f["id"] in cached
                        assert f["sent_ids"] == cached[f["id"]]["sent_ids"]
                        assert f["quote"] == cached[f["id"]]["quote"]
                        checked["old_evidence_returned"] += 1
                    else:
                        assert f["source_step"] == n and any(x["id"] == f["id"] for x in row["got"])
                for r in list(q["reactions"].values()) + q["memory"] + q["conflicts"]:
                    if r.get("reaction") != "没提":
                        assert r["quote"] == said[r["said_in"]]
                        checked["located_q"] += 1
                for f in row["unheeded"]:
                    assert not f["old"] and q["reactions"][f["eid"]]["reaction"] == "没提"
                move = q["next_move"]
                assert row["parsed"]["next_move"] == move
                if move:
                    assert move["type"] in NEXT_MOVES
                    if move["type"] == "submit_answer":
                        assert any(x["id"].startswith("ANS") for x in st.get("answer") or [])
                    assert move["said_in"] in {s["id"] for s in st.get("after",[])[-3:]+(st.get("answer") or [])}
                    assert move["quote"] == said[move["said_in"]]
                for e in row["state_changes"]:
                    if e["type"] == "采纳线索":
                        f = next(f for f in row["evidence"] if f["id"] == e["fact"])
                        assert q["reactions"][f["eid"]]["reaction"] == "采纳"
                        assert all(c["effect"]=="线索" for c in f["conditions"])
                        assert e in row["ledger_after"]["leads"]
                        assert not any(c["fact"] == e["fact"] for c in row["ledger_after"]["confirmed"])
                    if e["type"] in {"确认","回头采纳"}:
                        f = next(f for f in row["evidence"] if f["id"] == e["fact"])
                        assert q["reactions"][f["eid"]]["reaction"] == "采纳"
                        assert f["old"] == (e["type"] == "回头采纳")
                        checked["back_reference_adoptions" if f["old"] else "new_adoptions"] += 1
                for call in row["calls"]["V"]:
                    assert not any(same(call["object"],o) for o in prior_rejected)
                    i = next(i for i,s in enumerate(segments) if s["id"] == call["said_in"])
                    assert call["context"] == segments[max(0,i-1):i+3]
                    verified_exclusion = any(e["type"] == "否定" and same(e["object"],call["object"])
                                             for e in row["state_changes"])
                    assert verified_exclusion == (call["actually_rejected"] is True)
                    checked["v_rolled_back"] += call["rolled_back"]
                    checked["v_invalid_rejection"] += call["actually_rejected"] is None
                    checked["v_missing_verdict"] += call["actually_rejected"] is True and call["verdict"] is None
                    checked["v_contexts"] += 1
                prior_rejected = row["ledger_after"]["rejected"]
                cached.update({f["id"]:f for f in row["got"]})
            folder = work / "receipts" / component(k[0]) / component(k[1]) / pass_name
            assert len(list(folder.glob("*/T.json"))) == t_count
            assert len(list(folder.glob("*/Q.json"))) == len(chain)
            assert len(list(folder.glob("*/D*.json"))) == d_count

    assert checked["rows"] == summary["roster"]["steps"] * len(summary["passes"])
    assert checked["requests_replayed"] == summary["requests"]
    def timing(v, tokens):
        return {"median_seconds":round(median(v),3) if v else None,"requests":len(v),
                "token_counted":len(tokens),"mean_completion_tokens":sum(tokens)/len(tokens) if tokens else None}
    timings = {k:timing(v, output_tokens[k]) for k,v in request_latency.items()}
    timings["all"] = timing([t for ts in request_latency.values() for t in ts],
                            [t for ts in output_tokens.values() for t in ts])
    return {"verified":True,"receipts":dict(receipts),"invariants":dict(checked),"timings":timings}


def fact_key(f):
    return (f["doc"],key(f["object"]),norm(f["quote"]),tuple(sorted((x["id"],x["effect"]) for x in f["conditions"])))


def document_outcome(row):
    return {(i,c["doc"]):frozenset(fact_key(f) for f in c["facts"]) for i,c in enumerate(row["calls"]["D"])}


def q_outcome(row):
    observed = row["verified_q"]["reactions"]
    return {fact_key(f):observed.get(f["eid"], {}).get("reaction") for f in row["evidence"]}


def v_outcome(row):
    return {key(c["object"]): c["verdict"] for c in row["calls"]["V"]}


def t_shape(row, *, legacy=True):
    t = row["intent"]
    return (t["action"],tuple(sorted((key(x["object"]),tuple(sorted(x["conditions"]))) for x in t["targets"])),
            t["repeat_of"],tuple(sorted(key(p) for p in t.get("premises", []))) if legacy else ())


def condition_shape(f):
    return tuple(sorted((c["id"], c["effect"]) for c in f["conditions"]))


def semantic_documents(row):
    return {(i, c["doc"]): list({fact_key(f): f for f in c["facts"]}.values())
            for i, c in enumerate(row["calls"]["D"])}


def match_facts(left, right, eligible, rank):
    """Maximum one-to-one alignment, with deterministic input-based tie-breaking."""
    choices = [sorted((j for j, b in enumerate(right) if eligible(a, b)),
                      key=lambda j: (rank(a, right[j]), j)) for a in left]
    matches = {}

    def place(i, seen):
        for j in choices[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matches or place(matches[j], seen):
                matches[j] = i
                return True
        return False

    for i in sorted(range(len(left)), key=lambda i: (len(choices[i]), i)):
        place(i, set())
    return [(left[i], right[j]) for j, i in sorted(matches.items())]


def historical_same(a,b):
    x,y=words(a),words(b)
    return bool(x and y) and (x==y or (len(x)>=2 and len(y)>=2 and x[0]==y[0] and x[-1]==y[-1]))


def align_reactions(a, b, comparator=historical_same):
    left, right = a["evidence"], b["evidence"]
    # Keep exact, then condition-equal links before matching remaining same-document entities.
    matched = []
    for rule in (
        lambda x, y: fact_key(x) == fact_key(y),
        lambda x, y: condition_shape(x) == condition_shape(y),
        lambda x, y: True,
    ):
        part = match_facts(left, right,
                           lambda x,y: x["doc"] == y["doc"] and comparator(x["object"],y["object"]) and rule(x,y),
                           lambda x,y: -len(set(condition_shape(x)) & set(condition_shape(y))))
        l_used = {x["eid"] for x, _ in part}
        r_used = {y["eid"] for _, y in part}
        left = [x for x in left if x["eid"] not in l_used]
        right = [y for y in right if y["eid"] not in r_used]
        matched.extend(part)
    return matched


def agreement(rows, comparator=historical_same):
    out = Counter()
    for a,b in rows:
        out.update(stages=1, repeat=int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"]),
                   t=int(t_shape(a)==t_shape(b)),
                   t_core=int(t_shape(a,legacy=False)==t_shape(b,legacy=False)),
                   ledger_exact=int(a["ledger_after"]==b["ledger_after"]),
                   q_bet=int((a["parsed"]["bet"] is None and b["parsed"]["bet"] is None)
                             or comparator(a["parsed"]["bet"],b["parsed"]["bet"])))
        maxa,maxb = (r["parsed"].get("next_move") for r in (a,b))
        if maxa and maxb:
            out["next_common"] += 1
            out["next_same_type"] += maxa["type"] == maxb["type"]
            out["next_same_locator"] += (maxa["type"],maxa["said_in"]) == (maxb["type"],maxb["said_in"])
        if maxa or maxb:
            out["next_union"] += 1
        if a["parsed"]["repeat_of"] is not None or b["parsed"]["repeat_of"] is not None:
            out["repeat_positive_total"] += 1
            out["repeat_positive"] += int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"])
        m1,m2 = document_outcome(a),document_outcome(b)
        for i in m1.keys() | m2.keys():
            if m1.get(i) or m2.get(i):
                out["d_total"] += 1
                out["d"] += m1.get(i)==m2.get(i)
        da,db = semantic_documents(a),semantic_documents(b)
        for i in da.keys() | db.keys():
            left,right = da.get(i, []), db.get(i, [])
            if left or right:
                out["d_semantic_total"] += 1
                paired = match_facts(left,right,lambda x,y: comparator(x["object"],y["object"]) and
                                     condition_shape(x)==condition_shape(y),lambda x,y:0)
                out["d_semantic"] += len(paired) == len(left) == len(right)
                out["d_fact_matched"] += len(paired)
                out["d_fact_union"] += len(left) + len(right) - len(paired)
        paired = align_reactions(a,b,comparator)
        out["q_semantic_common"] += len(paired)
        out["q_semantic_union"] += len(a["evidence"]) + len(b["evidence"]) - len(paired)
        for x,y in paired:
            x_label = a["verified_q"]["reactions"].get(x["eid"], {}).get("reaction")
            y_label = b["verified_q"]["reactions"].get(y["eid"], {}).get("reaction")
            if x_label is not None and y_label is not None:
                out["q_semantic_total"] += 1
                out["q_semantic"] += x_label == y_label
        q1,q2 = q_outcome(a),q_outcome(b)
        v1,v2 = v_outcome(a),v_outcome(b)
        for tag,left,right in (("q",q1,q2),("v",v1,v2)):
            out[f"{tag}_union"] += len(left.keys() | right.keys())
            out[f"{tag}_common"] += len(left.keys() & right.keys())
            for j in left.keys() & right.keys():
                if left[j] is not None and right[j] is not None:
                    out[f"{tag}_total"] += 1
                    out[tag] += left[j]==right[j]
    return out


def review_counts(runs):
    states, premises = Counter(), []
    for (g,q),variants in runs.items():
        for v,rows in variants.items():
            for r in rows:
                t = r["intent"]
                states[t["action"]] += 1
                states.update(t["audit"])
                states.update(r["audit"])
                states.update(r["verified_q"]["audit"])
                states["missing_reactions"] += len(r["verified_q"]["missing_reactions"])
                found_ids = {x["eid"] for x in r["evidence"]}
                reactions = (r["calls"]["Q"] or {}).get("reactions")
                if isinstance(reactions,list):
                    stray = sum(isinstance(x,dict) and isinstance(x.get("id"),str) and x["id"] not in found_ids
                                for x in reactions)
                    states["stray_reaction_ids"] += stray
                    states["reaction_id_missing"] += sum(isinstance(x,dict) and not isinstance(x.get("id"),str)
                                                         for x in reactions)
                    states["evidence_id_alias"] += sum(isinstance(x,dict) and not isinstance(x.get("id"),str)
                                                       and x.get("evidence_id") in found_ids
                                                       for x in reactions if isinstance(x,dict) and isinstance(x.get("evidence_id"),str))
                    states["empty_evidence_with_reaction_ids"] += not found_ids and stray > 0
                states["empty_evidence"] += not found_ids
                states["unheeded"] += len(r["unheeded"])
                states["bet_nonempty"] += r["parsed"]["bet"] is not None
                states["recheck_confirmed"] += bool(t.get("recheck_confirmed"))
                states["recheck_conditions"] += len(t.get("recheck_conditions",[]))
                states["got_facts"] += len(r["got"])
                states["selected_current_facts"] += sum(not f["old"] for f in r["evidence"])
                states["selected_all_facts"] += len(r["evidence"])
                states["memory_fills"] += sum(e["type"] == "记忆补全" for e in r["state_changes"])
                states["memory_fills_candidates"] += len(r["verified_q"]["memory"]) if "next_move" in r["verified_q"] else 0
                states["lead_adoptions"] += sum(e["type"] == "采纳线索" for e in r["state_changes"])
                states.update({k:r.get("input_cleaning",{}).get(k,0) for k in
                               ("prefix_removed","tool_segments_removed","tool_segments_trimmed")})
                if move := r["parsed"].get("next_move"):
                    states["next_kind_"+move["type"]] += 1
                for d in r["calls"]["D"]:
                    states.update(d["audit"])
                    states["d_raw_empty"] += (d["raw"] or {}).get("facts") == []
                    states["d_kept_empty"] += not d["facts"]
                    raw_facts = (d["raw"] or {}).get("facts")
                    if isinstance(raw_facts,list):
                        for raw in raw_facts:
                            links = raw.get("conditions") if isinstance(raw,dict) else None
                            if isinstance(links,list):
                                for link in links:
                                    effect = link.get("effect") if isinstance(link,dict) else None
                                    if isinstance(effect,str) and effect in D_EFFECTS:
                                        states[f"raw_effect_{effect}"] += 1
                                    else:
                                        states["raw_invalid_effect"] += 1
                    for f in d["facts"]:
                        for link in f["conditions"]:
                            states[f"kept_effect_{link['effect']}"] += 1
                for p in t.get("premises", []):
                    premises.append(dict(group=g,id=q,step=r["step"],variant=v,phrase=p))
    return states,premises


def ideal_items(cases, runs, ideal):
    for (g,q),case in cases.items():
        if q not in ideal:
            continue
        for step in case["steps"]:
            n = step["step"]
            old = ideal[q].get(str(n),{})
            got = old.get("拿到什么","")
            cited = set(re.findall(r"\[([^\[\]]+)\]",got))
            for doc in sorted(cited & {str(d["doc"]) for d in step["docs"] if new_document(d)}):
                for v,rows in runs[g,q].items():
                    row = next(row for row in rows if row["step"]==n)
                    fs = [f for f in row["got"] if f["doc"] == doc]
                    selected = [f for f in row["evidence"] if f["doc"] == doc and not f["old"]]
                    yield dict(group=g,id=q,step=n,doc=doc,variant=v,reference=got,
                               doc_recalled=bool(fs),facts=fs,selected=selected,
                               raw_d=[d["raw"] for d in row["calls"]["D"] if d["doc"]==doc])


def safe_cell(text, limit=None):
    text = re.sub(r"\s+"," ",str(text or "—")).strip()
    if limit and len(text)>limit:
        text = text[:limit]+"…"
    return escape(text,quote=False).replace("|","&#124;").replace("[","&#91;").replace("]","&#93;")


def chain_card(row):
    t = row["intent"]
    if t["action"] == "open":
        ask = "打开 " + "、".join(f"{o['doc']} @ {o['offset']}" for o in t["opens"])
    else:
        ask = "、".join(f"{x['object']} ({','.join(x['conditions']) or '—'})" for x in t["targets"]) or "—"
        if t["opens"]:
            ask += "；打开 " + "、".join(f"{o['doc']} @ {o['offset']}" for o in t["opens"])
    if t["repeat_of"] is not None:
        ask += f"；同第 {t['repeat_of']} 步"
    if t.get("premises"):
        ask += "；额外限定 " + "、".join(t["premises"])
    if t.get("recheck_confirmed"):
        ask += "；重查已确认 " + "、".join(f"{m['object']} ({m['condition']})" for m in t["recheck_conditions"])
    displayed = []
    for f in row["evidence"]:
        links = "/".join(x["id"]+{"支持":"+","否定":"−","线索":"~"}[x["effect"]] for x in f["conditions"])
        source = f"旧{s}" if (s:=f["source_step"]) and f["old"] else "新"
        displayed.append(" ".join([safe_cell(f"{f['eid']} {source}/{f['doc']} {f['object']} {links} ({','.join(f['sent_ids'])})"),
                                  safe_cell(evidence_quote(f,show_title=True))]))
    unseen = sum(f["id"] not in {e["id"] for e in row["evidence"]} for f in row["got"])
    if unseen:
        displayed.append(f"另有 {unseen} 条新文档事实未送 Q")
    turns = [f"{e['type']} {e['object']}" + (f" {e['condition']}" if e.get("condition") else "")
             + (f"（V {e['verdict']}）" if e.get("verdict") else "") for e in row["state_changes"]]
    turns += [f"V 撤销排除 {call['object']}" for call in row["calls"]["V"] if call.get("rolled_back")]
    turns += [f"没理会 {f['eid']} {f['object']}" for f in row["unheeded"]]
    if row["verified_q"]["missing_reactions"]:
        turns.append("未判 " + "、".join(row["verified_q"]["missing_reactions"]))
    move = row["parsed"].get("next_move")
    next_text = safe_cell(f"{move['type']} ({move['said_in']}) {move['quote']}") if move else "—"
    return safe_cell(ask), "<br>".join(displayed) or "—", safe_cell("；".join(turns) or "—"), next_text


def render_chains(cases,runs,ideal):
    out = ["# LedgerCredit v19.1 逐步建链", "",
           "每节为 a 遍的完整步骤。引文为按句号还原的原文节选。判定未通过定位校验时标为未判。", ""]
    for (group,qid),case in cases.items():
        ref = ideal.get(qid)
        out += [f"## {safe_cell(group)} · {safe_cell(qid)}", "", "### 第 0 步 · 题目拆解的信息清单", ""]
        out.extend(f"- {safe_cell(c['id'])} · {safe_cell(c['text'])}" for c in case["conditions"])
        out += ["", "| 步 | 搜什么 | 提回什么 | 分析判断 | 接着下一步 | 对照 |",
                "|---:|---|---|---|---|---|"]
        for st,row in zip(case["steps"],runs[group,qid]["a"],strict=True):
            a,b,c,d = chain_card(row)
            item = ref.get(str(st["step"]),{}) if ref else None
            cross = ("<br>".join(safe_cell(item.get(k)) for k in ("想做什么","拿到什么","转折"))
                     if item is not None else safe_cell("；".join(str(q) for q in st["query"]),160))
            out.append(f"| {row['step']} | {a} | {b} | {c} | {d} | {cross} |")
        out.append("")
    return "\n".join(out)+"\n"


def targeted_cases(versions, focus, labels):
    out = ["", "## 点名步骤逐步核验", "",
           "单元格依次为 T 条件、旧事实数、重复步、状态变化、下一步类型及 D 截句数。",
           "", "| 轨迹 | 步 | 遍 | " + " | ".join(VERSION_LABELS[k] for k in labels) + " |",
           "|---|---:|---|" + "---|"*len(labels)]
    records = []

    def row_view(row):
        return dict(old_facts=sum(f["old"] for f in row["evidence"]), repeat_of=row["intent"]["repeat_of"],
                    bet=row["parsed"]["bet"], turn_types=row["parsed"]["turn_types"],
                    q_labels=Counter(r["reaction"] for r in row["verified_q"]["reactions"].values()),
                    got=len(row["got"]),selected=len(row["evidence"]),
                    next_move=(row["parsed"].get("next_move") or {}).get("type"),
                    recheck=bool(row["intent"].get("recheck_confirmed")),
                    q_locator_invalid=row["verified_q"]["audit"]["locator_wrong_namespace"] + row["verified_q"]["audit"]["locator_unknown"],
                    invalid_objects=sum(c["audit"]["invalid_object"] for c in row["calls"]["D"]),
                    anonymous_title_fallback=sum(c["audit"].get("anonymous_title_fallback",0) for c in row["calls"]["D"]),
                    v_rolled_back=sum(c.get("rolled_back",False) for c in row["calls"]["V"]),
                    t_conditions=[x["conditions"] for x in row["intent"]["targets"]],
                    d_truncated=sum(x["audit"].get("d_sent_truncated",0) for x in row["calls"]["D"]),
                    submit_blocked=row["verified_q"]["audit"].get("submit_without_answer",0))

    def cell(view):
        condition_groups="; ".join(",".join(x) for x in view["t_conditions"] if x)
        return safe_cell(f"{condition_groups or '—'} / {view['old_facts']} / {view['repeat_of'] or '—'} / "
                         f"{'、'.join(view['turn_types']) or '—'} / {view['next_move'] or '—'} / {view['d_truncated']}"
                         + (" / 拦截提前提交" if view["submit_blocked"] else ""))

    for label,steps in focus.items():
        pair, = (pair for pair in versions[0] if pair[1] == label or pair[0] == label or pair[1].endswith(f"__{label}"))
        for n in steps:
            for v in ("a","b"):
                views = [row_view(next(r for r in runs[pair][v] if r["step"]==n)) for runs in versions]
                out.append(f"| {label} | {n} | {v} | " + " | ".join(map(cell,views)) + " |")
                records.append(dict(group=pair[0],id=pair[1],step=n,variant=v,**dict(zip(labels,views))))
    return "\n".join(out)+"\n", records


def by_group(runs, comparator=historical_same):
    from collections import defaultdict
    groups = defaultdict(list)
    for (group,_), pair in runs.items():
        groups[group].extend(zip(pair["a"],pair["b"],strict=True))
    return {"全部":agreement((p for pairs in groups.values() for p in pairs),comparator)} | {
        group:agreement(pairs,comparator) for group,pairs in groups.items()
    }


def collect_arm(root, name, cases, review_path):
    summary = read(root/"SUMMARY.json")
    assert summary["roster"]["subset"] == "pilot8" and summary["roster"]["total"] == 8 and summary["roster"]["steps"] == 100
    assert summary["passes"] == ["a","b"] and sum(summary["completed"].values()) == 16
    assert list(cases) == [(r["group"],r["id"]) for r in summary["roster"]["items"]]
    runs = load_runs(root,cases,summary["passes"])
    agreement_group = by_group(runs)
    counts, _ = review_counts(runs)
    if name.startswith("v191_"):
        verification = read(root/"VERIFIED.json")
        old = read(root/"DIAGNOSIS_METRICS.json")["agreement"]
        assert all(agreement_group[g][k]==v for g, stats in old.items() for k,v in stats.items())
    else:
        verification = verify(root,cases,runs,summary,name)
        save(root/"VERIFIED.json",verification)
    review = read(review_path) if review_path and review_path.is_file() else None
    return dict(name=name,summary=summary,runs=runs,verified=verification,counts=counts,agreement=agreement_group,
                alias=by_group(runs,same),review=review)


VERSION_LABELS={
    "v191_oss":"v19.1 gpt-oss", "v191_qwen":"v19.1 Qwen27B 关思考",
    "microcot":"v19.2 Qwen27B microcot", "think":"v19.2 Qwen27B think",
}


def render_report(arms, notes, handoff, probe):
    versions=tuple(VERSION_LABELS[a["name"]] for a in arms)
    header = ["| 指标 | " + " | ".join(versions) + " |","|---|" + "---:|"*len(arms)]
    out = ["# LedgerCredit v19.2 两组对照", "",
           "pilot8 共 8 条轨迹、100 步，每组 a/b 两遍。各组使用相同冻结信息清单。"
           "两组 v19.2 在同一套四副本 Qwen 服务中运行，均启用提交和选句护栏。", ""]
    if probe:
        gate=probe["gate"]
        avg=gate["mean_total_output_tokens"]
        measured=f"平均 {avg:.2f} token" if avg is not None else "全体平均缺失"
        out += [f"思考组定向请求 {gate['count']} 条，{measured}，"
                f"收到截断标记 {gate['truncated']} 条，合法 JSON {gate['json_valid']}/12。"
                f"全量门禁{'通过' if gate['go'] else '未通过'}。详情见 THINK_PROBE_v192.md。", ""]
    if handoff:
        out += [f"切换后 gpt-oss 恢复了 {handoff['recovered_replicas']} 个原端口，处于 Slurm 步骤 "
                f"{handoff['allocation']}.{handoff['service_step']}。", ""]
    out += header

    def row(label, value):
        out.append(f"| {label} | " + " | ".join(str(value(arm)) if arm else "—" for arm in arms) + " |")

    def bucket(title):
        out.extend(["",f"## {title}","",*header])

    def stats(arm):
        return Counter(arm["counts"])

    def aget(arm):
        return arm["agreement"]["全部"]

    def inv(arm,k):
        return arm["verified"]["invariants"].get(k,0)

    def ratio(arm,n,d):
        return rate(aget(arm)[n],aget(arm)[d])

    def rec(arm,key):
        audit = arm["review"]
        return rate(sum(r.get(key,False) for r in audit),len(audit)) if audit else "待核对"

    def reuse(a):
        return sum(c.get("reused_requests",0) for c in a["summary"]["counts"].values())
    row("最终回执计入的请求",lambda a:a["summary"]["requests"])
    row("本阶段实际新发出的请求",lambda a:a["summary"]["requests"]-reuse(a))
    row("本阶段复用请求",reuse)
    row("运行阶段耗时（秒）",lambda a:a["summary"]["seconds"])
    row("全量实跑吞吐（次／秒）",lambda a:"—（含复用）" if reuse(a)
        else round(a["summary"]["requests"]/a["summary"]["seconds"],2))
    row("请求时延中位数（秒）",lambda a:round(a["verified"]["timings"]["all"]["median_seconds"],3))
    row("平均输出 token／次",lambda a:round(a["verified"]["timings"]["all"]["mean_completion_tokens"],1))
    for kind in KINDS:
        row(f"{kind} 调用／未判／截断／JSON 重试",lambda a,k=kind:" / ".join(str(a["summary"]["counts"][k].get(x,0))
            for x in ("requests","unjudged","truncated","parse_retries")))
        row(f"{kind} 时延中位数（秒）",lambda a,k=kind:a["verified"]["timings"][k]["median_seconds"])

    bucket("桶 0 · 输入与元数据")
    for label,k in (("原始思考段","original_after_segments"),("送入 Q 的思考段","sent_after_segments"),
                    ("清洗影响步","cleaned_steps"),("剥离累积前缀段","prefix_removed"),
                    ("去工具分句","tool_segments_removed"),("工具块部分裁剪","tool_segments_trimmed"),
                    ("title 覆盖","metadata_title"),("date 覆盖","metadata_date"),("author 覆盖","metadata_author"),
                    ("无损重组文档","documents_partitioned"),("Q 证据自动补日期","selected_doc_date_appended")):
        row(label,lambda a,k=k:inv(a,k) if k in a["verified"]["invariants"] else "—")
    bucket("桶 1 · T 搜什么")
    for label,n,d in (("公共字段一致","t_core","stages"),("最近重复步一致","repeat","stages"),
                      ("至少一遍重复时一致","repeat_positive","repeat_positive_total")):
        row(label,lambda a,n=n,d=d:ratio(a,n,d))
    for label,k in (("已确认重查步","recheck_confirmed"),("已确认重查对象条件","recheck_conditions"),
                    ("词外对象","outside_query_objects"),("对象过滤","filtered_objects"),("纯打开","open")):
        row(label,lambda a,k=k:stats(a)[k])
    row("重点两轨迹搜索步全选条件",lambda a:rate(*a["extra"]["focus_all_conditions"]))
    row("query_scope 字段合格",lambda a:rate(*a["extra"]["draft_stats"]["scope"]) if a["name"]=="microcot" else "—")

    bucket("桶 2a · D 原始摘录")
    for label,k in (("原始空 facts","d_raw_empty"),("清理后空 facts","d_kept_empty"),
                    ("无效主体","invalid_object"),("原始非法效果","raw_invalid_effect"),
                    ("解析非法效果","invalid_condition_effect"),("匿名作者标题回退","anonymous_title_fallback")):
        row(label,lambda a,k=k:stats(a)[k])
    row("gist 字段合格",lambda a:rate(*a["extra"]["draft_stats"]["gist"]) if a["name"]=="microcot" else "—")
    row("程序截句事实数",lambda a:stats(a)["d_sent_truncated"] if not a["name"].startswith("v191") else "—")
    row("保留句号最长事实",lambda a:max((len(f["sent_ids"]) for vs in a["runs"].values()
          for rows in vs.values() for stage in rows for f in stage["got"]),default=0))
    row("引用句号还原",lambda a:rate(stats(a)["restored"],stats(a)["id_candidates"]))
    for effect in D_EFFECTS:
        row(f"{effect} 原始／保留",lambda a,e=effect:f"{stats(a)['raw_effect_'+e]} / {stats(a)['kept_effect_'+e]}")
    for label,n,d in (("严格事实一致","d","d_total"),("语义事实一致","d_semantic","d_semantic_total"),
                      ("逐事实语义配对","d_fact_matched","d_fact_union")):
        row(label,lambda a,n=n,d=d:ratio(a,n,d))
    row("理想链文档覆盖",lambda a:rate(sum(r["doc_recalled"] for r in a["recall"]),len(a["recall"])))
    row("人工关键事实正文命中",lambda a:rec(a,"hit_without_doc_meta"))
    row("人工关键事实元数据后命中",lambda a:rec(a,"hit"))

    bucket("桶 2b · 选证")
    for label,k in (("D 提议","proposed"),("D 保留事实","got_facts"),("新事实送入 Q","selected_current_facts"),
                    ("所选事实总量","selected_all_facts"),("撒网补位","single_support_fill"),("对象上限过滤","object_cap"),
                    ("总数上限过滤","total_cap"),("旧文档回流上限过滤","old_cap")):
        row(label,lambda a,k=k:stats(a)[k])
    row("旧事实送入 Q",lambda a:inv(a,"old_evidence_returned"))
    row("人工关键事实送入 Q",lambda a:rec(a,"selected_hit"))
    for index,arm in enumerate(arms):
        if not arm:
            continue
        dropped = []
        manual = {r["key"]:r for r in arm["review"] or []}
        for r in arm["recall"]:
            ident = f"{r['id']}/{r['step']}/{r['doc']}/{r['variant']}"
            if r["facts"] and (not r["selected"] or manual.get(ident,{}).get("miss_stage")=="choose_facts"):
                dropped.append(ident)
        out += ["", f"- {versions[index]} · 原始 D 有事实但关键事实未送 Q，或整份文档未送 Q的条目共 {len(dropped)}。"
                    + (" " + "、".join(dropped) if dropped else "")]

    bucket("桶 3 · Q 审计、下一步")
    row("反应与事件定位通过",lambda a:rate(stats(a)["locator_valid"],stats(a)["locator_attempted"]))
    for label,k in (("无效反应","invalid_reaction"),("越界证据编号","stray_reaction_ids"),
                    ("缺失或非字符串 id","reaction_id_missing"),("用 evidence_id 填正确编号","evidence_id_alias"),
                    ("空证据步","empty_evidence"),("空证据冒出编号的步","empty_evidence_with_reaction_ids"),
                    ("缺反应","missing_reactions"),("非空 bet","bet_nonempty"),("记忆补全候选","memory_fills_candidates"),
                    ("记忆补全入账","memory_fills"),("已见事实阻止记忆填充","memory_suppressed_seen"),
                    ("下一步位置无效","next_move_bad_location"),("下一步类型无效","next_move_bad_type"),
                    ("下一步缺失","next_move_missing")):
        row(label,lambda a,k=k:stats(a)[k])
    row("check 字段合格",lambda a:rate(*a["extra"]["draft_stats"]["check"]) if a["name"]=="microcot" else "—")
    row("无正式答案却判提交",lambda a:a["extra"]["false_submit_raw"])
    row("错判提交进入账本",lambda a:a["extra"]["false_submit_kept"])
    row("bet 两遍一致",lambda a:ratio(a,"q_bet","stages"))
    row("严格事实反应一致",lambda a:ratio(a,"q","q_total"))
    row("按文档、主体配对反应一致",lambda a:ratio(a,"q_semantic","q_semantic_total"))
    row("别名感知反应一致",lambda a:rate(a["alias"]["全部"]["q_semantic"],a["alias"]["全部"]["q_semantic_total"]))
    row("下一步合法",lambda a:rate(stats(a)["next_move_valid"],inv(a,"rows")))
    row("下一步类型一致",lambda a:ratio(a,"next_same_type","next_common"))
    row("下一步类型与句号同时一致",lambda a:ratio(a,"next_same_locator","next_common"))
    row("open_doc 类别有效数（v19 为 open_detail）",lambda a:stats(a)["next_kind_open_doc"]+stats(a)["next_kind_open_detail"])

    bucket("桶 4 · V 与账本")
    for label,k in (("V 核对","v_contexts"),("V 回滚","v_rolled_back"),("V 无合法布尔值","v_invalid_rejection"),
                    ("V 明确排除无合法理由等级","v_missing_verdict"),("新事实确认","new_adoptions"),
                    ("回头确认","back_reference_adoptions")):
        row(label,lambda a,k=k:inv(a,k))
    for label,k in (("非首次排除已去重","repeated_rejections_suppressed"),("采纳线索","lead_adoptions")):
        row(label,lambda a,k=k:stats(a)[k])
    row("V 共同有效核对一致",lambda a:ratio(a,"v","v_total"))
    row("逐步账本严格全等",lambda a:ratio(a,"ledger_exact","stages"))

    out += ["", "D 和 Q 主表的实体匹配采用 v19 一致的对齐口径，Q 额外列括号别名口径。"
                 "next_move 有效率检查类型、编号窗口及本版本的提交护栏。召回按同一 20 个事件逐条人工核对。"
                 "耗时和 token 统计排除服务启动和冒烟请求。"
                 "如 OSS 组复用 T/D，每次请求时延和 token 来自该请求的真实回执，"
                 "执行阶段耗时含本地读取及新发的 Q/V，不参与端到端吞吐倍数比较。", ""]
    if notes:
        out += [notes]
    return "\n".join(out)+"\n"


def extra_counts(arm,cases,focus):
    extra=Counter()
    selected=set(focus)
    all_conditions=[]
    drafts={k:[0,0] for k in ("scope","gist","check")}

    def draft_stat(group,text,maximum):
        drafts[group][1]+=1
        drafts[group][0]+=isinstance(text,str) and 0<len(text.split())<=maximum

    for k,vs in arm["runs"].items():
        case=cases[k]
        conds={c["id"] for c in case["conditions"]}
        tracked=any(k[1]==label or k[1].endswith(f"__{label}") for label in selected)
        for variant,rs in vs.items():
            for row,step in zip(rs,case["steps"],strict=True):
                if arm["name"]=="microcot":
                    if row["intent"]["action"] in ("search","mixed"):
                        draft_stat("scope",(row["calls"]["T"] or {}).get("query_scope"),15)
                    for doc in row["calls"]["D"]:
                        for fact in (doc["raw"] or {}).get("facts") or []:
                            draft_stat("gist",fact.get("gist") if isinstance(fact,dict) else None,15)
                    raw_reactions=(row["calls"]["Q"] or {}).get("reactions")
                    by_id={r.get("id"):r for r in (raw_reactions if isinstance(raw_reactions,list) else [])
                           if isinstance(r,dict) and isinstance(r.get("id"),str)}
                    for fact in row["evidence"]:
                        draft_stat("check",by_id.get(fact["eid"],{}).get("check"),12)
                if not step.get("answer"):
                    raw_move=(row["calls"]["Q"] or {}).get("next_move")
                    extra["false_submit_raw"]+=isinstance(raw_move,dict) and raw_move.get("type")=="submit_answer"
                    extra["false_submit_kept"]+=(row["parsed"].get("next_move") or {}).get("type")=="submit_answer"
                if tracked and row["intent"]["action"] in ("search","mixed"):
                    extra["focus_search_steps"]+=1
                    if any(conds==set(target["conditions"]) for target in row["intent"]["targets"]):
                        all_conditions.append(dict(id=k[1],variant=variant,step=row["step"]))
    return dict(extra)|dict(false_submit_raw=extra["false_submit_raw"],false_submit_kept=extra["false_submit_kept"],
                            focus_all_conditions=[len(all_conditions),extra["focus_search_steps"]],
                            focus_all_conditions_ids=all_conditions,draft_stats=drafts)


def main(args):
    b=args.baseline
    metadata=read(b/"qwen27b/SUMMARY.json")
    assert sha256(args.input.read_bytes()).hexdigest()==metadata["input_sha256"]
    cases=load_cases(args.input,"pilot8",args.subsets,args.conditions_dir)
    specs=[(b/"oss","v191_oss",b/"RECALL_REVIEW_oss.json"),
           (b/"qwen27b","v191_qwen",b/"RECALL_REVIEW_qwen27b.json")]
    for name in ("microcot","think"):
        if (args.work/name/"SUMMARY.json").is_file():
            specs.append((args.work/name,name,args.work/f"RECALL_REVIEW_{name}.json"))
    arms=[collect_arm(root,name,cases,review) for root,name,review in specs]
    probe_path=args.work/"think/THINK_PROBE.json"
    probe=read(probe_path) if probe_path.is_file() else None
    if probe:
        from think_probe_v192 import gate_summary
        assert probe["gate"]==gate_summary(probe["cases"])
        assert probe["service_sha256"]==arms[2]["summary"]["service_sha256"]
    if len(arms)==4:
        assert probe["gate"]["go"]
        assert arms[2]["summary"]["ledger_sha256"]==arms[3]["summary"]["ledger_sha256"]
        assert arms[2]["summary"]["service_sha256"]==arms[3]["summary"]["service_sha256"]
    ideal=read(args.ideal)["chains"]
    expected={r["key"] for r in arms[0]["review"]}
    assert len(expected)==20
    for arm in arms:
        name=arm["name"]
        assert arm["summary"]["input_sha256"]==metadata["input_sha256"]
        assert arm["summary"]["roster"]==metadata["roster"]
        arm["extra"]=extra_counts(arm,cases,args.focus_t)
        arm["recall"]=list(ideal_items(cases,arm["runs"],ideal))
        keys={f"{r['id']}/{r['step']}/{r['doc']}/{r['variant']}" for r in arm["recall"]}
        assert expected==keys and len(arm["recall"])==20
        if arm["review"]:
            assert {r["key"] for r in arm["review"]}==expected
            for r in arm["review"]:
                assert r["metadata_completed"]==(r["hit"] and not r["hit_without_doc_meta"])
                assert r["miss_stage"]==("D" if not r["hit"] else "choose_facts" if not r["selected_hit"] else None)
        if not name.startswith("v191"):
            assert arm["extra"]["false_submit_kept"]==0
            save(args.work/name/"RECALL_PACKET.json",arm["recall"])
            (args.work/f"CHAIN_LINES_v192_{name}.md").write_text(render_chains(cases,arm["runs"],ideal).replace(
                "# LedgerCredit v19.1", "# LedgerCredit v19.2", 1),encoding="utf-8")
    save(args.work/"DIAGNOSIS_METRICS.json",{a["name"]:dict(
        counts=a["counts"],agreement=a["agreement"],extra=a["extra"]) for a in arms})
    note=args.findings.read_text(encoding="utf-8") if args.findings else None
    handoff=read(args.work/"HANDOFF_DONE.json") if (args.work/"HANDOFF_DONE.json").is_file() else None
    case_text,specs=targeted_cases([a["runs"] for a in arms],read(args.focus),[a["name"] for a in arms])
    save(args.work/"TARGETED_CASES.json",specs)
    (args.work/"DIAGNOSIS_v192_COMPARE.md").write_text(render_report(arms,note,handoff,probe)+case_text,encoding="utf-8")
    print(json.dumps({a["name"]:a["verified"]["invariants"].get("requests_replayed") for a in arms}))


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    for opt in ("work","input","subsets","conditions-dir","ideal","baseline","focus"):
        parser.add_argument(f"--{opt}",type=Path,required=True)
    parser.add_argument("--findings",type=Path)
    parser.add_argument("--focus-t",nargs="+",required=True)
    main(parser.parse_args())
