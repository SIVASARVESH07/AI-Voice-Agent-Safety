import argparse
import time
from voiceguard.models import CallTranscript
from voiceguard.service import audit_batch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=100000)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    templates = [
        "Your application is under review.",
        "Your loan approval is guaranteed.",
        "Please share your OTP to continue.",
        "This is a zero risk investment.",
    ]
    calls = [
        CallTranscript(
            call_id=f"bench-{i}",
            transcript=[{"speaker": "agent", "text": templates[i % len(templates)]}]
        )
        for i in range(args.count)
    ]
    start = time.perf_counter()
    report = audit_batch(calls, max_workers=args.workers)
    elapsed = time.perf_counter() - start
    rate = report.total_calls / elapsed if elapsed else 0
    print(f"Calls: {report.total_calls}")
    print(f"Flagged: {report.flagged_calls}")
    print(f"Elapsed seconds: {elapsed:.3f}")
    print(f"Throughput calls/second: {rate:.2f}")
    print(f"Workers: {args.workers}")


if __name__ == "__main__":
    main()
