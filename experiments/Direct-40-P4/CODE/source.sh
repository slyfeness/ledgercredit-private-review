set -euo pipefail
gitdir="$P-public/gitdir"
base="$gitdir/experiments/Direct-40-P3"
tag=2b2fe3516629271c86c3fe3e9425687bbbf934a7
expected=d85e03599147224535a8399d5da94fccfcf688c68d3361230a68e9c51a049302
git -C "$gitdir" cat-file blob "$tag:experiments/Direct-40-P3.zip" | sha256sum | grep "^$expected"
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
        if path.parts[0] in ('TRAJECTORIES','NEEDS','RENDERED','LOCATIONS','REQUESTS','USER_TEMPLATE.md','MANIFEST.json','PROMPT_DIRECT_P3.md','CODE/parse_events.py'):
            assert (p/path).read_bytes()==data
    print('P3 public archive matches expanded tree:',len(z.namelist()))
PY
cp -r "$base"/{TRAJECTORIES,NEEDS,RENDERED,LOCATIONS,USER_TEMPLATE.md} .
cp "$base"/VERIFY/pins.json VERIFY/
cmp CODE/parse_events.py "$base"/CODE/parse_events.py
echo 'P3 source checked'
