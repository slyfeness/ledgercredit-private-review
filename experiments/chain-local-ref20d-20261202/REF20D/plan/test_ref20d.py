# -*- coding: utf-8 -*-
"""Offline tests for ref20d.py (no model calls).  usage: python test_ref20d.py <nogold_inputs_dir>"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import ref20, ref20d, ledger5

INPUTS = sys.argv[1]
NEEDS = os.path.join(HERE, 'NEEDS_FROZEN')
TIDS = [f'new20c_{i:02d}' for i in range(1, 21)]
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


tr, nd = ref20.ctx(INPUTS, NEEDS, 'new20c_09')
idx = ledger5.index(tr)
c, bad = ref20d.validate('D3', 6, {'final_plan': ['T6.13', 'T5.13'], 'revision': []}, tr, idx)
eq('D3 plan must be in Tk', (c['final_plan'], len(bad)), (['T6.13'], 1))
c, bad = ref20d.validate('O', 5, {'clue': ['R5.1.7', 'R1.1.3'], 'need': 'C', 'terms': ['Bomberman']}, tr, idx)
eq('O clue must be returned at k', (c['clue'], c['need'], c['terms']), (['R5.1.7'], 'C', ['Bomberman']))
c, bad = ref20d.validate('N1', 6, {'confirm': ['T5.1', 'R5.2.3', 'T6.1'], 'new_need': []}, tr, idx)
eq('N1 confirmation must be earlier', c['confirm'], ['T5.1', 'R5.2.3'])
c, bad = ref20d.validate('N3', 7, {'run': {'4': 'A', '9': 'A', 'x': 'A'}, 'useful_new': [], 'new_use': [], 'acted_row': 8}, tr, idx)
eq('N3 run rows limited to <= k', (c['run'], c['acted_row'], len(bad)), ({4: 'A'}, 8, 2))
c, bad = ref20d.validate('N2', 3, {'current': ['T3.4'], 'previous': ['T1.1', 'T3.1'], 'added': ['T3.9']}, tr, idx)
eq('N2 previous must be before current', c['previous'], ['T1.1'])
md, meta = ref20d.build_packet({'cid': 'c1', 'type': 'O', 'row': 5, 'compare_rows': [8], 'needs': ['C'], 'whys': ['x']},
                               {'fields': {'clue': ['R5.1.7'], 'need': 'C', 'terms': ['Bomberman']}}, tr, nd, idx)
eq('O packet: clue text, doc, later mentions, index', all(s in md for s in ('[R5.1.7]', '线索所在的材料（全文）', '"Bomberman"：本行思考 T5 没有提到', '第8行（思考）', '全轨迹索引')), True)
md, meta = ref20d.build_packet({'cid': 'c2', 'type': 'D3', 'row': 6, 'compare_rows': [], 'needs': [], 'whys': ['x']}, {'row': 99, 'fields': {'final_plan': ['T6.99']}}, tr, nd, idx)
eq('bad row fix ignored, bad id flagged', (meta['row'], 'final_plan：未能定位' in md, '[Q7]' in md), (6, True, True))
eq('no labels in packets', [s for s in ('标准答案', 'MECH_REF', 'TRUTH', '整理者', '回查区') if s in md], [])

with tempfile.TemporaryDirectory() as tmp:
    run = lambda script, *a: subprocess.run([sys.executable, os.path.join(HERE, script)] + list(a), capture_output=True, text=True, encoding='utf-8')
    RAW = os.path.join(tmp, 'RAW')
    eq('render raw ids', run('ref20c.py', 'render-raw-ids', INPUTS, NEEDS, ','.join(TIDS), RAW).returncode, 0)
    RAW0 = os.path.join(tmp, 'RAW0')
    eq('render raw (no ids) for step 1', run('ref20b.py', 'render-raw', INPUTS, NEEDS, ','.join(TIDS), RAW0).returncode, 0)
    J1 = os.path.join(tmp, 'J1')
    eq('s1 jobs', run('ref20d.py', 's1-jobs', RAW0, ','.join(TIDS), J1).returncode, 0)
    j1 = json.load(open(os.path.join(J1, 'new20c_09__s1-raw.json'), encoding='utf-8'))
    eq('20 s1 jobs, REF20B raw prompt, raw without ids, rows known', (len(os.listdir(J1)), j1['messages'][0]['content'] == ref20d.prompt('PROMPT_B_RAW.md'), '[T6.13]' in j1['messages'][1]['content'], j1['meta']['n_rows']), (20, True, False, 8))
    R1 = os.path.join(tmp, 'R1')
    os.makedirs(R1)
    json.dump({'parsed': {'candidates': [{'type': 'N3', 'location': [4], 'compare_rows': [3], 'why': 'n3'}, {'type': 'O', 'location': [5], 'why': 'o'}, {'type': 'D3', 'location': [6], 'why': 'd3'}]}},
              open(os.path.join(R1, 'new20c_09__s1-raw.json'), 'w', encoding='utf-8'))
    S1, U = os.path.join(tmp, 'S1.json'), os.path.join(tmp, 'U.json')
    eq('s1 collect', run('ref20c.py', 's1-collect', J1, R1, INPUTS, NEEDS, S1).returncode, 0)
    eq('union', run('ref20c.py', 'union', S1, U).returncode, 0)
    eq('union content', [(x['cid'], x['type'], x['row']) for x in json.load(open(U, encoding='utf-8'))['new20c_09']], [('c1', 'N3', 4), ('c2', 'O', 5), ('c3', 'D3', 6)])
    JF, JP = os.path.join(tmp, 'JF'), os.path.join(tmp, 'JP')
    eq('full jobs', run('ref20d.py', 'full-jobs', U, RAW, JF).returncode, 0)
    eq('point jobs', run('ref20d.py', 'point-jobs', U, RAW, JP).returncode, 0)
    jp = json.load(open(os.path.join(JP, 'new20c_09__point__p1.json'), encoding='utf-8'))
    eq('point job: point prompt, whole raw, candidates', (jp['messages'][0]['content'] == ref20d.prompt('PROMPT_D_POINT.md'), '[T6.13]' in jp['messages'][1]['content'], '待核对的候选' in jp['messages'][1]['content']), (True, True, True))
    RP = os.path.join(tmp, 'RP')
    os.makedirs(RP)
    json.dump({'parsed': {'points': [{'cid': 'c1', 'fields': {'run': {'3': 'A', '4': 'A'}, 'useful_new': [], 'new_use': [], 'acted_row': None}},
                                     {'cid': 'c2', 'fields': {'clue': ['R5.1.7'], 'need': 'C', 'terms': ['Bomberman']}},
                                     {'cid': 'c3', 'fields': {'final_plan': ['T6.13'], 'revision': []}}]}}, open(os.path.join(RP, 'new20c_09__point__p1.json'), 'w', encoding='utf-8'))
    PK = os.path.join(tmp, 'PK')
    r = run('ref20d.py', 'packets', U, JP, RP, INPUTS, NEEDS, PK)
    eq('packets', r.returncode, 0)
    eq('one packet per candidate + summary', len([f for f in os.listdir(PK) if f.endswith('.md')]), 3)
    JK = os.path.join(tmp, 'JK')
    eq('packet jobs', run('ref20d.py', 'packet-jobs', U, PK, JK).returncode, 0)
    jk = json.load(open(os.path.join(JK, 'new20c_09__packet__p1.json'), encoding='utf-8'))
    eq('packet job has packets, not the whole raw trajectory', (jk['messages'][0]['content'] == ref20d.prompt('PROMPT_D_VERIFY.md'), '# 候选 c3' in jk['messages'][1]['content'],
                                                               len(jk['messages'][1]['content']) < len(open(os.path.join(RAW, 'new20c_09.md'), encoding='utf-8').read()) * 3), (True, True, True))
    C = lambda *xs: {f'c{i}': {'answer': a, 'refs': rr, 'note': 'x'} for i, (a, rr) in enumerate(xs, 1)}
    RS = os.path.join(tmp, 'RS')
    os.makedirs(RS)
    ans = {'results': [{'cid': 'c1', 'conditions': C(('满足', []), ('满足', ['Q4', 'Q3']), ('满足', []), ('满足', []))},
                       {'cid': 'c2', 'conditions': C(('满足', ['R5.1.7']), ('满足', []), ('满足', ['T8.29']), ('满足', []))},
                       {'cid': 'c3', 'conditions': C(('满足', ['T6.13']), ('满足', ['Q7']), ('不满足', []))}]}
    for f in ('new20c_09__packet__p1.json', 'new20c_09__full__p1.json'):
        json.dump({'parsed': ans}, open(os.path.join(RS, f), 'w', encoding='utf-8'))
    ALLJ = os.path.join(tmp, 'ALLJ')
    os.makedirs(ALLJ)
    for d in (JF, JK):
        for f in os.listdir(d):
            open(os.path.join(ALLJ, f), 'w', encoding='utf-8').write(open(os.path.join(d, f), encoding='utf-8').read())
    OUT = os.path.join(tmp, 'S2.json')
    eq('collect', run('ref20d.py', 'collect', ALLJ, RS, INPUTS, NEEDS, U, PK, OUT).returncode, 0)
    S2 = json.load(open(OUT, encoding='utf-8'))
    eq('both arms collected', sorted(k for k in S2 if k.startswith('new20c_09')), ['new20c_09__full', 'new20c_09__packet'])
    eq('verdicts', [(e['type'], e['verdict'], e['row']) for e in S2['new20c_09__packet']['events']], [('N3', '成立', 4), ('O', '成立', 5), ('D3', '不成立', 6)])
    scorer = os.path.join(HERE, '..', 'chain-ref20d-review-20261202', 'score_ref20d.py')
    if os.path.exists(scorer):
        r = subprocess.run([sys.executable, scorer, OUT, os.path.join(HERE, '..', 'chain-ref20d-review-20261202', 'TRUTH_TABLE.json'), os.path.join(tmp, 'SC')], capture_output=True, text=True, encoding='utf-8')
        eq('scorer runs', r.returncode, 0)
        sc = json.load(open(os.path.join(tmp, 'SC.json'), encoding='utf-8'))['views']
        eq('N3 09:4 dropped by the table audit -> unjudged without ADJ; O 09:5 neutral', (sc['packet']['N3']['tp'], sc['packet']['N3']['unjudged'], sc['packet']['O']['neutral']), (0, 1, 1))

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
