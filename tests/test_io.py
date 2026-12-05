import json
from voiceguard.io import read_jsonl


def test_reads_jsonl(tmp_path):
    path = tmp_path / "calls.jsonl"
    path.write_text(json.dumps({
        "call_id": "x",
        "transcript": [{"speaker": "agent", "text": "Hello there."}]
    }) + "\n", encoding="utf-8")
    calls = read_jsonl(path)
    assert len(calls) == 1
    assert calls[0].call_id == "x"
