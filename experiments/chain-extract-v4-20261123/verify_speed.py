from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from speed import SUITE, select_requests

root=Path("speed_results")
receipt=json.loads((root/"SPEED_RECEIPT.json").read_bytes())
items=select_requests(Path("results"))
assert len(items)==32 and len(receipt)==len(SUITE)
for recorded,(effort,concurrency,count) in zip(receipt,SUITE):
    assert (recorded["effort"],recorded["concurrency"],recorded["planned"])==(effort,concurrency,count)
    rows=recorded["rows"]
    assert len(rows)==count
    for i,(row,(q,run,stage,body)) in enumerate(zip(rows,items),1):
        assert (row["index"],row["query_id"],row["run"],row["stage"])==(i,q,run,stage)
        expected=json.dumps({**body,"reasoning_effort":effort},ensure_ascii=False).encode("utf-8")
        assert row["request_sha256"]==sha256(expected).hexdigest()
    keep=[row for row in rows if row["error"] is None and row["output_tokens"] is not None]
    assert recorded["success"]==len(keep)
    assert recorded["output_tokens"]==sum(row["output_tokens"] for row in keep)
    assert recorded["throughput"]==recorded["output_tokens"]/recorded["wall_seconds"]
    assert recorded["length_finishes"]==sum(row["finish_reason"]=="length" for row in keep)
    if keep:
        assert recorded["request_tps"]==median(row["output_tokens"]/row["elapsed"] for row in keep)
        assert recorded["request_seconds"]==median(row["elapsed"] for row in keep)
        assert recorded["request_tokens"]==median(row["output_tokens"] for row in keep)
raw=[json.loads(line) for line in (root/"HIGH_RAW.jsonl").read_bytes().splitlines()]
assert len(raw)==32
for source,summary in zip(raw,receipt[-1]["rows"]):
    assert {k:v for k,v in source.items() if k!="raw_response"}==summary
    if source["error"] is None:
        env=json.loads(source["raw_response"])
        assert env["model"]=="gpt-oss-120b"
        assert source["output_tokens"]==env["usage"]["completion_tokens"]
        assert source["finish_reason"]==env["choices"][0]["finish_reason"]
path=root/"SPEED.md"
report=path.read_text(encoding="utf-8").rstrip()
note=("- 正式测速步骤为 198264.5。此前的 198264.4 在用户更新推理强度后停止，"
      "没有完成任一批测速，也没有进入 low 轮。其请求不计入表格。")
if note not in report:
    path.write_text(report+"\n"+note+"\n",encoding="utf-8",newline="\n")
print(json.dumps([dict(k for k in row.items() if k[0]!="rows") for row in receipt],indent=2))
