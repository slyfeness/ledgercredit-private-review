"""Download disjoint official shard sets on two Slurm nodes."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Event
from time import monotonic
import json
import os
import shutil
import sys

from contextlib import closing
import download_xet_pinned_v3 as xet


def write_json(path, value):
    temp = path.with_suffix(".json.part")
    temp.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def prepare(work, plan_dir):
    specs = xet.snapshot(work)
    ms = xet.ms
    root = ms.STORE / f"{ms.REPO.split('/')[1]}--modelscope-{ms.REVISION}"
    size = sum(spec[1] for spec in specs.values())
    if not root.is_dir() or shutil.disk_usage(ms.STORE).free * 5 < size * 6:
        raise RuntimeError("weight directory or disk preflight failed")
    shards = sorted(spec for name, spec in specs.items() if name.endswith(".safetensors"))
    metadata = sorted(spec for name, spec in specs.items() if not name.endswith(".safetensors"))
    assert len(shards) == 94
    write_json(plan_dir / "PLAN.json", {"root": str(root), "bytes": size,
                                      "ranks": [metadata + shards[:50] + shards[-3:], shards[50:-3]]})


def fetch(plan_dir, plan):
    rank = int(os.environ["SLURM_PROCID"])
    if os.environ["SLURM_NTASKS"] != "2" or rank not in (0, 1):
        raise RuntimeError("expected two one-per-node download ranks")
    specs = plan["ranks"][rank]
    root = Path(plan["root"])
    xet.ms.emit({"phase": "rank_start", "rank": rank, "node": os.environ["SLURMD_NODENAME"],
                 "signing": "per_shard_pinned_balanced", "files": len(specs), "workers": 8 if rank == 0 else 4})
    rows, stop, started = [], Event(), monotonic()
    with ThreadPoolExecutor(max_workers=8 if rank == 0 else 4) as pool:
        futures = [pool.submit(xet.download, root, spec, stop) for spec in specs]
        try:
            for future in as_completed(futures):
                row = future.result()
                rows.append(row)
                xet.ms.emit({**row, "rank": rank})
        except BaseException:
            stop.set()
            for future in futures:
                future.cancel()
            raise
    write_json(plan_dir / f"RANK_{rank}.json",
               {"files": rows, "node": os.environ["SLURMD_NODENAME"],
                "seconds": round(monotonic() - started, 3)})


def preflight(plan):
    name, size, expected = next(spec for rank in plan["ranks"] for spec in rank
                                if spec[0].startswith("model.safetensors-00052-"))
    url = xet.signed_location(name, 0, 0, size, expected)
    for peer in xet.PEERS[xet.CDN]:
        with closing(xet.Direct(xet.CDN, timeout=20, peer=peer)) as connection:
            connection.request("GET", url.path + "?" + url.query,
                               headers={"Range": "bytes=0-0", "Accept-Encoding": "identity"})
            response = connection.getresponse()
            if response.status != 206 or response.getheader("Content-Range") != f"bytes 0-0/{size}":
                raise RuntimeError(f"unverified direct Range response from {peer}, HTTP {response.status}")
            assert len(response.read(2)) == 1
            xet.ms.emit({"phase": "verified_direct", "node": os.environ["SLURMD_NODENAME"],
                         "peer": connection.peer, "source": connection.source})


def finish(work, plan_dir, plan):
    ranks = [json.loads((plan_dir / f"RANK_{i}.json").read_text()) for i in (0, 1)]
    assert ranks[0]["node"] != ranks[1]["node"]
    rows = []
    for specs, rank in zip(plan["ranks"], ranks, strict=True):
        verified = rank["files"]
        if sorted((r["path"], r["bytes"], r["sha256"]) for r in verified) != sorted(map(tuple, specs)):
            raise RuntimeError("per-file verification receipts differ from the official manifest")
        rows.extend(verified)
    assert len({r["path"] for r in rows}) == len(rows)
    assert len([r for r in rows if r["path"].endswith(".safetensors")]) == 94
    receipt = {"model_path": plan["root"], "repo": xet.ms.REPO, "revision": xet.ms.REVISION,
               "hf_revision": xet.HF_REVISION, "bytes": plan["bytes"],
               "seconds": max(r["seconds"] for r in ranks), "files": sorted(rows, key=lambda r: r["path"]),
               "nodes": [r["node"] for r in ranks], "hash_source": "Official ModelScope and pinned HF LFS",
               "huggingface_shard_hashes_matched": 94, "huggingface_shard_hashes_required": 94}
    write_json(work / "WEIGHTS_VERIFIED.json", receipt)
    xet.ms.emit({"phase": "download_verified", "files": len(rows), "bytes": plan["bytes"]})


if __name__ == "__main__":
    phase, work_arg, plan_arg = sys.argv[1:]
    work, plan_dir = Path(work_arg), Path(plan_arg)
    if phase == "prepare":
        prepare(work, plan_dir)
    else:
        plan = json.loads((plan_dir / "PLAN.json").read_text())
        if phase == "fetch":
            fetch(plan_dir, plan)
        elif phase == "preflight":
            preflight(plan)
        elif phase == "finish":
            finish(work, plan_dir, plan)
        else:
            raise ValueError(phase)
