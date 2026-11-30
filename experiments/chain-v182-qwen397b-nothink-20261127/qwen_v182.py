"""Loopback-only Qwen Judge transport and five synthetic acceptance requests."""
import json
from pathlib import Path
from threading import Event, Lock
from urllib.parse import urlsplit

MODEL = "Qwen3.5-397B-A17B-GPTQ-Int4"
SAMPLING = dict(temperature=0, seed=2026112004, max_tokens=2048,
                response_format={"type": "json_object"}, chat_template_kwargs={"enable_thinking": False})


def wire(prompt, body):
    return dict(model=MODEL, **SAMPLING, messages=[
        {"role": "system", "content": prompt},
        {"role": "user", "content": json.dumps(body, ensure_ascii=False)},
    ])


def transport(endpoint):
    from judge import HttpJudgeClient, HttpJudgeConfig
    url = urlsplit(endpoint)
    assert (url.scheme, url.hostname, url.path) == ("http", "127.0.0.1", "/v1")
    assert url.port and not (url.username or url.password or url.query or url.fragment)
    return HttpJudgeClient(HttpJudgeConfig(endpoint, MODEL, timeout_seconds=180, enabled=True))


def reasoning_checks(attempt):
    if attempt["http_status"] != 200:
        return {}
    try:
        choice = json.loads(attempt["raw_response"])["choices"][0]
        message = choice["message"]
    except (ValueError, TypeError, KeyError, IndexError):
        return {}
    content = message.get("content")
    return dict(reasoning_empty=not message.get("reasoning"),
                reasoning_content_empty=not message.get("reasoning_content"),
                think_tag_free=not (isinstance(content, str) and
                                    ("<think>" in content.lower() or "</think>" in content.lower())))


def policy_error(attempt):
    checks = reasoning_checks(attempt)
    if checks and not all(checks.values()):
        return "thinking_observed"
    tokens = attempt["output_tokens"]
    if type(tokens) is int and tokens > 1200:
        return "completion_tokens_over_1200"
    return None


class GuardedClient:
    def __init__(self, endpoint, save, work):
        self.online = transport(endpoint)
        self.stop = Event()
        self.lock = Lock()
        self.save = save
        self.work = work

    def complete(self, request):
        if self.stop.is_set():
            raise RuntimeError("Judge stopped after the no-thinking runtime guard failed.")
        assert request["chat_template_kwargs"] == {"enable_thinking": False}
        assert "reasoning_effort" not in request
        attempt = self.online.complete(request)
        failure = policy_error(attempt)
        if failure:
            with self.lock:
                if not self.stop.is_set():
                    self.stop.set()
                    self.save(self.work/"GUARD_FAIL.json", dict(reason=failure, attempt=attempt))
            raise RuntimeError(f"Judge stopped immediately: {failure}")
        return attempt


def smoke(endpoint, folder, control, save):
    import concurrent.futures
    cond = [{"id":"c1","text":"机构在1998年开放"},{"id":"A","text":"机构名称"}]
    fact = dict(id="E1", doc="archive:4", object="Nera Institute", quote="The institute opened in 1998.",
                conditions=[dict(id="c1",effect="支持")], source_step=1, source="本步新文档")
    doc = dict(id="archive:4",sentences=[dict(id="S1",text="Nera Institute"),
               dict(id="S2",text="The institute opened in 1998.")])
    think = [dict(id="N1",text="Nera Institute opened in 1998, so this condition matches.")]
    tests = [
        ("T",dict(conditions=cond,queries=["Nera Institute opened 1998"],prior=[])),
        ("D",dict(conditions=cond,step_query=dict(searches=["Nera Institute"],opens=[]),document=doc)),
        ("D",dict(conditions=cond,step_query=dict(searches=[],opens=[dict(doc="archive:4",offset=2)]),document=doc)),
        ("Q",dict(asked=dict(description="机构名称",answer_type="机构"),conditions=cond,
                  ledger=dict(bet=None,confirmed=[],rejected=[],conflicts=[]),evidence=[fact],
                  thinking=think,submitted=[])),
        ("V",dict(conditions=cond,object="Nera Institute",reason="different opening date",
                  context=[dict(id="N1",text="A second record says 2002."),
                           dict(id="N2",text="Nera Institute is excluded.")],facts=[fact])),
    ]
    client = transport(endpoint)

    def check(item):
        kind, body = item
        version = "182" if kind == "D" else "181"
        prompt = (control/f"prompt_v{version}_{kind}.txt").read_text(encoding="utf-8")
        attempt = client.complete(wire(prompt, body))
        properties = reasoning_checks(attempt)
        passed = (attempt["http_status"] == 200 and attempt["finish_reason"] == "stop"
                  and isinstance(attempt["parsed"], dict) and bool(properties) and all(properties.values())
                  and type(attempt["output_tokens"]) is int and policy_error(attempt) is None)
        return dict(kind=kind, passed=passed, **properties, attempt=attempt)

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(check, tests))
    tokens = [r["attempt"]["output_tokens"] for r in rows]
    mean = sum(tokens)/5 if all(type(t) is int for t in tokens) else None
    passed = sum(r["passed"] for r in rows)
    go = passed == 5 and mean is not None and mean < 500
    save(folder/"SMOKE.json",dict(passed=passed,expected=5,mean_completion_tokens=mean,gate_passed=go,cases=rows))
    if not go:
        raise RuntimeError("The five no-thinking smoke requests did not pass.")
