from concurrent.futures import ThreadPoolExecutor
from .engine import audit_call
from .models import AuditResult, BatchAuditResponse, CallTranscript


def audit_batch(calls: list[CallTranscript], max_workers: int = 8) -> BatchAuditResponse:
    ids = [call.call_id for call in calls]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate call_id values are not allowed in a batch")
    if not calls:
        return BatchAuditResponse(total_calls=0, flagged_calls=0, results=[])

    workers = max(1, min(max_workers, len(calls), 32))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results: list[AuditResult] = list(pool.map(audit_call, calls))

    flagged = sum(result.status != "pass" for result in results)
    return BatchAuditResponse(
        total_calls=len(results),
        flagged_calls=flagged,
        results=results,
    )
