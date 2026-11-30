from pathlib import Path
p=Path(r"C:/Users/24413/.codex/chain-v114-v121-holdout-20261125/v121_runner.py")
s=p.read_text(encoding="utf-8").replace("prompt_v121_","prompt_v122_")
s=s.replace("frozen v12.1 Q1–Q5 protocol","frozen v12.2 Q1–Q5 protocol")
s=s.replace("25dd56f554889a54dc8b3288fd20ec0369994965a2ff878b1b59f82dfd477d88",
            "e980d4a8ea2170c3b24b82a2e0d518769764907bfcd2d73a19514457a206194a")
s=s.replace('from v113_runner import frozen_inputs as frozen_holdout, IDS','from v122_inputs import load_cases')
s=s.replace('from holdout_types import load_types\n','')
s=s.replace('from v121_filters import select_for_targets, ground_answer',
            'from v121_filters import ground_answer\nfrom v122_rules import select_all_new, checked_q3')
start=s.index("def checked_q3(")
s = s[:start]+s[s.index("def calls_of(",start):]
s=s.replace('        target_names = [r["object"] for r in targets]\n        selected, selection = select_for_targets(returns[t]["新文档"], target_names, chain_names(chain)+list(known), conditions)',
            '        selected, selection = select_all_new(returns[t]["新文档"])')
s=s.replace('        row["未判"] =', '        row["q3_stray_keys"] = q3["q3_stray_keys"]\n        row["未判"] =')
s=s.replace('def main(control, work, v112_control):','def main(control, work):')
start=s.index('    cases, meta, _ = frozen_holdout')
s=s[:start]+'    cases, meta = load_cases(work)\n'+s[s.index("    servers = endpoints(work)",start):]
assert "select_all_new(returns" in s and 'row["q3_stray_keys"]' in s and "frozen_holdout" not in s
Path("v122_runner.py").write_text(s,encoding="utf-8",newline="\n")
