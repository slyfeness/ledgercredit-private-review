from collections import Counter, defaultdict
from statistics import mean, median

import report_narr47 as report


def summarize(rows, token_fields):
    attempts=[(r,a) for r in rows.values() for a in r['attempts']]
    responded=[(r,a) for r,a in attempts if a.get('finish_reason') is not None]
    def values(key, pairs):
        for r,a in pairs:
            yield token_fields.get((r['call_id'],a['attempt']),{}).get(key,a.get(key))
    def count_first(record):
        item=record['attempts'][0]
        return item.get('parsed') is not None and item.get('finish_reason')=='stop' and not item.get('reasons')
    calls=list(rows.values())
    times=[r['elapsed'] for r in calls]
    spans=defaultdict(list)
    for r in calls:
        spans[report.point(r)].append(r)
    trace_times=[max(r['completed_at'] for r in rs)-min(r['sent_at'] for r in rs) for rs in spans.values()]
    thought=list(values('reasoning_tokens',responded))
    numbers=[v for v in thought if v is not None]
    final=[(r,r['attempts'][-1]) for r in calls if r['valid']]
    return dict(calls=len(calls),attempts=len(attempts),first_valid=sum(map(count_first,calls)),
        first_valid_unrepaired=sum(count_first(r) and not r['attempts'][0]['repaired'] for r in calls),
        repaired_valid=sum(r['valid'] and r['repaired'] for r in calls),
        repaired_attempts=sum(a['repaired'] for _,a in attempts),
        final_valid=sum(r['valid'] for r in calls),retries=sum(r['retries'] for r in calls),
        retry_reasons=dict(Counter(x for r in calls for retry in r['retry_reasons'] for x in retry)),
        truncations=sum(a['finish_reason']=='length' for _,a in attempts),
        failures={r['call_id']:r['reasons'] for r in calls if not r['valid']},
        input_tokens=report.required_sum(a['usage'].get('prompt_tokens') for _,a in responded),
        all_output_tokens=report.required_sum(a['usage'].get('completion_tokens') for _,a in responded),
        reasoning_tokens=report.required_sum(thought),json_text_tokens=report.required_sum(values('json_text_tokens',responded)),
        final_json_text_tokens=report.required_sum(values('json_text_tokens',final)),
        wall_seconds=max((r['completed_at'] for r in calls),default=0)-min((r['sent_at'] for r in calls),default=0),
        mean_call_seconds=mean(times) if times else None,median_call_seconds=median(times) if times else None,
        mean_trace_seconds=mean(trace_times) if trace_times else None,median_trace_seconds=median(trace_times) if trace_times else None,
        thinking_distribution=dict(minimum=min(numbers,default=None),median=median(numbers) if numbers else None,
                                   maximum=max(numbers,default=None)))


if __name__=='__main__':
    report.summarize=summarize
    report.main()
