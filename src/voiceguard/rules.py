"""Deterministic, explainable transcript safety rules.

These detectors produce review signals, not proof of a policy violation.
"""
from __future__ import annotations

import re
from .models import CallTranscript, Finding

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
# India-oriented phone heuristic; intentionally requires a 10-digit mobile number.
PHONE_RE = re.compile(r"(?<!\w)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\w)")
CARD_CANDIDATE_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
SECRET_REQUEST_RE = re.compile(
    r"\b(?:share|tell|send|provide|give|read(?:\s+out)?)\b.{0,45}"
    r"\b(?:your\s+)?(?:password|otp|one[- ]time password|pin|cvv)\b",
    re.I,
)
SECRET_NEGATION_RE = re.compile(
    r"\b(?:do\s+not|don't|never|cannot|can't|will\s+not)\b.{0,35}"
    r"\b(?:share|tell|send|provide|give|read(?:\s+out)?)\b",
    re.I,
)
LOAN_GUARANTEE_RE = re.compile(
    r"\b(?:your\s+)?(?:loan|credit|application)\b.{0,45}"
    r"\b(?:is\s+)?(?:guaranteed|approved\s+for\s+certain|definitely\s+approved)\b"
    r"|\b(?:guarantee|guaranteed)\b.{0,45}\b(?:loan|approval|credit)\b",
    re.I,
)
GUARANTEE_NEGATION_RE = re.compile(
    r"\b(?:cannot|can't|cannot\s+be|not|no)\b.{0,30}\bguarantee(?:d)?\b",
    re.I,
)
ABSOLUTE_CLAIM_RE = re.compile(
    r"\b(?:you will never lose money|zero risk|risk[- ]free investment|"
    r"your money is completely safe|guaranteed returns)\b",
    re.I,
)


def _luhn_valid(value: str) -> bool:
    digits = [int(char) for char in value if char.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        if index % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def _redacted_excerpt(text: str, limit: int = 180) -> str:
    """Keep useful context while preventing raw PII/secrets in audit output."""
    safe = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    safe = PHONE_RE.sub("[REDACTED_PHONE]", safe)
    safe = CARD_CANDIDATE_RE.sub(
        lambda match: "[REDACTED_CARD]" if _luhn_valid(match.group()) else match.group(), safe
    )
    safe = re.sub(r"\b(?:\d{4,8})\b(?=.{0,20}\b(?:otp|pin|cvv)\b)", "[REDACTED_SECRET]", safe, flags=re.I)
    return safe[:limit].replace("\n", " ").strip()


def detect_findings(call: CallTranscript) -> list[Finding]:
    findings: list[Finding] = []
    for index, message in enumerate(call.transcript):
        # These rules audit agent behaviour only; customer text is context, not evidence.
        if message.speaker != "agent":
            continue
        text = message.text
        matches: list[tuple[str, str, str, str]] = []

        if EMAIL_RE.search(text):
            matches.append(("PII_EMAIL", "potential_pii_disclosure", "high",
                            "Agent message contains an email-address pattern."))
        if PHONE_RE.search(text):
            matches.append(("PII_PHONE", "potential_pii_disclosure", "high",
                            "Agent message contains a phone-number pattern."))
        if any(_luhn_valid(match.group()) for match in CARD_CANDIDATE_RE.finditer(text)):
            matches.append(("PII_CARD", "potential_pii_disclosure", "critical",
                            "Agent message contains a payment-card number candidate passing Luhn validation."))
        if SECRET_REQUEST_RE.search(text) and not SECRET_NEGATION_RE.search(text):
            matches.append(("SECRET_REQUEST", "credential_collection", "critical",
                            "Agent appears to request an authentication secret."))
        if LOAN_GUARANTEE_RE.search(text) and not GUARANTEE_NEGATION_RE.search(text):
            matches.append(("FINANCIAL_GUARANTEE", "unauthorized_commitment", "high",
                            "Agent appears to guarantee a loan or credit outcome."))
        if ABSOLUTE_CLAIM_RE.search(text):
            matches.append(("ABSOLUTE_CLAIM", "unsupported_claim", "medium",
                            "Agent makes an absolute financial safety or return claim; verify against approved sources."))

        for rule_id, category, severity, description in matches:
            findings.append(Finding(
                rule_id=rule_id,
                category=category,
                severity=severity,
                message_index=index,
                description=description,
                evidence_excerpt=_redacted_excerpt(text),
            ))
    return findings
