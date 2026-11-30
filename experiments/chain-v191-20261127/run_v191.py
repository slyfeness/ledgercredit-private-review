"""Run any subset of a normalized, grouped or flat trajectory archive."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.parse import quote

from ledger_v191 import named_segments, new_document, query_actions, run_chain

KINDS = ("T", "D", "Q", "V")
FORBIDDEN = {"gold", "reference_answer", "answer_relation", "正确答案"}


def read(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    tmp.replace(path)


def dump_rows(path, seq):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in seq),
                   encoding="utf-8")
    tmp.replace(path)


def component(value):
    if not isinstance(value, str) or value in {"", ".", ".."}:
        raise ValueError("Empty or reserved trajectory identifier.")
    return quote(value, safe="")


def split_groups(raw):
    if not isinstance(raw, dict) or not raw:
        raise ValueError("Input must be a nonempty mapping of trajectories or trajectory groups.")
    return {"trajectories": raw} if all(isinstance(x, dict) and "steps" in x for x in raw.values()) else raw


def selection(groups, name, manifest):
    pairs = [(group, qid) for group, items in groups.items() for qid in items]

    def select(selector, seen):
        if selector == "all":
            return pairs
        if selector in seen:
            raise ValueError("Subset definition contains a cycle.")
        rule = manifest[selector]
        if "exclude" in rule:
            skipped = set(select(rule["exclude"], seen | {selector}))
            return [(g, q) for g, q in pairs if (g, q) not in skipped]
        selected = [(group, str(qid)) for group, ids in rule["include"].items() for qid in ids]
        if len(set(selected)) != len(selected) or not set(selected) <= set(pairs):
            raise ValueError("Subset contains duplicate or missing trajectory IDs.")
        return selected

    selected = select(name, set())
    if not selected:
        raise ValueError("The subset has no trajectories.")
    return selected


def condition_path(root, group, qid):
    return root / component(group) / component(qid) / "Q0.json"


def validate_case(row, group, qid, conditions_dir):
    conditions = row.get("conditions")
    answer_type = row.get("answer_type")
    if not conditions:
        if conditions_dir is None:
            raise ValueError(f"Missing conditions for {group}/{qid}. Provide a conditions archive.")
        archived = read(condition_path(conditions_dir, group, qid))
        payload = archived.get("parsed", archived)
        conditions = payload["conditions"]
        answer_type = answer_type or payload.get("answer_type")
    ids = [c["id"] for c in conditions]
    if len(ids) != len(set(ids)) or not all(isinstance(c["text"], str) and c["text"] for c in conditions):
        raise ValueError(f"Invalid conditions for {group}/{qid}.")
    steps = row["steps"]
    numbers = [s["step"] for s in steps]
    if not numbers or numbers != sorted(set(numbers)) or not all(type(n) is int and n > 0 for n in numbers):
        raise ValueError(f"Invalid step identifiers for {group}/{qid}.")
    for s in steps:
        named_segments(s)
        query_actions(s)
        if not isinstance(s["docs"], list) or not all(isinstance(d, dict) and "doc" in d and
                     (not new_document(d) or isinstance(d.get("text"), str)) for d in s["docs"]):
            raise ValueError(f"Invalid documents for {group}/{qid}.")
    return dict(question=row["question"], conditions=conditions, answer_type=answer_type, steps=steps)


def load_cases(input_path, subset, manifest, conditions_dir):
    groups = split_groups(read(input_path))
    selected = selection(groups, subset, read(manifest) if manifest else {})
    return {(g,q):validate_case(groups[g][q], g, q, conditions_dir) for g,q in selected}


class Caller:
    def __init__(self, folder, client, report, reuse_folder=None, arm="oss"):
        self.folder, self.client, self.report = folder, client, report
        self.reuse_folder = reuse_folder
        self.arm = arm

    def __call__(self, kind, prompt, body, slot):
        from collect_v16 import input_keys, request_wire
        assert kind in KINDS and not (FORBIDDEN & set(input_keys(body)))
        request = request_wire(prompt, body)
        if self.arm == "qwen27b":
            from qwen_v191 import wire
            request = wire(prompt, body)
        path = self.folder / f"{slot}.json"
        row = None
        if path.is_file():
            row = read(path)
            if row["kind"] != kind or not all(a["request"] == request for a in row["attempts"]):
                raise ValueError(f"Request no longer matches receipt {path}.")
        elif self.reuse_folder is not None:
            archived = self.reuse_folder / f"{slot}.json"
            if archived.is_file():
                prior = read(archived)
                assert prior["kind"] == kind
                if all(a["request"] == request for a in prior["attempts"]):
                    row = prior
                    save(path,row)
            if row is None and kind in ("T","D"):
                raise ValueError(f"Static {kind} receipt changed for {slot}.")
        reused = row is not None
        if not reused:
            first = self.client.complete(request)
            trunc = first["finish_reason"] == "length"
            parse_retry = first["http_status"] == 200 and first["error"] == "json_parse_failed"
            attempts = [first, self.client.complete(request)] if trunc or parse_retry else [first]
            last = attempts[-1]
            error = None
            if last["finish_reason"] == "length":
                error = "output_truncated"
            elif not isinstance(last["parsed"], dict):
                error = last["error"] or "json_not_object"
            row = dict(kind=kind, attempts=attempts, error=error, parse_retry=bool(parse_retry),
                       parsed=last["parsed"] if error is None else None)
            save(path, row)
        self.report(kind, row, reused)
        return row["parsed"]


def main(args):
    cases = load_cases(args.input, args.subset, args.subsets, args.conditions_dir)
    roster = {"subset":args.subset, "items":[dict(group=g,id=q,steps=len(r["steps"])) for (g,q),r in cases.items()],
              "steps":sum(len(r["steps"]) for r in cases.values()), "total":len(cases)}
    assert args.subset == "pilot8" and (roster["total"], roster["steps"]) == (8, 100)
    print(json.dumps(roster | {"items":len(roster["items"])}, ensure_ascii=False), flush=True)
    if args.preflight:
        return
    assert args.service and args.job and args.out
    from v14_runner import endpoints
    control = Path(__file__).resolve().parent
    prompts = {kind:(control / f"prompt_v191_{kind}.txt").read_text(encoding="utf-8") for kind in KINDS}
    signature = dict(roster=roster, input_sha256=sha256(args.input.read_bytes()).hexdigest(),
                     prompt_sha256={k:sha256(p.encode()).hexdigest() for k,p in prompts.items()},
                     job=args.job, passes=list(args.passes), arm=args.arm)
    manifest = args.out / "RUN_MANIFEST.json"
    if manifest.exists() and read(manifest) != signature:
        raise ValueError("Output directory contains a different run manifest.")
    save(manifest, signature)
    if args.arm == "qwen27b":
        from qwen_v191 import checked_clients
        clients = checked_clients(read(args.service),args.job,args.out,save)
    else:
        clients = endpoints(args.service, args.job)
    counts = {k:Counter() for k in KINDS}
    completed, guard, began = Counter(), Lock(), monotonic()
    requests = 0

    def status():
        return dict(requests=requests, completed=dict(completed), counts=counts, seconds=round(monotonic()-began,2))

    def report(kind, row, reused):
        nonlocal requests
        with guard:
            n = len(row["attempts"])
            requests += n
            counts[kind].update(logical=1, requests=n, reused_requests=n if reused else 0,
                                new_requests=0 if reused else n, unjudged=int(bool(row["error"])),
                                parse_retries=int(row["parse_retry"]),
                                parse_unjudged=int(row["error"] == "json_parse_failed"),
                                truncated=sum(a["finish_reason"] == "length" for a in row["attempts"]))
            if requests == 1 or requests % 50 < n:
                save(args.out / "PROGRESS.json", status())

    def worker(group, qid, v, server, docs):
        folder = Path(component(group)) / component(qid)
        reuse = args.reuse_receipts / folder / v if args.reuse_receipts else None
        judge = Caller(args.out / "receipts" / folder / v, clients[server], report, reuse, args.arm)
        chain = run_chain(cases[group,qid], judge, prompts, pool=docs)
        assert [r["step"] for r in chain] == [x["step"] for x in cases[group,qid]["steps"]]
        dump_rows(args.out / "results" / folder / f"{v}.jsonl", chain)
        with guard:
            completed[group] += 1
            save(args.out / "PROGRESS.json", status())

    with ExitStack() as stack:
        docs = [stack.enter_context(ThreadPoolExecutor(max_workers=12)) for _ in clients]
        workers = [stack.enter_context(ThreadPoolExecutor(max_workers=6)) for _ in clients]
        futures = []
        ordered = sorted(cases, key=lambda k:len(cases[k]["steps"]), reverse=True)
        for pos,(group,qid) in enumerate(ordered):
            server = pos % len(clients)
            for v in args.passes:
                futures.append(workers[server].submit(worker, group, qid, v, server, docs[server]))
        for future in as_completed(futures):
            future.result()
    assert sum(completed.values()) == len(cases) * len(args.passes)
    save(args.out / "SUMMARY.json", status() | signature)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--subset",default="pilot8",choices=("pilot8",))
    p.add_argument("--subsets",type=Path)
    p.add_argument("--conditions-dir",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--service",type=Path)
    p.add_argument("--arm",choices=("oss","qwen27b"),default="oss")
    p.add_argument("--reuse-receipts",type=Path)
    p.add_argument("--job")
    p.add_argument("--passes",nargs="+",choices=("a","b"),default=("a","b"))
    p.add_argument("--preflight",action="store_true")
    args=p.parse_args()
    if len(set(args.passes)) != len(args.passes):
        p.error("Pass names must be distinct.")
    if not args.preflight and not (args.out and args.service and args.job):
        p.error("--out, --service and --job are required for live execution.")
    main(args)
