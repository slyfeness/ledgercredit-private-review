"""Make a public ledger copy with the private-name example removed."""
from ast import FunctionDef, dump, parse
from pathlib import Path

source = Path("ledger_v134.py").read_bytes().decode("utf-8")
line = next(s for s in source.splitlines() if s.strip().startswith("('") and "~" in s
            and "Golds shorter than 2 words" in s)
sanitized = source.replace(line, "    (full name or adjacent first and last words). Golds shorter than 2 words are not")
def without_example(text):
    body = parse(text)
    fn = next(n for n in body.body if isinstance(n, FunctionDef) and n.name == "gold_hit")
    assert isinstance(fn.body[0].value.value, str)
    fn.body.pop(0)
    return dump(body)

assert without_example(source) == without_example(sanitized)
dest = Path("public_safe/ledger_v134.py")
dest.parent.mkdir(exist_ok=True)
dest.write_bytes(sanitized.encode("utf-8"))
