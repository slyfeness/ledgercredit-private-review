from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import sys

sys.path.insert(0, 'code')
from chain_extractor import request_body
from chain_extractor_v2 import read_prompts, verified_facts

SOURCE = Path('C:/Users/24413/.codex/chain-extract-v1-20261123/inputs')
ROOT = Path('results')


def read_jsonl(path):
    return [json.loads(x) for x in path.read_bytes().splitlines() if x]


def main():
    expected = json.loads(Path('RESULT_HASHES.json').read_bytes())
    actual = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
              for p in ROOT.rglob('*') if p.is_file()}
    assert len(actual) == 18 and actual == expected
    receipt = Counter()
    config = json.loads(Path('code/config_v2.json').read_bytes())
    assert config['reasoning_effort'] == 'high'
    prompts = read_prompts(Path('code'))
    conditions = read_jsonl(ROOT / 'CONDITIONS.jsonl')
    assert [c['query_id'] for c in conditions] == ['170','528','301','853','55','429','1055','183']

    phase_counts = {}

    def validate(r, phase, payload):
        assert r['request'] == request_body(prompts[phase], payload, config)
        receipt['judge_requests'] += 1
        receipt['reasoning_saved'] += r['reasoning_full'] is not None
        receipt['parse_failures'] += r['error'] == 'json_parse_failed'
        receipt['other_failures'] += r['error'] not in (None, 'json_parse_failed')
        receipt['output_tokens'] += r['output_tokens'] or 0
        receipt['finish_other_than_stop'] += r['finish_reason'] != 'stop'

    for result in conditions:
        q = result['query_id']
        question = json.loads((SOURCE / q / 'PREPARED.json').read_bytes())['question']
        payload = {'question': question}
        assert len(result['attempts']) in (1, 2)
        for attempt in result['attempts']:
            validate(attempt['receipt'], 'C', payload)
            receipt['condition_requests'] += 1
            payload = dict(question=question, previous_validation_errors=attempt['validation']['reasons'])
        receipt['condition_retries'] += result['retried']
        receipt['condition_fallbacks'] += result['sentence_fallback']
        if not result['sentence_fallback']:
            assert result['validation']['valid']
        if q not in ('170', '528'):
            continue

        data = json.loads((SOURCE / q / 'PREPARED.json').read_bytes())
        ids = [row['id'] for row in result['conditions']]
        common = {'question': question, 'conditions': result['conditions']}
        rings = data['rings']
        for run in ('R1', 'R2'):
            folder = ROOT / (q + '__rep1') / run
            states = read_jsonl(folder / 'STATE.jsonl')
            checks = read_jsonl(folder / 'VERIFY.jsonl')
            chain = (folder / 'CHAIN.md').read_text(encoding='utf-8')
            assert len(states) == len(rings)
            assert [s['type'] for s in states] == ['start', *['call'] * (len(rings)-2), 'final']
            assert chain.count('## \u7b2c ') == len(rings)-2
            calls = {(key[0], key[1]): list(rows) for key, rows in
                     groupby(read_jsonl(folder / 'RAW.jsonl'), lambda r: (r['phase'], r['stage']))}
            required = [('S', 0), *((phase, ring['stage']) for ring in rings[1:-1]
                                     for phase in ('A', 'B')), ('F', len(rings)-1)]
            assert list(calls) == required
            for state in states:
                s = state['state']
                names = [c['name'] for c in s['candidates']]
                assert len(set(names)) == len(names)
                assert sum(c['status'] == '\u5f53\u524d' for c in s['candidates']) <= 1
                assert set(s['confirmed']).isdisjoint(s['open'])
                assert set(s['confirmed']) | set(s['open']) == set(ids)
                receipt['state_carried'] += state['state_carried_due_to_failure']
            for lhs, rhs in zip(states, states[1:]):
                assert set(c['name'] for c in lhs['state']['candidates']) <= set(
                    c['name'] for c in rhs['state']['candidates'])

            def stage(phase, idx, payload):
                group = calls[phase, idx]
                assert len(group) in range(1, 5)
                assert [r['attempt'] for r in group] == list(range(1, len(group)+1))
                assert all(r['error'] == 'json_parse_failed' for r in group[:-1])
                for r in group:
                    validate(r, phase, payload)
                receipt['chain_retries'] += len(group)-1
                return group[-1]

            initial = {'candidates': [], 'confirmed': [], 'open': ids}
            stage('S', 0, {**common, 'state': initial, 'thinking_before_first_call': rings[0]['thinking']})
            facts = []
            for i, ring in enumerate(rings[1:-1], 1):
                idx = ring['stage']
                assert idx == i
                before = states[i-1]['state']
                a = stage('A', idx, {**common, 'state': before, 'thinking_before': ring['thinking_before'],
                                     'calls': ring['calls']})
                new, _ = verified_facts(a['parsed'], ring)
                stage('B', idx, {**common, 'state': before, 'prior_verified_facts': facts,
                                 'new_verified_facts': new, 'thinking_after': ring['thinking_after']})
                facts.extend({'stage': idx, **x} for x in new)
            stage('F', len(rings)-1, {**common, 'state': states[-2]['state'], 'verified_facts': facts,
                                      **{k: v for k, v in rings[-1].items() if k != 'type'}})
            receipt.update('quote_' + x['status'] for x in checks)
            phase_counts[f'{q}/{run}'] = {
                'stages': len(rings)-2, 'requests': sum(map(len, calls.values())),
                'quotes': dict(Counter(x['status'] for x in checks)),
            }
    print(json.dumps({'verified_files': len(actual), 'metrics': dict(receipt),
                      'per_chain': phase_counts}, indent=2))


if __name__ == '__main__':
    main()
