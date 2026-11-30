from pathlib import Path
p=Path(r"C:/Users/24413/.codex/chain-v113-holdout-20261124"); v=Path(r"C:/Users/24413/.codex/chain-v12-20261124")
source=(p/"v113_runner.py").read_text(encoding="utf-8").replace("prompt_v112_","prompt_v114_")
source=source.replace('from v113_cache import same_answer, prefix_delta, prefix_snapshot',
                      'from v113_cache import same_answer, prefix_delta, prefix_snapshot\nfrom holdout_types import load_types')
source=source.replace("18c110ff7ce29ea82d179e8c5da0392357600639060480fbd0b99040dd758293",
                      "eee439c7a043d20c3e1d417c5dc09a0497029bbb5f2dce932354ba2d5901a4dc")
source=source.replace("57164fa6fef7f084e5528f0e31c128d5db99b8f91eb02276bbfd18a5350111fc",
                      "8355881ae43e4e2b961439a80ade1fb60af8f737fd99293f7574d3070ae28844")
source=source.replace('"下一轮思考": step["after"] or step["after_marker"],',
                      '"下一轮思考": step["after"] or step["after_marker"],\n                    "所问对象类型": metadata["answer_type"],')
source=source.replace('    service = endpoints(work)',
                      '    types = load_types(work.parent,IDS)\n    for q in IDS:\n        metadata[q]["answer_type"] = types[q]\n    service = endpoints(work)')
source=source.replace("v11.3 留出验证运行记录","v11.4 留出验证运行记录")
assert 'metadata["answer_type"]' in source
Path("v114_runner.py").write_text(source,encoding="utf-8",newline="\n")
s=(v/"v12_runner.py").read_text(encoding="utf-8").replace("prompt_v12_","prompt_v121_")
s=s.replace("frozen v12 Q1–Q5 protocol with immutable v11.2 ledger rules","frozen v12.1 Q1–Q5 protocol with immutable v11.3 ledger rules")
s=s.replace('from v12_rules import (ledger, restriction_errors, select_sentences, tokens_for_claim, fact_rows,',
'''local_v113 = Path(__file__).resolve().parent.parent / "chain-v113-holdout-20261124"
if local_v113.is_dir():
    sys.path.append(str(local_v113))
from v113_runner import frozen_inputs as frozen_holdout, IDS
from v113_cache import prefix_snapshot, prefix_delta
from holdout_types import load_types
from v121_filters import select_for_targets, ground_answer
import ledger_v113 as ledger
from v12_rules import (restriction_errors, tokens_for_claim, fact_rows,''')
for old,new in {
"6323baa7d056359331fa0beba72b3b21d8653c7841fd58bef037a722ec439a9c":"25dd56f554889a54dc8b3288fd20ec0369994965a2ff878b1b59f82dfd477d88",
"d4eeb8beb1b4481d0a833fa3bd237789ed01e32c007740cfdf426061af0804ec":"030e904b5a5023100be2291cb25d5ff3bc13c898303eb5733d020b7566852011",
"ledger_v112.py":"ledger_v113.py",
"64ddfe7252fbb0b46983408695e51d5ae04a306fff40edda18216bba8e6d44d8":"1fb68e5bd5843206be34b39a8e40b64b0b0b028fa6e827a9fcff9cee335ebbea",
}.items():
    assert old in s
    s=s.replace(old,new)
s=s.replace('        subjects = [r["object"] for r in targets] + chain_names(chain) + list(known)\n        selected, selection = select_sentences(returns[t]["新文档"], subjects, conditions)',
'''        target_names = [r["object"] for r in targets]
        selected, selection = select_for_targets(returns[t]["新文档"], target_names, chain_names(chain)+list(known), conditions)''')
s=s.replace('        q4_prompt = prompts["Q4"].replace("{上一步答案}", chain["answer"] or "无")',
'''        q4_prompt = (prompts["Q4"].replace("{上一步答案}", chain["answer"] or "无")
                                  .replace("{所问对象类型}", metadata["answer_type"]))''')
needle='        answer_chain = None if not q4["passed"] else {"answer":q4_output["answer"],"linked":q4_output["linked"]}'
s=s.replace(needle,'''        input_name = None if not q4["passed"] else q4_output["answer"]
        name_sources = {"thought": [r["text"] for orig in steps[:i+1] for r in orig["before"]+orig["after"]],
                        "query": [x for orig in steps[:i+2] for x in orig["queries"]],
                        "evidence": [ev["text"] for ev in evidence_registry.values()]}
        found_in = ground_answer(input_name,name_sources)
        if not q4["passed"]:
            answer_chain = None
        else:
            answer_chain = {"answer":input_name if found_in else None,"linked":q4_output["linked"]}
        q4["name_check"] = {"proposed":input_name,"matched_source":found_in,
                            "cleared":input_name is not None and found_in is None}''')
s=s.replace('    cases, meta, _ = frozen_inputs(v112_control,work)',
'''    cases, meta, _ = frozen_holdout(v112_control,work)
    types = load_types(work.parent,IDS)
    for q in IDS:
        meta[q]["answer_type"]=types[q]''')
s=s.replace('    servers = endpoints(work)','    servers = endpoints(work)\n    cache_before = prefix_snapshot(servers)')
s=s.replace('    atomic(work/"RUN_RECEIPT.json",dump(metrics)+"\\n")',
'''    metrics["prefix_cache"] = prefix_delta(cache_before,prefix_snapshot(servers))
    atomic(work/"RUN_RECEIPT.json",dump(metrics)+"\\n")''')
assert 'found_in = ground_answer' in s and 'select_for_targets(returns' in s and 'metadata["answer_type"]' in s
Path("v121_runner.py").write_text(s,encoding="utf-8",newline="\n")
