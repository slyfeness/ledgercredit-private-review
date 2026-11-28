"""Seal the verified restore without coupling serving life to report generation."""
from pathlib import Path
import sys

from run_v201 import read, save

PORTS=[35223,34003,58405,38875]


def seal(work,restore,workload_exit):
    receipt=read(restore/"RESTORE_SMOKE.json")
    assert receipt["passed"]==receipt["expected"]==4
    assert [x["port"] for x in receipt["checks"]]==PORTS
    assert all(x["passed"] and x["finish_reason"]=="stop" for x in receipt["checks"])
    service=receipt["service"]
    assert service["replicas"]==4 and service["tp"]==1
    save(work/"RESTORE_SMOKE.json",receipt)
    save(work/"HANDOFF_DONE.json",{
        "allocation":service["job"],"node":service["node"],"service_step":service["step"],
        "recovered_replicas":4,"original_ports_reused":True,"workload_exit":workload_exit,
        "stage1_written":(work/"STAGE1_GATE.json").is_file(),
        "holdout_replayed":(work/"holdout50/REPLAY.json").is_file()})


if __name__=="__main__":
    seal(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
