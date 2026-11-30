"""Download an immutable official Qwen snapshot on a direct Slurm route."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from threading import Event
from urllib.parse import quote, urlencode, urljoin, urlsplit
import http.client
import ipaddress
import json
import re
import shutil
import socket
import ssl
import subprocess
import sys
import time

REPO = "Qwen/Qwen3.5-397B-A17B-GPTQ-Int4"
REVISION = "ff0ea7b12c6367b392e3a963ac8ba7b1071e82fc"
API = f"https://modelscope.cn/api/v1/models/{REPO}/repo"
STORE = Path("/file_storage01/home/weiyu/lanyi/models")
DEVICE = "bond0"
GATEWAY = "172.29.15.254"
MODEL_SCOPE_IP = "39.99.133.195"
SSL = ssl.create_default_context()
BLOCK = 4 * 1024 * 1024
CONNECT_TIMEOUT_SECONDS = 20
READ_TIMEOUT_SECONDS = 180
DOWNLOAD_WORKERS = 8
CDN_PEERS = ("111.47.223.10", "111.47.223.6")


def approved_route(host, cdn_peer):
    if host == "modelscope.cn":
        peer = MODEL_SCOPE_IP
    elif host == "cdn-lfs-cn-1.modelscope.cn" and cdn_peer in CDN_PEERS:
        peer = cdn_peer
    else:
        raise RuntimeError(f"unexpected redirect host: {host}")
    if not ipaddress.ip_address(peer).is_global:
        raise RuntimeError(f"non-public peer for {host}: {peer}")
    route, = json.loads(subprocess.check_output(["ip", "-j", "route", "get", peer]))
    source = route.get("prefsrc")
    if route.get("dev") != DEVICE or route.get("gateway") != GATEWAY or not source:
        raise RuntimeError(f"unverified route for {host}")
    slaves = (Path("/sys/class/net") / DEVICE / "bonding/slaves").read_text().split()
    if not slaves or not all((Path("/sys/class/net") / n / "device").exists() for n in slaves):
        raise RuntimeError("outgoing bond was not verified on physical devices")
    return source, peer


class DirectHTTPS(http.client.HTTPSConnection):
    def __init__(self, host, cdn_peer=None):
        super().__init__(host, timeout=CONNECT_TIMEOUT_SECONDS, context=SSL)
        self.source, self.peer = approved_route(host, cdn_peer)

    def connect(self):
        raw = socket.create_connection((self.peer, 443), self.timeout, (self.source, 0))
        try:
            if (raw.getsockname()[0], raw.getpeername()[0]) != (self.source, self.peer):
                raise RuntimeError(f"socket address mismatch for {self.host}")
            self.sock = SSL.wrap_socket(raw, server_hostname=self.host)
            self.sock.settimeout(READ_TIMEOUT_SECONDS)
        except BaseException:
            raw.close()
            raise


def request(url, method, offset=0, cdn_peer=None):
    for _ in range(4):
        target = urlsplit(url)
        if target.scheme != "https" or not target.hostname or target.username or target.port not in (None, 443):
            raise RuntimeError("only HTTPS to an approved official host is permitted")
        conn = DirectHTTPS(target.hostname, cdn_peer)
        try:
            path = target.path + ("?" + target.query if target.query else "")
            headers = {"User-Agent": "zhurong-official-snapshot", "Accept-Encoding": "identity"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            conn.request(method, path, headers=headers)
            response = conn.getresponse()
            if response.status in (301, 302, 303, 307, 308):
                url = urljoin(url, response.getheader("Location"))
                conn.close()
                continue
            if response.status != (206 if offset else 200):
                raise RuntimeError(f"{method} {target.hostname} returned HTTP {response.status}")
            return conn, response
        except BaseException:
            conn.close()
            raise
    raise RuntimeError("too many redirects")


def emit(row):
    print(json.dumps(row, ensure_ascii=False), flush=True)


def file_url(path):
    return API + "?" + urlencode({"Revision": REVISION, "FilePath": path}, quote_via=quote)


def verify_file(path, expected, size):
    with path.open("rb") as source:
        return path.stat().st_size == size and sha256_stream(source).hexdigest() == expected


def sha256_stream(stream):
    h = sha256()
    for data in iter(lambda: stream.read(BLOCK), b""):
        h.update(data)
    return h


def download(root, spec, stop):
    path, size, expected = spec
    final = root / path
    partial = root / (path + ".part")
    if stop.is_set():
        raise RuntimeError("download stopped after another request failed")
    if final.exists():
        if not verify_file(final, expected, size):
            raise RuntimeError(f"existing file mismatches: {path}")
        return {"path": path, "sha256": expected, "bytes": size, "existing": True}
    offset = partial.stat().st_size if partial.exists() else 0
    if offset > size:
        raise RuntimeError(f"partial file exceeds manifest length: {path}")
    if partial.exists() and offset == size:
        if not verify_file(partial, expected, size):
            raise RuntimeError(f"full-size partial file mismatches: {path}")
        partial.rename(final)
        return {"path": path, "sha256": expected, "bytes": size, "resumed_bytes": offset}
    h = sha256()
    if offset:
        with partial.open("rb") as existing:
            h = sha256_stream(existing)
    url = file_url(path)
    shard = re.search(r"-(\d{5})-of-00094\.safetensors\Z", path)
    cdn_peer = CDN_PEERS[(int(shard[1]) - 1) % len(CDN_PEERS)] if shard else CDN_PEERS[0]
    conn, head = request(url, "HEAD", cdn_peer=cdn_peer)
    try:
        if head.length is not None and int(head.getheader("Content-Length", size)) != size:
            raise RuntimeError(f"unexpected length before transfer: {path}")
        route = {"host": conn.host, "peer": conn.peer, "source": conn.source, "dev": DEVICE}
    finally:
        conn.close()
    started = time.monotonic()
    conn, response = request(url, "GET", offset, cdn_peer=cdn_peer)
    try:
        if conn.host != route["host"] or conn.source != route["source"]:
            raise RuntimeError(f"download endpoint differed from HEAD probe: {path}")
        if offset and response.getheader("Content-Range") != f"bytes {offset}-{size-1}/{size}":
            raise RuntimeError(f"wrong Content-Range: {path}")
        if response.getheader("Content-Length") and int(response.getheader("Content-Length")) != size-offset:
            raise RuntimeError(f"wrong Content-Length: {path}")
        total = offset
        with partial.open("ab" if partial.exists() else "xb") as out:
            while not stop.is_set():
                data = response.read(BLOCK)
                if not data:
                    break
                total += len(data)
                if total > size:
                    raise RuntimeError(f"oversized response: {path}")
                h.update(data)
                out.write(data)
        if stop.is_set() or total != size or h.hexdigest() != expected:
            raise RuntimeError(f"incomplete or invalid file: {path}, {total}/{size} bytes")
        partial.rename(final)
        return {"path": path, "sha256": expected, "bytes": size,
                "route": {**route, "peer": conn.peer},
                "resumed_bytes": offset, "seconds": round(time.monotonic() - started, 3)}
    finally:
        conn.close()


def main(report_path):
    manifest_url = API + "/files?" + urlencode({"Revision": REVISION, "Recursive": "true"})
    conn, reply = request(manifest_url, "GET")
    try:
        manifest = json.loads(reply.read(2_000_000))
        if manifest.get("Success") is not True:
            raise RuntimeError("official manifest response was unsuccessful")
        files = manifest["Data"]["Files"]
    finally:
        conn.close()
    report_path.mkdir(parents=True, exist_ok=True)
    (report_path / "MODELSCOPE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    specs = []
    for f in files:
        path, size, digest = f["Path"], f["Size"], f["Sha256"]
        if f["Type"] != "blob" or not re.fullmatch(r"[A-Za-z0-9_.-]+", path) or path in (".", ".."):
            raise RuntimeError("unexpected repository entry")
        if not isinstance(size, int) or size < 0 or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise RuntimeError(f"invalid file manifest for {path}")
        specs.append((path, size, digest))
    if len({s[0] for s in specs}) != len(specs):
        raise RuntimeError("duplicate paths in official manifest")
    shards = [s for s in specs if s[0].endswith(".safetensors")]
    expected_names = {f"model.safetensors-{i:05d}-of-00094.safetensors" for i in range(1,95)}
    if {row[0] for row in shards} != expected_names:
        raise RuntimeError("expected all 94 official shards")
    hf_manifest = json.loads(Path(__file__).with_name("HF_AVAILABLE_SHA256.json").read_bytes())
    shard_hashes = {p: digest for p, _, digest in shards}
    if not hf_manifest or any(shard_hashes.get(p) != digest for p, digest in hf_manifest.items()):
        raise RuntimeError("ModelScope and the available Hugging Face shard hashes differ")
    total = sum(r[1] for r in specs)
    free = shutil.disk_usage(STORE).free
    if free * 5 < total * 6:
        raise RuntimeError(f"disk availability {free} is less than 1.2 × {total} bytes")
    root = STORE / f"{REPO.split('/')[1]}--modelscope-{REVISION}"
    root.mkdir(exist_ok=True)
    emit({"phase": "download_start", "repo": REPO, "revision": REVISION,
          "planned_bytes": total, "available_bytes": free, "files": len(specs),
          "workers": DOWNLOAD_WORKERS, "read_timeout_seconds": READ_TIMEOUT_SECONDS,
          "pinned_official_cdn_peers": CDN_PEERS})
    started, ok, stop = time.monotonic(), [], Event()
    with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as pool:
        jobs = [pool.submit(download, root, spec, stop) for spec in specs]
        try:
            for done in as_completed(jobs):
                result = done.result()
                ok.append(result)
                emit(result)
        except BaseException:
            stop.set()
            for job in jobs:
                job.cancel()
            raise
    verified = {"model_path": str(root), "repo": REPO, "revision": REVISION, "bytes": total,
                "seconds": round(time.monotonic() - started, 3),
                "files": sorted(ok, key=lambda r:r["path"]), "hash_source": "ModelScope official repository",
                "huggingface_shard_hashes_matched": len(hf_manifest),
                "huggingface_shard_hashes_required": len(shards)}
    output = report_path / "WEIGHTS_VERIFIED.json"
    temp = output.with_suffix(".json.part")
    temp.write_text(json.dumps(verified, indent=2) + "\n", encoding="utf-8")
    temp.replace(output)
    emit({"phase":"download_verified", "files": len(ok), "bytes": total, "seconds": verified["seconds"]})


if __name__ == "__main__":
    main(Path(sys.argv[1]))

