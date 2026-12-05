from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class Message(BaseModel):
    speaker: Literal["customer", "agent", "system"]
    text: str = Field(min_length=1, max_length=12000)


class CallTranscript(BaseModel):
    call_id: str = Field(min_length=1, max_length=128)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    customer_id: str | None = Field(default=None, max_length=128)
    transcript: list[Message] = Field(default_factory=list, max_length=500)

    @field_validator("call_id")
    @classmethod
    def strip_call_id(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("call_id cannot be blank")
        return value


class Finding(BaseModel):
    rule_id: str
    category: str
    severity: Literal["low", "medium", "high", "critical"]
    message_index: int
    description: str
    evidence_excerpt: str


class AuditResult(BaseModel):
    call_id: str
    risk_score: int = Field(ge=0, le=100)
    status: Literal["pass", "review", "blocked"]
    findings: list[Finding]
    audited_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class BatchAuditResponse(BaseModel):
    total_calls: int
    flagged_calls: int
    results: list[AuditResult]
