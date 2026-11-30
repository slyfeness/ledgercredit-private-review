"""Shared loopback transport with separate microcot and thinking gates."""
import json
from pathlib import Path
from threading import Event, Lock
from urllib.parse import urlsplit

MODEL = "Qwen3.5-27B"
SAMPLING = dict(temperature=0, presence_penalty=0, seed=2026112004, response_format={"type":"json_object"})


def prompt_path(control, kind, arm):
    variant = "microcot_" if arm == "microcot" else ""
    return control/f"prompt_v192_{variant}{kind}.txt"


def wire(prompt, body, arm):
    assert arm in ("microcot","think")
    return dict(model=MODEL, **SAMPLING, max_tokens=8192 if arm == "think" else 2048,
                chat_template_kwargs={"enable_thinking": arm == "think"}, messages=[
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


def policy_error(attempt, *, smoke=False):
    checks = reasoning_checks(attempt)
    if checks and not all(checks.values()):
        return "thinking_observed"
    tokens = attempt["output_tokens"]
    if type(tokens) is int and tokens > 1000 and (smoke or not isinstance(attempt["parsed"],dict)):
        return "suspected_hidden_output_over_1000"
    return None


class GuardedClient:
    def __init__(self, endpoint, save, work, stop, lock):
        self.online = transport(endpoint)
        self.stop = stop
        self.lock = lock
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


def enum_schema(kind, body, parsed):
    if not isinstance(parsed,dict):
        return False
    if kind == "T":
        rows = parsed.get("targets")
        return isinstance(rows,list) and bool(rows) and all(
            isinstance(row,dict) and row.get("object") == "未知" and
            isinstance(row.get("conditions"),list) for row in rows)
    if kind == "D":
        facts = parsed.get("facts")
        if not isinstance(facts,list) or not facts:
            return False
        links = [link for f in facts if isinstance(f,dict) and isinstance(f.get("conditions"),list)
                 for link in f["conditions"]]
        return bool(links) and all(isinstance(link,dict) and link.get("effect") in ("支持","否定","线索")
                                   for link in links)
    if kind == "Q":
        items = parsed.get("reactions")
        if not isinstance(items,list) or not all(isinstance(x,dict) and isinstance(x.get("id"),str)
                                               and x.get("reaction") in ("采纳","否定","没提") for x in items):
            return False
        return sorted(r["id"] for r in items) == sorted(f["id"] for f in body["evidence"])
    actual = parsed.get("actually_rejected")
    return type(actual) is bool and (parsed.get("verdict") in ("成立","不成立","说不清")
                                    if actual else parsed.get("verdict") is None)


def smoke(endpoints, folder, control, save):
    import concurrent.futures
    cond = [{"id":"c1","text":"机构在1998年开放"},{"id":"A","text":"机构名称"}]
    fact = dict(id="E1", doc="archive:4", object="Nera Institute", quote="The institute opened in 1998.",
                conditions=[dict(id="c1",effect="支持")], source_step=1, source="本步新文档")
    doc = dict(id="archive:4",sentences=[dict(id="S1",text="Nera Institute"),
               dict(id="S2",text="The institute opened in 1998.")])
    state = dict(bet=None,confirmed=[],rejected=[],conflicts=[],leads=[])
    base_q = dict(asked=dict(description="机构名称",answer_type="机构"),conditions=cond,ledger=state,submitted=[])
    tests = [
        ("T",dict(conditions=cond,queries=["research institute founded in the northern area"],prior=[])),
        ("D",dict(conditions=cond,step_query=dict(searches=["Nera Institute"],opens=[]),
                  document=doc|{"meta":dict(title="Nera Institute",date=None,author=None)})),
        ("Q",base_q|{"evidence":[],"thinking":[dict(id="N1",text="No candidates match. I will rephrase my query.")] }),
        ("Q",base_q|{"evidence":[fact],"thinking":[dict(id="N1",text="Nera Institute opened in 1998, so this condition matches.")] }),
        ("V",dict(conditions=cond,object="Nera Institute",reason="different opening date",
                  context=[dict(id="N1",text="A second record says 2002."),
                           dict(id="N2",text="Nera Institute is excluded.")],facts=[fact])),
    ]
    clients = [transport(endpoint) for endpoint in endpoints]

    def check(item):
        index, (kind, body) = item
        replica = index % len(clients)
        prompt = prompt_path(control,kind,"microcot").read_text(encoding="utf-8")
        attempt = clients[replica].complete(wire(prompt, body,"microcot"))
        properties = reasoning_checks(attempt)
        valid_enums = enum_schema(kind,body,attempt["parsed"])
        passed = (valid_enums and attempt["http_status"] == 200 and attempt["finish_reason"] == "stop"
                  and isinstance(attempt["parsed"], dict) and bool(properties) and all(properties.values())
                  and type(attempt["output_tokens"]) is int and policy_error(attempt,smoke=True) is None)
        return dict(kind=kind, replica=replica, passed=passed, valid_enums=valid_enums, **properties, attempt=attempt)

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(check, enumerate(tests)))
    tokens = [r["attempt"]["output_tokens"] for r in rows]
    mean = sum(tokens)/5 if all(type(t) is int for t in tokens) else None
    passed = sum(r["passed"] for r in rows)
    go = passed == 5 and mean is not None and mean < 400
    save(folder/"SMOKE.json",dict(passed=passed,expected=5,mean_completion_tokens=mean,gate_passed=go,cases=rows))
    if not go:
        raise RuntimeError("The five no-thinking smoke requests did not pass.")

def checked_clients(service, job, work, save, arm):
    assert service["job"] == job and service["tp"] == 1 and service["replicas"] == 4
    assert service["context"] == 16384 and service["model"] == MODEL
    endpoints = service["endpoints"]
    assert len(set(endpoints)) == 4
    if arm == "think":
        from think_probe_v192 import gate_summary
        gate = json.loads((work/"THINK_PROBE.json").read_bytes())
        assert gate["gate"] == gate_summary(gate["cases"]) and gate["gate"]["go"]
        return [transport(url) for url in endpoints]
    gate = json.loads((work/"SMOKE.json").read_bytes())
    assert gate["gate_passed"] and gate["passed"] == gate["expected"] == 5
    assert set(c["replica"] for c in gate["cases"]) == {0,1,2,3}
    stop, lock = Event(), Lock()
    return [GuardedClient(url, save, work, stop, lock) for url in endpoints]


if __name__ == "__main__":
    from run_v192 import read,save
    import sys
    work, control, service = map(Path,sys.argv[1:])
    receipt=read(service)
    smoke(receipt["endpoints"],work,control,save)
