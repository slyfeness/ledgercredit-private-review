"""Render the completed portion after the user stopped the last retry."""
from datetime import datetime, timezone
from pathlib import Path
import re

from run_narr3 import ROOT, render, verify
from request_narr3 import utc
from service_backend import read, write

STAMP = re.compile(r'INFO (\d\d-\d\d \d\d:\d\d:\d\d)')
KV = re.compile(r'GPU KV cache usage: ([\d.]+)%')
MTP = re.compile(r'Accepted: (\d+) tokens, Drafted: (\d+) tokens')


def telemetry(rows):
    start = min(r['sent_at'] for r in rows)
    end = max(r['completed_at'] for r in rows)
    year = datetime.fromtimestamp(start, timezone.utc).year
    intervals = [(r['stage'],r['replica'],a['generation_sent_at'],a['completed_at']) for r in rows
                 for a in r['attempts'] if a['generation_sent_at'] is not None]
    buckets = {key:dict(drafts=0,accepted=0,peak=[None,None]) for key in ('needs','narr','both')}
    peak = [None,None]
    for replica in range(2):
        previous = start
        sample_window = None
        for line in (ROOT/f'runtime_replica_{replica}.log').read_text(encoding='utf-8').splitlines():
            # Logs are in UTC. Per-interval metrics are emitted just after the engine row.
            stamp = STAMP.search(line)
            if not stamp:
                continue
            at = datetime.strptime(f'{year}-{stamp.group(1)}','%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc).timestamp()
            if not start <= at <= end + 11:
                continue
            if match := KV.search(line):
                window_start, previous = previous, at
                stages = {kind for kind,i,s,e in intervals if i==replica and s < at and e > window_start}
                value = float(match.group(1))/100
                peak[replica] = max(peak[replica] or 0, value)
                sample_window = buckets['both' if len(stages)>1 else next(iter(stages))] if stages else None
                if sample_window is not None:
                    sample_window['peak'][replica] = max(sample_window['peak'][replica] or 0, value)
            if (match := MTP.search(line)) and sample_window is not None:
                accepted,drafted = map(int, match.groups())
                sample_window['accepted'] += accepted
                sample_window['drafts'] += drafted
                sample_window = None
    accepted = sum(b['accepted'] for b in buckets.values())
    drafted = sum(b['drafts'] for b in buckets.values())
    return dict(source='server_log_10s', stage_buckets=buckets, summary=dict(
        sampling_seconds=10,mtp_draft_tokens=drafted,mtp_accepted_tokens=accepted,
        mtp_acceptance_rate=accepted/drafted if drafted else None,peak_kv_fraction=peak))


def main():
    cases = verify()
    interruption = read(ROOT/'USER_INTERRUPTION.json')
    rows = [read(path) for path in sorted((ROOT/'RAW').rglob('*.json'))]
    assert len(rows) == interruption['raw_receipts_saved'] == 30
    assert read(ROOT/'GATE_NARR3.json')['passed']
    assert sum(not row.get('needs_valid',row['valid']) for row in rows) == 1
    render_code = render(cases, ROOT, ROOT/'RENDER.log')
    assert render_code == 0
    start = min(r['sent_at'] for r in rows)
    end = max(r['completed_at'] for r in rows)
    write(ROOT/'SERVER_METRICS.json', telemetry(rows))
    write(ROOT/'RUN_DONE.json', dict(started_utc=utc(start),finished_utc=utc(end),elapsed_seconds=end-start,
        gate_passed=True,formal_calls=len(rows),render_exit=render_code,interrupted=interruption))
    print('Rendered the 19 completed chains using the frozen checker; saved the cancellation receipt.')


if __name__=='__main__':
    main()
