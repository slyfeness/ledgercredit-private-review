"""Exercise native restart behavior with three genuine Qwen receipts and fake transport."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil

from resume_judge import ResumeJudge


def main(root):
    samples = root.parent / "chain-model-compare-20261125" / "timing-sample-198830.118"
    tags = ("Q1", "Q1-vote2", "Q1-vote3")
    receipts = {tag: json.loads((samples / f"205-{tag}.json").read_bytes()) for tag in tags}
    sent = []

    def fake_post(url, request):
        sent.append(request)
        original = receipts["Q1-vote3"]
        assert request == original["request"]
        return original["http_status"], original["raw_response"]

    def replay(client, folder):
        for tag, original in receipts.items():
            request = original["request"]
            system, user = request["messages"]
            config = {**request, "url": "http://127.0.0.1:1/v1", "timeout_seconds": 1800}
            parsed, error, _ = client(folder, f"{tag}.try1", system["content"], json.loads(user["content"]), config)
            assert (parsed, error) == (original["parsed"], original["error"])
        return {"reused": client.reused, "new": client.new}

    with TemporaryDirectory() as temporary:
        folder = Path(temporary)
        for tag in tags[:2]:
            shutil.copyfile(samples / f"205-{tag}.json", folder / f"{tag}.try1.1.json")
        before = replay(ResumeJudge(post=fake_post), folder)
        after = replay(ResumeJudge(post=fake_post), folder)
        assert before == {"reused": 2, "new": 1}
        assert after == {"reused": 3, "new": 0} and len(sent) == 1
        receipt = {"first": before, "restart": after, "transport_calls_total": len(sent)}
        (root / "RESTART_RECEIPT.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
        print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main(Path(__file__).resolve().parent)
