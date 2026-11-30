from pathlib import Path

old=Path(__file__).resolve().parent.parent / "chain-v122-all14-20261125"
s=(old/"v122_runner.py").read_text(encoding="utf-8")

def change(before,after):
    global s
    assert s.count(before)==1, before
    s=s.replace(before,after)

s=s.replace("v12.2 Q1–Q5 protocol with immutable v11.3 ledger rules","v12.3 Q1–Q5 protocol with per-document Q2 extraction")
s=s.replace("prompt_v122_", "prompt_v123_").replace("ledger_v113", "ledger_v123")
s=s.replace("e980d4a8ea2170c3b24b82a2e0d518769764907bfcd2d73a19514457a206194a",
            "68593f941041a4f7db4946748818257cd2c96a3b73c4036247e566dce3aacf90")
s=s.replace("1fb68e5bd5843206be34b39a8e40b64b0b0b028fa6e827a9fcff9cee335ebbea",
            "3284d6a7c15a9764ce0c556927c59245e6fc709a631779e2321c902ecb29eec2")
change("from holdout_finalize import finish_ledger","from v123_finalize import finish_ledger")
change('if name == "Q5":','if name in ("Q2", "Q5"):')
change('def execute(work, case, metadata, variant, url, prompts, send):','''def check_document_facts(value):
    if not isinstance(value, dict) or not isinstance(value.get("facts"), list):
        return ["facts 必须是数组"]
    if len(value["facts"]) > 3:
        return ["同一篇文档最多 3 条 facts"]
    return []


def extract_document(folder, index, doc, prompt, payload, cfg, ids, send):
    call = checked(folder, f"Q2-{index}", prompt, {**payload, "返回句子": [doc]}, cfg,
                   check_document_facts, send)
    shown = {sentence["id"] for sentence in doc["sentences"]}
    facts, rejected = fact_rows(call["parsed"] or {"facts":[]}, ids, shown)
    return {**call, "docid": str(doc["docid"])}, facts, rejected


def execute(work, case, metadata, variant, url, prompts, send, q2_pool=None):''')
i=s.index('        shown = {s["id"] for doc in selected')
j=s.index('        fresh = materialize', i)
s=s[:i]+'''        payload = {**common, "本步目标": targets}
        requests = [(folder, index, doc, prompts["Q2"], payload, cfg, ids, send)
                    for index, doc in enumerate(selected, 1)]
        if q2_pool is None:
            extracted = [extract_document(*request) for request in requests]
        else:
            pending_q2 = [q2_pool.submit(extract_document, *request) for request in requests]
            extracted = [future.result() for future in pending_q2]
        q2 = [call for call, _, _ in extracted]
        facts = [fact for _, rows, _ in extracted for fact in rows]
        rejected_facts = [{"docid":call["docid"], **reason} for call, _, rejected in extracted for reason in rejected]
'''+s[j:]
change('        row["q3_stray_keys"] = q3["q3_stray_keys"]',
       '        row["unjudged_q2_documents"] = [call["docid"] for call in q2 if not call["passed"]]\n'
       '        row["q3_stray_keys"] = q3["q3_stray_keys"]')
change('    with ThreadPoolExecutor(max_workers=len(queue)) as pool:\n        jobs = {pool.submit(execute,work,case,meta[case["query_id"]],v,url,prompts,judge):',
       '    with ThreadPoolExecutor(max_workers=64) as q2_pool, ThreadPoolExecutor(max_workers=len(queue)) as pool:\n'
       '        jobs = {pool.submit(execute,work,case,meta[case["query_id"]],v,url,prompts,judge,q2_pool):')
Path("v123_runner.py").write_bytes(s.encode("utf-8"))
prior=Path(r"C:/Users/24413/.codex/chain-v114-v121-holdout-20261125")/"holdout_finalize.py"
s=prior.read_text(encoding="utf-8")
assert "import ledger_v113 as ledger" in s
Path("v123_finalize.py").write_bytes(s.replace("import ledger_v113 as ledger","import ledger_v123 as ledger").encode("utf-8"))
