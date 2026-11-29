"""Replay the frozen M2.2.2 design archive with no online fallback."""
from argparse import ArgumentParser, Namespace
from hashlib import sha256
import json
from pathlib import Path
import sys

from m22_runner import DESIGN, check_manifest, run_batch
from rules_m22 import premise_key, valid_p
from run_v201 import read, save
from run_v21 import call_error, judge_request


def frozen_p_paths(project):
    previous = project / "chain-m22-groundtruth-20261128"
    recent = project / "chain-m222-dualroute-20261128"
    paths = {}
    groups = {}
    for root, count in ((previous, 392), (recent, 190)):
        files = sorted((root / "design_p_cache/receipts/P").glob("*.json"))
        assert len(files) == count, (root.name, len(files), count)
        groups[root.name] = len(files)
        for path in files:
            assert path.stem not in paths, path.stem
            paths[path.stem] = path
    assert len(paths) == 582
    return recent, paths, groups


def prepare(work, project, prompts):
    prior, paths, sizes = frozen_p_paths(project)
    inputs = work / "frozen_sources"
    cache = inputs / "design_p_cache/receipts/P"
    cache.mkdir(parents=True, exist_ok=True)
    for group in DESIGN:
        target = inputs / group
        source = prior / group
        if not target.is_symlink():
            target.symlink_to(source, target_is_directory=True)
        assert target.resolve() == source.resolve()
    signatures = {}
    for key, path in paths.items():
        data = path.read_bytes()
        raw = json.loads(data)
        last = raw["attempts"][-1]
        request = last["request"]
        body = json.loads(request["messages"][1]["content"])
        assert premise_key(body) == key and raw["kind"] == "P" and raw["error"] is None, key
        assert call_error(last) is None and valid_p(last["parsed"]), key
        assert request == judge_request(prompts["P"], body, "P"), key
        signatures[key] = sha256(data).hexdigest()
        target = cache / path.name
        if not target.is_symlink():
            target.symlink_to(path)
        assert target.resolve() == path.resolve()
    assert {path.stem for path in cache.glob("*.json")} == set(paths)
    return inputs, sizes, signatures


def replay(work, project, calibration):
    prompts = check_manifest()
    combined, sizes, signatures = prepare(work, project, prompts)
    args = Namespace(root=work, project=project, calibration=calibration, m22=combined)
    used = set()
    for group in DESIGN:
        print(f"Offline build {group}", flush=True)
        used.update(run_batch(group, args, prompts, False, offline=True))
    assert used <= signatures.keys()
    assert used
    for round_number in (1, 2):
        verified = set()
        for group in DESIGN:
            print(f"Offline compare {round_number} {group}", flush=True)
            verified.update(run_batch(group, args, prompts, True, offline=True))
            trace = read(work / group / "REPLAY.json")
            assert trace["inconsistencies"] == trace["model_requests"] == 0
            assert not any(stat.get("calls", 0) for stat in trace["counts"].values())
            if round_number == 1:
                save(work / group / "REPLAY_ROUND1.json", trace)
            else:
                assert trace == read(work / group / "REPLAY_ROUND1.json")
        assert verified == used
    save(work / "OFFLINE_REPLAY_AUDIT.json", dict(archived_p=sizes, validated_p=len(signatures),
         used_p=len(used), rounds=2, model_requests=0, v_calls=0, inconsistencies=0, gpu_requests=0))


def block_network(event, _args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        raise RuntimeError(f"Network use in CPU replay: {event}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("work", "project", "calibration"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    sys.addaudithook(block_network)
    replay(args.work, args.project, args.calibration)

