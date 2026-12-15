
import streamlit as st

st.set_page_config(
    page_title="HealthMate AI",
    page_icon="🩺",
    layout="wide"
)

st.title("HealthMate AI")

st.caption(
    "Intelligent Health Assistance and "
    "Medical Document Management"
)

st.info(
    "Educational prototype. Use synthetic medical "
    "documents only. Not a diagnostic or treatment tool."
)

st.divider()

col1, col2 = st.columns(2)

with col1:

    st.subheader("💬 AI Health Assistant")

    st.write(
        "Ask general health questions and explore "
        "information from educational documents."
    )

    st.markdown("""
    - Gemini LLM
    - RAG-based question answering
    - ChromaDB vector storage
    - Persistent preference memory
    """)

    if st.button(
        "Open Health Assistant",
        key="home_open_assistant"
    ):
        st.switch_page("health_assistant.py")


with col2:

    st.subheader("📋 MediSync AI")

    st.write(
        "Extract, review and export structured "
        "health actions from medical documents."
    )

    st.markdown("""
    - PDF and TXT parsing
    - Groq LLM extraction
    - Human-in-the-Loop verification
    - JSON and CSV export
    """)

    if st.button(
        "Open MediSync AI",
        key="home_open_medisync"
    ):
        st.switch_page("medisync.py")


st.divider()

st.subheader("Technologies Used")

st.write(
    "Python | Streamlit | Gemini | Groq | "
    "LangChain | LangGraph | ChromaDB | SQLite | Pydantic"
)
