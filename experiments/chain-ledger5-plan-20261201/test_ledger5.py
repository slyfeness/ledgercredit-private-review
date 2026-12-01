# -*- coding: utf-8 -*-
"""Offline tests for ledger5.py (no model calls). usage: python test_ledger5.py <nogold_inputs_dir>"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import stage_chain as sc
import narr43
import ledger5 as L

INPUTS = sys.argv[1]
P = L.load_prompts()
TID = 'new20c_05'
T = sc.parse_traj(open(os.path.join(INPUTS, TID + '.md'), encoding='utf-8').read())
N = json.load(open(os.path.join(HERE, 'NEEDS_FROZEN', TID + '.json'), encoding='utf-8'))['parsed']
I = L.index(T)
fails = []


def eq(name, got, want):
    if got != want:
        fails.append(f'{name}: got {got!r}, want {want!r}')


def find(prefix, sub):
    for sid, (s, _, _) in I['ids'].items():
        if sid.startswith(prefix) and sub in s:
            return sid
    raise SystemExit(f'test setup: no sentence {prefix} containing {sub!r}')


# ---- index and messages
eq('only new text is indexed', [k for k in sorted(I['R']) if any(d['doc'].startswith('wiki25:8177115') for d in I['R'][k])], [2, 3])
ev_msgs = L.evid_messages(P, T, N, 2, I)
eq('evid input has sentence ids', '[R2.' in ev_msgs[1]['content'], True)
eq('evid input has no thinking', any(s in ev_msgs[1]['content'] for s in I['T'][2][:3]), False)
eq('evid calls', L.evid_calls(T, I), [2, 3, 4])
zoe = find('R2.', 'Zoé')
opened = find('R3.', 'Three other events')
geller = find('R2.', 'Geller')

# ---- phase EVID results -> props
EV = {2: {"props": [{"text": "1948 年 12 月 15 日，第一座法国核反应堆 Zoé 在 Fort de Châtillon 测试", "sents": [zoe], "needs": ["C"]},
                    {"text": "无效编号", "sents": ["R2.99.1"], "needs": ["A"]},
                    {"text": "Zoé 由 Joliot-Curie 在 1950 年设计", "sents": [zoe], "needs": ["C"]},
                    {"text": "Richard Geller 是法国物理学家", "sents": [geller], "needs": ["C"]}]},
      3: {"props": [{"text": "打开后的片段讲第四共和国时期巴黎的几件大事", "sents": [opened], "needs": ["A"]}]},
      4: {"props": []}}
props, log = L.build_props(T, I, EV)
eq('props ids', sorted(props), ['E2.1', 'E2.2', 'E2.3', 'E3.1'])
eq('bad sentence id logged', len(log), 1)
eq('year not in source flagged', props['E2.2']['flags'], ['年份 1950 不在所引原句里'])

# ---- phase STAGE
st_msgs = L.stage_messages(P, T, N, 2, I, props)
c = st_msgs[1]['content']
eq('stage input has both segments and facts', ('[T1.4]' in c, '[T2.5]' in c, '[E2.1]' in c, '本次返回（程序）' in c), (True, True, True, True))
eq('last call note', '这是最后一次调用' in L.stage_messages(P, T, N, 4, I, props)[1]['content'], True)

S = {1: {"plan": {"sents": ["T0.8"], "reason": "先查宣言通过的城市和年份。", "used_earlier": []},
         "targets": [{"need": "A", "target": "宣言通过的城市"}],
         "judgments": [{"need": "A", "kind": "认定", "text": "认定宣言 1948 年在巴黎通过", "sents": ["T1.3"]},
                       {"need": "B", "kind": "认定", "text": "引用了下一段的话", "sents": ["T2.5"]}],
         "plan_only": False, "discussed": ["E2.1"], "used_earlier": [], "claims": [], "final_plan": []},
     2: {"plan": {"sents": ["T1.4"], "reason": "转查 1948 年巴黎测试的反应堆。", "used_earlier": [{"prop": "E2.1", "how": "x", "sents": ["T1.4"]}]},
         "targets": [{"need": "C", "target": "1948 年巴黎测试的反应堆"}],
         "judgments": [{"need": "C", "kind": "认定", "text": "认定反应堆是 Zoé", "sents": ["T2.5"]}],
         "plan_only": False, "discussed": ["E2.1"], "used_earlier": [],
         "claims": [{"text": "反应堆是 Zoé", "sents": ["T2.5"], "kind": "关键推断"}], "final_plan": []},
     3: {"plan": {"sents": ["T2.6"], "reason": "打开原文核对。", "used_earlier": []},
         "targets": [{"need": "C", "target": "打开文档核对"}],
         "judgments": [{"need": "A", "kind": "认定", "text": "认为片段确认了宣言部分", "sents": ["T3.1"]}],
         "plan_only": False, "discussed": ["E3.1"], "used_earlier": [], "claims": [], "final_plan": []},
     4: {"plan": {"sents": ["T3.3"], "reason": "再核实 Zoé。", "used_earlier": []},
         "targets": [{"need": "C", "target": "Zoé 的更多细节"}],
         "judgments": [{"need": "C", "kind": "认定", "text": "认定 Zoé，准备交卷", "sents": ["T4.4"]}],
         "plan_only": False, "discussed": [], "used_earlier": [{"prop": "E2.1", "how": "再次用来确认 Zoé", "sents": ["T4.2"]}],
         "claims": [], "final_plan": ["T4.5"]}}
clean, logs = {}, []
for k, v in S.items():
    clean[k], lg = L.clean_stage(T, I, props, k, v)
    logs += lg
eq('judgment citing another segment dropped', [j['text'] for j in clean[1]['judgments']], ['认定宣言 1948 年在巴黎通过'])
eq('discussed of another return dropped', clean[1]['discussed'], [])
eq('plan use of a same-call fact dropped', clean[2]['plan']['used_earlier'], [])
eq('earlier use kept', [u['prop'] for u in clean[4]['used_earlier']], ['E2.1'])
eq('final plan kept on last call', clean[4]['final_plan'], ['T4.5'])
eq('cleaning logged', len(logs) >= 3, True)

# ---- phase CLAIM
claim = clean[2]['claims'][0]
cm, h = L.claim_messages(P, T, I, props, claim)
eq('claim horizon', h, 2)
eq('claim sees facts up to horizon only', ('[E2.1]' in cm[1]['content'], '[E3.1]' in cm[1]['content']), (True, False))
eq('claim candidates include the Zoé sentence', f'[{zoe}]' in cm[1]['content'], True)
res, clog = L.clean_claim(I, props, h, {"type": "直接支持", "basis": "第 2 次返回写了 Zoé 测试", "sents": [zoe, opened], "props": ["E2.1", "E3.1"]})
eq('claim drops later material', (res['sents'], res['props'], len(clog)), ([zoe], ['E2.1'], 2))

# ---- assemble
parsed, flags = L.assemble(T, N, I, props, clean, {2: [(claim, res)]})
st = {s['call']: s for s in parsed['steps']}
eq('source from cited sentence', '（Agent 自称凭知识）' in st[1]['read'], True)
eq('no source invented elsewhere', '凭知识' in st[2]['read'], False)
eq('plan quote filled from ids', st[2]['plan_quote'], [L.text_of(I, 'T1.4')])
eq('old evidence placed with use segment', [(e['from_call'], e['use_seg']) for e in st[4]['evidence'] if e['kind'] == '旧证据'], [(2, 'T4')])
eq('discussed flag', [e['discussed'] for e in st[2]['evidence']], [True, False, False])
eq('claim check', (parsed['claim_checks'][0]['type'], parsed['claim_checks'][0]['docs']), ('直接支持', ['wiki25:8177115']))
eq('ending from log', parsed['ending'].startswith('正式提交：'), True)
eq('never-handled clue', [x['status'] for x in parsed['leads'] if x['item'].startswith('Richard Geller')], ['始终未处理'])
eq('clue named in a later query', [x['status'] for x in parsed['leads'] if x['item'].startswith('Zoé 由')], ['已搜索未确认'])
chk = narr43.check(T, N, parsed)
eq('assembled output passes narr43 provenance checks',
   (chk['plan_future'], chk['plan_missing'], chk['read_future'], chk['read_missing'], chk['ev_missing'], chk['ev_leak'], chk['coverage_ok']),
   (0, 0, 0, 0, 0, 0, True))

# ---- CLI end to end
with tempfile.TemporaryDirectory() as tmp:
    def run(*a):
        r = subprocess.run([sys.executable, os.path.join(HERE, 'ledger5.py')] + list(a), capture_output=True, text=True, encoding='utf-8')
        if r.returncode:
            print(r.stderr[-1500:])
        return r.returncode
    nd = os.path.join(HERE, 'NEEDS_FROZEN')
    J1, R1, J2, R2, PR, J3, R3, OUT = [os.path.join(tmp, x) for x in ('J1', 'R1', 'J2', 'R2', 'PROPS', 'J3', 'R3', 'OUT')]
    eq('cli evid-jobs', run('evid-jobs', INPUTS, nd, TID, J1), 0)
    eq('evid job files', sorted(os.listdir(J1)), [f'{TID}__2.json', f'{TID}__3.json', f'{TID}__4.json'])
    os.makedirs(R1)
    for k, v in EV.items():
        json.dump({'parsed': v}, open(os.path.join(R1, f'{TID}__{k}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    eq('cli stage-jobs', run('stage-jobs', INPUTS, nd, TID, R1, J2, PR), 0)
    eq('stage job files', len(os.listdir(J2)), 4)
    os.makedirs(R2)
    for k, v in S.items():
        json.dump({'parsed': v}, open(os.path.join(R2, f'{TID}__{k}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    eq('cli claim-jobs', run('claim-jobs', INPUTS, nd, TID, PR, R2, J3), 0)
    eq('claim job files', sorted(os.listdir(J3)), [f'{TID}__2__1.json'])
    os.makedirs(R3)
    json.dump({'parsed': {"type": "直接支持", "basis": "x", "sents": [zoe], "props": ["E2.1"]}}, open(os.path.join(R3, f'{TID}__2__1.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    eq('cli assemble', run('assemble', INPUTS, nd, TID, PR, R2, R3, OUT, 'pass1'), 0)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'narr43.py'), INPUTS, OUT, os.path.join(tmp, 'RENDER'), TID], capture_output=True, text=True, encoding='utf-8')
    eq('narr43 renders the assembled output', (r.returncode, os.path.exists(os.path.join(tmp, 'RENDER', 'CHAINS_FOR_CLAUDE', TID + '.md'))), (0, True))
    if r.returncode:
        print(r.stderr[-1500:])

print('\n'.join(fails) if fails else 'ALL TESTS PASSED')
sys.exit(1 if fails else 0)
