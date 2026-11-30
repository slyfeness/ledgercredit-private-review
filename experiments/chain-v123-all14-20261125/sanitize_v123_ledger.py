from pathlib import Path
from ast import dump, parse, FunctionDef
from hashlib import sha256

root=Path.cwd()
ledger=root/"ledger_v123.py"
src=ledger.read_bytes().decode("utf-8")
old=next(line for line in src.splitlines() if line.strip().startswith("('") and "~" in line and "Golds shorter than 2 words" in line)
new=src.replace(old,"    (full name or adjacent first and last words). Golds shorter than 2 words are not")
assert old not in new
def without_doc(text):
    tree=parse(text)
    fn=next(x for x in tree.body if isinstance(x,FunctionDef) and x.name=="gold_hit")
    assert isinstance(fn.body[0].value.value,str)
    fn.body.pop(0)
    return dump(tree)
assert without_doc(src)==without_doc(new)
public=root/"public_safe"
public.mkdir(exist_ok=True)
(public/ledger.name).write_bytes(new.encode("utf-8"))
publisher=root/"publish_v123_public.py"
script=publisher.read_text(encoding="utf-8")
oldpath='files["ledger_v123.py"]=(root/"ledger_v123.py").read_bytes()'
newpath='files["ledger_v123.py"]=(root/"public_safe"/"ledger_v123.py").read_bytes()'
assert oldpath in script or newpath in script
publisher.write_bytes(script.replace(oldpath,newpath).encode("utf-8"))
print("Public ledger docstring-only change",sha256((public/ledger.name).read_bytes()).hexdigest())
