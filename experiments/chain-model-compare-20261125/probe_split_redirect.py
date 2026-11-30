"""Check official redirect headers and two one-byte Range responses."""
from contextlib import closing
from pathlib import Path
import json
import sys
from urllib.parse import urlsplit

import download_xet_resume as xet


def main(work):
    pin = json.loads((work / "HF_LFS_CROSSCHECK.json").read_bytes())
    for index in (52, 54):
        name = f"model.safetensors-{index:05d}-of-00094.safetensors"
        row = pin["matches"][name]
        with closing(xet.Direct(xet.MIRROR, timeout=20)) as client:
            client.request("HEAD", f"/{xet.ms.REPO}/resolve/{xet.HF_REVISION}/{name}",
                           headers={"Range": "bytes=0-67108863"})
            response = client.getresponse()
            location = urlsplit(response.getheader("Location", ""))
            diagnostic = {"shard": index, "http": response.status, "peer": client.peer,
                  "revision_matches": response.getheader("X-Repo-Commit") == pin["revision"],
                  "sha_matches": response.getheader("X-Linked-ETag", "").strip('"') == row["sha256"],
                  "size_matches": response.getheader("X-Linked-Size") == str(row["size"]),
                  "redirect_host": location.hostname, "retry_after": response.getheader("Retry-After")}
            print(json.dumps(diagnostic), flush=True)
            assert response.status in (302, 307) and all(diagnostic[k] for k in
                   ("revision_matches", "sha_matches", "size_matches"))
            assert location.scheme == "https" and location.hostname == xet.CDN
            assert not location.username and location.port in (None, 443)
        for offset in (0, 67108864):
            with closing(xet.Direct(xet.CDN, timeout=20)) as client:
                client.request("GET", location.path + "?" + location.query,
                               headers={"Range": f"bytes={offset}-{offset}", "Accept-Encoding": "identity"})
                response = client.getresponse()
                exact_range = response.getheader("Content-Range") == f"bytes {offset}-{offset}/{row['size']}"
                print(json.dumps({"shard": index, "cdn_http": response.status, "peer": client.peer,
                                  "offset": offset, "exact_range": exact_range}), flush=True)
                if response.status == 206 and exact_range:
                    assert len(response.read(2)) == 1


if __name__ == "__main__":
    main(Path(sys.argv[1]))
