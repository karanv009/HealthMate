
"""Human-in-the-Loop verification dashboard for MediSync AI."""

import hashlib
import streamlit as st
import pandas as pd

from pydantic import ValidationError
from document_parser import extract_text
from groq_engine import extract_actions
from schemas import ExtractionResult
from export_engine import export_json, export_csv


# ----------------------------------------
# PAGE CONFIGURATION
# ----------------------------------------

st.set_page_config(
    page_title="MediSync AI",
    page_icon="🩺",
    layout="wide"
)

st.title("MediSync AI")

st.caption(
    "Intelligent Medical Document Parsing "
    "& Human Verification System"
)

st.warning(
    "Educational prototype. Use synthetic reports only. "
    "Document text is sent to the Groq API. "
    "Review approval is not clinical authorization."
)


# ----------------------------------------
# SESSION STATE
# ----------------------------------------

defaults = {
    "document_id": None,
    "actions": None,
    "approved": None,
    "review_snapshot": None,
    "editor_version": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_review():
    st.session_state.actions = None
    st.session_state.approved = None
    st.session_state.review_snapshot = None
    st.session_state.editor_version += 1


# ----------------------------------------
# SIDEBAR
# ----------------------------------------

with st.sidebar:

    st.header("MediSync AI")

    st.subheader("Upload Document")

    uploaded_file = st.file_uploader(
        "Choose a PDF or TXT file",
        type=["pdf", "txt"]
    )

    notes = st.text_area(
        "Or paste synthetic medical notes",
        height=180
    )

    consent = st.checkbox(
        "I confirm this is synthetic test data "
        "that can be sent to Groq."
    )

    extract_button = st.button(
        "Extract Health Actions",
        type="primary",
        disabled=not consent
    )

    reset_button = st.button("Reset Analysis")

    st.divider()

    st.caption("Powered by Groq LLM")

    st.caption("Human-in-the-Loop Verification")


# ----------------------------------------
# DOCUMENT PROCESSING
# ----------------------------------------

if reset_button:
    reset_review()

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


# Reset old actions if the document changes.

document_id = hashlib.sha256(
    (source + "\0" + text).encode("utf-8")
).hexdigest()

if st.session_state.document_id != document_id:

    reset_review()

    st.session_state.document_id = document_id


# ----------------------------------------
# GROQ EXTRACTION
# ----------------------------------------

if extract_button:

    reset_review()

    if not text.strip():

        st.warning("Please upload a document or enter notes.")

    else:

        try:

            with st.spinner("Extracting health actions..."):

                st.session_state.actions = extract_actions(
                    text
                )

            st.success("Document processed successfully!")

        except Exception:

            st.error(
                "Extraction failed. Check the document "
                "and Groq API configuration."
            )


# ----------------------------------------
# ORIGINAL DOCUMENT PREVIEW
# ----------------------------------------

if text:

    with st.expander("View Original Document"):

        st.caption(source)

        st.text(text)


# ----------------------------------------
# EXTRACTED ACTIONS
# ----------------------------------------

actions = st.session_state.actions

if actions is None:

    st.info(
        "Upload a document and click "
        "'Extract Health Actions' to begin."
    )

    st.stop()


if not actions:

    st.info("No documented health actions were found.")

    st.stop()


# ----------------------------------------
# DASHBOARD METRICS
# ----------------------------------------

st.subheader("Extraction Overview")

df = pd.DataFrame(actions)

categories = [
    "Medication",
    "Appointment",
    "Lab Test",
    "Lifestyle"
]

columns = st.columns(5)

columns[0].metric(
    "Total Actions",
    len(df)
)

for index, category in enumerate(categories):

    columns[index + 1].metric(
        category,
        int((df["category"] == category).sum())
    )


# ----------------------------------------
# HUMAN-IN-THE-LOOP TABLE
# ----------------------------------------

st.divider()

st.subheader("Review Extracted Health Actions")

st.caption(
    "Compare each action with the original report. "
    "Correct any extraction errors and select a review status."
)

df["review_status"] = "Pending"

edited_df = st.data_editor(
    df,

    key=f"editor_{st.session_state.editor_version}",

    hide_index=True,

    num_rows="fixed",

    disabled=["evidence"],

    column_order=[
        "category",
        "action",
        "details",
        "timing",
        "evidence",
        "review_status"
    ],

    column_config={

        "category": st.column_config.SelectboxColumn(
            "Category",
            options=categories,
            required=True
        ),

        "action": st.column_config.TextColumn(
            "Health Action",
            required=True,
            width="medium"
        ),

        "details": st.column_config.TextColumn(
            "Details",
            width="medium"
        ),

        "timing": st.column_config.TextColumn(
            "Timing",
            width="medium"
        ),

        "evidence": st.column_config.TextColumn(
            "Original Evidence",
            width="large"
        ),

        "review_status": st.column_config.SelectboxColumn(
            "Review Status",
            options=[
                "Pending",
                "Approved",
                "Rejected"
            ],
            required=True
        )
    }
)


# ----------------------------------------
# VERIFICATION METRICS
# ----------------------------------------

approved_df = edited_df[
    edited_df["review_status"] == "Approved"
]

rejected_df = edited_df[
    edited_df["review_status"] == "Rejected"
]

pending_df = edited_df[
    edited_df["review_status"] == "Pending"
]

approved_count = len(approved_df)
rejected_count = len(rejected_df)
pending_count = len(pending_df)

st.subheader("Verification Progress")

col1, col2, col3 = st.columns(3)

col1.metric("Approved", approved_count)

col2.metric("Rejected", rejected_count)

col3.metric("Pending", pending_count)

progress = (
    approved_count + rejected_count
) / len(edited_df)

st.progress(progress)

st.caption(
    f"{progress * 100:.0f}% of actions reviewed"
)


# ----------------------------------------
# INVALIDATE OLD CONFIRMATION
# ----------------------------------------

current_snapshot = edited_df.to_json(
    orient="records"
)

if st.session_state.review_snapshot != current_snapshot:

    st.session_state.approved = None

    st.session_state.review_snapshot = None


# ----------------------------------------
# FINAL HUMAN CONFIRMATION
# ----------------------------------------

st.divider()

if pending_count:

    st.info(
        "Review all pending actions before confirming."
    )

if st.button(
    "Confirm Reviewed Actions",
    type="primary",
    disabled=pending_count > 0
):

    try:

        verified_actions = approved_df.drop(
            columns=["review_status"]
        ).to_dict(orient="records")

        validated = ExtractionResult.model_validate(
            {"actions": verified_actions}
        )

        st.session_state.approved = (
            validated.model_dump()["actions"]
        )

        st.session_state.review_snapshot = current_snapshot

    except ValidationError:

        st.error(
            "Some approved actions contain invalid fields. "
            "Please correct them before confirming."
        )


# ----------------------------------------
# VERIFIED RESULTS
# ----------------------------------------

if st.session_state.approved is not None:

    if st.session_state.approved:

        st.success(
            "Human review completed successfully!"
        )

        st.subheader("Verified Health Actions")

        st.dataframe(
            pd.DataFrame(st.session_state.approved),
            hide_index=True
        )

        with st.expander("View Verified JSON"):

            st.json({
                "actions": st.session_state.approved
            })

    else:

        st.info(
            "Review completed. No actions were approved."
        )


# ----------------------------------------
# PHASE 6: EXPORT VERIFIED HEALTH ACTIONS
# ----------------------------------------

if (
    st.session_state.approved
    and st.session_state.review_snapshot == current_snapshot
    and pending_count == 0
):

    st.divider()

    st.subheader("Export Verified Health Actions")

    verified_actions = st.session_state.approved

    st.caption(
        f"{len(verified_actions)} confirmed actions "
        "are available for download."
    )

    try:

        # Generate JSON and CSV data.

        json_data = export_json(verified_actions)

        csv_data = export_csv(verified_actions)

        # Create download buttons.

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name="medisync_health_actions.json",
                mime="application/json",
                use_container_width=True,
                key="download_json"
            )

        with col2:

            st.download_button(
                label="Download CSV",
                data=csv_data.encode("utf-8-sig"),
                file_name="medisync_health_actions.csv",
                mime="text/csv",
                use_container_width=True,
                key="download_csv"
            )

        st.caption(
            "Only confirmed and approved actions "
            "are included in these downloads."
        )

        st.info(
            "Exported actions are reviewed transcriptions "
            "of the original document, not new medical "
            "recommendations."
        )

    except (ValidationError, ValueError):

        st.error(
            "Unable to export the reviewed actions. "
            "Please verify the data and confirm again."
        )
