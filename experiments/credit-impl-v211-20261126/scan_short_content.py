"""Read-only private scan; output identifiers and hashes, never matched text."""
import ast
from collections import Counter
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
sys.dont_write_bytecode = True
import tokenize
import unicodedata

TASK = Path(__file__).resolve().parent
REPO = Path(sys.argv[1])
BASE = '52daf61'
sys.path.insert(0, str(TASK / 'reference'))
spec = importlib.util.spec_from_file_location('short_content_private_loader', TASK/'reference'/'test_credit_v2.py')
loader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loader)
_, golds = loader.groups()
state = Path(loader.STATE)
qids = sorted([d.name.split('__')[0] for d in state.iterdir() if d.is_dir()], key=int)
assert len(qids) == 44


def norm(value):
    return ''.join(c.lower() for c in unicodedata.normalize('NFKC', value) if c.isalnum())


needles = {}
def add(qid, field, value, kind='complete'):
    if not isinstance(value, str) or not value.strip():
        return
    normalized = norm(value)
    if not normalized:
        return
    needles[(qid, field, normalized, kind)] = value.strip()


for qid in qids:
    add(qid, 'gold', golds[qid])
    for variant in ('a', 'b'):
        path = state / (qid+'__rep1') / (variant+'.jsonl')
        if not path.exists():
            continue
        for line in path.read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            queries = row['record'].get('query', [])
            queries = queries if isinstance(queries, list) else queries.split(' | ')
            for query in queries:
                add(qid, 'query', query)
            call = row['calls']['Q1']
            call = call[0] if isinstance(call, list) else call
            for attempt in call['attempts']:
                payload = json.loads(attempt['receipt']['request']['messages'][1]['content'])
                add(qid, 'question', payload['题目原文'])
                for condition in payload['条件清单']:
                    text = condition['text']
                    field = 'condition.'+condition['id']
                    add(qid, field, text)
                    words = re.findall(r"[\w'-]+", text)
                    for width in (3, 5, 8):
                        for start in range(max(0, len(words)-width+1)):
                            phrase = ' '.join(words[start:start+width])
                            if len(norm(phrase)) >= 12:
                                add(qid, field, phrase, 'word_fragment_'+str(width))
                    for fragment in re.findall(r'[\u3400-\u9fff]{4,}', text):
                        for start in range(max(1, len(fragment)-5)):
                            add(qid, field, fragment[start:start+6], 'han_fragment')


files = subprocess.check_output(['git','diff','--name-only',BASE],cwd=REPO,text=True).splitlines()
files += subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=REPO,text=True).splitlines()
files = sorted(set(files))
hits, file_counts = [], {}
for filename in files:
    path = REPO / filename
    if not path.is_file():
        continue
    source = path.read_text(encoding='utf-8-sig')
    lines = source.splitlines()
    sections = []
    if path.suffix == '.py':
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                sections.append((node.lineno, getattr(node,'end_lineno',node.lineno), node.value, 'string_literal'))
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.COMMENT:
                sections.append((token.start[0],token.end[0],token.string,'comment'))
    else:
        sections = [(i,i,line,'documentation') for i,line in enumerate(lines,1)]
    file_counts[filename] = {'string_or_comment_sections':len(sections), 'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    seen = set()
    for first,last,text,section_type in sections:
        normalized = norm(text)
        lower = unicodedata.normalize('NFKC',text).casefold()
        for (qid,field,needle,kind),value in needles.items():
            if needle not in normalized:
                continue
            # Short single words require whole-word equality, avoiding identifier
            # substrings such as a country abbreviation in a generic variable.
            if len(needle) <= 4 and re.fullmatch(r'[A-Za-z0-9]+', value):
                if not re.search(r'(?<![\w])'+re.escape(value.casefold())+r'(?![\w])', lower):
                    continue
            locator = first
            for number in range(first,min(last,len(lines))+1):
                if needle in norm(lines[number-1]):
                    locator = number
                    break
            identity = (filename,locator,qid,field,kind)
            if identity in seen:
                continue
            seen.add(identity)
            hits.append(dict(file=filename,line=locator,end_line=last,qid=qid,field_type=field,
                match_type=kind,container_type=section_type,normalized_length=len(needle),
                source_value_sha256=hashlib.sha256(value.encode('utf-8')).hexdigest()))

result = dict(base_commit=BASE, head_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
    scope='working-tree contents of all changed files; all string literals, comments and documentation, no minimum full-field length',
    trajectory_count=len(qids),files_scanned=len(file_counts),
    source_needle_counts=dict(Counter(field.split('.')[0] for _,field,_,_ in needles)),
    conditions_fragment_policy='all 3/5/8-word windows with >=12 normalized characters, plus Han fragments',
    match_count=len(hits), matches=hits,file_hashes=file_counts,
    caveat='matches are candidate content overlap; common generic vocabulary may be a false positive; no source content is emitted')
destination=TASK/'private_tests'/'results'/'short_content_scan.json'
destination.parent.mkdir(exist_ok=True,parents=True)
destination.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({key:result[key] for key in ('head_commit','trajectory_count','files_scanned','source_needle_counts','match_count')},ensure_ascii=False))
for hit in hits:
    print(json.dumps({key:hit[key] for key in ('file','line','qid','field_type','match_type','normalized_length')},ensure_ascii=False))
