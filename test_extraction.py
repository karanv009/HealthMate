
import streamlit as st

from document_parser import extract_text
from groq_engine import extract_actions


st.set_page_config(
    page_title="MediSync Extraction Test",
    layout="wide"
)

st.title("MediSync AI - Extraction Testing")

st.warning(
    "Educational prototype. Use synthetic reports only. "
    "Extracted text is sent to the Groq API."
)

uploaded_file = st.file_uploader(
    "Upload synthetic medical document",
    type=["pdf", "txt"]
)

notes = st.text_area(
    "Or paste synthetic medical notes"
)

if st.button("Extract Health Actions"):

    try:
        text = (
            extract_text(uploaded_file)
            if uploaded_file
            else notes
        )

        with st.expander("Original Document"):
            st.text(text)

        with st.spinner("Groq is extracting actions..."):
            actions = extract_actions(text)

        st.success("Extraction successful!")

        st.metric(
            "Total Actions",
            len(actions)
        )

        st.subheader("Structured JSON")
        st.json({"actions": actions})

        st.subheader("Extracted Actions")
        st.dataframe(actions)

    except Exception:
        st.error(
            "Extraction failed. Check the document "
            "and API configuration."
        )
