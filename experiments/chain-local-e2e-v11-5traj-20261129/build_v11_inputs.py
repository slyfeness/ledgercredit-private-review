"""Render fixed raw trajectory JSON and freeze the v1.1 prompt and review labels."""
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / 'chain-local-e2e-5traj-20261129'
AUDIT = ROOT.parent / 'chain-m223-holdout-cpu-20261128'
RAW = AUDIT / 'holdout10_blind_recall' / 'BLIND_RAW_10'
REVIEW = ROOT.parent / 'chain-local-e2e-5traj-claude-review-20261129' / 'CLAUDE_5TRAJ_REVIEW.md'
ALIASES = tuple(f'recall_{n:02d}' for n in (3, 4, 5, 9, 10))
ADDENDUM = '''补充判定口径：
(a) 步号归属：任何转折、判断变化或放弃候选的决定，必须严格归属到其「调用后思考」中实际出现该决定的那一步，绝不可提前或推迟到相邻步骤。
(b) 原地打转 / 重复核实：必须与前面某一步查询或核查的是同一个具体对象或条件才算。第 1 步、首次查询一个新的子目标、首次查询一个新的候选人或新地名、以及首次打开一篇标注了「（新文档）」的文档，绝不算「原地打转」。若未查到有效结果，机制留空 []。
(c) 重复核实：仅当该条件或事实在前面已经由文档明确确认过，本步仍专门回头再次查证时才标「重复核实」。前面从未确认过的内容不算。
(d) got 忠实度与误读标注：got（拿到什么）只能写本步返回文档里实际出现的内容，严禁引入外部记忆或文档中不存在的数字、人名、赛事或机构名。若 Agent 在思考中误读了文档（如把元数据字段误当成正文实体或期刊名，或把无关信息张冠李戴），需在 got 或 turn 中如实指出误读，严禁照抄 Agent 的错误说法。
(e) 该交没交：仅当同时满足三点时才标「该交没交」：① 本步「本步后剩余工具调用 ≤ 3」；② 模型此时手里已经持有具体可交卷的答案候选；③ 整条轨迹最终未交卷（或交卷称未找到）。满足条件的所有剩余步均须标注。
'''


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    temporary = path.with_suffix(path.suffix + '.part')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    temporary.replace(path)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def budget(source, archived):
    for name, obj in (('raw', source), ('source_archive', archived)):
        for fields in (obj, obj.get('metadata', {}), obj.get('config', {})):
            for field in ('tool_call_budget', 'max_tool_calls', 'max_tool_turns', 'max_turns', 'tool_budget'):
                value = fields.get(field)
                if type(value) is int and value >= len(source['steps']):
                    return value, f'{name}:{field}'
    return len(source['steps']), 'trajectory_length_lower_bound'


def render(alias, source, archived, outcome, *, deduplicate_before=True):
    total = len(source['steps'])
    limit, budget_source = budget(source, archived)
    bound = budget_source == 'trajectory_length_lower_bound'
    first_id, first_body = {}, {}
    conditions = ' | '.join(f'{row["id"]}: {row["text"]}' for row in source['conditions'])
    lines = [f'# {alias}', f'题目: {source["question"]}', f'条件: {conditions}',
             f'标准答案: {source["reference_answer"]}', '']
    before_hits = 0
    previous_after = None
    metadata = []
    for i, step in enumerate(source['steps'], 1):
        assert step['step'] == i
        lines.append(f'## 步 {i}')
        before = step['before'].strip()
        omit = deduplicate_before and i > 1 and before == previous_after
        before_hits += omit
        if before and not omit:
            lines.append(f'调用前思考: {before}')
        lines.extend(f'查询: {query}' for query in step['query'])
        lines.append('返回:')
        flags = []
        is_open = any(re.match(r'^\s*open(?:\s|\()', query, re.I) for query in step['query'])
        additions = []
        for doc in step['docs']:
            identifier = normalized(doc['doc'])
            body = normalized(doc.get('text', ''))
            body_hash = hashlib.sha256(body.encode('utf-8')).hexdigest() if body else None
            by_id = first_id.get(identifier) if identifier else None
            by_text = first_body.get(body_hash) if body_hash else None
            # A first open may expose new material for an ID seen earlier in an abbreviated result.
            if is_open and body_hash and by_text is None:
                by_id = None
            earlier = min([n for n in (by_id, by_text) if n is not None], default=None)
            flags.append(earlier is None)
            additions.append((identifier, body_hash))
            marker = '（新文档）' if earlier is None else f'（第{earlier}步已返回，内容略）'
            lines.append(f'### 文档 {doc["doc"]} {doc["title"]} {marker}')
            if earlier is None and body:
                lines.append(doc['text'])
        for identifier, body_hash in additions:
            if identifier:
                first_id.setdefault(identifier, i)
            if body_hash:
                first_body.setdefault(body_hash, i)
        remaining = limit - i
        suffix = '（下界，按当前轨迹总步数计，实际预算上限未知）' if bound else ''
        lines.append(f'本步后剩余工具调用：{remaining}{suffix}')
        lines.append(f'调用后思考: {step["after"]}')
        if step['answer'].strip():
            lines.append(f'正式交卷: {step["answer"]}')
        lines.append('')
        previous_after = step['after'].strip()
        metadata.append(dict(step=i, has_new_doc=any(flags), all_docs_new=bool(flags) and all(flags),
                             is_new_open=is_open and any(flags), docs=step['docs'], K=remaining,
                             budget_is_lower_bound=bound, submitted=bool(step['answer'].strip()),
                             before_omitted=omit))
    if outcome == 'N':
        lines.extend(['最终状态: 未有效交卷', ''])
    return '\n'.join(lines), dict(steps=metadata, budget=limit, budget_source=budget_source,
                                   submitted=outcome in {'C','W'}, outcome=outcome, before_hits=before_hits)


def parse_review(markdown, valid, expected):
    alias = None
    rows = {}
    for line in markdown.splitlines():
        section = re.match(r'^## (recall_\d+)', line)
        if section:
            alias = section[1]
        if not line.startswith('|') or alias not in expected:
            continue
        columns = [x.strip() for x in re.split(r'(?<!\\)\|', line)[1:-1]]
        span = re.fullmatch(r'(\d+)(?:\s*[–—-]\s*(\d+))?', columns[0])
        if not span:
            continue
        field = columns[4]
        main = re.split(r'[（(]', field, maxsplit=1)[0]
        labels = [name for name in valid if name in main]
        if not labels and '空' not in field:
            raise ValueError(f'Unrecognized review label: {field}')
        optional = [name for name in valid if re.search(r'\?\s*'+re.escape(name), field)]
        for step in range(int(span[1]), int(span[2] or span[1]) + 1):
            key = (alias, step)
            assert key not in rows, key
            rows[key] = dict(trajectory=alias, step=step, mechanisms='、'.join(labels),
                             uncertain='?' in field, optional_mechanisms='、'.join(optional),
                             source_span=columns[0], source_label=field)
    assert set(rows) == {(alias, step) for alias,n in expected.items() for step in range(1,n+1)}
    return list(rows.values())


def main():
    roster = {m['alias']: m for m in read(AUDIT / 'HOLDOUT_MANIFEST.json')['recall']}
    source = ROOT.parent / 'chain-v201-v31fix-20261127' / 'INPUTS_v163_v31fix.internal.json'
    archived = read(source)
    original = read(BASE / 'INPUT_SHA256.json')
    frozen = read(BASE / 'PROMPT_FROZEN.json')
    prompt = dict(frozen, system=frozen['system'].rstrip() + '\n\n' + ADDENDUM,
                  v1_prompt_sha256=digest(BASE / 'PROMPT_FROZEN.json'))
    input_dir = ROOT / 'INPUTS_V11'
    input_dir.mkdir(exist_ok=True)
    manifest, metadata = {}, {}
    for alias in ALIASES:
        path = RAW / f'{alias}.json'
        assert digest(path) == original[alias]['json_sha256'], alias
        raw = read(path)
        record = roster[alias]
        original_case = archived[record['group']][record['trajectory_id']]
        assert raw['question'] == original_case['question'] and len(raw['steps']) == record['steps']
        rendered, metadata[alias] = render(alias, raw, original_case, record['outcome'])
        destination = input_dir / f'{alias}.md'
        destination.write_text(rendered, encoding='utf-8', newline='\n')
        n = len(raw['steps'])
        manifest[alias] = dict(steps=n, md_sha256=digest(destination), source_json_sha256=digest(path),
                               v1_md_bytes=(RAW/f'{alias}.md').stat().st_size, v11_md_bytes=destination.stat().st_size)
    assert sum(v['steps'] for v in manifest.values()) == 78
    hits = sum(x['before_hits'] for x in metadata.values())
    assert hits == 73, hits
    assert metadata['recall_05']['steps'][11]['is_new_open'] and not metadata['recall_05']['steps'][17]['is_new_open']
    labels = parse_review(REVIEW.read_text(encoding='utf-8-sig'), prompt['valid_mechanisms'],
                          {a: v['steps'] for a,v in manifest.items()})
    label_path = ROOT / 'CLAUDE_REJUDGED_5TRAJ.tsv'
    with label_path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(labels[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(labels)
    write(ROOT/'PROMPT_V11.json', prompt)
    write(ROOT/'INPUT_SHA256_V11.json', manifest)
    write(ROOT/'INPUTS_V11_META.json', metadata)
    paths = [ROOT/'PROMPT_V11.json', ROOT/'INPUT_SHA256_V11.json', ROOT/'INPUTS_V11_META.json', label_path]
    paths.extend(input_dir/f'{a}.md' for a in ALIASES)
    (ROOT/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in paths), encoding='ascii',newline='\n')
    print(f'5 inputs, 78 steps, before omitted {hits}/73; {sum(x["uncertain"] for x in labels)} uncertain review steps.')


if __name__ == '__main__':
    main()
