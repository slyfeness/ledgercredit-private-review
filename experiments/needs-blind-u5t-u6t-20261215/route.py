from pathlib import Path
import hashlib
d=Path('blind76')
f=Path('u7/quick_u7.py').read_bytes()
assert hashlib.sha256(f).hexdigest()=='4a977d97d4348ecaddc0c03c1ebe88119feebfa6796aaa33523663cd017b37de'
s=f.decode()
a=s.index('    system=Path(a.system)')
b=s.index('    rows=records(a)',a)
s=s[:a]+"""    systems={g:Path(a.system[g]).read_bytes() for g in groups}
    for g,b in systems.items():safe(g,b)
"""+s[b:]
s=s.replace('        think=a.thinking_by_group[g]',"        prompt=systems[g].decode('utf8')\n        think=a.thinking_by_group[g]").replace("    save(out/'SYSTEM.md',system)","    for g,b in systems.items():save(out/Path(a.system[g]).name,b)").replace('sha256=hashlib.sha256(system).hexdigest()', 'sha256={g:hashlib.sha256(b).hexdigest() for g,b in systems.items()}')
(d/'quick_blind.py').write_bytes(s.encode())
for v in ['U5','U6']:
 n='PROMPT_NEEDS_'+v+'.md'
 src=Path('runs')/('needs-'+v.lower()+'-20261215')
 assert (src/n).read_bytes()==(src/'SYSTEM.md').read_bytes()
 (d/n).write_bytes((src/n).read_bytes())
