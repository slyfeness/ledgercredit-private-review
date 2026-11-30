"""Verify the failed shard and report only public timing metadata."""
from contextlib import closing
from pathlib import Path
from urllib.parse import parse_qs
import json
import sys
import time

import download_xet_pinned_v3 as xet


def main(work):
    name = "model.safetensors-00066-of-00094.safetensors"
    offset = 671088640
    row = json.loads((work / "HF_LFS_CROSSCHECK.json").read_bytes())["matches"][name]
    url = xet.signed_location(name, offset, offset, row["size"], row["sha256"])
    info = parse_qs(url.query)
    print(json.dumps({"expires_raw": info.get("Expires"), "aws_expiry_seconds": info.get("X-Amz-Expires"),
                      "date": info.get("X-Amz-Date"), "checked_unix": int(time.time())}), flush=True)
    for peer in xet.PEERS[xet.CDN]:
        with closing(xet.Direct(xet.CDN, timeout=20, peer=peer)) as client:
            client.request("GET", url.path + "?" + url.query,
                           headers={"Range": f"bytes={offset}-{offset}", "Accept-Encoding": "identity"})
            reply = client.getresponse()
            assert reply.status == 206 and reply.getheader("Content-Range") == f"bytes {offset}-{offset}/{row['size']}"
            assert len(reply.read(2)) == 1
            print(json.dumps({"peer": peer, "verified": True}), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
