from pathlib import Path
import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title="VoiceGuard", page_icon="🛡️", layout="wide")
st.title("🛡️ VoiceGuard — Safety Audit Dashboard")
st.caption("Transcript-based demonstrator. Findings are heuristic review signals, not proof of a violation.")

report_path = Path("reports/audit_report.json")
uploaded = st.file_uploader("Upload an audit_report.json", type=["json"])
if uploaded:
    data = json.load(uploaded)
elif report_path.exists():
    data = json.loads(report_path.read_text(encoding="utf-8"))
else:
    st.info("No report found. Run `make run` or upload an audit_report.json.")
    st.stop()

results = data.get("results", [])
total = data.get("total_calls", len(results))
flagged = data.get("flagged_calls", sum(r.get("status") != "pass" for r in results))

c1, c2, c3 = st.columns(3)
c1.metric("Calls audited", total)
c2.metric("Calls flagged", flagged)
c3.metric("Flag rate", f"{(flagged / total * 100) if total else 0:.1f}%")

rows = []
for result in results:
    for finding in result.get("findings", []):
        rows.append({
            "Call ID": result.get("call_id"),
            "Status": result.get("status"),
            "Risk score": result.get("risk_score"),
            "Rule": finding.get("rule_id"),
            "Category": finding.get("category"),
            "Severity": finding.get("severity"),
            "Description": finding.get("description"),
            "Evidence": finding.get("evidence_excerpt"),
        })

if rows:
    frame = pd.DataFrame(rows)
    st.subheader("Findings")
    st.dataframe(frame, use_container_width=True, hide_index=True)
    st.subheader("Findings by severity")
    st.bar_chart(frame["Severity"].value_counts())
else:
    st.success("No findings in this report.")

st.subheader("Call-level results")
st.dataframe(pd.DataFrame([
    {"Call ID": r.get("call_id"), "Status": r.get("status"), "Risk score": r.get("risk_score"),
     "Finding count": len(r.get("findings", []))}
    for r in results
]), use_container_width=True, hide_index=True)
