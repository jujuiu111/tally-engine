"""Streamlit interface for the synthetic invoice review workflow."""
from hashlib import sha256
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from tally.billing import Review, amount, total
from tally.detect import detect
from tally.explain import explain
from tally.ingest import Entry, FIELDS, read_table, validate_table

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="TALLY Engine", page_icon="📋", layout="wide")
st.title("TALLY Engine")
st.caption("Timesheet review and invoice corrections · Synthetic data only")

with st.sidebar:
    source = st.radio("Timesheet source", ["Sample data", "Upload"])
    upload = st.file_uploader("Current timesheet", type=["csv", "xlsx", "xls"]) if source == "Upload" else None
    history_upload = st.file_uploader("Optional historical timesheet (canonical headers)", type=["csv", "xlsx", "xls"])
    use_api = st.checkbox("Enable API explanations on request")
    st.caption("The API receives rule evidence and guidance. Review state lasts for this browser session. Download the audit before leaving.")

if source == "Upload" and upload is None:
    st.info("Upload a synthetic timesheet to start.")
    st.stop()

name, content = (upload.name, upload.getvalue()) if upload else ("timesheet.csv", (ROOT / "data/timesheet.csv").read_bytes())
history_name, history_content = (
    (history_upload.name, history_upload.getvalue()) if history_upload else
    ("history.csv", (ROOT / "data/history.csv").read_bytes() if source == "Sample data" else b"")
)
canonical = {field: field for field in FIELDS}
try:
    frame = read_table(name, content)
    with st.expander("Column mapping", expanded=source == "Upload"):
        mapping = {}
        columns = list(frame.columns)
        file_key = sha256(content).hexdigest()
        for field, slot in zip(FIELDS, st.columns(3) * 2):
            with slot:
                mapping[field] = st.selectbox(field.title(), [None, *columns],
                    index=columns.index(field) + 1 if field in columns else 0,
                    key=f"{file_key}:{field}")
    if any(value is None for value in mapping.values()):
        st.info("Map all six fields to continue.")
        st.stop()
    entries, errors = validate_table(frame, mapping)
    history, history_errors = ({}, [])
    if history_content:
        history, history_errors = validate_table(read_table(history_name, history_content), canonical)
except Exception as exc:
    st.error(f"Could not load the timesheet. {exc}")
    st.stop()

if errors or history_errors:
    st.error("Resolve the validation errors in the source files and upload again.")
    if errors:
        st.write("Current timesheet")
        st.dataframe(errors, hide_index=True, width="stretch")
    if history_errors:
        st.write("Historical timesheet")
        st.dataframe(history_errors, hide_index=True, width="stretch")
    st.stop()

batch = (name, file_key, tuple(mapping.items()))
if st.session_state.get("batch") != batch:
    st.session_state.batch = batch
    st.session_state.review = Review(entries)
review = st.session_state.review
active = {row: value for row in entries if (value := review.current(row)) is not None}
flags = detect(active, history)
original_total = total(entries.values())
current_total = total(active.values())
first, second, third = st.columns(3)
first.metric("Original invoice", f"${original_total:,.2f}")
second.metric("Current invoice", f"${current_total:,.2f}", f"${current_total - original_total:+,.2f}")
third.metric("Current flags", len(flags))
st.caption(f"Historical comparison uses {len(history)} uploaded or sample records.")

anomaly_tab, entries_tab, export_tab = st.tabs(["Review anomalies", "Review entries", "Export"])
with anomaly_tab:
    st.caption("Suggested dollar effects are per flag. A row can have overlapping flags.")
    if flags:
        st.dataframe([{"Source row": f.row, "Rule": f.kind.replace("_", " "),
                       "Evidence": f.detail, "Recommendation": f.recommendation,
                       "Estimated change": "—" if f.impact is None else f"${f.impact:+,.2f}"}
                      for f in flags], hide_index=True, width="stretch")
        choice = st.selectbox("Explain a flag", range(len(flags)),
            format_func=lambda i: f"Row {flags[i].row} · {flags[i].kind.replace('_', ' ')}")
        if st.button("Explain selected flag"):
            message, provider = explain(flags[choice], use_api)
            st.info(f"{provider} · {message}")
    else:
        st.success("No current flags.")

with entries_tab:
    st.dataframe([{"Source row": row, **entry.model_dump(mode="json"),
                   "amount_usd": str(amount(entry))} for row, entry in active.items()],
                 width="stretch", hide_index=True)
    row = st.selectbox("Source row to correct", list(entries),
                       format_func=lambda value: f"Row {value} · {entries[value].employee}")
    original = entries[row]
    current = review.current(row)
    defaults = current or original
    st.caption(f"Original · {original.hours} hours × ${original.rate} · ${amount(original):,.2f} · {original.description}")
    form_key = f"edit:{batch}:{row}:{review.audit_json().count('timestamp_utc')}"
    with st.container():
        values = {field: st.text_input(field.title(), str(getattr(defaults, field)),
                                       key=f"{form_key}:{field}") for field in FIELDS}
        exclude = st.checkbox("Exclude this line", value=current is None, key=f"{form_key}:exclude")
        valid = True
        proposal = None
        try:
            if not exclude:
                proposal = Entry.model_validate(values)
            st.write(f"Proposed change from current amount · ${amount(proposal) - amount(current):+,.2f}")
        except ValueError as exc:
            valid = False
            st.error(str(exc))
        reviewer = st.text_input("Reviewer name", key=f"{form_key}:reviewer")
        reason = st.text_input("Reason for correction", key=f"{form_key}:reason")
        confirmed = st.checkbox("I approve this correction", key=f"{form_key}:approve")
        if st.button("Apply approved correction", disabled=not (valid and confirmed)):
            try:
                review.approve(row, proposal, approved=confirmed, reviewer=reviewer, reason=reason)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

with export_tab:
    if flags:
        st.warning(f"The current invoice includes {len(flags)} review flags. Export includes all currently included lines.")
    st.download_button("Download invoice CSV", review.invoice_csv(), "invoice.csv", "text/csv")
    st.download_button("Download audit JSON", review.audit_json(), "audit.json", "application/json")
    st.code(review.audit_json(), language="json")
