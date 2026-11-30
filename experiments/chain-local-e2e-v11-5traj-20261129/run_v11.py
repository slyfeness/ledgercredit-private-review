"""Run the frozen v1.1 inputs on either the local Qwen service or the official API."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
import getpass
import json
import os
from pathlib import Path
from time import monotonic, sleep
import urllib.error
import urllib.request

from build_v11_inputs import ALIASES, ROOT, digest, read, write
from qwen_e2e import complete, coverage, parse

API = 'https://api.deepseek.com/chat/completions'
MODELS_API = 'https://api.deepseek.com/models'
DS_MODEL = 'deepseek-reasoner'
QWEN_MODEL = 'Qwen3.5-27B'


def load_cases(root, evaluation_files=True):
    for line in (root/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        sha, name = line.split('  ', 1)
        if not evaluation_files and name in {'CLAUDE_REJUDGED_5TRAJ.tsv','INPUTS_V11_META.json'}:
            # Keep the reviewer labels and full returned texts out of inference staging.
            continue
        assert digest(root/name) == sha, name
    prompt = read(root/'PROMPT_V11.json')
    index = read(root/'INPUT_SHA256_V11.json')
    cases = {}
    for alias in ALIASES:
        source = root/'INPUTS_V11'/f'{alias}.md'
        n = index[alias]['steps']
        assert digest(source) == index[alias]['md_sha256']
        cases[alias] = n, [{'role':'system','content':prompt['system']},
                            {'role':'user','content':prompt['user'].format(expected_steps=n,
                                              prompt_text=source.read_text(encoding='utf-8'))}]
    return cases, frozenset(prompt['valid_mechanisms'])


def ds_request(key, payload=None):
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload is not None else None
    request = urllib.request.Request(API if payload is not None else MODELS_API, data=body,
                                     headers={'Authorization':'Bearer '+key,
                                     'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=1200) as response:
        return json.load(response)


def ds_preflight(key, root):
    phase = 'authentication'
    try:
        ds_request(key)
        phase = 'model_probe'
        result = ds_request(key, dict(model=DS_MODEL, messages=[{'role':'user','content':'Reply with OK.'}], max_tokens=16))
        receipt = dict(requested=DS_MODEL, returned=result.get('model'), http_status=200,
                       has_choice=bool(result.get('choices')))
    except urllib.error.HTTPError as error:
        payload = error.read()
        try:
            code = json.loads(payload).get('error', {}).get('code')
        except (TypeError, ValueError, AttributeError):
            code = None
        receipt = dict(requested=DS_MODEL, http_status=error.code, error_code=code)
    except (OSError, ValueError) as error:
        receipt = dict(requested=DS_MODEL, failure=type(error).__name__)
    receipt['phase'] = phase
    write(root/'DEEPSEEK_PREFLIGHT.json', receipt)
    print(f'DeepSeek model check: HTTP {receipt.get("http_status", "no connection")}', flush=True)
    return receipt.get('http_status') == 200 and receipt.get('has_choice')


def ds_generate(key, alias, n, messages, valid, output):
    started = monotonic()
    parsed = None
    attempts = []
    for attempt in range(1,5):
        current = dict(attempt=attempt, usage={})
        tick = monotonic()
        retry = True
        try:
            raw = ds_request(key, dict(model=DS_MODEL, messages=messages, max_tokens=32768))
            choice = raw['choices'][0]
            message = choice['message']
            current.update(usage=raw.get('usage',{}), finish_reason=choice['finish_reason'],
                           content=message.get('content') or '', returned_model=raw.get('model'),
                           reasoning_chars=len(message.get('reasoning_content') or ''))
            parsed = parse(current['content'], valid)
        except urllib.error.HTTPError as error:
            current['http_status'] = error.code
            retry = error.code == 429 or 500 <= error.code < 600
        except (AssertionError, ValueError, TypeError, AttributeError, KeyError, OSError) as error:
            current['error'] = type(error).__name__
        current['elapsed'] = round(monotonic()-tick,2)
        attempts.append(current)
        if parsed is not None or not retry or attempt == 4:
            break
        sleep(2*attempt)
    receipt = dict(traj_id=f'blind/{alias}', model=DS_MODEL, elapsed=round(monotonic()-started,2),
                   usage=current['usage'], finish_reason=current.get('finish_reason'),
                   reasoning_chars=current.get('reasoning_chars'), returned_model=current.get('returned_model'),
                   parsed=parsed, retries=len(attempts)-1, attempts=attempts, coverage=coverage(parsed,n))
    write(output/f'{alias}.json', receipt)
    return receipt


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('model', choices=('qwen27','deepseek'))
    cli.add_argument('--root', type=Path, default=ROOT)
    cli.add_argument('--endpoints', nargs='*')
    cli.add_argument('--prompt-key', action='store_true')
    args = cli.parse_args()
    root = args.root
    cases, valid = load_cases(root, evaluation_files=args.model == 'deepseek')
    key = None
    if args.model == 'deepseek':
        while True:
            if args.prompt_key and not os.getenv('DEEPSEEK_API_KEY'):
                entered = getpass.getpass('DeepSeek API key (input hidden; Enter to quit): ').strip()
                if entered:
                    os.environ['DEEPSEEK_API_KEY'] = entered
                del entered
            key = os.getenv('DEEPSEEK_API_KEY')
            if not key:
                raise SystemExit('DEEPSEEK_API_KEY is required in this process.')
            if ds_preflight(key, root):
                break
            receipt = read(root/'DEEPSEEK_PREFLIGHT.json')
            if not args.prompt_key or receipt.get('http_status') != 401:
                raise SystemExit('No study input sent. Inspect DEEPSEEK_PREFLIGHT.json.')
            del os.environ['DEEPSEEK_API_KEY']
            print('Official endpoint rejected that key. No study input sent. Paste an active platform key.', flush=True)
        output = root/'DEEPSEEK_V11'
    else:
        if not args.endpoints:
            cli.error('qwen27 requires at least one local vLLM endpoint.')
        output = root/'QWEN27B_V11'
    output.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        pending = {}
        for i,(alias,(n,messages)) in enumerate(cases.items()):
            path = output/f'{alias}.json'
            if path.exists() and read(path).get('parsed') is not None:
                print(f'{alias}: reusing validated case receipt', flush=True)
                continue
            if key:
                future = pool.submit(ds_generate,key,alias,n,messages,valid,output)
            else:
                endpoint = args.endpoints[i % len(args.endpoints)]
                future = pool.submit(complete,endpoint,QWEN_MODEL,alias,n,messages,valid,output)
            pending[future] = alias
        for future in as_completed(pending):
            row = future.result()
            cov = row['coverage']
            print(f'{pending[future]}: {cov["observed"]}/{cov["expected"]} steps, '
                  f'{row["retries"]} retries, {row["elapsed"]:.1f}s', flush=True)
    return 0 if all((output/f'{alias}.json').exists() and read(output/f'{alias}.json').get('parsed') is not None
                    for alias in ALIASES) else 2


if __name__ == '__main__':
    raise SystemExit(main())
