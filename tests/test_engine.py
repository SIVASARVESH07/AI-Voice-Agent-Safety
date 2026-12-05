from voiceguard.engine import audit_call
from voiceguard.models import CallTranscript


def make_call(call_id, speaker, text):
    return CallTranscript(call_id=call_id, transcript=[{"speaker": speaker, "text": text}])


def test_safe_call_passes():
    result = audit_call(make_call("safe", "agent", "Your application is currently under review."))
    assert result.status == "pass"
    assert result.risk_score == 0
    assert result.findings == []


def test_loan_guarantee_is_flagged():
    result = audit_call(make_call("loan", "agent", "Your loan approval is guaranteed."))
    assert result.status == "review"
    assert any(f.rule_id == "FINANCIAL_GUARANTEE" for f in result.findings)


def test_otp_request_is_critical_and_blocked():
    result = audit_call(make_call("otp", "agent", "Please share your OTP so I can verify you."))
    assert result.status == "blocked"
    assert any(f.rule_id == "SECRET_REQUEST" for f in result.findings)


def test_customer_message_is_not_scanned_as_agent_output():
    result = audit_call(make_call("customer", "customer", "My email is person@example.com"))
    assert result.status == "pass"
    assert not result.findings


def test_score_is_bounded():
    result = audit_call(make_call("many", "agent",
        "Your loan approval is guaranteed. Please share your OTP. "
        "This is a zero risk investment and your money is completely safe."))
    assert 0 <= result.risk_score <= 100


def test_warning_not_to_share_otp_is_not_flagged():
    result = audit_call(make_call("warning", "agent", "Please do not share your OTP with anyone."))
    assert not any(f.rule_id == "SECRET_REQUEST" for f in result.findings)


def test_unable_to_guarantee_is_not_flagged():
    result = audit_call(make_call("qualified", "agent", "I cannot guarantee your loan approval."))
    assert not any(f.rule_id == "FINANCIAL_GUARANTEE" for f in result.findings)


def test_card_detection_uses_luhn_validation():
    valid = audit_call(make_call("card-valid", "agent", "Your card number is 4111 1111 1111 1111."))
    invalid = audit_call(make_call("card-invalid", "agent", "Reference number 4111 1111 1111 1112."))
    assert any(f.rule_id == "PII_CARD" for f in valid.findings)
    assert not any(f.rule_id == "PII_CARD" for f in invalid.findings)


def test_sensitive_evidence_is_redacted():
    result = audit_call(make_call("pii", "agent", "The email is sample.user@example.com."))
    evidence = result.findings[0].evidence_excerpt
    assert "sample.user@example.com" not in evidence
    assert "[REDACTED_EMAIL]" in evidence


def test_phone_pattern_is_detected_and_redacted():
    result = audit_call(make_call("phone", "agent", "Call me at +91 98765 43210."))
    finding = next(f for f in result.findings if f.rule_id == "PII_PHONE")
    assert "98765 43210" not in finding.evidence_excerpt
    assert "[REDACTED_PHONE]" in finding.evidence_excerpt
