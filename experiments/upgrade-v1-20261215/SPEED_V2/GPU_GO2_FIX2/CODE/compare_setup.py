import re,json,os,sys,hashlib
from pathlib import Path
case=Path(sys.argv[1])
previous=Path(os.environ['x'])
prev=previous/'cases/CW-GRPO-base-4B/attempt-4'
def resolved(folder,root):
    contents=(folder/'RESOLVED_CONFIG.yaml').read_text()
    return contents.replace(str(folder.resolve()),'<OUTPUT>').replace((folder/'NODE_LOCAL_CACHE').read_text().strip(),'<NODE_TMP>').replace(str(root.resolve()),'<RUN_ROOT>')
old,new=resolved(prev,previous),resolved(case,Path('.'))
assert new==old
assert (previous/'code/search_tool.yaml').read_bytes()==Path('code/search_tool.yaml').read_bytes()
ports={}
with (case/'train.raw').open(errors='replace') as src:
    for line in src:
        if 'server_args=ServerArgs(' not in line: continue
        match=re.search(r'\bport=(\d+),.*?\brandom_seed=(\d+),',line)
        if match: ports[int(match[1])]=int(match[2])
orig=json.loads(Path('proof/SEEDS.json').read_text())['by_rank']
assert [ports[k] for k in sorted(ports)]==orig and len(ports)==4
r=dict(hydra_equal_after_path_replacement=True,normalized_yaml_sha256=hashlib.sha256(old.encode()).hexdigest(),tool_config_equal=True,current_ports_to_seed=ports,sglang_seeds_by_rank=orig,loader_seed=None)
Path('proof/SETUP.json').write_text(json.dumps(r,indent=2)+'\n')
print(r)
