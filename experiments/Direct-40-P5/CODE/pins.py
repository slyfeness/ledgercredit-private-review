import json,hashlib,pathlib
files={h:{'system':f'PROMPT_P5_{h}.md','sha256':hashlib.sha256(pathlib.Path(f'PROMPT_P5_{h}.md').read_bytes()).hexdigest()} for h in 'AB'}
assert [v['sha256'] for v in files.values()]==['9e9f8e83f30d32ec240c073245c374ae8f95a8f6accf57d1e80c1528c59c10e9','bb359b891aae7c964a2fca02180bfcdc285fcd5559d98726ff1658ad77c57557']
pathlib.Path('VERIFY/PROMPTS.json').write_text(json.dumps(files,indent=2))
