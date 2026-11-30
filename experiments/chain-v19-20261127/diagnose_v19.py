"""Verify the universal run and render a dataset-crossed offline review."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from html import escape
import json
import re
from pathlib import Path
from statistics import median

from ledger_v19 import D_EFFECTS, NEXT_MOVES, document_sentences, evidence_quote, key, named_segments, new_document, norm, parse_doc_meta, run_chain, same
from run_v19 import FORBIDDEN, KINDS, component, load_cases, read, save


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


def verify(work, cases, runs, summary):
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
            assert request["model"] == "gpt-oss-120b" and request["reasoning_effort"] == "medium"
            assert request["temperature"] == 0 and request["seed"] == 2026112004
            assert request["max_tokens"] == 16384 and request["response_format"] == {"type":"json_object"}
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
            prior_confirmed = []
            folder = work / "receipts" / component(k[0]) / component(k[1]) / pass_name
            consumed = set()
            prompts = {kind: (Path(__file__).parent / f"prompt_v19_{kind}.txt").read_text(encoding="utf-8")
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
            for row, st in zip(chain, case["steps"], strict=True):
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
                    i = next(i for i,s in enumerate(segments) if s["id"] == call["said_in"])
                    assert call["context"] == segments[max(0,i-1):i+3]
                    verified_exclusion = any(e["type"] == "否定" and same(e["object"],call["object"])
                                             for e in row["state_changes"])
                    assert verified_exclusion == (call["actually_rejected"] is True)
                    checked["v_rolled_back"] += call["rolled_back"]
                    checked["v_invalid_rejection"] += call["actually_rejected"] is None
                    checked["v_missing_verdict"] += call["actually_rejected"] is True and call["verdict"] is None
                    checked["v_contexts"] += 1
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


def align_reactions(a, b):
    left, right = a["evidence"], b["evidence"]
    # Keep exact, then condition-equal links before matching remaining same-document entities.
    matched = []
    for rule in (
        lambda x, y: fact_key(x) == fact_key(y),
        lambda x, y: condition_shape(x) == condition_shape(y),
        lambda x, y: True,
    ):
        part = match_facts(left, right,
                           lambda x,y: x["doc"] == y["doc"] and same(x["object"],y["object"]) and rule(x,y),
                           lambda x,y: -len(set(condition_shape(x)) & set(condition_shape(y))))
        l_used = {x["eid"] for x, _ in part}
        r_used = {y["eid"] for _, y in part}
        left = [x for x in left if x["eid"] not in l_used]
        right = [y for y in right if y["eid"] not in r_used]
        matched.extend(part)
    return matched


def agreement(rows):
    out = Counter()
    for a,b in rows:
        out.update(stages=1, repeat=int(a["parsed"]["repeat_of"]==b["parsed"]["repeat_of"]),
                   t=int(t_shape(a)==t_shape(b)),
                   t_core=int(t_shape(a,legacy=False)==t_shape(b,legacy=False)),
                   ledger_exact=int(a["ledger_after"]==b["ledger_after"]),
                   q_bet=int((a["parsed"]["bet"] is None and b["parsed"]["bet"] is None)
                             or same(a["parsed"]["bet"],b["parsed"]["bet"])))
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
                paired = match_facts(left,right,lambda x,y: same(x["object"],y["object"]) and
                                     condition_shape(x)==condition_shape(y),lambda x,y:0)
                out["d_semantic"] += len(paired) == len(left) == len(right)
                out["d_fact_matched"] += len(paired)
                out["d_fact_union"] += len(left) + len(right) - len(paired)
        paired = align_reactions(a,b)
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
    out = ["# LedgerCredit v19 逐步建链", "",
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


def targeted_cases(versions, focus):
    out = ["", "## 点名步骤逐步核验", "",
           "单元格依次为旧事实数、重复步、bet、状态变化及下一步类型。",
           "", "| 轨迹 | 步 | 遍 | v18 | v18.1 | v18.2 | v19 |",
           "|---|---:|---|---|---|---|---|"]
    records = []
    labels = ("v18","v181","v182","v19")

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
                    v_rolled_back=sum(c.get("rolled_back",False) for c in row["calls"]["V"]))

    def cell(view):
        return safe_cell(f"{view['old_facts']} / {view['repeat_of'] or '—'} / {view['bet'] or '—'} / "
                         f"{'、'.join(view['turn_types']) or '—'} / {view['next_move'] or '—'}"
                         + (" / 重查已确认" if view["recheck"] else ""))

    for label,steps in focus.items():
        pair, = (pair for pair in versions[0] if pair[1] == label or pair[0] == label or pair[1].endswith(f"__{label}"))
        for n in steps:
            for v in ("a","b"):
                views = [row_view(next(r for r in runs[pair][v] if r["step"]==n)) for runs in versions]
                out.append(f"| {label} | {n} | {v} | " + " | ".join(map(cell,views)) + " |")
                records.append(dict(group=pair[0],id=pair[1],step=n,variant=v,**dict(zip(labels,views,strict=True))))
    return "\n".join(out)+"\n", records


def by_group(runs):
    from collections import defaultdict
    groups = defaultdict(list)
    for (group,_), pair in runs.items():
        groups[group].extend(zip(pair["a"],pair["b"],strict=True))
    return {"全部":agreement(p for pairs in groups.values() for p in pairs)} | {
        group:agreement(pairs) for group,pairs in groups.items()
    }


def render_metrics(summaries, verified, counts, agreements, reviews, recall):
    def metric(name, values):
        return f"| {name} | " + " | ".join(map(str,values)) + " |"

    def pick(*keys, fallback=0):
        values = []
        for root in block:
            value = root
            for key_name in keys:
                value = value.get(key_name,{})
            values.append(value if value != {} else fallback)
        return values

    def ratios(rows,n,d):
        return [rate(row.get(n,0),row.get(d,0)) for row in rows]

    def msec(value):
        return f"{value:.3f}" if value is not None else "—"

    def mtok(value):
        return f"{value:.1f}" if value is not None else "—"

    out = ["# LedgerCredit v19 四版对照", "",
           "[已验证] 8 条轨迹、100 步、两遍，共 200 步。三版使用同一份输入、gpt-oss-120b 和 medium。"
           "第 0 步信息清单来自同一份冻结条件。v19 的所有回执已逐条回放。两遍每对 D 请求逐字段一致，"
           "请求仅包含条件、静态查询动作和文档。", "",
           "| 指标 | v18 | v18.1 | v18.2 | v19 |", "|---|---:|---:|---:|---:|"]
    block = summaries
    out.append(metric("耗时（秒）",pick("seconds")))
    out.append(metric("最终账本使用的请求",pick("requests")))
    out.append(metric("实际发出的请求",[v.get("recovery",{}).get("total_online_requests",s["requests"])
                                      for v,s in zip(verified,summaries,strict=True)]))
    out.append(metric("单请求耗时中位数（秒）",
                      [msec(v["timings"]["all"]["median_seconds"]) for v in verified]))
    out.append(metric("平均输出 token／请求",
                      [mtok(v["timings"]["all"]["mean_completion_tokens"]) for v in verified]))
    for label,key_name in (("未判","unjudged"),("截断","truncated"),("JSON 解析重试","parse_retries")):
        out.append(metric(label,[sum(s["counts"][k].get(key_name,0) for k in KINDS) for s in summaries]))
    for k in KINDS:
        for label,key_name in (("调用","requests"),("未判","unjudged"),("JSON 重试","parse_retries"),("截断","truncated")):
            out.append(metric(f"{k} {label}",pick("counts",k,key_name)))
        out.append(metric(f"{k} 单请求耗时中位数（秒）", [msec(v["timings"][k]["median_seconds"]) for v in verified]))
    block = counts
    for label,key_name in (
        ("T 额外限定","extra_premises"),("纯打开步骤","open"),("混合步骤","mixed"),
        ("T 词外对象","outside_query_objects"),("T 复述或泛指候选","filtered_objects"),
        ("D 原始 facts 为空的请求","d_raw_empty"),("D 程序清理后无事实的请求","d_kept_empty"),
        ("Q 非空 bet 单元","bet_nonempty"),("D 无效主体","invalid_object"),("D 无效条件枚举","invalid_condition_effect"),("D 超过事实条数上限","over_limit"),
        ("D 路人候选事实项","bystander_seen"),("D 硬否定排除的路人对象步","bystander_denied"),
        ("D 支持不足排除的路人事实","bystander_insufficient"),("选证每对象上限触发","object_cap"),
        ("选证总量上限触发","total_cap"),("Q 串用 E/S 编号","locator_wrong_namespace"),
        ("Q 其他无效定位","locator_unknown"),("Q 无效反应","invalid_reaction"),
        ("Q 缺有效反应","missing_reactions"),("Q 被排除的冲突","filtered_conflict"),("Q 没理会","unheeded"),
    ):
        out.append(metric(label,pick(key_name)))
    out.append(metric("D 匿名作者回退标题",["—",*pick("anonymous_title_fallback")[1:]]))
    for label,k in (("重查已确认","recheck_confirmed"),("实际记忆补全","memory_fills"),
                    ("采纳线索","lead_adoptions"),("next_move 合法","next_move_valid")):
        out.append(metric(label,["—","—","—",counts[-1].get(k,0)]))
    out.append(metric("D 文档句号还原",ratios(counts,"restored","id_candidates")))
    out.append(metric("Q 定位通过",ratios(counts,"locator_valid","locator_attempted")))
    block = verified
    for label,key_name in (("送入 Q 的旧事实","old_evidence_returned"),("回头采纳","back_reference_adoptions"),
                           ("新文档采纳","new_adoptions"),("V 核对","v_contexts")):
        out.append(metric(label,pick("invariants",key_name)))
    for label,key_name in (("V 拦下的假排除","v_rolled_back"),("V 未返回有效布尔值","v_invalid_rejection"),
                           ("程序记录硬否定冲突","hard_denial_conflicts")):
        out.append(metric(label,["—",*pick("invariants",key_name)[1:]]))
    out.append(metric("理想链引用文档覆盖",[rate(sum(r["doc_recalled"] for r in rows),len(rows)) for rows in recall]))
    out.append(metric("20 项人工关键事实召回",[rate(sum(r["hit"] for r in rows),len(rows)) if rows else "待核对" for rows in reviews]))
    for label,n,d in (
        ("T 结构，原报告口径","t","stages"),("T 公共字段一致","t_core","stages"),
        ("最近重复步一致","repeat","stages"),("至少一遍有重复时的一致","repeat_positive","repeat_positive_total"),
        ("D 严格事实全等","d","d_total"),("D 语义事实一致","d_semantic","d_semantic_total"),
        ("D 逐事实语义配对／并集","d_fact_matched","d_fact_union"),
        ("Q bet 一致","q_bet","stages"),("Q 严格 fact_key 反应一致","q","q_total"),
        ("Q 按 DocID、主体的反应一致","q_semantic","q_semantic_total"),
        ("Q 严格共同事实／并集","q_common","q_union"),("Q 按主体配对／并集","q_semantic_common","q_semantic_union"),
        ("V 共同有效核对一致","v","v_total"),("V 共同对象步／并集","v_common","v_union"),
        ("逐步账本严格全等","ledger_exact","stages"),
    ):
        out.append(metric(label,ratios([a["全部"] for a in agreements],n,d)))
    out += ["", "v18.2 耗时合计三个 Slurm 步骤，其余各版采用客户端耗时。"
            "延迟和输出 token 按最终使用的回执统计。", "",
            "T 公共字段忽略 v18 独有的 premises。D 严格与语义一致率均以至少一遍非空的文档为分母，"
            "语义口径忽略句号选择，比较文档内主体及条件效果的一对一匹配。Q 先按精确事实、再按相同文档和主体对齐，"
            "只统计双方都有有效反应的配对。时延与 token 按实际请求计，排除服务启动时间。",
            "", "## 分组一致率", "",
            "| 组 | 模块 | v18 | v18.1 | v18.2 | v19 |", "|---|---|---:|---:|---:|---:|"]
    for g in agreements[0]:
        if g == "全部":
            continue
        for label,n,d in (("T 公共字段","t_core","stages"),("重复步","repeat","stages"),
                          ("D 严格全等","d","d_total"),("D 语义一致","d_semantic","d_semantic_total"),
                          ("Q bet","q_bet","stages"),("Q 主体反应","q_semantic","q_semantic_total"),
                          ("逐步账本","ledger_exact","stages")):
            out.append(metric(f"{g} | {label}",ratios([a[g] for a in agreements],n,d)))
    if reviews[-1]:
        base = [{r["key"]:r["hit"] for r in rows} for rows in reviews]
        newly = sum(base[-1][k] and not base[-2][k] for k in base[-1])
        lost = sum(base[-2][k] and not base[-1][k] for k in base[-1])
        out += ["", f"与 v18.2 相比，相同的 20 项中补回 {newly} 项、丢失 {lost} 项。"]
    return "\n".join(out)+"\n"


def render_buckets(summary, checked, counts, agreement_all, recall, review):
    inv = checked["invariants"]
    attempts = inv["documents_partitioned"]
    steps = inv["rows"]
    c = Counter(counts)
    a = agreement_all["全部"]
    out = [
        "", "## 桶 0 · 文档预处理", "",
        f"按文档请求计，两遍各 {attempts//2} 篇次。title {rate(inv['metadata_title'],attempts)}，"
        f"date {rate(inv['metadata_date'],attempts)}，author {rate(inv['metadata_author'],attempts)}。"
        f"无损重组 {attempts}/{attempts}。实际送入 Q 且自动补日期的事实 {inv.get('selected_doc_date_appended',0)} 条。",
        "", "## 桶 1 · T 搜什么", "",
        f"公共字段一致 {rate(a['t_core'],a['stages'])}，最近重复步一致 {rate(a['repeat'],a['stages'])}，"
        f"至少一遍有重查时 {rate(a['repeat_positive'],a['repeat_positive_total'])}。"
        f"已确认重查 {c['recheck_confirmed']} 步、{c['recheck_conditions']} 个对象条件，"
        f"词外对象拦截 {c['outside_query_objects']} 个，纯打开 {c['open']} 步。",
        "", "## 桶 2a · D 原始摘录", "",
        f"原始空 facts {rate(c['d_raw_empty'],attempts)}，清理后空 {rate(c['d_kept_empty'],attempts)}。"
        f"句号还原 {rate(c['restored'],c['id_candidates'])}，无效主体 {c['invalid_object']} 条，"
        f"原始非法条件枚举 {c['raw_invalid_effect']} 条，其中在已通过句号和主体校验的事实里过滤 "
        f"{c['invalid_condition_effect']} 条。匿名主体回退 {c['anonymous_title_fallback']} 条。",
        "", "| 条件效果 | 原始输出 | 程序保留 |", "|---|---:|---:|",
    ]
    out.extend(f"| {label} | {c[f'raw_effect_{label}']} | {c[f'kept_effect_{label}']} |" for label in D_EFFECTS)
    out += ["", f"D 严格文档一致 {rate(a['d'],a['d_total'])}，语义一致 {rate(a['d_semantic'],a['d_semantic_total'])}，"
            f"逐事实语义配对 {rate(a['d_fact_matched'],a['d_fact_union'])}。"
            f"理想链文档覆盖 {rate(sum(r['doc_recalled'] for r in recall),len(recall))}，"
            f"原始返回中至少有一条事实的文档 {sum(any((d or {}).get('facts') for d in r['raw_d']) for r in recall)}/{len(recall)}。"]
    if review:
        raw_hits = sum(r["hit"] for r in review)
        selected_hits = sum(r["selected_hit"] for r in review)
        out += ["", f"人工关键事实从正文直接命中 {sum(r['hit_without_doc_meta'] for r in review)}/{len(review)}，"
                f"元数据补全后 {raw_hits}/{len(review)}，其中 {sum(r['metadata_completed'] for r in review)} 项依赖自动补全。"]
    out += ["", "## 桶 2b · choose_facts 选证", "",
            f"原始 D 提议 {c['proposed']} 条，经过句号、主体和条件校验后保留 {c['got_facts']} 条。"
            f"实际送入 Q 的新事实 {c['selected_current_facts']} 条，旧事实回流 {inv.get('old_evidence_returned',0)} 条，"
            f"合计 {c['selected_all_facts']} 条。理想链文档本步至少一条送入 Q {rate(sum(bool(r['selected']) for r in recall),len(recall))}。"]
    lost_docs = [r for r in recall if r["facts"] and not r["selected"]]
    by_key = {r["key"]:r for r in review or []}
    if lost_docs or any(r["miss_stage"]=="choose_facts" for r in by_key.values()):
        out += ["", "| 题／步／文档／遍 | D 保留 | 进 Q | 瓶颈 |", "|---|---:|---:|---|"]
        for r in recall:
            ident = f"{r['id']}/{r['step']}/{r['doc']}/{r['variant']}"
            judgment = by_key.get(ident,{})
            if (r in lost_docs) or judgment.get("miss_stage") == "choose_facts":
                reason = "关键事实在选证丢失" if judgment.get("miss_stage")=="choose_facts" else "文档事实全未送 Q"
                out.append(f"| {ident} | {len(r['facts'])} | {len(r['selected'])} | {reason} |")
    else:
        out += ["", "本批文档均无 D 已保留、选证全过滤的案例。"]
    if review:
        out += ["", f"最终送入 Q 的关键事实 {selected_hits}/{len(review)}。"
                f"失配归因到 D {sum(r['miss_stage']=='D' for r in review)} 项，"
                f"归因到选证 {sum(r['miss_stage']=='choose_facts' for r in review)} 项。"]
    out += ["", "## 桶 3 · Q 思考审计", "",
            f"反应和事件定位通过 {rate(c['locator_valid'],c['locator_attempted'])}，"
            f"无效反应 {c['invalid_reaction']} 条，缺有效反应 {c['missing_reactions']} 条。"
            f"无效中有 {c['stray_reaction_ids']} 条引用未提供的证据编号。空证据的 {c['empty_evidence']} 步中，"
            f"{c['empty_evidence_with_reaction_ids']} 步出现这类编号。"
            f"bet 非空 {rate(c['bet_nonempty'],steps)}，两遍一致 {rate(a['q_bet'],a['stages'])}。"
            f"按文档、主体对齐的反应一致 {rate(a['q_semantic'],a['q_semantic_total'])}。",
            "", f"记忆补全候选 {c['memory_fills_candidates']} 条，入账 {c['memory_fills']} 条。"
            f"next_move 有效 {rate(c['next_move_valid'],steps)}，缺失 {c['next_move_missing']}，"
            f"类别无效 {c['next_move_bad_type']}，位置无效 {c['next_move_bad_location']}。"
            f"两遍均有效的 {a['next_common']} 步中，类型一致 {rate(a['next_same_type'],a['next_common'])}，"
            f"类型和句号同时一致 {rate(a['next_same_locator'],a['next_common'])}。",
            "", "## 桶 4 · V 与账本", "",
            f"V 核对 {inv.get('v_contexts',0)} 次，拦下假排除 {inv.get('v_rolled_back',0)} 次，"
            f"无有效布尔值 {inv.get('v_invalid_rejection',0)} 次，明确排除却无有效理由等级 {inv.get('v_missing_verdict',0)} 次，共同有效核对一致 {rate(a['v'],a['v_total'])}。"
            f"确认新事实 {inv.get('new_adoptions',0)} 条，回头确认 {inv.get('back_reference_adoptions',0)} 条，"
            f"采纳线索 {c['lead_adoptions']} 条。逐步账本严格全等 {rate(a['ledger_exact'],a['stages'])}。"]
    return "\n".join(out)+"\n"


def main(args):
    summary = read(args.work/"SUMMARY.json")
    assert summary["roster"]["subset"] == "pilot8" and summary["roster"]["total"] == 8 and summary["roster"]["steps"] == 100
    assert summary["passes"] == ["a","b"]
    cases = load_cases(args.input,"pilot8",args.subsets,args.conditions_dir)
    assert sha256(args.input.read_bytes()).hexdigest() == summary["input_sha256"]
    assert list(cases) == [(r["group"],r["id"]) for r in summary["roster"]["items"]]
    versions = [args.baseline18,args.baseline181,args.baseline182/"reconciled",args.work]
    summaries = [read(root/"SUMMARY.json") for root in versions]
    assert all(s["roster"] == summary["roster"] and s["input_sha256"] == summary["input_sha256"] for s in summaries)
    runs = [load_runs(root,cases,summary["passes"]) for root in versions]
    verification = verify(args.work,cases,runs[-1],summary)
    states = [review_counts(r) for r in runs]
    agreement_by_version = [by_group(r) for r in runs]
    baseline_stats = read(args.baseline_attempts)
    verified = [read(root/"VERIFIED.json") for root in versions[:3]]+[verification]
    for idx,root in enumerate(versions[:3]):
        old = read(root/"DIAGNOSIS_METRICS.json")
        for group, measures in old["agreement"].items():
            assert all(agreement_by_version[idx][group][k] == v for k,v in measures.items()), (root,group)
        if idx != 2:
            measured = baseline_stats[root.name]["all"]
            assert measured["requests"] == measured["token_counted"] == summaries[idx]["requests"]
            verified[idx]["timings"]["all"] = measured
    summaries[2]["seconds"] = verified[2]["recovery"]["total_step_seconds"]
    ideal = read(args.ideal)["chains"]
    recall = [read(root/"RECALL_PACKET.json") for root in versions[:3]]
    recall.append(list(ideal_items(cases,runs[-1],ideal)))
    reviews = [read(root/"RECALL_REVIEW.json") for root in (args.baseline18,args.baseline181,args.baseline182)]
    reviews.append(read(args.review) if args.review else None)
    keys = [{f"{r['id']}/{r['step']}/{r['doc']}/{r['variant']}" for r in rows} for rows in recall]
    assert all(k==keys[-1] for k in keys) and len(keys[-1]) == 20
    for rows in reviews:
        if rows:
            assert len(rows) == 20 and {r["key"] for r in rows} == keys[-1]
    if reviews[-1]:
        for r in reviews[-1]:
            assert r["metadata_completed"] == (r["hit"] and not r["hit_without_doc_meta"])
            assert (r["miss_stage"] == "D") == (not r["hit"])
            assert (r["miss_stage"] == "choose_facts") == (r["hit"] and not r["selected_hit"])
            assert not r["selected_hit"] or r["hit"]
    total_counts = [c | {"extra_premises":len(p)} for c,p in states]
    table = render_metrics(summaries,verified,total_counts,agreement_by_version,reviews,recall)
    buckets = render_buckets(summary,verification,total_counts[-1],agreement_by_version[-1],recall[-1],reviews[-1])
    focus_report, specs = targeted_cases(runs,read(args.focus))
    findings = args.findings.read_text(encoding="utf-8") if args.findings else None
    save(args.work/"VERIFIED.json",verification)
    save(args.work/"DIAGNOSIS_METRICS.json",dict(counts=total_counts[-1],agreement=agreement_by_version[-1],
         baselines=agreement_by_version[:3]))
    save(args.work/"RECALL_PACKET.json",recall[-1])
    save(args.work/"TARGETED_CASES.json",specs)
    (args.work/"DIAGNOSIS_v19.md").write_text(table+buckets+focus_report+("\n"+findings if findings else ""),encoding="utf-8")
    (args.work/"CHAIN_LINES_v19.md").write_text(render_chains(cases,runs[-1],ideal),encoding="utf-8")
    print(json.dumps(verification,ensure_ascii=False))


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    for opt in ("work","input","subsets","conditions-dir","ideal","baseline18","baseline181","baseline182","baseline-attempts","focus"):
        parser.add_argument(f"--{opt}",type=Path,required=True)
    parser.add_argument("--review",type=Path)
    parser.add_argument("--findings",type=Path)
    main(parser.parse_args())
