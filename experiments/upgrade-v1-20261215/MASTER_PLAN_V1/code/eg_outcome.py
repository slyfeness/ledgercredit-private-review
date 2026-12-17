"""EG outcome only. Evidence remains explicitly synthetic. No raw question or gold in diagnostics."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
import json
import os
import re

MODEL = "Qwen3.8-27B"
FIG6_SHA = "d06d1c34ae6ec8bcbd693420f951c4d9388d4cae0036b2a59fa8bfe5ffe858bf"


def template():
    raw = Path(__file__).with_name("fig6.txt").read_bytes()
    if sha256(raw).hexdigest() != FIG6_SHA:
        raise RuntimeError("Unexpected EG Appendix F template")
    return raw.decode()


def parse(reply):
    # Match only a labelled verdict, not words mentioned in the reasoning.
    if not isinstance(reply, str):
        return None
    rows = [line.strip().replace("**", "").replace(chr(96), "") for line in reply.splitlines()]
    labels = [line for line in rows if re.match(r"^correct\s*[:：]", line, re.I)]
    if len(labels) != 1:
        return None
    m = re.fullmatch(r"""correct\s*[:：]\s*['"‘“]?(yes|no)['"’”]?[.]?""", labels[0], re.I)
    return int(m[1].lower() == "yes") if m else None


def final_body(batch, i, tokenizer):
    # Qwen3.5 pre-fills <think>. If it never closes, no text is safe to send.
    audit = batch.non_tensor_batch["sampled_rollout_audit"][i]
    r = audit["rounds"][-1]
    start, n = r["offset"], r["sampled"]
    ids = batch.batch["responses"][i, start:start+n].tolist()
    if not n or len(ids) != n or not batch.batch["response_mask"][i, start:start+n].all():
        raise ValueError("final assistant span mismatch")
    endings = [tokenizer.convert_tokens_to_ids(x) for x in ("<|im_end|>", "<|endoftext|>")]
    if ids[-1] in endings:
        ids.pop()
    if any(k in endings for k in ids):
        raise ValueError("nonterminal EOS: old rollout cannot be used")
    raw = tokenizer.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False)
    _, closed, body = raw.rpartition("</think>")
    if not closed or "<think>" in body:
        return ""
    return body


WORKERS = 32

def reply(choice, parser):
    from judge_d import from_choice, tokenizer
    ids = choice["token_ids"]
    tok = tokenizer()
    if tok.token_to_id("</think>") in ids:
        return from_choice(choice, parser)[0]
    if choice["message"].get("reasoning") or choice["message"].get("reasoning_content"):
        raise RuntimeError("EG Judge unexpectedly split reasoning")
    if not ids or choice["finish_reason"] != "stop":
        return ""
    if ids[-1] in (tok.token_to_id("<|im_end|>"), tok.token_to_id("<|endoftext|>")):
        ids = ids[:-1]
    return tok.decode(ids, skip_special_tokens=False)


def local_client(parser=parse):
    base = urlsplit(os.environ["CW_JUDGE_URL"])
    if (base.scheme != "http" or base.hostname != "127.0.0.1" or
            base.path.rstrip("/") != "/v1" or base.port in (None, 8000) or
            os.environ.get("CW_JUDGE_MODEL") != MODEL):
        raise ValueError("expected a loopback-only EG Judge, distinct from retrieval")
    def request(prompt):
        payload = {"model": MODEL, "temperature": 0.0,
                   "messages": [{"role": "user", "content": prompt}]}
        payload.update(return_token_ids=True, chat_template_kwargs={"enable_thinking": False})
        conn = HTTPConnection("127.0.0.1", base.port, timeout=None)
        try:
            conn.request("POST", "/v1/chat/completions", json.dumps(payload).encode(),
                         {"Content-Type": "application/json"})
            res = conn.getresponse()
            if res.status != 200:
                raise HTTPException(str(res.status))
            response = json.loads(res.read())
            return reply(response["choices"][0], parser)
        finally:
            conn.close()
    return request


def ask(prompt, request):
    errors = []
    for _ in range(4):
        try:
            result = parse(request(prompt))
        except (OSError, HTTPException, KeyError, IndexError, TypeError, json.JSONDecodeError):
            errors.append("request_or_schema")
            continue
        if result is not None:
            return result, errors
        errors.append("parse")
    return None, errors


def adjudicate(batch, tokenizer, step, dp, request=None):
    import torch
    from fast_final_hooks import eg_placeholder
    prompt = template()
    if request is None:
        request = local_client()
    def run(i):
        data = batch.non_tensor_batch
        failure = data["sampled_rollout_audit"][i].get("tool_fault")
        if failure:return None,[failure]
        question = data["extra_info"][i]["question"]
        target = data["reward_model"][i]["ground_truth"]["target"]
        # MuSiQue preparation stores the canonical answer first, then aliases.
        gold = target if isinstance(target, str) else target[0]
        if not isinstance(question, str) or not isinstance(gold, str) or not gold:
            raise ValueError("missing question or answer")
        body = final_body(batch, i, tokenizer)
        return ask(prompt.format(question=question, response=body, correct_answer=gold), request)
    t = monotonic()
    with ThreadPoolExecutor(max_workers=min(len(batch), WORKERS)) as pool:
        results = list(pool.map(run, range(len(batch))))
    reasons=[None if s is not None else (e[0] if e[0] in ("timeout","tool_failure") else "judge_unrecoverable") for s,e in results]
    audit = {"step": int(step), "seconds": monotonic()-t, "prompt_sha256": FIG6_SHA,
             "enable_thinking":False, "workers":WORKERS, "read_timeout":None, "evidence":"PLACEHOLDER", "model":MODEL,
             "attempts": sum(len(e)+int(s is not None) for (s,e),reason in zip(results,reasons) if reason not in ("timeout","tool_failure")),
             "causes":dict(Counter(filter(None,reasons))),
             "excluded": [i for i,(s,e) in enumerate(results) if s is None],
             "rows":[{"row":i,"outcome":s,"errors":e} for i,(s,e) in enumerate(results)]}
    path = Path(os.environ["GO2_CASE"]) / f"eg-outcome-{step}.json"
    record_start = monotonic()
    scores = torch.tensor([[s if s is not None else 0.] for s,_ in results], dtype=torch.float32)
    eg_placeholder(batch, scores)
    for a,reason in zip(batch.non_tensor_batch['eg_annotation'],reasons,strict=True):
        a["exclusion"]=reason
    audit["placeholder_s"]=monotonic()-record_start
    audit["devices"]=sorted({str(x.device) for x in batch.batch.values() if isinstance(x,torch.Tensor)})
    path.write_text(json.dumps(audit, indent=2)+"\n")
    return batch
