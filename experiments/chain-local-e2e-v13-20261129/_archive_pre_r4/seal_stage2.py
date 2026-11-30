"""Check the private human seal and freeze exact inference files before requests."""
from datetime import datetime
from pathlib import Path
import csv
import shutil

from verify_stage1 import main as verify_stage1
from prepare_v12 import digest, read, write

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
ORIGINAL = BASE / 'chain-local-e2e-v12-20traj-20261129'
PLAN = BASE / 'chain-e2e-v13-plan-20261129'
TRUTH = BASE / 'chain-e2e-v13-truth-fresh10-20261129'
SEALED = {
    'TRUTH_FRESH10.internal.json': '7b00e28b4ef996727d1fe46f76a61c7f62ce244b32597ab319e8720e92e0b439',
    'TRUTH_FRESH10_NOTES.tsv': '4b81fa8bd28af6ec9db5a4bc251020f07349451eed290171eb3ccb507960d277',
    'KEY_TURNS_FRESH10.md': '20e043fb5252e07df447d8e6e26bc17f4661159690befb37aaad44543d874106',
}
INPUT_SEAL = '8def35c226e5ecc3d9c2e995bb1b6386f94640386ad17eeca7806d434554e8ac'


def main():
    seal = read(TRUTH / 'SEAL.json')
    assert datetime.fromisoformat(seal['sealed_utc']).isoformat() == '2026-11-29T17:02:41+00:00'
    assert seal['files'] == SEALED
    assert all(digest(TRUTH / name) == expected for name, expected in SEALED.items())
    assert digest(ROOT / 'FRESH10_INPUTS' / 'SHA256SUMS') == seal['inputs_sha256sums_sha256'] == INPUT_SEAL
    verify_stage1()
    fresh = {a: r['steps'] for a, r in read(ROOT / 'FRESH10_MANIFEST.json')['roster'].items()}
    orig = {a: r['steps'] for a, r in read(ORIGINAL / 'CASE_INDEX.json').items()}
    assert (len(fresh), sum(fresh.values()), len(orig), sum(orig.values())) == (10, 113, 20, 222)
    with (TRUTH / 'TRUTH_FRESH10_NOTES.tsv').open(encoding='utf-8-sig', newline='') as handle:
        notes = list(csv.DictReader(handle, delimiter='\t'))
    assert len(notes) == 113 and sum(x['uncertain'] == '1' for x in notes) == 8
    sources = {'PROMPT_V12.json': ORIGINAL, 'PROMPT_V13.json': PLAN,
               'prepare_v12.py': ORIGINAL, 'run_v12.py': ORIGINAL}
    for name, origin in sources.items():
        target = ROOT / name
        if not target.exists():
            shutil.copyfile(origin / name, target)
        assert digest(target) == digest(origin / name)
    old_hashes = dict(line.split('  ', 1)[::-1] for line in
                      (ORIGINAL / 'INFERENCE_SHA256SUMS').read_text(encoding='ascii').splitlines())
    assert digest(ROOT / 'PROMPT_V12.json') == old_hashes['PROMPT_V12.json']
    actual_original = {a: digest(ORIGINAL / 'INPUTS_20' / f'{a}.md') for a in orig}
    assert all(old_hashes[f'INPUTS_20/{a}.md'] == h for a, h in actual_original.items())
    write(ROOT / 'STAGE2_INDEX.json', dict(fresh=fresh, orig=orig, orig_sha256=actual_original))
    frozen = sorted([*sources, 'run_v13.py', 'preflight_v13.py', 'serve_v13.sh', 'STAGE2_INDEX.json',
                     'FRESH10_INPUTS/SHA256SUMS'])
    (ROOT / 'STAGE2_INFERENCE_SHA256SUMS').write_text(''.join(f'{digest(ROOT / name)}  {name}\n'
        for name in frozen), encoding='ascii', newline='\n')
    write(ROOT / 'STAGE2_SEAL_VERIFIED.json', dict(seal_file_sha256=digest(TRUTH / 'SEAL.json'),
          sealed_utc=seal['sealed_utc'], input_manifest_sha256=INPUT_SEAL, truth_sha256=SEALED,
          prompt_sha256={name: digest(ROOT / name) for name in sources if name.startswith('PROMPT')},
          uncertain=8, matrix={'qwen27b': 80, 'deepseek': 20}))
    print('Truth seal, input manifests, copied prompts and all 30 trajectory lengths verified.')


if __name__ == '__main__':
    main()
