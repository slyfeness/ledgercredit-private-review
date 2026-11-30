"""Check frozen inputs and add literal gold markers to new-document headings only."""
import ast
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import unicodedata

ROOT = Path(__file__).resolve().parent
HOME = ROOT.parent
OLD = HOME / 'chain-local-e2e-v12-20traj-20261129'
BLIND = HOME / 'chain-e2e-v13-truth-fresh10-20261129'
PLAN = HOME / 'chain-e2e-v13-plan-20261129'
CARD20 = HOME / 'chain-e2e-v12-plan-20261129' / 'KEY_TURNS_20.md'
INPUT_MANIFEST = '8def35c226e5ecc3d9c2e995bb1b6386f94640386ad17eeca7806d434554e8ac'
PROMPT_R4 = 'e21e1ba2e8abfac3db0c38e184b5094923e6ffb82c9c36ec1f7b836ad024cc75'
TRUTH_HASHES = {'TRUTH_FRESH10.internal.json':'7b00e28b4ef996727d1fe46f76a61c7f62ce244b32597ab319e8720e92e0b439',
 'TRUTH_FRESH10_NOTES.tsv':'4b81fa8bd28af6ec9db5a4bc251020f07349451eed290171eb3ccb507960d277',
 'KEY_TURNS_FRESH10.md':'20e043fb5252e07df447d8e6e26bc17f4661159690befb37aaad44543d874106'}
MARK = '（含标准答案字样）'
PERSON = re.compile(r"^(?:who\b|what (?:is|was) (?:the )?name of\b)|\b(?:what|which) (?:[a-z-]+ ){0,3}(?:person|author|actor|actress|director|artist|politician|player|singer|musician|individual|man|woman)\b", re.I)
NUMBER = re.compile(r'^[+\-−~≈$€£]?\s*(?:\d[\d,. /:\-–]*)(?:\s*(?:%|[km]|th|st|nd|rd|million|billion|years?|days?|dollars?|USD|km|miles?))?$', re.I)

from prepare_v12 import digest, read, write
from run_v12 import verify


def plain(s):
    return unicodedata.normalize('NFKC', s).strip()


def answer_policy(gold, question):
    aliases, skips = [], {}
    for raw in dict.fromkeys(gold):
        assert isinstance(raw,str)
        value = plain(raw)
        if len(value) <= 3:
            skips[raw] = '长度≤3'
        elif NUMBER.fullmatch(value) or not re.search(r'[A-Za-z]',value):
            skips[raw] = '数字类或无英文字母'
        else:
            aliases.append(value)
    return aliases, skips


def matched_aliases(text, aliases, shorten):
    result = []
    for name in aliases:
        parts = name.split()
        form = [parts]
        if shorten and len(parts) > 2:
            form.append([parts[0],parts[-1]])
        if any(re.search(r'(?<!\w)'+r'\s+'.join(map(re.escape,words))+r'(?!\w)', plain(text),re.I) for words in form):
            result.append(name)
    return result


def annotate(text, steps, aliases, shorten):
    lines = text.splitlines(keepends=True)
    i, hits = 0, []
    for step in steps:
        number = step['step']
        anchor = f'## 步 {number}'
        while i < len(lines) and lines[i].rstrip('\r\n') != anchor:
            i += 1
        if i == len(lines):
            raise ValueError(f'Missing step {number}.')
        i += 1
        for d in step['docs']:
            tag = '（新文档）' if d['new'] else f'（第{d["first_step"]}步已返回，内容略）'
            heading = f'### 文档 {d["doc"]} {d["title"]} {tag}'
            header_lines = heading.splitlines()
            while i < len(lines):
                line = lines[i].rstrip('\r\n')
                if [x.rstrip("\r\n") for x in lines[i:i+len(header_lines)]] == header_lines:
                    break
                if re.fullmatch(r'## 步 \d+',line):
                    raise ValueError(f'DocID {d["doc"]} missing in step {number}.')
                i += 1
            if i == len(lines):
                raise ValueError(f'Missing DocID {d["doc"]} in step {number}.')
            i += len(header_lines) - 1
            body = d.get('text') or ''
            matched = matched_aliases(body, aliases, shorten) if d['new'] else []
            if matched:
                lines[i] = header_lines[-1] + MARK + lines[i][len(header_lines[-1]):]
                hits.append(dict(step=number,docid=d['doc'],matched_aliases=matched))
            i += 1
            if d['new'] and body.strip():
                body_lines = body.splitlines(keepends=True)
                if any(lines[i+j].rstrip('\r\n') != v.rstrip('\r\n') for j,v in enumerate(body_lines)):
                    raise ValueError(f'Body differs for {d["doc"]} in step {number}.')
                i += len(body_lines)
    return ''.join(lines), hits


def header(markdown, label):
    return next(x[len(label):].strip() for x in markdown.splitlines() if x.startswith(label))


def gold_value(value):
    if value.startswith('['):
        row = ast.literal_eval(value)
        if isinstance(row,list) and all(isinstance(x,str) for x in row):
            return row
        raise ValueError('Unrecognized list gold.')
    return [value]


def schedule(cases):
    groups = []
    for cohort, backend, arm, use_marker, passes in [
        ('fresh','qwen27b','v12',False,(1,2)),
        ('fresh','qwen27b','r4_marked',True,(1,2)),
        ('fresh','qwen27b','r4_unmarked',False,(1,)),
        ('fresh','deepseek','r4_marked',True,(1,)),
        ('orig','qwen27b','r4_marked',True,(1,2)),
    ]:
        prefix = 'fresh10' if cohort=='fresh' else 'orig20'
        for n in passes:
            groups.append(dict(name=f'{prefix}_{backend}_{arm}_pass{n}',cohort=cohort,backend=backend,
                               version='12' if arm=='v12' else '13',marked=use_marker,cases=cases[cohort]))
    return groups


def main():
    seal = read(BLIND/'SEAL.json')
    assert seal['files'] == TRUTH_HASHES
    assert datetime.fromisoformat(seal['sealed_utc']).isoformat() == '2026-11-29T17:02:41+00:00'
    assert all(digest(BLIND/k) == v for k,v in TRUTH_HASHES.items())
    assert seal['inputs_sha256sums_sha256'] == digest(ROOT/'FRESH10_INPUTS/SHA256SUMS') == INPUT_MANIFEST
    assert digest(PLAN/'PROMPT_V13.json') == PROMPT_R4
    verify(ROOT/'FRESH10_INPUTS','SHA256SUMS')
    verify(OLD,'INFERENCE_SHA256SUMS')
    assert len(re.findall(r'K\d+\s*[：:]',CARD20.read_text(encoding='utf-8-sig'))) == 43
    assert len(re.findall(r'K\d+\s*[：:]',(BLIND/'KEY_TURNS_FRESH10.md').read_text(encoding='utf-8-sig'))) == 30
    for name, source in [('PROMPT_V12.json',OLD),('PROMPT_V13.json',PLAN)]:
        target = ROOT/name
        if not target.exists():
            shutil.copyfile(source/name,target)
        assert digest(target)==digest(source/name)
    paths = {'fresh': (ROOT/'FRESH10_INPUTS', ROOT/'FRESH10_INPUTS_MARKED', ROOT/'FRESH10_INPUTS/FRESH10_INPUTS_META.json'),
             'orig': (OLD/'INPUTS_20', ROOT/'ORIG20_INPUTS_MARKED', OLD/'INPUTS_20_META.json')}
    receipt, counts, hashes = {}, {}, {}
    for cohort,(source,target,index) in paths.items():
        data = read(index)
        target.mkdir(exist_ok=True)
        counts[cohort],hashes[cohort] = {},{}
        for case,row in data.items():
            original = source/f'{case}.md'
            raw = original.read_bytes().decode('utf-8')
            question = row.get('question') or header(raw,'题目: ')
            primary = row.get('reference_answer') or header(raw,'标准答案: ')
            gold = gold_value(primary) if isinstance(primary,str) else primary
            gold = list(dict.fromkeys([*gold,*(row.get('reference_aliases') or [])]))
            aliases, skips = answer_policy(gold,question)
            person = PERSON.search(question) is not None
            marked,hits = annotate(raw,row['steps'],aliases,person)
            assert marked.count(MARK)-raw.count(MARK)==len(hits)
            assert marked.replace(MARK,'')==raw if MARK not in raw else marked.count(MARK)==raw.count(MARK)+len(hits)
            dest = target/f'{case}.md'
            dest.write_bytes(marked.encode('utf-8'))
            receipt[case] = dict(gold=gold, eligible=bool(aliases), decision='marked' if hits else 'eligible_no_hit' if aliases else 'skipped',
                reason='new document body literal match' if hits else 'no literal hit in new document bodies' if aliases else 'no qualifying aliases',
                aliases=aliases, skipped_aliases=skips, allow_person_first_last=person, hits=hits,
                source_sha256=digest(original), marked_sha256=digest(dest))
            counts[cohort][case]=len(row['steps'])
            hashes[cohort][case] = dict(unmarked=digest(original),marked=digest(dest))
        (target/'SHA256SUMS').write_text(''.join(f'{receipt[k]["marked_sha256"]}  {k}.md\n' for k in sorted(data)),encoding='ascii',newline='\n')
    assert [(len(x),sum(x.values())) for x in counts.values()]==[(10,113),(20,222)]
    matrix=schedule(counts)
    assert sum(len(g['cases']) for g in matrix if g['backend']=='qwen27b')==90
    assert sum(len(g['cases']) for g in matrix if g['backend']=='deepseek')==10
    write(ROOT/'R4_MATRIX.json',dict(matrix=matrix,input_sha256=hashes, prompt_sha256={
        '12':digest(ROOT/'PROMPT_V12.json'),'13':PROMPT_R4},sealed_input_manifest_sha256=INPUT_MANIFEST))
    write(ROOT/'GOLD_MARKER_RECEIPT.json',dict(cases=receipt, key_cards_sha256={
        'fresh':TRUTH_HASHES['KEY_TURNS_FRESH10.md'],'orig':digest(CARD20)}, truth_seal_sha256=digest(BLIND/'SEAL.json')))
    print('R4 sealed',len(receipt),'cases;',sum(bool(row['hits']) for row in receipt.values()),'cases with markers;',sum(len(row['hits']) for row in receipt.values()),'marked documents.')

if __name__=='__main__':
    main()
