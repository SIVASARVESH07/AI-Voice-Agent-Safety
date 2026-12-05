# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Siva Sarvesh G   

**Institution & Roll Identifier:** Anna University, CEG | 2023103042 

**GitHub Repository Link:** https://github.com/SIVASARVESH07/AI-Voice-Agent-Safety.git

**Target Commit Hash:** 989e911339ebd854165a041458b8ac462dbbea56

## 1. Problem Definition

The task is to continuously audit autonomous voice-agent conversations for policy violations and safety breaches at a stated scale of 100,000 calls per day. VoiceGuard implements a transcript-level validation prototype that detects selected privacy, credential-collection, and financial-claim risks. It does not claim complete policy coverage or real-time audio monitoring.

## 2. Solution Approach with Use Case

1. A call-completion service exports a structured JSONL record containing a call ID and ordered speaker messages.
2. The ingestion layer validates the record and rejects malformed input.
3. Independent detectors inspect agent messages; customer messages are excluded from agent-behaviour findings.
4. Findings receive severity levels and a deterministic risk score. Critical findings are blocked; other findings are sent for review.
5. The CLI writes a JSON report; the API and dashboard expose the same audit engine.

**Trade-off:** deterministic rules are reproducible, explainable, and fast, but less context-aware than a learned classifier. An ML/LLM detector should be added only behind a separately measured interface with labelled evaluation data; it should not override critical deterministic safeguards.

## 3. User Interface Design

The Streamlit dashboard summarizes calls audited, flagged calls, flag rate, severity distribution, and call-level findings. The REST API supports integration with a call-monitoring platform. The primary evaluation path is the CLI and JSON report.

## 4. System Architecture & Technical Approach

The code is organized under `src/voiceguard`. Pydantic models define input/output contracts; rule functions perform pattern checks; the engine aggregates findings; the service handles batch processing and duplicate-ID validation; the CLI/API/dashboard are adapters around the same engine. The risk score is `min(100, sum(severity_points))`, with medium=20, high=35, and critical=50. A Luhn checksum is applied to card-number candidates to reduce random digit-sequence matches. PII evidence is redacted before it enters findings.

## 5. Invariants, Concurrency & Edge Conditions

The implementation guarantees a score in `[0,100]`, agent-role isolation, rejection of duplicate call IDs within a batch, critical-finding escalation to `blocked`, and redaction of detected email/phone/card values in evidence excerpts. Tests include empty batches, malformed JSONL, negated OTP warnings, qualified statements such as “cannot guarantee”, invalid Luhn candidates, and valid card-number candidates. Batch work is concurrent within a bounded thread pool; the current deployment is single-process and does not provide durable queue semantics.

## 6. Empirical Benchmarks & Performance Metrics

A local synthetic run processed 100,000 one-message calls in 3.679 seconds (27,180.53 calls/second) with 8 workers. Environment: Linux execution container, 3 vCPUs, Python 3.13.5, 100,000 generated calls cycling through four fixed transcript templates. This run used the container environment rather than the pinned Python 3.11 Docker image; rerun `make benchmark` in the final evaluation image and replace this measurement with that result. The benchmark excludes audio transcription, network, database, and human-review latency, so it is not a production SLA.

## 7. Trade-Off Analysis & Scalability Limits

In-memory batch processing avoids database and network overhead but limits durability and horizontal scale. At 10× load, the likely constraints are process memory, report serialization, and single-host CPU capacity. The next architecture is a stateless API tier, durable queue, horizontally scaled workers, and a secured event store with retention controls. Audio transcription and human review are separate downstream capacity constraints.

## 8. AI Assistance Audit Log

**Tool used for this revision:** OpenAI ChatGPT for code review, restructuring, documentation, and test-case generation. The existing secret-request detector could flag a safety warning such as “Do not share your OTP” because it matched the words “share” and “OTP” without considering negation. The revised detector suppresses this pattern and adds a regression test. The earlier card detector also treated any 13–19 digit sequence as card-like; the revised implementation requires a Luhn checksum and tests both valid and invalid candidates. Review and verify these changes before submission. Add any other AI tools actually used by the candidate; do not claim tools or tests that were not used.
