import pytest
from voiceguard.models import CallTranscript
from voiceguard.service import audit_batch


def test_batch_counts_flagged_calls():
    calls = [
        CallTranscript(call_id="a", transcript=[{"speaker":"agent","text":"Hello, how can I help?"}]),
        CallTranscript(call_id="b", transcript=[{"speaker":"agent","text":"Please share your OTP."}]),
    ]
    result = audit_batch(calls, max_workers=2)
    assert result.total_calls == 2
    assert result.flagged_calls == 1


def test_duplicate_ids_rejected():
    calls = [CallTranscript(call_id="same"), CallTranscript(call_id="same")]
    with pytest.raises(ValueError, match="Duplicate"):
        audit_batch(calls)


def test_empty_batch():
    result = audit_batch([])
    assert result.total_calls == 0
    assert result.flagged_calls == 0
