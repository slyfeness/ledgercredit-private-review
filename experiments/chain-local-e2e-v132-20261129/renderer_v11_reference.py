"""Prepare the frozen 20-trajectory comparison using only the specified local sources."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import unicodedata

ROOT = Path(__file__).resolve().parent
HOME = ROOT.parent
PRIOR = HOME/'chain-local-e2e-v11-5traj-20261129'
PLAN = HOME/'chain-e2e-v12-plan-20261129'
BLIND = HOME/'chain-m223-holdout-cpu-20261128'/'holdout10_blind_recall'
BLIND_IDS = tuple(f'recall_{n:02d}' for n in range(1,11))
BCP_IDS = ('18','183','202','205','270','301','342','405','853','1122')
CONTEXT_FULL = {'18','183','342'}
IDS = BLIND_IDS + BCP_IDS


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    part = path.with_suffix(path.suffix+'.part')
    part.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    part.replace(path)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def norm(text):
    return ' '.join(unicodedata.normalize('NFKC',text).casefold().split())


def string(value):
    if isinstance(value,list):
        return '\n'.join(x['text'] for x in value)
    return value or ''


def source_budget(raw, archive):
    for name, obj in [('raw',raw),('archive',archive)]:
        for fields in (obj,obj.get('metadata',{}),obj.get('config',{})):
            for field in ('tool_call_budget','max_tool_calls','max_tool_turns','max_turns','tool_budget'):
                value = fields.get(field)
                if type(value) is int and value >= len(raw['steps']):
                    return value,f'{name}:{field}'
    return len(raw['steps']),'trajectory_length_lower_bound'


def render(alias, raw, archive, outcome):
    conditions = ' | '.join(f'{c["id"]}: {c["text"]}' for c in raw['conditions'])
    size, source = source_budget(raw,archive)
    limit = source == 'trajectory_length_lower_bound'
    marker = '（下界，按当前轨迹总步数计，实际预算上限未知）' if limit else ''
    lines = [f'# {alias}',f'题目: {raw["question"]}',f'条件: {conditions}',f'标准答案: {raw["reference_answer"]}','']
    earlier_ids, earlier_bodies = {},{}
    rows, previous, duplicates = [],None,0
    for i,step in enumerate(raw['steps'],1):
        assert step['step']==i
        before,after,answer = (string(step.get(k)) for k in ('before','after','answer'))
        omit = i>1 and before.strip()==previous
        duplicates += omit
        lines.append(f'## 步 {i}')
        if before.strip() and not omit:
            lines.append(f'调用前思考: {before.strip()}')
        queries = step['query']
        lines.extend(f'查询: {q}' for q in queries)
        lines.append('返回:')
        opening = any(re.match(r'^\s*open(?:\s|\()',q,re.I) for q in queries)
        doc_meta = []
        for doc in step['docs']:
            identifier = norm(doc['doc'])
            body = norm(doc.get('text',''))
            content_hash = sha256(body.encode('utf-8')).hexdigest() if body else None
            by_id = earlier_ids.get(identifier) if identifier else None
            by_body = earlier_bodies.get(content_hash) if content_hash else None
            if opening and content_hash and by_body is None:
                by_id = None
            first = min((old for old in (by_id,by_body) if old is not None),default=None)
            tag = '（新文档）' if first is None else f'（第{first}步已返回，内容略）'
            lines.append(f'### 文档 {doc["doc"]} {doc["title"]} {tag}')
            if first is None and body:
                lines.append(doc['text'])
            doc_meta.append(dict(doc,new=first is None,first_step=first or i,normalized_docid=identifier,
                                 normalized_body_sha256=content_hash))
        for d in doc_meta:
            if d['normalized_docid']:
                earlier_ids.setdefault(d['normalized_docid'],i)
            if d['normalized_body_sha256']:
                earlier_bodies.setdefault(d['normalized_body_sha256'],i)
        lines.extend([f'本步后剩余工具调用：{size-i}{marker}',f'调用后思考: {after}'])
        if answer.strip():
            lines.append(f'正式交卷: {answer}')
        lines.append('')
        previous = after.strip()
        flags=[d['new'] for d in doc_meta]
        rows.append(dict(step=i,docs=doc_meta,after=after,has_new_doc=any(flags),all_docs_new=bool(flags) and all(flags),
                         is_new_open=opening and any(flags),K=size-i,budget_is_lower_bound=limit,
                         submitted=bool(answer.strip()),before_omitted=omit))
    stop = 'context_full' if alias in CONTEXT_FULL else None
    if outcome=='N':
        lines.extend(['最终状态: 未有效交卷'+('（上下文写满）' if stop else ''),''])
    return '\n'.join(lines),dict(group='blind' if alias in BLIND_IDS else 'BCP10',steps=rows,budget=size,
                                 budget_source=source,submitted=outcome in {'C','W'},outcome=outcome,
                                 termination=stop,before_hits=duplicates)


def revise_prompt(prompt):
    changes = (
        ('若未查到有效结果，机制留空 []。','这类步不算原地打转/重复核实；其他机制（自加限定、坚持无据候选、沿限定走等）照常判断。'),
        ('找到并采纳了新的有文档依据的正确候选/正确桥接实体，或用新文档证据首次确认了某条题目条件，或有根有据地排除了一个真正干扰候选。',
         '仅在以下两种情况下标记：用本步新文档首次确认了某条题目条件；或找到并采纳了一个对的候选或桥接实体。'),
        ('本步返回文档里与题目真正相关的关键信息（无关就写“无关”或“无新文档”）。',
         '只写本步标为「（新文档）」的返回里与题目相关的内容。标为「（第N步已返回，内容略）」的旧文档只写「旧文档（第N步）」，不得复述正文。不得写入任何文档里没有的数字或名字（无关就写“无关”或“无新文档”）。'),
        ('每一步必须写清四件事：','每一步必须写清以下内容：'),
        ('4. `mechanisms`','4. `direction`：本步追的对象或限定对照标准答案和文档的方向，只能填「对」「错」或「不明」。判断不了填「不明」，此时不标「自加限定」或「沿限定走」。\n5. `dropped`：本步调用后思考里明确放弃的候选名称列表，没有则填 []。放弃本身不计入机制。\n6. `mechanisms`'),
        ('  "steps": [','  "key_turns": [{"step": 1, "what": "发生了什么", "why": "为什么错或为什么关键", "basis": "文档"}],\n  "steps": ['),
        ('      "mechanisms": []','      "direction": "不明",\n      "dropped": [],\n      "mechanisms": []'),
        ('- `steps` 必须严格覆盖','- `key_turns` 列 1–3 个对结局影响最大的关键步：步号、发生了什么、为什么错或为什么关键、依据。`basis` 取「文档」「标准答案」「常识」之一。答对且没绕路的可为空列表 []。\n- `steps` 必须严格覆盖'),
        ('只能写本步返回文档里实际出现的内容','只能写本步新文档里实际出现的内容（旧文档只保留步号引用）'),
    )
    system = prompt['system']
    for old,new in changes:
        assert system.count(old)==1, old
        system=system.replace(old,new)
    return dict(prompt,system=system)


def csv_rows(path):
    with path.open(encoding='utf-8-sig',newline='') as handle:
        return list(csv.DictReader(handle,delimiter='\t'))


def main():
    archive_file=HOME/'chain-v201-v31fix-20261127'/'INPUTS_v163_v31fix.internal.json'
    gold_file=HOME/'chain-v163-20261126'/'GOLD_v163.internal.json'
    old_prompt=PRIOR/'PROMPT_V11.json'
    archive, gold, prompt = read(archive_file), read(gold_file)['BCP10'], read(old_prompt)
    assert digest(archive_file)=='09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f'
    cards=PLAN/'KEY_TURNS_20.md'
    outcomes={}
    for line in cards.read_text(encoding='utf-8-sig').splitlines():
        m=re.match(r'^\| (recall_\d+|\d+) \| (对|错|未交卷)',line)
        if m:
            outcomes[m[1]]={'对':'C','错':'W','未交卷':'N'}[m[2]]
    assert set(outcomes)==set(IDS)
    manifest_file=BLIND.parent/'HOLDOUT_MANIFEST.json'
    blind_lookup={x['alias']:x for x in read(manifest_file)['recall']}
    inputs=ROOT/'INPUTS_20'
    inputs.mkdir(exist_ok=True)
    sources=[old_prompt,archive_file,gold_file,cards,PLAN/'PLAN_V12_FOR_AI.md',manifest_file]
    meta={}
    for alias in IDS:
        if alias in BLIND_IDS:
            raw_file=BLIND/'BLIND_RAW_10'/f'{alias}.json'
            raw=read(raw_file)
            sources.append(raw_file)
            item=blind_lookup[alias]
            assert item['outcome']==outcomes[alias]
            archived=archive.get(item['group'],{}).get(item['trajectory_id'],{})
        else:
            archived=archive['BCP10'][alias]
            raw=dict(archived,reference_answer=gold[alias])
        rendered,meta[alias]=render(alias,raw,archived,outcomes[alias])
        if (PRIOR/'INPUTS_V11'/f'{alias}.md').exists():
            assert rendered == (PRIOR/'INPUTS_V11'/f'{alias}.md').read_text(encoding='utf-8'),alias
        (inputs/f'{alias}.md').write_text(rendered,encoding='utf-8',newline='\n')
    assert sum(len(meta[x]['steps']) for x in BLIND_IDS)==116
    assert sum(len(meta[x]['steps']) for x in BCP_IDS)==106
    assert {a for a,v in meta.items() if v['termination']=='context_full'}==CONTEXT_FULL
    assert all(any(s['submitted'] for s in k['steps'])==k['submitted'] for k in meta.values())
    truth={a:{str(s['step']):[] for s in meta[a]['steps']} for a in IDS}
    original=BLIND/'claude_blind_labels.tsv'
    rejudged=PRIOR/'CLAUDE_REJUDGED_5TRAJ.tsv'
    sources.extend([original,rejudged])
    revision=csv_rows(rejudged)
    overridden={x['trajectory'] for x in revision}
    for row in csv_rows(original):
        if row['trajectory'] not in overridden:
            truth[row['trajectory']][row['step']].append(row['mechanism'])
    for row in revision:
        truth[row['trajectory']][row['step']]=row['mechanisms'].split('、') if row['mechanisms'] else []
    for name in ('IDEAL_LABELS','HOLDOUT_LABELS'):
        path=HOME/'chain-ideal-v10-20261126'/f'{name}.internal.json'
        sources.append(path)
        for a,labels in read(path)['labels'].items():
            assert set(labels)==set(truth[a])
            truth[a]=labels
    assert all(set(tags)<=set(prompt['valid_mechanisms']) for case in truth.values() for tags in case.values())
    shutil.copyfile(old_prompt,ROOT/'PROMPT_V11.json')
    write(ROOT/'PROMPT_V12.json',revise_prompt(prompt))
    assert digest(old_prompt)==digest(ROOT/'PROMPT_V11.json')
    shutil.copyfile(cards,ROOT/'KEY_TURNS_20.md')
    write(ROOT/'INPUTS_20_META.json',meta)
    write(ROOT/'TRUTH_20.internal.json',truth)
    write(ROOT/'SOURCE_SHA256.json',{str(path):digest(path) for path in sources})
    print('222 steps; omitted before:',sum(v['before_hits'] for v in meta.values()),'/ 202')


if __name__=='__main__':
    main()
