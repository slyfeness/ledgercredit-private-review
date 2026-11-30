from hashlib import sha256
from pathlib import Path
import json

EXPECTED_TYPES="8f9a986e38390b7f454196ef72a3dcbd320872155895245ce687246e49ee8c55"


def load_types(root,ids):
    path=root/"ANSWER_TYPES_holdout.json"
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=EXPECTED_TYPES:
        raise ValueError("ANSWER_TYPES_holdout.json SHA-256 mismatch")
    value=json.loads(raw)
    if set(value)-{"note"}!=set(ids) or not all(isinstance(value[q],str) and value[q].strip() for q in ids):
        raise ValueError("Unexpected holdout answer-type roster")
    return {q:value[q] for q in ids}
