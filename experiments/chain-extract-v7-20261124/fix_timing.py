from pathlib import Path
p=Path("post_v7.py")
s=p.read_text(encoding="utf-8").replace("import json\nimport sys","import json\nimport os\nimport subprocess\nimport sys")
s=s.replace('    c_done=(work/"CONDITION_STAGE.json").stat().st_mtime\n    start=c_done-prior["prepare_seconds"]-prior["conditions_seconds"]',
'''    scheduler = subprocess.check_output(
        ["sacct","-nP","-j","198387.0,"+extractor["step_id"],"-o","JobID,Start,End,ElapsedRaw,State"],
        env={**os.environ,"TZ":"UTC"},text=True)
    records = {parts[0]:parts[1:] for line in scheduler.splitlines() if (parts:=line.split("|")) and len(parts)==5}
    opened,finished,_,condition_state = records["198387.0"]
    assert condition_state=="COMPLETED" and records[extractor["step_id"]][3]=="COMPLETED"
    start=datetime.fromisoformat(opened).replace(tzinfo=timezone.utc).timestamp()
    c_done=datetime.fromisoformat(finished).replace(tzinfo=timezone.utc).timestamp()''')
s=s.replace('    seal_time=datetime.fromisoformat(seal["committed_utc"].replace("Z","+00:00")).timestamp()', '''    seal_time=datetime.fromisoformat(seal["committed_utc"].replace("Z","+00:00")).timestamp()
    extracted=datetime.fromisoformat(records[extractor["step_id"]][0]).replace(tzinfo=timezone.utc).timestamp()
    assert start < c_done < seal_time <= extracted''')
p.write_text(s,encoding="utf-8",newline="\n")
