from fastapi import FastAPI, HTTPException
from .engine import audit_call
from .models import CallTranscript
from .service import audit_batch

app = FastAPI(
    title="VoiceGuard Safety Audit API",
    version="1.0.0",
    description="Audits AI voice-agent transcripts for selected safety risks."
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/audit")
def audit_one(call: CallTranscript):
    return audit_call(call)


@app.post("/audit/batch")
def audit_many(calls: list[CallTranscript]):
    try:
        return audit_batch(calls)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
