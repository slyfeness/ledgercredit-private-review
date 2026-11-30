from pathlib import Path
import ast

ROOT = Path(r'C:/Users/24413/Documents/Codex/2026-10-13/1-q02-stage-q02-155-s43/work/redundancy-mechanism-analysis-phase1-ledger-sparse')
C = ROOT / 'ledger-grpo/src/ledger_grpo/credit'
REF = Path(__file__).parent / 'reference/credit_v211.py'
ref = REF.read_text(encoding='utf-8')
def function(name):
    node = next(n for n in ast.parse(ref).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return '\n'.join(ref.splitlines()[node.lineno-1:node.end_lineno])
def edit(name, pairs):
    path = C / name
    text = path.read_text(encoding='utf-8')
    for old, new in pairs:
        assert text.count(old) == 1, (name, old[:100], text.count(old))
        text = text.replace(old, new)
    path.write_text(text, encoding='utf-8', newline='\n')

p = C / 'utility.py'
s = p.read_text(encoding='utf-8')
s = s[:s.index('def trajectory_reward(')] + function('trajectory_reward') + '\n\n\n' + s[s.index('def token_shares('):]
p.write_text(s, encoding='utf-8', newline='\n')
edit('utility.py', [
    ('*, tool_call_count=None):', '*, tool_call_count=None, exec_counts=None):'),
    ('outcome, waste_cost, params)\n', 'outcome, waste_cost, params, exec_counts)\n'),
    ('outcome, 0.0, params)\n', 'outcome, 0.0, params, exec_counts)\n'),
])
edit('schema.py', [
    ("        unmatched = tool_units if len(self.records) != len(tool_units) or len(self.derived) != len(self.records) else []\n", "        exec_counts = {u.unit_id: max(1, len(u.tool_names)) for u in self.units if u.unit_id in tool_units}\n"),
    ('list(unmatched) + unfinished + list(explicit)', 'unfinished + list(explicit)'),
    ("conds=self.conds or ['A']", 'conds=self.conds'),
    ('confident=self.confident, tool_call_count=len(tool_units), unfinished_units=unfinished)', 'confident=self.confident, tool_units=len(tool_units), exec_counts=exec_counts,\n                    tool_call_count=sum(exec_counts.values()), unfinished_units=unfinished)'),
])
edit('allocate.py', [
    ('''    if not recv or not give:
        log["mode"] = "no_receiver" if not recv else "nothing_to_move"
        return A, log
    B =''', '''    if not give:
        log["mode"] = "nothing_to_move"
        return A, log
    if not recv:
        log["no_receiver"] = True
    B ='''),
    ('''    if not recv or not give:
        log["mode"] = "no_receiver" if not recv else "nothing_to_move"
        return A, log
    for u in give:''', '''    if not give:
        log["mode"] = "nothing_to_move"
        return A, log
    if not recv:
        log["no_receiver"] = True
    for u in give:'''),
    ('    ks = {}\n', '    ks, samples = {}, {}\n'),
    ('    return shuffled_role, shuffled_e, dict(shuffle_ks=ks, shuffle_seed=seed,', '''        samples[r + "_length"] = ([tokens.get(u, 0) for u in before], [tokens.get(u, 0) for u in after])
        samples[r + "_position"] = ([position[u] for u in before], [position[u] for u in after])
    return shuffled_role, shuffled_e, dict(shuffle_ks=ks, shuffle_samples=samples, shuffle_seed=seed,'''),
])
edit('group.py', [
    ('\n\ndef credit_for_group(', '\n\n' + function('ledger_complete') + '\n\n\n' + function('outcome_only_group') + '\n\n\ndef credit_for_group('),
    ('    if confident is not None and len(confident) != len(trajs):', '    if params.requires_ledger and not all(ledger_complete(tr) for tr in trajs):\n        return outcome_only_group(trajs, params)\n    if confident is not None and len(confident) != len(trajs):'),
    ('tool_call_count=tr.get("tool_call_count", sum(u != "F" for u in units)))', 'tool_call_count=tr.get("tool_call_count", sum(u != "F" for u in units)),\n                                 exec_counts=tr.get("exec_counts"))'),
])
edit('training.py', [
    ('    from .group import credit_for_group\n', '    from .group import credit_for_group, ledger_complete\n'),
    ('''        for tr in group:
            if tr.records and len(tr.records) == len(tr.derived):''', '''        fallback = selected and cfg.requires_ledger and not all(ledger_complete(tr.to_credit_dict()) for tr in group)
        for tr in group:
            if not fallback and tr.records and len(tr.records) == len(tr.derived):'''),
    ('''        full = credit_for_group(rows, cfg, confident=[tr.confident for tr in group], training_step=training_step,
                                length_cutpoints=length_cutpoints) if selected else deepcopy(baseline)
        chosen = select_masked_nll_units(group, full, cfg) if selected else [set() for _ in group]
        if selected and cfg.process_sup == 'zero_sum' and eligible_group(group, full):''', '''        full = credit_for_group(rows, cfg, confident=[tr.confident for tr in group], training_step=training_step,
                                length_cutpoints=length_cutpoints) if selected and not fallback else deepcopy(baseline)
        if fallback:
            for credit in full:
                credit['log'].update(mode='ledger_fallback', ledger_fallback=True)
        chosen = select_masked_nll_units(group, full, cfg) if selected and not fallback else [set() for _ in group]
        if selected and not fallback and cfg.process_sup == 'zero_sum' and eligible_group(group, full):'''),
    ("    return prepared\n", "    prepared['metrics'].update(ledger_fallback_groups=prepared['credit_metrics']['groups']['ledger_fallback_count'],\n                               ledger_fallback_trajectories=prepared['credit_metrics']['credit']['ledger_fallback_trajectories'],\n                               no_receiver=prepared['credit_metrics']['credit']['no_receiver_count'])\n    return prepared\n"),
])
edit('metrics.py', [
    ('from .utility import best_candidate_progress', 'from .utility import best_candidate_progress\nfrom .allocate import _ks_distance'),
    ('    group_result["count"] = len(group_indices)', '    group_result["count"] = len(group_indices)\n    group_result["ledger_fallback_count"] = sum(any(credits[i].get("log", {}).get("ledger_fallback", False) for i in indices)\n                                                for indices in group_indices)'),
    ('    shuffle = defaultdict(list)', '    shuffle = defaultdict(list)\n    shuffle_samples = defaultdict(lambda: [[], []])'),
    ('        for source in ("P", "R"):', '        for name, (before, after) in log.get("shuffle_samples", {}).items():\n            shuffle_samples[name][0].extend(before)\n            shuffle_samples[name][1].extend(after)\n        for source in ("P", "R"):'),
    ('        infeasible_count=sum(', '        no_receiver_count=sum(bool(cr.get("log", {}).get("no_receiver")) for cr in credits),\n        ledger_fallback_trajectories=sum(bool(cr.get("log", {}).get("ledger_fallback")) for cr in credits),\n        infeasible_count=sum('),
    ('                         shuffle_ks_mean=', '                         shuffle_ks_batch={key: _ks_distance(*values) for key, values in shuffle_samples.items()},\n                         shuffle_ks_mean='),
])
edit('providers.py', [('q1_early_stop=False, cache_q2=True', 'q1_early_stop=True, cache_q2=True')])
p = ROOT / 'ledger-grpo/CREDIT_V21.md'
s = p.read_text(encoding='utf-8').replace('# Credit v2.1 integration', '# Credit v2.1.1 integration')
s = s.replace('If ledger/model-call counts differ, all ambiguous tool units are protected as K\nand counted; they retain the trajectory advantage.', 'For ledger-required presets, an incomplete ledger in any selected trajectory\nmakes the whole group fall back to preset A, without process supervision or\nzero-sum signals. Completeness requires one record and one derived row per\ntool-bearing unit; zero-tool trajectories are complete. Missing ledgers also\nfall back, including null providers.')
s += '''\n## v2.1.1 patch\n\n`H` is the budget in executed tool calls. A model-call unit occupies the number\nof its deduplicated, actually executed tool events; calls not dispatched because\nof the budget do not count. `exec_counts` advances progress-area time, and its\nsum drives A_eff. Without explicit counts, reference records each occupy one\nslot for v2.1 compatibility. Unit/token ownership is unchanged.\n\nWhen give-up units exist but no receiver exists, allocation has zero capacity:\ndefault `drop` clears them and records the dropped mass and `no_receiver`.\n`abstain` and `partial` preserve the base advantage; `clear_only` clears them.\nNo give-up units still means nothing to move.\n\nD reports `shuffle_ks_batch` from pooled C/R samples over the entire batch;\nper-trajectory KS maximum remains a separate diagnostic. Metrics include\nledger-fallback groups/trajectories and no-receiver counts. Live ledgers enable\nQ1 early stopping by default; replay tests explicitly control that switch.\n'''
p.write_text(s, encoding='utf-8', newline='\n')

# Update assertions whose old expectations are explicitly replaced by this patch.
p=ROOT/'ledger-grpo/tests/test_credit_core.py'
s=p.read_text(encoding='utf-8').replace('self.assertEqual(A, {1: 1., "F": 1.})\n        self.assertEqual(log["mode"], "no_receiver")', 'self.assertEqual(A, {1: 0., "F": 1.})\n        self.assertTrue(log["no_receiver"])\n        self.assertEqual(log["mode"], "drop")')
p.write_text(s,encoding='utf-8',newline='\n')
p=ROOT/'ledger-grpo/tests/test_credit_tokens.py'
s=p.read_text(encoding='utf-8').replace('test_mismatch_marks_all_ambiguous_calls_and_group_enforces_question', 'test_incomplete_ledger_is_distinct_from_explicit_mismatch').replace("self.assertEqual(tr.to_credit_dict()['unmatched_units'], [1, 2])", "from ledger_grpo.credit.group import ledger_complete\n        self.assertFalse(ledger_complete(tr.to_credit_dict()))\n        self.assertEqual(tr.to_credit_dict()['unmatched_units'], [])")
p.write_text(s,encoding='utf-8',newline='\n')
print('patched')
