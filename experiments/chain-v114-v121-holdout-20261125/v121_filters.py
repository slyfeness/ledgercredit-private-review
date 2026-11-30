"""v12.1 filtering and answer-name checks on model-visible source text."""
from pathlib import Path
import re
import sys
import unicodedata

local = Path(__file__).resolve().parent.parent/"chain-v12-20261124"
if local.is_dir():
    sys.path.append(str(local))
from v12_rules import select_sentences


def select_for_targets(docs,names,context_names,conditions):
    concrete=[n.strip() for n in names if isinstance(n,str) and n.strip() and n.strip()!="未知"]
    if len(concrete)==len(names) and concrete:
        return select_sentences(docs,concrete+context_names,conditions)
    return docs,[{"docid":doc["docid"],"mode":"unknown_unfiltered",
                  "kept_ids":[r["id"] for r in doc["sentences"]],"discarded_ids":[]} for doc in docs]


def normalized_name(text):
    text=unicodedata.normalize("NFKC",text).casefold()
    return " ".join(re.findall(r"[^\W_]+",text))


def ground_answer(answer,sources):
    if not isinstance(answer,str) or not answer.strip():
        return None
    name=normalized_name(answer)
    if not name:
        return None
    left="" if "\u3400" <= name[0] <= "\u9fff" else r"(?<!\w)"
    right="" if "\u3400" <= name[-1] <= "\u9fff" else r"(?!\w)"
    pattern=re.compile(left+re.escape(name)+right)
    for kind,texts in sources.items():
        if any(pattern.search(normalized_name(s)) for s in texts if isinstance(s,str)):
            return kind
    return None
