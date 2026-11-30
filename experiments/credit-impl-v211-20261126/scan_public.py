"""Scan only changed public files against private inputs; emit counts/paths only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--task', type=Path, required=True)
    p.add_argument('--base', default='HEAD')
    args = p.parse_args()
    changed = subprocess.check_output(['git', 'diff', '--name-only', args.base], cwd=args.repo, text=True).splitlines()
    changed += subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], cwd=args.repo, text=True).splitlines()
    texts, hashes = {}, {}
    for relative in sorted(set(changed)):
        path = args.repo / relative
        if path.is_file():
            raw = path.read_bytes()
            hashes[relative] = hashlib.sha256(raw).hexdigest()
            texts[relative] = raw.decode('utf-8')
    findings = []
    patterns = {
        'local_absolute_path': r'(?i)(?:C:[/\\]|/persist_data/|/file_storage01/|/home/weiyu/)',
        'github_token': r'\b(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}',
        'private_key': r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',
        'bearer_literal': r'(?i)Bearer\s+[A-Za-z0-9_\-.]{24,}',
        'credential_literal': r'(?i)(?:api_key|access_token|password)\s*[:=]\s*[\x22\x27][A-Za-z0-9_\-.]{24,}',
    }
    for name, text in texts.items():
        for kind, pattern in patterns.items():
            if re.search(pattern, text):
                findings.append({'file': name, 'kind': kind})
    normalize = lambda s: ' '.join(s.split())
    public = {name: normalize(text) for name, text in texts.items()}
    examined = 0
    public_windows = {}
    for name, content in public.items():
        for offset in range(len(content) - 79):
            fragment = content[offset:offset+80]
            if fragment.count(' ') >= 6:
                public_windows.setdefault(fragment, set()).add(name)
    seen_texts = set()
    # Windows are sufficient to detect copied prose while avoiding generic JSON keys.
    for path in sorted((args.task.parent / 'credit-impl-v21-20261125' / 'private_inputs' / 'originals').glob('*.json')):
        data = json.loads(path.read_text(encoding='utf-8'))
        for text in strings(data):
            plain = normalize(text)
            if len(plain) < 80 or plain in seen_texts or len(re.findall(r'\w+', plain)) < 12:
                continue
            seen_texts.add(plain)
            examined += 1
            for offset in range(0, len(plain) - 79, 40):
                fragment = plain[offset:offset+80]
                if fragment.count(' ') < 6:
                    continue
                for name in public_windows.get(fragment, ()):
                    findings.append({'file': name, 'kind': 'private_prose_window', 'source_id': path.stem,
                                     'fragment_sha256': hashlib.sha256(fragment.encode()).hexdigest()})
    result = {'files_scanned': len(texts), 'source_trajectories': 44, 'private_strings_examined': examined,
              'findings': findings, 'passed': not findings, 'file_sha256': hashes,
              'limitations': 'Exact prose windows plus credential/path patterns; manual review also required.'}
    destination = args.task / 'results' / 'public_scan.json'
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'file_sha256'}, ensure_ascii=False))
    if findings:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
