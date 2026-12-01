"""Run the v4 variant where the same model response supplies its question needs."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from time import time
import json
import sys

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
sys.path.insert(0, str(BASE))

import narr3
import narr4
from request_narr4 import Job, b, generate, reasoning_counts, tokenize, utc
from run_narr4 import PASSES, idle_samples
from service_backend import digest, read, write


@dataclass(frozen=True)
class SelfNeedsJob(Job):
    def payload(self, tokens):
        return dict(super().payload(tokens), cache_salt=f'ledger-narr4-selfneeds-20261201-{self.group}-{self.alias}')


def prepare_prompt():
    source = BASE/'PROMPT_NARR_V4.json'
    original = read(source)
    supplied = '* 题目原文，以及已经定好的信息需求 A、B、C……（使用这套编号，不重新拆分需求）。'
    instruction = ('* 题目原文。先仅根据题目原文自己拆出必须查明的信息需求，按 A、B、C……编号，'
                   '以后各列和结局沿用本次编号。不要从轨迹或外部知识填充需求，也不要写出答案。'
                   '在 JSON 的 question_needs 中给出 final（最终要回答的内容）及 needs（id、text、question_words）。'
                   'question_words 必须逐字摘自题目，text 说明要查明什么。')
    prompt = dict(original)
    assert prompt['system'].count(supplied)==1 and prompt['user'].count('信息需求：\n{needs_text}\n')==1
    prompt['system'] = prompt['system'].replace(supplied,instruction)
    example = '{\n  "steps": ['
    needs_example = {
        'final':'指出流经该出生地的河流',
        'needs':[{'id':'A','text':'Jonas Berg 的出生地','question_words':'the birthplace of conductor Jonas Berg'},
                 {'id':'B','text':'流经该出生地的河流','question_words':'Which river flows through'}],
    }
    assert prompt['system'].count(example)==2
    new_example = '{\n  "question_needs": '+json.dumps(needs_example,ensure_ascii=False)+',\n  "steps": ['
    exemplar, schema = prompt['system'].split(example,1)
    empty_schema = '{\n  "question_needs": {"final": "", "needs": [{"id": "A", "text": "", "question_words": ""}]},\n  "steps": ['
    prompt['system'] = exemplar + new_example + schema.replace(example,empty_schema,1)
    prompt['user'] = prompt['user'].replace('信息需求：\n{needs_text}\n','')
    write(ROOT/'PROMPT_NARR_V4_SELF_NEEDS.json',prompt)
    return prompt


def verify_inputs():
    frozen = read(BASE/'FROZEN_NARR4.json')
    assert 'ALL TESTS PASSED' in (BASE/'TESTS.log').read_text(encoding='utf-8').splitlines()
    for directory, records in ((BASE,frozen['plan']),(BASE/'INPUTS',frozen['inputs'])):
        assert all(digest(directory/name)==sha for name,sha in records.items())
    return frozen


def messages_for(prompt, trace):
    return [dict(role='system',content=prompt['system']),dict(role='user',content=prompt['user'].format(
        question=trace['question'], n_calls=len(trace['stages']), trajectory_text=narr4.render_input(trace)))]


def render(cases, traces, rows):
    by_pass, needs_checks = {}, {}
    for p in PASSES:
        by_pass[p], needs_checks[p] = {}, {}
        (ROOT/'RAW'/'needs'/p).mkdir(parents=True,exist_ok=True)
        (ROOT/'LEDGERS'/p).mkdir(parents=True,exist_ok=True)
        for case in cases:
            row = rows[p,case]
            parsed = row['parsed'] if row['valid'] else None
            raw = (parsed or {}).get('question_needs')
            candidate_needs = raw if isinstance(raw,dict) and isinstance(raw.get('needs'),list) else {}
            trace = traces[case]
            needs_checks[p][case] = narr3.check_needs(trace['question'],candidate_needs)
            write(ROOT/'RAW'/'needs'/p/f'{case}.json',dict(parsed=candidate_needs,source='same_chain_response',
                                                          check=needs_checks[p][case]))
            status = narr4.check(trace,candidate_needs,parsed)
            by_pass[p][case] = status
            led, diag = narr4.build_ledger(trace,candidate_needs,parsed)
            out = ROOT/'LEDGERS'/p
            write(out/f'{case}.json',dict(ledger=led,diagnostics=diag))
            (out/f'{case}.md').write_text(narr4.render_ledger_md(trace,candidate_needs,led,diag),encoding='utf-8')
            out = ROOT/'CHAINS_FOR_CLAUDE'/p
            out.mkdir(parents=True,exist_ok=True)
            (out/f'{case}.md').write_text(narr4.render_chain_md(trace,candidate_needs,{p:parsed}),encoding='utf-8')
    totals = {}
    for p,cases_checked in by_pass.items():
        first = next(iter(cases_checked.values()))
        totals[p] = {key:sum(r[key] for r in cases_checked.values()) for key,value in first.items() if type(value)==int}
        totals[p]['coverage_ok_trajs'] = sum(r['coverage_ok'] for r in cases_checked.values())
    totals['needs'] = {p:dict(valid=sum(r['valid'] for r in rs.values()),trajectories=len(rs),
                             question_words_ok=sum(r['question_words_ok'] for r in rs.values()),
                             n_needs=sum(r['n_needs'] for r in rs.values())) for p,rs in needs_checks.items()}
    write(ROOT/'NARR4_CHECKS.json',dict(per_pass_totals=totals,per_trajectory=by_pass,needs=needs_checks))


class Telemetry(b.Sampler):
    def __init__(self,relay):
        super().__init__(relay)
        self.snapshots=[]

    def observe(self, snapshot):
        super().observe(snapshot)
        self.snapshots.append(dict(at=time(), replicas=snapshot))
        write(ROOT/'LIVE_METRICS.json',self.snapshots[-1])


def main():
    start = time()
    frozen = verify_inputs()
    cases = frozen['cases']
    assert not (ROOT/'RAW').exists()
    traces = {alias:b.sc.parse_traj((BASE/'INPUTS'/f'{alias}.md').read_text(encoding='utf-8')) for alias in cases}
    prompt = prepare_prompt()
    message_sets = {alias:messages_for(prompt,traces[alias]) for alias in cases}
    assert '{needs_text}' not in prompt['user']
    write(ROOT/'SELF_NEEDS_CONFIG.json',dict(original_prompt_sha256=frozen['plan']['PROMPT_NARR_V4.json'],
        variant_prompt_sha256=digest(ROOT/'PROMPT_NARR_V4_SELF_NEEDS.json'),prior_needs_injected=0,
        cases=cases, passes=list(PASSES), generation='one completion per trajectory and pass'))
    if sys.argv[1:] == ['--offline']:
        print('ALL TESTS PASSED',flush=True)
        return
    ready = b.wait_ready()
    with b.Relay('speed-mtp/runtime') as relay:
        baseline = idle_samples(relay)
        write(ROOT/'IDLE_PREFLIGHT.json',baseline)
        with ThreadPoolExecutor(max_workers=4) as pool:
            tasks = {case:pool.submit(tokenize,relay,i%2,message_sets[case]) for i,case in enumerate(cases)}
            counts = {case:task.result() for case,task in tasks.items()}
        jobs = [SelfNeedsJob('narr',p,case,message_sets[case],counts[case])
                for case in sorted(cases,key=lambda a:(-counts[a],a)) for p in PASSES]
        write(ROOT/'DISPATCH.json',dict(service_step=b.SERVICE_STEP, submissions=[dict(id=j.id,replica=i%2,
              input_tokens=j.prompt_tokens,max_tokens=j.payload(j.prompt_tokens)['max_tokens']) for i,j in enumerate(jobs)]))
        completed=[]
        with Telemetry(relay) as stats, ThreadPoolExecutor(max_workers=8) as pool:
            active = [pool.submit(generate,relay,i%2,j,ROOT) for i,j in enumerate(jobs)]
            print('Dispatched 8 self-needs chain requests (question and trajectory only)',flush=True)
            for future in as_completed(active):
                row = future.result()
                completed.append(row)
                print(f"{len(completed)}/8 {row['call_id']} valid={row['valid']} retries={row['retries']}",flush=True)
        write(ROOT/'SERVER_METRICS.json',dict(summary=stats.summary(),snapshots=stats.snapshots))
        write(ROOT/'REASONING_TOKENS.json',reasoning_counts(relay,completed))
        write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
    render(cases,traces,{(r['pass_id'],r['trajectory']):r for r in completed})
    write(ROOT/'RUN_DONE.json',dict(started_utc=utc(start),finished_utc=utc(time()),elapsed_seconds=time()-start,
          formal_calls=len(completed),render_exit=0,service_step=b.SERVICE_STEP,planned_requests=8,external_needs_calls=0))


if __name__=='__main__':
    main()
