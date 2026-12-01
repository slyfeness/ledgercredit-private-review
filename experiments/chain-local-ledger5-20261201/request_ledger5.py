"""Submit and record the sealed mechanism requests."""
from collections import deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, time
from urllib.error import HTTPError
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/'plan'))
import narr3
import service_backend as b
from service_backend import digest, parse, read, summarize_response, write

ROOT = Path(__file__).resolve().parent
MODEL = 'Qwen3.8-27B'



def utc(stamp):
    return datetime.fromtimestamp(stamp, timezone.utc).isoformat()


@dataclass(frozen=True)
class Job:
    kind: str
    group: str
    pass_name: str
    alias: str
    messages: list
    prompt_tokens: int | None = None
    needs_sha256: str = ""

    @property
    def id(self):
        return f'{self.group}/{self.pass_name}/{self.kind}/{self.alias}'

    def payload(self, tokens):
        assert 0 < tokens < 98304 - 512
        salt = f'l5-20261201-{self.group}-{self.pass_name}-{self.kind}-{self.alias}'
        return dict(model=MODEL, messages=self.messages, max_tokens=min(49152, 98304 - tokens - 512),
                    temperature=0.6, top_p=0.95, chat_template_kwargs={'enable_thinking': self.group == 'on'},
                    cache_salt=salt)


def tokenize(relay, replica, messages, thinking):
    return relay.request(b.ENDPOINTS[replica] + '/tokenize', dict(model=MODEL, messages=messages,
        add_generation_prompt=True, chat_template_kwargs={'enable_thinking': thinking}), timeout=180)['count']


def generate(relay, replica, job, root=ROOT):
    endpoint = b.ENDPOINTS[replica]
    destination = root / 'L5' / job.group / job.pass_name / job.kind.upper() / (job.alias + '.json')
    assert not destination.exists(), job.id
    sent = time()
    tokens, payload = job.prompt_tokens, None
    attempts = []
    blank_retry_used = False
    for attempt in range(1, 5):
        began = time()
        row = dict(parsed=None, content=None, reasoning_content=None, repaired=False, usage={}, finish_reason=None,
                   generation_sent_at=None)
        reasons = []
        transport = False
        try:
            if payload is None:
                if tokens is None:
                    tokens = tokenize(relay, replica, job.messages, job.group == 'on')
                payload = job.payload(tokens)
            row['generation_sent_at'] = time()
            response = relay.request(endpoint + '/v1/chat/completions', payload, timeout=3600)
            row.update(summarize_response(response))
            row.update(parse(row['content']))
            if row['finish_reason'] != 'stop':
                reasons.append('finish_reason:' + str(row['finish_reason']))
            if row['parsed'] is None:
                reasons.append('json:' + row.get('error', 'no_object'))
        except HTTPError as exc:
            reasons.append('http:' + str(exc.code))
        except (OSError, TimeoutError) as exc:
            transport = True
            reasons.append('transport:' + type(exc).__name__)
        valid = not reasons
        if job.group == 'on' and valid and not (row['reasoning_content'] or '').strip() and not blank_retry_used and attempt < 4:
            blank_retry_used = True
            reasons.append('empty_reasoning')
        end = time()
        row.update(attempt=attempt, sent_at=began, completed_at=end, elapsed=end-began,
                   reasoning_chars=len(row['reasoning_content'] or ''), reasons=reasons)
        attempts.append(row)
        checkpoint=root/'ATTEMPTS'/job.id/f'{attempt}.json'
        checkpoint.parent.mkdir(parents=True,exist_ok=True)
        write(checkpoint,row)
        if not reasons or attempt == 4:
            break
        print(f'{job.id} attempt {attempt} retry reasons: {reasons}', flush=True)
    encoded = json.dumps(job.messages, ensure_ascii=False, separators=(',', ':')).encode()
    result = dict(row, parsed=row['parsed'] if valid else None, valid=valid, stage=job.kind, replica=replica,
        pass_id=job.pass_name, group=job.group, enable_thinking=job.group == 'on', trajectory=job.alias, call_id=job.id, needs_sha256=job.needs_sha256,
        sent_at=sent, completed_at=end, sent_utc=utc(sent), completed_utc=utc(end), elapsed=end-sent,
        input_chars=sum(len(m['content']) for m in job.messages), input_tokens=tokens,
        max_tokens=payload['max_tokens'] if payload else None, messages_sha256=hashlib.sha256(encoded).hexdigest(),
        retries=len(attempts)-1, retry_reasons=[a['reasons'] for a in attempts[:-1]], attempts=attempts)
    destination.parent.mkdir(parents=True, exist_ok=True)
    write(destination, result)
    return result


class Telemetry(b.Sampler):
    def __init__(self, relay):
        super().__init__(relay)
        self.snapshots = []

    def observe(self, snapshot):
        super().observe(snapshot)
        self.snapshots.append(dict(at=time(), replicas=snapshot))
        write(ROOT/'LIVE_METRICS.json', self.snapshots[-1])


def reasoning_counts(relay, completed):
    """Retokenize reasoning text locally only when the service omitted the true split."""
    def count(row, attempt):
        n = attempt.get('reasoning_tokens')
        source = 'provider'
        if n is None and attempt['finish_reason'] is not None:
            source = 'retokenized_text'
            reasoning = attempt['reasoning_content'] or ''
            try:
                n = relay.request(b.ENDPOINTS[row['replica']] + '/tokenize', dict(model=MODEL,
                    prompt=reasoning, add_special_tokens=False), timeout=60)['count'] if reasoning else 0
            except (OSError, TimeoutError):
                source = 'unavailable'
        return dict(call_id=row['call_id'], attempt=attempt['attempt'], tokens=n,
                    source=source if n is not None else 'unavailable')
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(count, row, attempt) for row in completed for attempt in row['attempts']]
        return [future.result() for future in futures]

