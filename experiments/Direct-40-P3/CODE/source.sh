set -euo pipefail
gitdir="$P-public/gitdir"
base="$gitdir/experiments/Direct-40-P2"
tag=1be761ebf866285de8457ea0453c2900a63a9ff6
expected=0f1b768c1d088211b1eb442f50abaf23ca0ee6bc6a4f14fd18067766250c6436
git -C "$gitdir" cat-file blob "$tag:experiments/Direct-40-P2.zip" | sha256sum | grep "^$expected"
echo "$expected  $base.zip" | sha256sum -c -
(cd "$base" && sha256sum --quiet -c SHA256SUMS)
(cd "$P" && sha256sum --quiet -c SHA256SUMS)
"$V/bin/python" -B - "$base" "$P" <<'PY'
import sys,zipfile,pathlib
base,p=map(pathlib.Path,sys.argv[1:])
with zipfile.ZipFile(str(base)+'.zip') as z:
    for name in z.namelist():
        path=pathlib.Path(name).relative_to(base.name)
        data=z.read(name)
        assert (base/path).read_bytes()==data
        if path.parts[0] in ('TRAJECTORIES','NEEDS','RENDERED','LOCATIONS','REQUESTS','USER_TEMPLATE.md','MANIFEST.json','PROMPT_DIRECT_P2.md','CODE/parse_events.py'):
            assert (p/path).read_bytes()==data
    print('P2 public archive matches expanded tree:',len(z.namelist()))
PY
cp -r "$base"/{TRAJECTORIES,NEEDS,RENDERED,LOCATIONS,USER_TEMPLATE.md} .
cp "$base"/VERIFY/pins.json VERIFY/
cmp CODE/parse_events.py "$base"/CODE/parse_events.py
echo 'P2 source checked'
