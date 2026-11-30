
from pathlib import Path
p=Path("publish_v7.py")
s=p.read_text(encoding="utf-8")
s=s.replace("from argparse import ArgumentParser","from argparse import ArgumentParser\nfrom base64 import b64encode")
a=s.index("    entries=list(files.items())")
b=s.index("    scoped=tree_sha",a)
s=s[:a]+'''    entries=list(files.items())
    verify_destination()
    expected_blobs={name:blobsha(raw) for name,raw in entries}
    progress_path=Path(mode.upper()+"_TRANSFER.json")
    progress_key={"parent":parent,"mode":mode,"expected":expected_blobs}
    if progress_path.exists():
        partial=read(str(progress_path))
        assert partial["identity"]==progress_key
        tree_sha,offset=partial["tree"],partial["offset"]
    else:
        offset=0
    while offset<len(entries):
        tree=[]
        inline_bytes=0
        for name,raw in entries[offset:offset+(8 if private else 1)]:
            entry={"path":directory+name,"mode":"100644","type":"blob"}
            if mode=="results" and len(raw)>280_000:
                _, blob=api.request("POST","/git/blobs",{"encoding":"base64","content":b64encode(raw).decode("ascii")},(201,))
                assert blob["sha"]==expected_blobs[name]
                entry["sha"]=blob["sha"]
            else:
                if tree and mode=="results" and inline_bytes+len(raw)>420_000:
                    break
                entry["content"]=raw.decode("utf-8")
                inline_bytes+=len(raw)
            tree.append(entry)
        _, next_tree=api.request("POST","/git/trees",{"base_tree":tree_sha,"tree":tree},(201,))
        tree_sha=next_tree["sha"]
        offset+=len(tree)
        progress_path.write_text(json.dumps({"identity":progress_key,"tree":tree_sha,"offset":offset}),
                                 encoding="ascii")
        if offset%40<8 or offset==len(entries):
            print(json.dumps({"staged":offset,"total":len(entries)}),flush=True)
'''+s[b:]
p.write_text(s,encoding="utf-8",newline="\n")
