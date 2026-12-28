from prepare import *
assert sha(pr.encode())=='9e9f8e83f30d32ec240c073245c374ae8f95a8f6accf57d1e80c1528c59c10e9'
assert sha(P('PROMPT_P5_B.md').read_bytes())=='bb359b891aae7c964a2fca02180bfcdc285fcd5559d98726ff1658ad77c57557'
assert for_a('x\n\n请按照要求逐Stage完成四类事件标注。')=='x'
