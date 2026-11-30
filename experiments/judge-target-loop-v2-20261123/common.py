"""Independent annotation records and deterministic temporal derivations."""
from collections import defaultdict
import re
import unicodedata


def require(ok, message):
    if not ok:
        raise ValueError(message)


def result_snippets(items):
    out = []
    for row in items[:5]:
        title, snippet = row.get("title") or "", row.get("snippet") or ""
        if not title:
            match = re.match(r"^Title:[ \t]*(.+?)(?:\r?\n|$)", snippet, re.IGNORECASE)
            if match:
                title = match[1]
        out.append({"title":title[:240], "snippet":snippet[:1200]})
    return out

