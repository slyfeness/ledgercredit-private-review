"""Stage a known-good Harmony vocab without accessing an external endpoint."""
import hashlib
import json
import os
from pathlib import Path
import sys

BASE = Path('/file_storage01/home/weiyu/lanyi')
CACHE_KEY = 'fb374d419588a4632f3f557e76b4b70aebbca790'
EXPECTED = '446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d'


def main(work):
    vocab = work/'oss_vocab'
    vocab.mkdir(exist_ok=True)
    prior = BASE/'m2v61-204095-t/tiktoken-rs-cache'/CACHE_KEY
    current = BASE/'m2v61-204800-t/tiktoken-rs-cache'/CACHE_KEY
    raw = prior.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED
    target = vocab/'o200k_base.tiktoken'
    temporary = target.with_suffix('.part')
    temporary.write_bytes(raw)
    temporary.replace(target)
    os.environ['TIKTOKEN_ENCODINGS_BASE'] = str(vocab)
    os.environ['TIKTOKEN_RS_CACHE_DIR'] = str(vocab/'unused-remote-cache')
    from openai_harmony import HarmonyEncodingName, load_harmony_encoding
    ready = load_harmony_encoding(HarmonyEncodingName.HARMONY_GPT_OSS)
    assert ready.encode('OK')
    result = dict(source_job='204095', old_runtime_sha256=hashlib.sha256(current.read_bytes()).hexdigest(),
                  verified_sha256=EXPECTED, bytes=len(raw), offline_harmony_load=True)
    (work/'OSS_VOCAB_PREFLIGHT.json').write_text(json.dumps(result)+'\n')
    print('Verified local Harmony vocabulary loaded successfully.',flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
