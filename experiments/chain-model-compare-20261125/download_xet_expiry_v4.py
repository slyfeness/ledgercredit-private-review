"""Continue official Qwen shards via authenticated Hugging Face Xet redirects."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from hashlib import sha256
from itertools import cycle
from pathlib import Path
from threading import Event
from time import monotonic, time
from urllib.parse import parse_qs, urlsplit
import http.client
import importlib.util
import ipaddress
import json
import re
import shutil
import socket
import subprocess
import sys

MODULE = Path(__file__).with_name("download_official_pinned.py")
reference = importlib.util.spec_from_file_location("official_modelscope", MODULE)
ms = importlib.util.module_from_spec(reference)
reference.loader.exec_module(ms)
MIRROR = "hf-mirror.com"
CDN = "cas-bridge.xethub.hf.co"
HF_REVISION = "df333de344e06b492063d1ca04e2d4ee878f7595"
RANGE_SIZE = 64 * 1024 * 1024
WORKERS = 8
PEERS = {MIRROR: ("104.250.143.18",), CDN: ("13.33.183.18", "13.33.183.37", "13.33.183.46", "13.33.183.70")}
peer_choice = {host: cycle(ips) for host, ips in PEERS.items()}


class Direct(http.client.HTTPSConnection):
    def __init__(self, host, *, timeout, peer=None):
        super().__init__(host, timeout=timeout)
        self.pinned_peer = peer

    def connect(self):
        if self.host not in PEERS:
            raise RuntimeError("unexpected HTTPS host")
        self.peer = self.pinned_peer or next(peer_choice[self.host])
        if self.peer not in PEERS[self.host]:
            raise RuntimeError(f"unverified peer for {self.host}")
        route, = json.loads(subprocess.check_output(["ip", "-j", "route", "get", self.peer]))
        if not ipaddress.ip_address(self.peer).is_global or route.get("dev") != ms.DEVICE or route.get("gateway") != ms.GATEWAY:
            raise RuntimeError(f"unverified direct route: {self.host}")
        slaves = (Path("/sys/class/net") / ms.DEVICE / "bonding/slaves").read_text().split()
        if not slaves or not all((Path("/sys/class/net") / n / "device").exists() for n in slaves):
            raise RuntimeError("outgoing bond was not verified on physical devices")
        self.source = route["prefsrc"]
        raw = socket.create_connection((self.peer,443),ms.CONNECT_TIMEOUT_SECONDS,(self.source,0))
        try:
            if (raw.getsockname()[0],raw.getpeername()[0]) != (self.source,self.peer):
                raise RuntimeError("socket route mismatch")
            self.sock = ms.SSL.wrap_socket(raw,server_hostname=self.host)
            self.sock.settimeout(ms.READ_TIMEOUT_SECONDS)
        except BaseException:
            raw.close()
            raise


def snapshot(work):
    listing = ms.API + f"/files?Revision={ms.REVISION}&Recursive=true"
    conn, response = ms.request(listing, "GET")
    with closing(conn):
        model = json.loads(response.read(2_000_000))
    assert model["Success"] is True
    files = model["Data"]["Files"]
    official = {}
    for row in files:
        path, size, digest = row["Path"], row["Size"], row["Sha256"]
        if (row["Type"] != "blob" or not re.fullmatch(r"[A-Za-z0-9_.-]+", path) or path in (".","..")
            or path in official or type(size) is not int or size < 0 or not re.fullmatch(r"[0-9a-f]{64}",digest)):
            raise RuntimeError("unexpected official manifest entry")
        official[path] = (path, size, digest)
    with closing(Direct(MIRROR,timeout=20)) as conn:
        conn.request("GET",f"/api/models/{ms.REPO}/revision/{HF_REVISION}?blobs=true")
        reply = conn.getresponse()
        if reply.status != 200:
            raise RuntimeError(f"mirror manifest returned HTTP {reply.status}")
        hf = json.loads(reply.read(1_000_000))
    assert hf["sha"] == HF_REVISION
    weights = {row["rfilename"]: row["lfs"] for row in hf["siblings"] if row["rfilename"].endswith(".safetensors")}
    expected = {f"model.safetensors-{i:05d}-of-00094.safetensors" for i in range(1,95)}
    assert weights.keys() == expected
    assert all(official[p] == (p,w["size"],w["sha256"]) for p,w in weights.items())
    (work / "MODELSCOPE_MANIFEST.json").write_text(json.dumps(model,indent=2),encoding="utf-8")
    (work / "HF_LFS_CROSSCHECK.json").write_text(json.dumps({"revision": HF_REVISION,"matches":weights},indent=2),encoding="utf-8")
    return official


def signed_location(path, start, end, size, expected):
    headers = {"Range": f"bytes={start}-{end}", "Accept-Encoding":"identity"}
    with closing(Direct(MIRROR,timeout=20)) as c:
        c.request("HEAD",f"/{ms.REPO}/resolve/{HF_REVISION}/{path}",headers=headers)
        reply = c.getresponse()
        etag=reply.getheader("X-Linked-ETag","").strip('"')
        checks = (reply.getheader("X-Repo-Commit") == HF_REVISION, etag == expected,
                  reply.getheader("X-Linked-Size") == str(size))
        if reply.status not in (302,307) or not all(checks):
            raise RuntimeError(f"unexpected redirect for {path} at {start}: HTTP {reply.status}, revision/hash/size={checks}")
        url = urlsplit(reply.getheader("Location",""))
        if url.scheme != "https" or url.hostname != CDN or url.username or url.port not in (None,443):
            raise RuntimeError(f"unexpected weight endpoint for {path}")
    return url


def stream_range(path, start, end, size, expected, out, digest, stop, url=None):
    headers = {"Range": f"bytes={start}-{end}", "Accept-Encoding":"identity"}
    if url is None:
        url = signed_location(path, start, end, size, expected)
    with closing(Direct(CDN,timeout=20)) as c:
        c.request("GET",url.path+"?"+url.query,headers=headers)
        reply=c.getresponse()
        if reply.status!=206 or reply.getheader("Content-Range")!=f"bytes {start}-{end}/{size}":
            raise RuntimeError(f"unexpected CDN range for {path} at {start}: HTTP {reply.status}")
        total=0
        while not stop.is_set():
            data=reply.read(1024*1024)
            if not data:
                break
            total+=len(data)
            if total>end-start+1:
                raise RuntimeError(f"oversized weight segment for {path}")
            out.write(data)
            digest.update(data)
        if total!=end-start+1 or stop.is_set():
            raise RuntimeError(f"incomplete range for {path} at {start}: {total} bytes")
        return {"host":c.host,"peer":c.peer,"source":c.source,"dev":ms.DEVICE}


def next_refresh(url):
    expiry = parse_qs(url.query).get("Expires", [""])[0]
    if not expiry.isdecimal():
        return monotonic() + 900
    remaining = int(expiry) - time()
    if remaining <= 30:
        raise RuntimeError("signed CDN URL has less than 30 seconds remaining")
    return monotonic() + max(0, min(3600, remaining - 90))


def download(root, spec, stop):
    path, size, expected = spec
    if not path.endswith(".safetensors"):
        return ms.download(root,spec,stop)
    final, part = root/path, root/(path+".part")
    if stop.is_set():
        raise RuntimeError("download stopped after another request failed")
    if final.exists():
        if not ms.verify_file(final,expected,size):
            raise RuntimeError(f"existing file mismatches: {path}")
        return {"path":path,"sha256":expected,"bytes":size,"existing":True}
    offset = part.stat().st_size if part.exists() else 0
    if offset > size:
        raise RuntimeError(f"oversized retained file: {path}")
    digest = sha256()
    if offset:
        with part.open("rb") as source:
            digest = ms.sha256_stream(source)
    route = None
    url, refresh_at = None, 0.0
    started=monotonic()
    with part.open("ab") as out:
        for start in range(offset,size,RANGE_SIZE):
            end=min(start+RANGE_SIZE,size)-1
            try:
                if url is None or monotonic() >= refresh_at:
                    url = signed_location(path,start,end,size,expected)
                    refresh_at = next_refresh(url)
                route=stream_range(path,start,end,size,expected,out,digest,stop,url)
            except BaseException:
                stop.set()
                raise
            out.flush()
    if stop.is_set() or part.stat().st_size!=size or digest.hexdigest()!=expected:
        raise RuntimeError(f"SHA-256 or size mismatch: {path}")
    part.rename(final)
    return {"path":path,"bytes":size,"sha256":expected,"resumed_bytes":offset,
            "seconds":round(monotonic()-started,3),"route":route}


def main(work):
    official=snapshot(work)
    canonical=ms.STORE/f"{ms.REPO.split('/')[1]}--modelscope-{ms.REVISION}"
    assert canonical.is_dir()
    size=sum(row[1] for row in official.values())
    free=shutil.disk_usage(ms.STORE).free
    if free*5<size*6:
        raise RuntimeError("weight disk below 1.2× manifest")
    ms.emit({"phase":"download_start","repo":ms.REPO,"hf_revision":HF_REVISION,
             "revision":ms.REVISION,"files":len(official),"verified_reference_shards":94,
             "weight_transport":CDN,"redirect_endpoint":MIRROR,"planned_bytes":size,"workers":WORKERS})
    result, stop, started=[],Event(),monotonic()
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures=[pool.submit(download,canonical,spec,stop) for spec in official.values()]
        try:
            for future in as_completed(futures):
                row=future.result()
                result.append(row)
                ms.emit(row)
        except BaseException:
            stop.set()
            for future in futures:
                future.cancel()
            raise
    elapsed=round(monotonic()-started,3)
    receipt={"model_path":str(canonical),"repo":ms.REPO,"revision":ms.REVISION,
             "hf_revision":HF_REVISION,"bytes":size,"seconds":elapsed,"files":sorted(result,key=lambda x:x["path"]),
             "hash_source":"Official ModelScope; all weight shards match the pinned Hugging Face LFS manifest",
             "huggingface_shard_hashes_matched":94,"huggingface_shard_hashes_required":94}
    temp=work/"WEIGHTS_VERIFIED.json.part"
    temp.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    temp.replace(work/"WEIGHTS_VERIFIED.json")
    ms.emit({"phase":"download_verified","files":len(result),"bytes":size,"seconds":elapsed})


if __name__=="__main__":
    main(Path(sys.argv[1]))

