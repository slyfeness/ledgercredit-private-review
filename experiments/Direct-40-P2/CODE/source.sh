set -euo pipefail
gitdir="$P-public/gitdir"
base="$gitdir/experiments/Direct-40-P1"
tag=3e874e09349f9d1d678ef468e41ffca6fdfde98f
expected=b0a4269ec3d5b5d22b0d6884419a9c2964b692c9b41ca075998c6c5ba9b22c6c
git -C "$gitdir" cat-file blob "$tag:experiments/Direct-40-P1.zip" | sha256sum | grep "^$expected"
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
        if path.parts[0] in ('TRAJECTORIES','NEEDS','RENDERED','LOCATIONS','REQUESTS','USER_TEMPLATE.md','MANIFEST.json','PROMPT_DIRECT_P1.md','CODE/parse_events.py'):
            assert (p/path).read_bytes()==data
    print('P1 public archive matches expanded tree:',len(z.namelist()))
PY
cp -r "$base"/{TRAJECTORIES,NEEDS,RENDERED,LOCATIONS,USER_TEMPLATE.md} .
cp "$base"/VERIFY/pins.json VERIFY/
cmp CODE/parse_events.py "$base"/CODE/parse_events.py
echo 'P1 source checked'
