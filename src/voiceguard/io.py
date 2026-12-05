import json
from pathlib import Path
from .models import CallTranscript, BatchAuditResponse


def read_jsonl(path: str | Path) -> list[CallTranscript]:
    calls = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                calls.append(CallTranscript.model_validate(json.loads(line)))
            except Exception as exc:
                raise ValueError(f"Invalid input at line {line_number}: {exc}") from exc
    return calls


def write_report(report: BatchAuditResponse, path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report.model_dump_json(indent=2), encoding="utf-8")
