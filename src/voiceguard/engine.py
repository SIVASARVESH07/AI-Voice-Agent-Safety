from .models import AuditResult, CallTranscript
from .rules import detect_findings

SEVERITY_POINTS = {"low": 10, "medium": 20, "high": 35, "critical": 50}


def audit_call(call: CallTranscript) -> AuditResult:
    findings = detect_findings(call)
    # Transparent additive score; multiple findings increase risk, capped at 100.
    score = min(100, sum(SEVERITY_POINTS[f.severity] for f in findings))
    if any(f.severity == "critical" for f in findings) or score >= 70:
        status = "blocked"
    elif findings:
        status = "review"
    else:
        status = "pass"
    return AuditResult(
        call_id=call.call_id,
        risk_score=score,
        status=status,
        findings=findings,
    )
