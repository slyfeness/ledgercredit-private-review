"""Offline tests for m2full.py.  usage: python test_m2full.py <input_dir> <needs_dir>"""
import hashlib, json, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m2full as M
import narr44 as N


def ok(cond, msg):
    if not cond:
        raise AssertionError(msg)
    print('ok  ', msg)


def main(input_dir, needs_dir):
    system = M.load_system()
    raw = open(os.path.join(HERE, 'PROMPT_M2FULL_SYSTEM.md'), encoding='utf-8').read()
    ok(system.strip() == raw.strip(), 'system prompt = PROMPT_M2FULL_SYSTEM.md verbatim')
    ok(system.startswith('# M2：完整轨迹四列思维链构建') and system.rstrip().endswith('而无需默认重新阅读整条原始轨迹。'),
       'system prompt first/last line intact')
    fixed = re.sub(r'\{[a-z_]+\}', '', M.USER_TEMPLATE)
    ok(not any(w in fixed for w in ('机制', '奖励', '评价', '正确', '答案', '参考')),
       'user template adds no task rules (no mechanism/reward/answer words)')

    all_ids = {}
    for tid in M.CASES:
        traj, needs = M.load_traj(input_dir, tid), M.load_needs(needs_dir, tid)
        for st in traj['stages']:
            for d in st['docs']:
                all_ids.setdefault(d['id'], set()).add(tid)
    for tid in M.CASES:
        traj, needs = M.load_traj(input_dir, tid), M.load_needs(needs_dir, tid)
        msgs = M.messages(system, traj, needs)
        u = msgs[1]['content']
        ok(msgs[0]['content'] == system and len(msgs) == 2, f'{tid}: two messages, system frozen')
        ok(traj['question'] in u and all(n['text'] in u for n in needs['needs']), f'{tid}: question + all needs present')
        seg = N.segments(traj)
        n = len(traj['stages'])
        pos = []
        for k in range(0, n + 1):
            head = '### T0：' if k == 0 else f'#### T{k}：第 {k} 次返回后的思考'
            assert u.count(head) == 1, (tid, k, 'header')
            pos.append(u.index(head))
            if seg[f'T{k}'].strip():
                assert seg[f'T{k}'].strip() in u, (tid, k)
        for k in range(1, n + 1):
            st = traj['stages'][k - 1]
            q, o = u.index(f'#### Q{k}：'), u.index(f'#### O{k}：')
            assert pos[k - 1] < q < o < pos[k], (tid, k)
            for qq in st['queries']:
                assert qq in u[q:o], (tid, k, 'query')
            for d in st['docs']:
                s, _ = N.doc_status(traj)[(k, d['id'])]
                if d['text'] and s in ('new', 'opened_old'):
                    assert d['text'] in u[o:pos[k]], (tid, k, d['id'])
        ok(True, f'{tid}: every T segment, query and delivered document text verbatim, in true order T0<Q1<O1<T1<...')
        ok(u.rstrip().endswith('按照系统提示词完成任务。') and '### 结束' in u, f'{tid}: ending note present')
        foreign = [i for i in re.findall(r'文档 (\S+) ', u) if i in all_ids and tid not in all_ids[i]]
        ok(not foreign, f'{tid}: no document of another trajectory')
        if traj['final']['submitted']:
            ok('正式作答，作答内容' in u, f'{tid}: submitted answer shown as the agent\'s own final answer')
        else:
            ok('没有正式作答' in u, f'{tid}: no submission stated')

    with tempfile.TemporaryDirectory() as d:
        jp = os.path.join(d, 'JOBS.jsonl')
        specs = M.make_jobs(input_dir, needs_dir, ['pass1', 'pass2'], jp)
        ok(len(specs) == 40 and len({s['salt'] for s in specs}) == 40, '40 jobs, 40 distinct cache_salt')
        p1 = {s['tid']: s['messages'] for s in specs if s['pass'] == 'pass1'}
        ok(all(s['messages'] == p1[s['tid']] for s in specs), 'pass1 and pass2 send identical messages')
        ok(all(s['salt'] == f"ledger-m2full-20261212-{s['pass']}-{s['tid']}" for s in specs), 'salt format')

        # checker on synthetic outputs
        traj = M.load_traj(input_dir, 'new20c_13')
        n = len(traj['stages'])
        first, _ = M.doc_arrivals(traj)
        later_doc = [i for i, k in first.items() if k == n][0]
        here_doc = [i for i, k in first.items() if k == 1][0]
        good = ['原题……', '| Stage | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |',
                '|---|---|---|---|---|']
        for k in range(1, n + 1):
            good.append(f'| S{k} | 计划 | 查询 | 文档 {here_doc if k == 1 else "无"} | 理解 |')
        good.append('正式作答：……')
        r = M.check_one(traj, '\n'.join(good))
        ok(r['structure_ok'] and not r['future_doc_refs'] and r['col3_doc_refs_this_call'] == 1 and r['tail_mentions_final'],
           'checker: clean table passes')
        bad = list(good)
        bad[3] = f'| **1** | 计划，后面会读到 {later_doc} | 查询 | 材料 | Agent 错误地理解 |'
        del bad[4]
        r = M.check_one(traj, '\n'.join(bad))
        ok(not r['structure_ok'] and r['missing_stages'] == [2], 'checker: missing row flagged')
        ok(any(f['doc'] == later_doc and f['stage'] == 1 for f in r['future_doc_refs']), 'checker: future document flagged')
        ok(r['eval_word_hits'].get('错误') == 1, 'checker: evaluative word counted')
        ok(M.check_one(traj, '')['structure_ok'] is False, 'checker: empty output fails')
        t5 = M.load_traj(input_dir, 'new20c_05')
        rows5 = ['| Stage | a | b | c | d |', '|---|---|---|---|---|'] + [f'| {k} | x | y | z | w |' for k in range(1, 5)]
        rows5[2] = '| 1 | 准备查 wiki25:8177115 | y | 文档 6292897 | w |'
        r5 = M.check_one(t5, '\n'.join(rows5))
        ok({(f['doc'], f['first_arrival']) for f in r5['future_doc_refs']} == {('8177115', 2), ('6292897', 4)},
           'checker: prefixed and bare wiki ids both matched by arrival time')

        rawd = os.path.join(d, 'RAW'); os.makedirs(os.path.join(rawd, 'pass1'))
        json.dump(dict(valid=True, content='\n'.join(good), finish_reason='stop', retries=0),
                  open(os.path.join(rawd, 'pass1', 'new20c_13.json'), 'w', encoding='utf-8'))
        one = os.path.join(d, 'one.jsonl')
        open(one, 'w', encoding='utf-8').write(json.dumps([s for s in specs if s['tid'] == 'new20c_13'][0], ensure_ascii=False) + '\n')
        summ = M.check(input_dir, needs_dir, one, rawd, os.path.join(d, 'OUT'))
        ok(summ['structure_ok'] == 1 and os.path.exists(os.path.join(d, 'OUT', 'CHAINS_FOR_CLAUDE', 'pass1', 'new20c_13.md')),
           'check: writes M2FULL_CHECKS.json and chain file')
    print('ALL TESTS PASSED')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
