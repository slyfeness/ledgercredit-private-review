"""Submit and record the sealed narr v4 requests."""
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

import service_backend_narr48 as b
from service_backend_narr48 import digest, parse, read, summarize_response, write

ROOT = Path(__file__).resolve().parent
MODEL = 'Qwen3.8-27B'



def utc(stamp):
    return datetime.fromtimestamp(stamp, timezone.utc).isoformat()


@dataclass(frozen=True)
class Job:
    spec: dict
    prompt_tokens: int

    @property
    def id(self):
        return '/'.join((self.spec['config'],self.spec['pass'],self.spec['job_id']))

    @property
    def messages(self):
        return self.spec['messages']

    def payload(self, tokens):
        assert 0 < tokens < 98304
        return dict(model=MODEL, messages=self.messages, max_tokens=98304-tokens,
                    temperature=0.6, top_p=0.95, chat_template_kwargs={'enable_thinking': True},
                    cache_salt=self.spec['salt'])


def tokenize(relay, replica, messages):
    return relay.request(b.ENDPOINTS[replica] + '/tokenize', dict(model=MODEL, messages=messages,
        add_generation_prompt=True, chat_template_kwargs={'enable_thinking': True}), timeout=180)['count']


def generate(relay, replica, job, root=ROOT):
    endpoint = b.ENDPOINTS[replica]
    destination = root / 'RAW48' / (job.id + '.json')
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
                    tokens = tokenize(relay, replica, job.messages)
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
        if valid and not (row['reasoning_content'] or '').strip() and not blank_retry_used and attempt < 4:
            blank_retry_used = True
            reasons.append('empty_reasoning')
        end = time()
        row.update(attempt=attempt, sent_at=began, completed_at=end, elapsed=end-began,
                   reasoning_chars=len(row['reasoning_content'] or ''), reasons=reasons)
        attempts.append(row)
        if not reasons or transport or attempt == 4:
            break
        print(f'{job.id} attempt {attempt} retry reasons: {reasons}', flush=True)
    encoded = json.dumps(job.messages, ensure_ascii=False, separators=(',', ':')).encode()
    result = dict(row, parsed=row['parsed'] if valid else None, valid=valid, stage='window', replica=replica,
        pass_id=job.spec['pass'], trajectory=job.spec['tid'], tid=job.spec['tid'], job_id=job.spec['job_id'],
        rows=job.spec['rows'], config=job.spec['config'], call_id=job.id,
        sent_at=sent, completed_at=end, sent_utc=utc(sent), completed_utc=utc(end), elapsed=end-sent,
        input_chars=sum(len(m['content']) for m in job.messages), input_tokens=tokens,
        max_tokens=payload['max_tokens'] if payload else None, cache_salt=payload['cache_salt'] if payload else None, messages_sha256=hashlib.sha256(encoded).hexdigest(),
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

    def summary(self):
        base = super().summary()
        for_replica = zip(*(s['replicas'] for s in self.snapshots))
        measured = [[r.get('kv_cache_usage_perc', r.get('gpu_cache_usage_perc')) for r in records]
                    for records in for_replica]
        samples = [[value for value in values if value is not None] for values in measured]
        base['mean_kv_fraction'] = [sum(values)/len(values) if values else None for values in samples]
        return base


def reasoning_counts(relay, completed):
    """Use a provider token split when available, otherwise tokenize each field."""
    def count(row, attempt):
        entry = dict(call_id=row['call_id'], attempt=attempt['attempt'])
        details = attempt['usage'].get('completion_tokens_details') or {}
        for field, detail, key in (('reasoning_content','reasoning_tokens','reasoning_tokens'),
                                    ('content','content_tokens','json_text_tokens')):
            tokens = details.get(detail)
            source = 'provider'
            if tokens is None and attempt['finish_reason'] is not None:
                text = attempt[field] or ''
                try:
                    tokens = relay.request(b.ENDPOINTS[row['replica']] + '/tokenize', dict(
                        model=MODEL, prompt=text, add_special_tokens=False), timeout=60)['count'] if text else 0
                    source = 'same_model_tokenizer'
                except (OSError, TimeoutError, HTTPError):
                    pass
            entry[key] = tokens
            entry[key+'_source'] = source if tokens is not None else 'unavailable'
        return entry

    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(count,row,a) for row in completed for a in row['attempts']]
        return [future.result() for future in futures]
