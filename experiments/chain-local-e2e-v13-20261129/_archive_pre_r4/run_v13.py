"""Execute the sealed v1.3 experiment with independent receipts per trajectory."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
import os

from run_v12 import parse, request, summarize_response, verify
from prepare_v12 import read, write

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / 'chain-local-e2e-v12-20traj-20261129'
CONTEXT = 98304
MAX_OUTPUT = 32768


def groups(backend, roster):
    for version in (12, 13):
        for number in ((1, 2) if backend == 'qwen27b' else (1,)):
            yield f'fresh10_{backend}_v{version}_pass{number}', version, 'fresh', roster['fresh']
    if backend == 'qwen27b':
        for number in (1, 2):
            yield f'orig20_{backend}_v13_pass{number}', 13, 'orig', roster['orig']


def cap_tokens(prefill):
    size = min(MAX_OUTPUT, CONTEXT - prefill - 512)
    if size <= 0:
        raise ValueError('No completion headroom.')
    return size


def load_messages(root, version, cohort, alias, expected):
    prompt = read(root / f'PROMPT_V{version}.json')
    source = (root / 'FRESH10_INPUTS' if cohort == 'fresh' else PRIOR / 'INPUTS_20')
    return [{'role': 'system', 'content': prompt['system']},
            {'role': 'user', 'content': prompt['user'].format(
                expected_steps=expected, prompt_text=(source / f'{alias}.md').read_text(encoding='utf-8'))}]


def message_payload(backend, group, messages, prefill=None):
    isolation = 'ledger-e2e-20261129-v13-' + group
    if backend == 'qwen27b':
        return dict(model='Qwen3.5-27B', messages=messages, max_tokens=cap_tokens(prefill),
                    temperature=0.6, top_p=0.95, chat_template_kwargs={'enable_thinking': True},
                    cache_salt=isolation)
    return dict(model='deepseek-reasoner', messages=messages, max_tokens=MAX_OUTPUT, user_id=isolation)


def complete(root, backend, endpoint, key, group, version, cohort, alias, expected, token_counts):
    qwen = backend == 'qwen27b'
    messages = load_messages(root, version, cohort, alias, expected)
    prefill = None
    if qwen:
        prefill = request(endpoint + '/tokenize', dict(model='Qwen3.5-27B', messages=messages,
                          add_generation_prompt=True, chat_template_kwargs={'enable_thinking': True}))['count']
        if prefill != token_counts[f'{cohort}_{version}'][alias]['prompt_tokens']:
            raise ValueError(f'{alias}: server/CPU token count mismatch.')
    payload = message_payload(backend, group, messages, prefill)
    output = root / 'RAW' / group / f'{alias}.json'
    if output.exists():
        prior = read(output)
        if (prior['group'], prior['trajectory_id'], prior['expected_steps']) != (group, alias, expected):
            raise ValueError(f'{group}/{alias}: receipt mismatch.')
        return prior
    started = monotonic()
    attempts = []
    for index in range(4 if qwen else 1):
        tick = monotonic()
        item = dict(attempt=index + 1, parsed=None)
        json_failure = False
        try:
            raw = request(endpoint + ('/v1/chat/completions' if qwen else '/chat/completions'),
                          payload, key, timeout=3600 if qwen else 1800)
            item.update(summarize_response(raw))
            try:
                item['parsed'] = parse(item['content'])
            except (ValueError, TypeError) as error:
                item['error'] = 'content_' + type(error).__name__
                json_failure = True
        except HTTPError as error:
            item.update(http_status=error.code, error='HTTPError')
            error.close()
        except (OSError, ValueError, TypeError, KeyError) as error:
            item['error'] = type(error).__name__
        item['elapsed'] = round(monotonic() - tick, 3)
        if qwen and item.get('reasoning_content') is not None and item.get('reasoning_tokens') is None:
            try:
                item['reasoning_tokens'] = request(endpoint + '/tokenize', dict(
                    model=payload['model'], prompt=item['reasoning_content'], add_special_tokens=False))['count']
                item['reasoning_token_source'] = 'retokenized_text_no_special_tokens'
            except (OSError, ValueError, KeyError):
                item['reasoning_token_count_error'] = True
        attempts.append(item)
        if not json_failure or index == 3 or not qwen:
            break
        sleep(index + 1)
    result = {**attempts[-1], 'group': group, 'trajectory_id': alias, 'expected_steps': expected,
              'requested_model': payload['model'], 'request_prompt_tokens': prefill,
              'max_tokens': payload['max_tokens'], 'cache_isolation': payload.get('cache_salt', payload.get('user_id')),
              'retries': len(attempts) - 1, 'attempts': attempts,
              'completed_utc': datetime.now(timezone.utc).isoformat(), 'elapsed': round(monotonic() - started, 3)}
    write(output, result)
    return result


def verify_inputs(root, include_orig=True):
    verify(root, 'STAGE2_INFERENCE_SHA256SUMS')
    verify(root / 'FRESH10_INPUTS', 'SHA256SUMS')
    index = read(root / 'STAGE2_INDEX.json')
    if include_orig:
        from prepare_v12 import digest
        for alias, expected in index['orig'].items():
            if digest(PRIOR / 'INPUTS_20' / f'{alias}.md') != index['orig_sha256'][alias]:
                raise ValueError(f'{alias}: original input mismatch.')
    return index


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('backend', choices=('qwen27b', 'deepseek'))
    parser.add_argument('root', type=Path)
    parser.add_argument('endpoints', nargs='*')
    args = parser.parse_args()
    root, backend = args.root.resolve(), args.backend
    qwen = backend == 'qwen27b'
    roster = verify_inputs(root, include_orig=qwen)
    key = None
    if qwen:
        endpoints = args.endpoints
        assert len(endpoints) == 2 and all(urlsplit(x).hostname == '127.0.0.1' for x in endpoints)
        counts = read(root / 'QWEN_CPU_PREFLIGHT_V13.json')
    else:
        key = os.getenv('DEEPSEEK_API_KEY')
        if not key:
            raise SystemExit('DEEPSEEK_API_KEY is required.')
        endpoints, counts = ['https://api.deepseek.com'], {}
        try:
            request(endpoints[0] + '/models', key=key)
        except HTTPError as error:
            status = error.code
            error.close()
            write(root / 'DEEPSEEK_AUTH_V13.json', {'http_status': status})
            print(f'DeepSeek official model check: HTTP {status}. No study input sent.', flush=True)
            return 41 if status == 401 else 2
        write(root / 'DEEPSEEK_AUTH_V13.json', {'http_status': 200})
        print('DeepSeek official model check: HTTP 200.', flush=True)
    started = monotonic()
    all_receipts = []
    for group, version, cohort, cases in groups(backend, roster):
        (root / 'RAW' / group).mkdir(parents=True, exist_ok=True)
        print(f'{group} START {len(cases)}', flush=True)
        with ThreadPoolExecutor(max_workers=8) as pool:
            jobs = {pool.submit(complete, root, backend, endpoints[i % len(endpoints)], key,
                                group, version, cohort, alias, expected, counts): alias
                    for i, (alias, expected) in enumerate(cases.items())}
            for job in as_completed(jobs):
                result = job.result()
                all_receipts.append(result)
                print(f'{group}/{jobs[job]} parsed={result["parsed"] is not None} '
                      f'finish={result.get("finish_reason")} retry={result["retries"]} '
                      f'seconds={result["elapsed"]}', flush=True)
    if len(all_receipts) != (80 if qwen else 20):
        raise ValueError('Unexpected matrix size.')
    write(root / f'{backend.upper()}_DONE_V13.json', dict(receipts=len(all_receipts),
          valid_json=sum(x['parsed'] is not None for x in all_receipts),
          attempts=sum(len(x['attempts']) for x in all_receipts), wall_seconds=round(monotonic()-started, 3)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
