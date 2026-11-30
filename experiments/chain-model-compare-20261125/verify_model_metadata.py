"""Compare installed small files against the pinned Hugging Face tree."""
from contextlib import closing
from hashlib import sha1, sha256
from pathlib import Path
import json
import sys

import download_xet_signed_v2 as xet


def main(work):
    manifest = json.loads((work / "MODELSCOPE_MANIFEST.json").read_bytes())
    root = xet.ms.STORE / f"{xet.ms.REPO.split('/')[1]}--modelscope-{xet.ms.REVISION}"
    with closing(xet.Direct(xet.MIRROR, timeout=20)) as connection:
        connection.request("GET", f"/api/models/{xet.ms.REPO}/revision/{xet.HF_REVISION}?blobs=true")
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Hugging Face metadata HTTP {response.status}")
        tree = json.loads(response.read(1_000_000))
    assert tree["sha"] == xet.HF_REVISION
    siblings = {row["rfilename"]: row for row in tree["siblings"]}
    checks = []
    for row in manifest["Data"]["Files"]:
        name = row["Path"]
        if name.endswith(".safetensors"):
            continue
        source = (root / name).read_bytes()
        assert sha256(source).hexdigest() == row["Sha256"]
        hf = siblings.get(name)
        if hf is None:
            checks.append({"path": name, "hf_status": "absent"})
            continue
        expected = hf.get("lfs", {}).get("sha256")
        if expected:
            actual = sha256(source).hexdigest()
        else:
            expected = hf.get("blobId")
            actual = sha1(f"blob {len(source)}\0".encode() + source).hexdigest()
        status = "matches" if expected and expected == actual and hf.get("size") == len(source) else "differs"
        checks.append({"path": name, "hf_status": status})
    result = {"hf_revision": xet.HF_REVISION, "modelscope_revision": xet.ms.REVISION, "files": checks}
    receipt = work / "METADATA_CROSSCHECK.json"
    tmp = receipt.with_suffix(".json.part")
    tmp.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    tmp.replace(receipt)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
