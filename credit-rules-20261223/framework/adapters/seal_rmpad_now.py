from pathlib import Path
import hashlib,re,tarfile
root=Path('delivery')
out=root/'SPEED_V2/RMPAD_NOW'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
items=sorted(p for p in out.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
assert items and all(not p.is_symlink() and p.stat().st_size<50000000 for p in items)
forbidden=re.compile(rb'(?<![A-Za-z0-9_])(?:s[k]-|h[f]_(?!(?:config(?:_path)?|home|hub_offline|datasets_offline)\b)|gh[p]_|github_pa[t]_|api_ke[y])|Authorization:\s*Beare[r]',re.I)
sums=out/'SHA256SUMS'
sums.write_text(''.join(f'{sha(p)}  {p.relative_to(out)}\n' for p in items))
items.append(sums)
hits=[str(p) for p in items if forbidden.search(p.read_bytes())]
print('secret scan',len(hits),hits)
assert not hits
with tarfile.open('rmpad-now-delivery.tar.gz','w:gz') as tar:
    for p in items: tar.add(p,arcname=str(p.relative_to(root)),recursive=False)
print('sealed',len(items),sha(sums))
