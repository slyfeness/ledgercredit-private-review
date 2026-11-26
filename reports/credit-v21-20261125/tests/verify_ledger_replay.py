"""Private 44-chain ledger/replay verification. Never opens a network connection."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
from hashlib import sha256
from time import monotonic
import argparse
import ast
import json
import sys

BASE = Path(__file__).resolve().parents[1]
CODEX = BASE.parent
CHAIN = CODEX / 'chain-v134-scale-20261125'
STATE = CHAIN / 'results_v134' / 'STATE'
REFERENCE = BASE / 'reference'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def normalized(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


def differences(left, right, path=''):
    left, right = normalized(left), normalized(right)
    if type(left) != type(right):
        return [path + ':type']
    if isinstance(left, dict):
        if set(left) != set(right):
            return [path + ':keys']
        return [diff for key in left for diff in differences(left[key], right[key], path + '/' + str(key))]
    if isinstance(left, list):
        if len(left) != len(right):
            return [path + ':length']
        return [diff for index, (a, b) in enumerate(zip(left, right)) for diff in differences(a, b, path + '/' + str(index))]
    return [] if left == right else [path]


def cases_and_metadata():
    from ledger_grpo.credit.providers import payload, literal
    sys.path.insert(0, str(REFERENCE))
    from test_credit_v2 import groups
    groups_by_id, golds = groups()
    old_root = CODEX / 'chain-v122-all14-20261125' / 'input'
    old_metadata = read(old_root / 'METADATA.json')
    answer_types = read(CHAIN / 'ANSWER_TYPES_14.json')
    q0 = read(CODEX / 'chain-v131-scale-20261125' / 'CONDITIONS_v131_new.json')
    manifest = read(BASE / 'private_inputs' / 'PREPARED_NEW.json')
    cases, metadata = [], {}
    for directory in sorted(STATE.iterdir(), key=lambda path: int(path.name.split('__')[0])):
        qid = directory.name.split('__')[0]
        rows = [json.loads(line) for line in (directory / 'a.jsonl').read_text(encoding='utf-8').splitlines()]
        question = payload(rows[0]['calls']['Q1'])['题目原文']
        conditions = literal(payload(rows[0]['calls']['Q1'])['条件清单'])
        old_path = old_root / 'prepared' / (directory.name + '.json')
        path = old_path if old_path.is_file() else BASE / 'private_inputs' / 'prepared_new' / (directory.name + '.json')
        if not old_path.is_file():
            assert sha256(path.read_bytes()).hexdigest() == manifest[qid]['prepared_sha256']
        case = read(path)
        assert case['group'] == groups_by_id[qid]
        case['conditions'] = conditions
        cases.append(case)
        if old_path.is_file():
            item = dict(old_metadata[qid], answer_type=answer_types[qid])
        else:
            item = {'question': question, 't_belief': None, 'answer_type': q0[qid]['parsed']['answer_type']}
        assert item['question'] == question
        item['gold'] = golds[qid]
        metadata[qid] = item
    return cases, metadata


def phase_counts(rows):
    from ledger_grpo.credit.pipeline import calls_of
    logical, requests = Counter(), Counter()
    for row in rows:
        for phase, call in calls_of(row):
            name = phase.split('.')[0]
            logical[name] += 1
            requests[name] += len(call['attempts'])
    return logical, requests


def run(workspace):
    sys.path.insert(0, str(Path(workspace) / 'ledger-grpo' / 'src'))
    from ledger_grpo.credit import ledger
    from ledger_grpo.credit.judge import ReplayJudgeClient, ReplayMissError
    from ledger_grpo.credit.pipeline import prepare_returns, finish_ledger, WIRE
    from ledger_grpo.credit.providers import LiveJudgeLedgerProvider, RecordedLedgerProvider, blank_skippable_q5, q5_skip_candidates
    started = monotonic()
    cases, metadata = cases_and_metadata()
    sys.path.insert(0, str(REFERENCE))
    import credit_v21 as credit_reference
    from test_credit_v2 import load
    assert len(cases) == 44
    source_hash = sha256((REFERENCE / 'ledger_v134.py').read_bytes()).hexdigest()
    public_ledger_bytes = Path(ledger.__file__).read_bytes()
    def executable_ast(raw):
        tree = ast.parse(raw.decode('utf-8-sig'))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
                node.body.pop(0)
        return ast.dump(tree, include_attributes=False)
    # Public documentation examples are sanitized; runtime statements stay exact.
    assert executable_ast((REFERENCE / 'ledger_v134.py').read_bytes()) == executable_ast(public_ledger_bytes)
    prompts = {f'Q{i}': (CHAIN / f'prompt_v134_Q{i}.txt').read_bytes().decode('utf-8') for i in range(6)}
    source_names = ['v134_main.py', 'v134_input.py', 'v134_pair.py', 'v134_rules.py'] + [f'prompt_v134_Q{i}.txt' for i in range(6)]
    result = {'ledger_source_sha256': source_hash, 'ported_ledger_sha256': sha256(public_ledger_bytes).hexdigest(), 'ledger_executable_ast_equal': True, 'sources_sha256': {name: sha256((CHAIN/name).read_bytes()).hexdigest() for name in source_names}, 'ledger_recompute': {'chains': 0, 'steps': 0, 'mismatches': [], 'extra_derived_fields': []}, 'replay': {}, 'q5_audit': {'eligible': 0, 'total': 0, 'credit_differences': [], 'mechanism_differences': []}, 'online_judge_requests': 0}
    for case in cases:
        qid, tid = case['query_id'], case['trajectory_id']
        _, returns_text = prepare_returns(case['steps'])
        for variant in ('a', 'b'):
            recorded = RecordedLedgerProvider(STATE, variant=variant).load(tid)
            full = {'query_id': qid, 'group': case['group'], 'conditions': recorded.conds, 'steps': deepcopy(recorded.records)}
            recalculated = finish_ledger(full, returns_text, metadata[qid])['steps']
            diff = differences(recalculated, recorded.derived)
            if diff:
                result['ledger_recompute']['mismatches'].append({'trajectory_id': tid, 'variant': variant, 'fields': diff})
            result['ledger_recompute']['chains'] += 1
            result['ledger_recompute']['steps'] += len(recorded.records)
            extras = set(recorded.derived[0]) - set(recalculated[0])
            result['ledger_recompute']['extra_derived_fields'].extend(sorted(extras))
        recorded = RecordedLedgerProvider(STATE).load(tid)
        changed = blank_skippable_q5(recorded.records)
        eligible = q5_skip_candidates(recorded.records)
        result['q5_audit']['eligible'] += len(eligible)
        result['q5_audit']['total'] += sum(len(record.get('excluded', [])) for record in recorded.records)
        full = {'query_id': qid, 'group': case['group'], 'conditions': recorded.conds, 'steps': changed}
        recalculated = finish_ledger(full, returns_text, metadata[qid])['steps']
        mechanism_fields = ('labels', 'position', 'tier', 'missed', 'missed_gold', 'view', 'unsupported', 'unused')
        before = [{key: row[key] for key in mechanism_fields} for row in recorded.derived]
        after = [{key: row[key] for key in mechanism_fields} for row in recalculated]
        if differences(before, after):
            result['q5_audit']['mechanism_differences'].append({'trajectory_id': tid, 'fields': differences(before, after)})
        outcome = {'Y': case['group'] == 'C', 'submitted': case['group'] in ('C', 'W')}
        tokens = load(qid)[3]
        has_final = outcome['submitted'] or tokens.get('F', 0) > 0
        for settings in ({}, {'privileged': True}):
            params = dict(credit_reference.PARAMS, **settings)
            snapshots = []
            for records, derived in ((recorded.records, recorded.derived), (changed, recalculated)):
                units, P, R, DIAG = credit_reference.extract_events(records, derived, recorded.conds, outcome, has_final, None, metadata[qid]['gold'], params)
                role, e = credit_reference.assign_roles(units, P, R, None, params)
                nu = credit_reference.token_shares(units, tokens)
                A, log = credit_reference.allocate(units, nu, 1.0 if case['group']=='C' else -1.0, role, e, params)
                waste = sum(params['lam'] for unit in units if any(tag.startswith('浪费') for _, tag in R.get(unit, [])))
                U, info = credit_reference.trajectory_reward(records, derived, recorded.conds, outcome, waste, params)
                snapshots.append(dict(P=dict(P), R=dict(R), DIAG=dict(DIAG), role=role, e=e, A=A, log=log, U=U, info=info))
            diff = differences(*snapshots)
            if diff:
                result['q5_audit']['credit_differences'].append({'trajectory_id': tid, 'settings': settings, 'fields': diff})
    for early in (False, True):
        label = 'q1_early_stop' if early else 'frozen'
        report = {'trajectories': 0, 'steps': 0, 'missing_requests': [], 'record_mismatches': [], 'derived_mismatches': [], 'logical_calls': {}, 'requests': {}, 'q2_cache_hits': 0, 'q1_early_stops': 0}
        logical_total, request_total = Counter(), Counter()
        for case in cases:
            tid, qid = case['trajectory_id'], case['query_id']
            replay = ReplayJudgeClient.from_state_files([STATE / tid / 'a.jsonl'])
            provider = LiveJudgeLedgerProvider(replay, prompts, q1_early_stop=early)
            group = [{'metadata': {'case': case, 'ledger_metadata': metadata[qid]}}]
            try:
                actual, = provider.build(group)
            except ReplayMissError:
                report['missing_requests'].extend({'trajectory_id': tid, 'request': request} for request in replay.missing_requests)
                continue
            expected = RecordedLedgerProvider(STATE).load(tid)
            for field, key in [('records','record_mismatches'), ('derived','derived_mismatches')]:
                diff = differences(getattr(expected, field), getattr(actual, field))
                if diff:
                    report[key].append({'trajectory_id': tid, 'fields': diff})
            logical, requests = phase_counts(actual.rows)
            logical_total.update(logical)
            request_total.update(requests)
            report['q2_cache_hits'] += provider.stats['q2_cache_hits']
            report['q1_early_stops'] += provider.stats['q1_early_stops']
            report['trajectories'] += 1
            report['steps'] += len(actual.records)
            assert replay.online_requests == 0
        report['logical_calls'], report['requests'] = dict(logical_total), dict(request_total)
        report['q1_logical_per_step'] = logical_total['Q1'] / report['steps'] if report['steps'] else None
        report['total_logical_per_step'] = sum(logical_total.values()) / report['steps'] if report['steps'] else None
        report['total_requests_per_step'] = sum(request_total.values()) / report['steps'] if report['steps'] else None
        result['replay'][label] = report
    result['elapsed_seconds'] = round(monotonic()-started,3)
    result['passed'] = not result['ledger_recompute']['mismatches'] and all(not report[key] for report in result['replay'].values() for key in ('missing_requests','record_mismatches','derived_mismatches')) and not result['q5_audit']['credit_differences']
    destination = BASE/'private_tests'/'results'/'ledger_replay.internal.json'
    destination.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({**{key:value for key,value in result.items() if key not in ('sources_sha256','replay')}, 'replay': {label:{key:value if not isinstance(value,list) else len(value) for key,value in report.items()} for label,report in result['replay'].items()}},ensure_ascii=False))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', required=True)
    args = parser.parse_args()
    run(args.workspace)
