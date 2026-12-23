import re
ANSWER_TAG = re.compile(r"</?answer>|</?think>")

def candidate_answer(message):
    if message["role"] != "assistant":
        return ""
    body = message.get("content") or ""
    latest = ""
    start = None
    for match in ANSWER_TAG.finditer(body):
        tag = match.group()
        if tag == "<answer>":
            start = match.end()
        elif tag == "</answer>":
            if start is not None:
                latest = body[start:match.start()].strip()
            start = None
        else:
            start = None
    return latest

