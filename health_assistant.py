import streamlit as st
from chatbot import stream_health_assistant, llm
from rag import (
    index_pdf,
    retrieve_documents,
    build_medical_context,
    get_source_references,
    list_indexed_documents,
)
from memory import (
    init_memory_db,
    get_memories,
    format_memories_for_prompt,
    extract_and_save_memories,
    delete_user_memories,
)


# Fixed ID is ONLY for a single-user local assignment demo.
# Use an authenticated user ID before supporting multiple users.
DEMO_USER_ID = "healthmate-demo-user"


# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="HealthMate",
    page_icon="🩺",
    layout="centered"
)


# ==========================================
# AVATARS
# ==========================================

USER_AVATAR = "assets/user.png"
BOT_AVATAR = "assets/chatbot.png"


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown(
    """
    <style>

    /* =====================================
       MAIN APP
       ===================================== */

    .block-container {
        max-width: 850px;
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 2rem;
    }


    /* =====================================
       HEADER
       ===================================== */

    h1 {
        font-size: 3rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.2rem !important;
    }


    /* =====================================
       QUICK QUESTION SECTION
       ===================================== */

    .quick-title {
        font-size: 1.15rem;
        font-weight: 600;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }


    /* =====================================
       QUICK QUESTION BUTTONS
       ===================================== */

    div.stButton > button {
        width: 100%;
        min-height: 75px;
        border-radius: 14px;
        text-align: left;
        padding: 12px 16px;
        transition:
            transform 0.2s ease,
            box-shadow 0.2s ease,
            border-color 0.2s ease,
            background 0.2s ease;
    }

    div.stButton > button:hover {
        transform: translateY(-2px);
    }


    /* =====================================
       CHAT MESSAGE SPACING
       ===================================== */

    [data-testid="stChatMessage"] {
        padding-top: 0.6rem;
        padding-bottom: 0.6rem;
    }


    /* =====================================
       CHAT MESSAGE CONTENT
       ===================================== */

    [data-testid="stChatMessageContent"] {
        border-radius: 16px;
        padding: 0.85rem 1rem;
        line-height: 1.65;
        max-width: 100%;
    }


    /* =====================================
       DARK THEME
       ===================================== */

    [data-theme="dark"] div.stButton > button {
        background: #11151f;
        color: #f8fafc;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    [data-theme="dark"] div.stButton > button:hover {
        background: #181e2a;
        border-color: rgba(139, 92, 246, 0.6);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
    }

    [data-theme="dark"] [data-testid="stChatMessageContent"] {
        background: #11151f;
        border: 1px solid rgba(255, 255, 255, 0.07);
    }

    [data-theme="dark"] [data-testid="stChatInput"] textarea {
        background: #111827 !important;
        color: #f8fafc !important;
        border: 1px solid rgba(139, 92, 246, 0.45) !important;
    }

    [data-theme="dark"] [data-testid="stChatInput"] textarea:focus {
        border-color: #8b5cf6 !important;
        box-shadow:
            0 0 0 2px rgba(139, 92, 246, 0.12),
            0 0 20px rgba(139, 92, 246, 0.08) !important;
    }

    [data-theme="dark"] [data-testid="stChatInput"] textarea::placeholder {
        color: #94a3b8 !important;
    }


    /* =====================================
       LIGHT THEME
       ===================================== */

    [data-theme="light"] div.stButton > button {
        background: #ffffff;
        color: #1f2937;
        border: 1px solid #e5e7eb;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }

    [data-theme="light"] div.stButton > button:hover {
        background: #f8f7ff;
        color: #111827;
        border-color: #8b5cf6;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
    }

    [data-theme="light"] [data-testid="stChatMessageContent"] {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
    }

    [data-theme="light"] [data-testid="stChatInput"] textarea {
        background: #ffffff !important;
        color: #1f2937 !important;
        border: 1px solid #d1d5db !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }

    [data-theme="light"] [data-testid="stChatInput"] textarea:focus {
        border-color: #8b5cf6 !important;
        box-shadow:
            0 0 0 2px rgba(139, 92, 246, 0.10),
            0 4px 20px rgba(0, 0, 0, 0.06) !important;
    }

    [data-theme="light"] [data-testid="stChatInput"] textarea::placeholder {
        color: #6b7280 !important;
    }


    /* =====================================
       CHAT INPUT
       ===================================== */

    [data-testid="stChatInput"] {
        border-radius: 18px !important;
    }

    [data-testid="stChatInput"] button {
        border-radius: 12px !important;
    }


    /* =====================================
       MOBILE RESPONSIVENESS
       ===================================== */

    @media (max-width: 600px) {

        .block-container {
            padding-left: 0.7rem;
            padding-right: 0.7rem;
            padding-top: 1.2rem;
        }

        h1 {
            font-size: 2.2rem !important;
        }

        [data-testid="stChatMessageContent"] {
            padding: 0.7rem 0.85rem;
            font-size: 14px;
        }

        div.stButton > button {
            min-height: 65px;
            font-size: 14px;
        }
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# HEADER
# ==========================================

st.title("🩺 HealthMate")

st.caption(
    "AI Health & Wellness Assistant"
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ==========================================
# ASSIGNMENT 2: PDF RAG + PERSISTENT MEMORY
# ==========================================

init_memory_db()

with st.sidebar:

    st.header("📚 Medical Knowledge Base")
    st.caption("Upload a text-based medical PDF to make it searchable.")

    uploaded_pdf = st.file_uploader(
        "Choose a medical PDF",
        type=["pdf"],
        key="medical_pdf_upload",
    )

    if st.button(
        "Process PDF",
        key="process_medical_pdf",
        disabled=uploaded_pdf is None,
        use_container_width=True,
    ):
        try:
            with st.spinner("Extracting, chunking and indexing the PDF..."):
                result = index_pdf(uploaded_pdf.getvalue(), uploaded_pdf.name)

            if result["status"] == "already_indexed":
                st.info(
                    f"{result['filename']} is already indexed "
                    f"({result['chunks']} chunks)."
                )
            else:
                st.success(
                    f"Indexed {result['filename']} into "
                    f"{result['chunks']} searchable chunks."
                )
        except Exception as error:
            st.error(f"Could not process this PDF: {error}")

    st.divider()
    st.subheader("Indexed PDFs")
    try:
        indexed_documents = list_indexed_documents()
        if indexed_documents:
            for item in indexed_documents:
                st.caption(f"📄 {item['filename']}")
        else:
            st.caption("No PDFs indexed yet.")
    except Exception:
        st.caption("The document index will appear here after setup.")

    st.divider()
    st.header("🧠 Persistent Memory")
    memory_enabled = st.checkbox(
        "Allow HealthMate to remember my non-clinical preferences",
        value=False,
        key="memory_opt_in",
        help=(
            "When enabled, HealthMate may save preferences such as diet "
            "choices, exercise interests and response style. It will not "
            "store diagnoses, symptoms, medicines, allergies or lab results."
        ),
    )
    st.caption(
        "This starter uses a fixed demo user ID and is for a single-user "
        "local demonstration, not a multi-user deployment."
    )

    if memory_enabled:
        saved_memories = get_memories(DEMO_USER_ID)
        if saved_memories:
            st.markdown("**Saved preferences**")
            for item in saved_memories:
                st.caption(f"• {item['memory_key']}: {item['memory_value']}")
        else:
            st.caption("No preferences saved yet.")

    if st.button("Delete all saved memories", use_container_width=True):
        deleted_count = delete_user_memories(DEMO_USER_ID)
        st.success(f"Deleted {deleted_count} saved memory item(s).")

    st.divider()
    st.caption(
        "HealthMate provides educational information, not diagnosis or treatment. "
        "Do not upload documents containing another person's private information."
    )


# ==========================================
# QUICK QUESTIONS
# ==========================================

if len(st.session_state.messages) == 0:

    st.markdown(
        '<div class="quick-title">💡 What can I help you with?</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        sleep_clicked = st.button(
            "😴  Sleep\n\nGet tips for better sleep",
            key="sleep"
        )

        bmi_clicked = st.button(
            "⚖️  BMI\n\nUnderstand your BMI",
            key="bmi"
        )

    with col2:

        water_clicked = st.button(
            "💧  Hydration\n\nLearn about water intake",
            key="water"
        )

        exercise_clicked = st.button(
            "🏃  Exercise\n\nGet simple fitness tips",
            key="exercise"
        )


    # Determine selected question

    quick_prompt = None

    if sleep_clicked:

        quick_prompt = (
            "What are some simple tips for getting better sleep?"
        )

    elif bmi_clicked:

        quick_prompt = (
            "What is BMI and how is it calculated?"
        )

    elif water_clicked:

        quick_prompt = (
            "How much water should a person drink each day?"
        )

    elif exercise_clicked:

        quick_prompt = (
            "What are some simple exercises for staying healthy?"
        )

else:

    quick_prompt = None


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    if message["role"] == "user":

        with st.chat_message(
            "user",
            avatar=USER_AVATAR
        ):

            st.markdown(
                message["content"]
            )

    else:

        with st.chat_message(
            "assistant",
            avatar=BOT_AVATAR
        ):

            st.markdown(
                message["content"]
            )


# ==========================================
# USER INPUT
# ==========================================

prompt = st.chat_input(
    "Ask HealthMate anything about your health..."
)


# ==========================================
# HANDLE INPUT
# ==========================================

if prompt or quick_prompt:

    # Use normal input if available
    if prompt:

        user_prompt = prompt

    else:

        user_prompt = quick_prompt


    # --------------------------------------
    # SAVE USER MESSAGE
    # --------------------------------------

    st.session_state.messages.append({
        "role": "user",
        "content": user_prompt
    })


    # --------------------------------------
    # RETRIEVE MEDICAL PDF CONTEXT + MEMORY
    # --------------------------------------

    retrieved_docs = []
    medical_context = ""
    source_references = []

    try:
        retrieved_docs = retrieve_documents(user_prompt, k=4)
        medical_context = build_medical_context(retrieved_docs)
        source_references = get_source_references(retrieved_docs)
    except Exception:
        st.warning(
            "Medical document search is currently unavailable. "
            "HealthMate will continue without PDF context."
        )

    memory_context = ""
    if memory_enabled:
        memory_context = format_memories_for_prompt(get_memories(DEMO_USER_ID))


    # --------------------------------------
    # DISPLAY USER MESSAGE
    # --------------------------------------

    with st.chat_message(
        "user",
        avatar=USER_AVATAR
    ):

        st.markdown(
            user_prompt
        )


    # ======================================
    # ASSISTANT RESPONSE
    # ======================================

    with st.chat_message(
        "assistant",
        avatar=BOT_AVATAR
    ):

        # ----------------------------------
        # Loading indicator
        # ----------------------------------

        loading_placeholder = st.empty()

        loading_placeholder.markdown(
            "🔄 **HealthMate is thinking...**"
        )


        # ----------------------------------
        # Stream response
        # ----------------------------------

        first_chunk = [True]


        def response_stream():

            for chunk in stream_health_assistant(
                st.session_state.messages,
                medical_context=medical_context,
                memory_context=memory_context,
            ):

                if first_chunk[0]:

                    loading_placeholder.empty()

                    first_chunk[0] = False

                yield chunk


        response = st.write_stream(
            response_stream()
        )

        if source_references:
            with st.expander("📚 Sources retrieved from your medical PDFs"):
                for source in source_references:
                    st.markdown(
                        f"- **{source['source']}** — page {source['page']}"
                    )


    # ======================================
    # SAVE ASSISTANT RESPONSE
    # ======================================

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })


    # --------------------------------------
    # EXTRACT LONG-TERM MEMORY WITH CONSENT
    # --------------------------------------

    if memory_enabled:
        try:
            saved_items = extract_and_save_memories(
                user_id=DEMO_USER_ID,
                user_message=user_prompt,
                llm=llm,
            )
            if saved_items:
                st.toast(
                    f"Saved {len(saved_items)} preference(s) to HealthMate memory.",
                    icon="🧠",
                )
        except Exception:
            st.warning(
                "The answer was generated, but preference memory could not be updated."
            )