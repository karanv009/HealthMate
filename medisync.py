"""Redesigned MediSync AI document ingestion, HITL verification, and export dashboard."""

import hashlib
import html
import pandas as pd
import streamlit as st
from pydantic import ValidationError

from document_parser import extract_text
from export_engine import export_csv, export_json
from groq_engine import extract_actions
from schemas import ExtractionResult
from theme import apply_theme
from ui_components import (
    ICONS,
    render_category_cards,
    render_kpi_card,
    render_navbar,
    render_workflow_stepper,
)

apply_theme()
render_navbar(active_page="medisync")

# ==========================================
# SESSION STATE
# ==========================================
defaults = {
    "document_id": None,
    "actions": None,
    "approved": None,
    "review_snapshot": None,
    "editor_version": 0,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_review() -> None:
    """Clear extracted actions and confirmation state without touching theme."""
    st.session_state.actions = None
    st.session_state.approved = None
    st.session_state.review_snapshot = None
    st.session_state.editor_version += 1


def _format_file_size(num_bytes: int) -> str:
    """Format byte count into a clean human-readable string."""
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


# ==========================================
# HEADER & SAFETY NOTICE
# ==========================================
st.markdown(
    f'<div class="hm-card-sm" style="margin-bottom: 1rem; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.75rem;">'
    f'<div style="display:flex; align-items:center; gap:0.85rem;">'
    f'<div class="hm-icon-well" style="width:44px; height:44px;">{ICONS["layers"]}</div>'
    f"<div>"
    f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; font-size:1.3rem; color:var(--text-primary);">MediSync AI</div>'
    f'<div style="font-size:0.88rem; color:var(--text-secondary);">Turn synthetic healthcare documents into structured, human-verified actions</div>'
    f"</div></div>"
    f'<span class="hm-badge">Synthetic Data Only · Not Clinical Authorization</span>'
    f"</div>",
    unsafe_allow_html=True,
)

st.warning(
    "Educational prototype. Use synthetic reports only. "
    "Document text is sent to the Groq API. "
    "Review approval is not clinical authorization."
)

# ==========================================
# DETERMINE WORKFLOW STAGE FOR STEPPER
# ==========================================
actions_state = st.session_state.actions
approved_state = st.session_state.approved

if approved_state is not None:
    stepper_stage = 4
    stepper_done = {1, 2, 3, 4}
elif actions_state is not None:
    stepper_stage = 3
    stepper_done = {1, 2}
else:
    stepper_stage = 1
    stepper_done = set()

render_workflow_stepper(stepper_stage, stepper_done)

# ==========================================
# DOCUMENT INGESTION SECTION
# ==========================================
ingest_col1, ingest_col2 = st.columns([1.05, 1.0], gap="large")

with ingest_col1:
    st.markdown(
        '<div style="font-weight:700; font-size:0.98rem; margin-bottom:0.45rem; color:var(--text-primary);">'
        "Upload Document (PDF or TXT)"
        "</div>",
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Drop a PDF or TXT file here, or click to browse",
        type=["pdf", "txt"],
        key="medisync_file_uploader",
    )
    if uploaded_file is not None:
        size_label = _format_file_size(uploaded_file.size)
        st.markdown(
            f'<div class="hm-card-sm" style="margin-top:0.5rem; padding:0.65rem 0.9rem; display:flex; align-items:center; justify-content:space-between;">'
            f'<div style="display:flex; align-items:center; gap:0.55rem; font-weight:600; font-size:0.88rem;">'
            f'<span style="color:var(--accent-primary); display:flex;">{ICONS["document"]}</span>'
            f'<span>{html.escape(uploaded_file.name)}</span>'
            f"</div>"
            f'<span style="font-size:0.8rem; color:var(--text-secondary); font-weight:600;">{html.escape(size_label)}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )

with ingest_col2:
    st.markdown(
        '<div style="font-weight:700; font-size:0.98rem; margin-bottom:0.45rem; color:var(--text-primary);">'
        "Or Paste Synthetic Medical Notes"
        "</div>",
        unsafe_allow_html=True,
    )
    notes = st.text_area(
        "Paste synthetic medical notes",
        height=165,
        placeholder='e.g., "Follow-up appointment in 3 months. Continue Vitamin D 1000 IU daily."',
        label_visibility="collapsed",
        key="medisync_notes_input",
    )

st.markdown('<div style="height: 0.45rem;"></div>', unsafe_allow_html=True)

consent = st.checkbox(
    "I confirm this is synthetic test data that can be sent to Groq.",
    key="medisync_consent_checkbox",
)

btn_col1, btn_col2, _ = st.columns([1.4, 0.9, 1.7], gap="medium")
with btn_col1:
    extract_button = st.button(
        "✨  Extract Health Actions",
        type="primary",
        disabled=not consent,
        use_container_width=True,
        key="medisync_extract_btn",
    )
with btn_col2:
    reset_button = st.button(
        "Reset Analysis",
        use_container_width=True,
        key="medisync_reset_btn",
    )

# ==========================================
# DOCUMENT PROCESSING
# ==========================================
if reset_button:
    reset_review()
    st.rerun()

try:
    if uploaded_file is not None:
        text = extract_text(uploaded_file)
        source = uploaded_file.name
    else:
        text = notes.strip()
        source = "Pasted Medical Notes"
except Exception:
    reset_review()
    st.error("Unable to read the uploaded document.")
    st.stop()

document_id = hashlib.sha256(
    (source + "\0" + text).encode("utf-8")
).hexdigest()

if st.session_state.document_id != document_id:
    reset_review()
    st.session_state.document_id = document_id

# ==========================================
# GROQ EXTRACTION
# ==========================================
if extract_button:
    reset_review()

    if not text.strip():
        st.warning("Please upload a PDF/TXT document or enter synthetic notes.")
    else:
        try:
            with st.spinner("Extracting structured health actions with Groq..."):
                st.session_state.actions = extract_actions(text)
            st.success("Document processed successfully!")
            st.rerun()
        except Exception:
            st.error(
                "Extraction failed. Check the document and Groq API configuration."
            )

# ==========================================
# CATEGORY OVERVIEW CARDS (LIVE VALUES)
# ==========================================
actions = st.session_state.actions
categories = ["Medication", "Appointment", "Lab Test", "Lifestyle"]

if actions:
    df_counts = pd.DataFrame(actions)
    live_counts = {
        cat: int((df_counts["category"] == cat).sum()) for cat in categories
    }
    has_extraction = True
else:
    live_counts = {cat: 0 for cat in categories}
    has_extraction = False

st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
render_category_cards(live_counts, has_extraction=has_extraction)

if actions is None:
    st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
    st.info(
        "Upload a synthetic PDF/TXT document or paste notes, confirm the consent checkbox, "
        "and click 'Extract Health Actions' to begin."
    )
    st.stop()

if not actions:
    st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
    st.info("No documented health actions were found in this document.")
    st.stop()

# ==========================================
# HITL VERIFICATION DASHBOARD
# ==========================================
st.divider()
st.subheader("MediSync AI — Human-in-the-Loop Review")
st.caption(
    "Compare each extracted action against the original document. "
    "Edit any inaccuracies and set Review Status to Approved or Rejected."
)

df = pd.DataFrame(actions)
df["review_status"] = "Pending"

# Placeholders for top KPI row (updated from edited_df below via container ordering)
kpi_container = st.container()

st.markdown('<div style="height: 0.65rem;"></div>', unsafe_allow_html=True)

preview_col, table_col = st.columns([1.0, 1.85], gap="large")

with preview_col:
    st.markdown(
        f'<div class="hm-card" style="padding:1.15rem;">'
        f'<div style="display:flex; align-items:center; gap:0.55rem; margin-bottom:0.6rem;">'
        f'<span style="color:var(--accent-primary); display:flex;">{ICONS["document"]}</span>'
        f'<span style="font-weight:700; font-size:0.98rem; color:var(--text-primary);">Document Preview</span>'
        f"</div>"
        f'<div style="font-size:0.8rem; color:var(--text-secondary); margin-bottom:0.6rem;">Source: <strong>{html.escape(source)}</strong></div>'
        f'<div class="hm-doc-preview">{html.escape(text)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

with table_col:
    st.markdown(
        '<div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.55rem;">'
        '<span style="font-weight:700; font-size:0.98rem; color:var(--text-primary);">Structured Actions (Editable)</span>'
        '<div style="display:flex; gap:0.4rem; flex-wrap:wrap;">'
        '<span class="hm-status-pill hm-status-approved">● Approved</span>'
        '<span class="hm-status-pill hm-status-pending">● Pending</span>'
        '<span class="hm-status-pill hm-status-rejected">● Rejected</span>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    edited_df = st.data_editor(
        df,
        key=f"editor_{st.session_state.editor_version}",
        hide_index=True,
        num_rows="fixed",
        disabled=["evidence"],
        use_container_width=True,
        column_order=[
            "category",
            "action",
            "details",
            "timing",
            "evidence",
            "review_status",
        ],
        column_config={
            "category": st.column_config.SelectboxColumn(
                "Category",
                options=categories,
                required=True,
            ),
            "action": st.column_config.TextColumn(
                "Action",
                required=True,
                width="medium",
            ),
            "details": st.column_config.TextColumn(
                "Details",
                width="medium",
            ),
            "timing": st.column_config.TextColumn(
                "Timing",
                width="medium",
            ),
            "evidence": st.column_config.TextColumn(
                "Original Evidence",
                width="large",
            ),
            "review_status": st.column_config.SelectboxColumn(
                "Review Status",
                options=["Pending", "Approved", "Rejected"],
                required=True,
            ),
        },
    )

# ==========================================
# VERIFICATION METRICS & PROGRESS
# ==========================================
approved_df = edited_df[edited_df["review_status"] == "Approved"]
rejected_df = edited_df[edited_df["review_status"] == "Rejected"]
pending_df = edited_df[edited_df["review_status"] == "Pending"]

total_count = len(edited_df)
approved_count = len(approved_df)
rejected_count = len(rejected_df)
pending_count = len(pending_df)

with kpi_container:
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_kpi_card("Total Extracted", total_count, "document", tone="neutral")
    with k2:
        render_kpi_card("Approved", approved_count, "check", tone="approved")
    with k3:
        render_kpi_card("Pending", pending_count, "clock", tone="pending")
    with k4:
        render_kpi_card("Rejected", rejected_count, "x_circle", tone="rejected")

progress = (approved_count + rejected_count) / total_count if total_count else 0.0

st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
prog_col1, prog_col2 = st.columns([2.2, 1.0], vertical_alignment="center", gap="large")

with prog_col1:
    st.markdown(
        f'<div style="font-weight:600; font-size:0.9rem; margin-bottom:0.35rem; color:var(--text-primary);">'
        f"Review Progress — {progress * 100:.0f}% ({approved_count + rejected_count} of {total_count} reviewed)"
        f"</div>",
        unsafe_allow_html=True,
    )
    st.progress(progress)

with prog_col2:
    confirm_clicked = st.button(
        "Confirm Reviewed Actions",
        type="primary",
        disabled=pending_count > 0,
        use_container_width=True,
        key="medisync_confirm_btn",
    )

if pending_count > 0:
    st.info("Review all pending actions (approve or reject) before confirming.")

# ==========================================
# INVALIDATE STALE CONFIRMATION
# ==========================================
current_snapshot = edited_df.to_json(orient="records")

if st.session_state.review_snapshot != current_snapshot:
    st.session_state.approved = None
    st.session_state.review_snapshot = None

# ==========================================
# FINAL HUMAN CONFIRMATION
# ==========================================
if confirm_clicked:
    try:
        verified_actions = approved_df.drop(columns=["review_status"]).to_dict(
            orient="records"
        )
        validated = ExtractionResult.model_validate({"actions": verified_actions})
        st.session_state.approved = validated.model_dump()["actions"]
        st.session_state.review_snapshot = current_snapshot
        st.rerun()
    except ValidationError:
        st.error(
            "Some approved actions contain invalid fields. "
            "Please correct them before confirming."
        )

# ==========================================
# VERIFIED RESULTS & EXPORT
# ==========================================
if st.session_state.approved is not None:
    if st.session_state.approved:
        st.success("Human review completed successfully!")
        st.subheader("Verified Health Actions")
        st.dataframe(
            pd.DataFrame(st.session_state.approved),
            hide_index=True,
            use_container_width=True,
        )
        with st.expander("View Verified JSON"):
            st.json({"actions": st.session_state.approved})
    else:
        st.info("Review completed. No actions were approved.")

if (
    st.session_state.approved
    and st.session_state.review_snapshot == current_snapshot
    and pending_count == 0
):
    st.divider()
    st.subheader("Export Verified Health Actions")

    verified_actions = st.session_state.approved
    st.caption(
        f"{len(verified_actions)} confirmed and approved action(s) are ready for download."
    )

    try:
        json_data = export_json(verified_actions)
        csv_data = export_csv(verified_actions)

        exp_col1, exp_col2 = st.columns(2, gap="medium")
        with exp_col1:
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name="medisync_health_actions.json",
                mime="application/json",
                use_container_width=True,
                key="download_json",
            )
        with exp_col2:
            st.download_button(
                label="Download CSV",
                data=csv_data.encode("utf-8-sig"),
                file_name="medisync_health_actions.csv",
                mime="text/csv",
                use_container_width=True,
                key="download_csv",
            )

        st.info(
            "Exported actions are reviewed transcriptions of the original document, "
            "not new medical recommendations or clinical authorization."
        )
    except (ValidationError, ValueError):
        st.error(
            "Unable to export the reviewed actions. "
            "Please verify the data and confirm again."
        )
