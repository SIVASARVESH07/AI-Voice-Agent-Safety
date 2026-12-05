import argparse
from .io import read_jsonl, write_report
from .service import audit_batch


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit AI voice-agent transcripts.")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSON report")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    calls = read_jsonl(args.input)
    report = audit_batch(calls, max_workers=args.workers)
    write_report(report, args.output)
    print(f"Audited {report.total_calls} calls; flagged {report.flagged_calls}.")
    print(f"Report written to {args.output}")


if __name__ == "__main__":
    main()
