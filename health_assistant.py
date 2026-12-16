"""Redesigned AI Health Assistant conversational workspace."""

import streamlit as st
import streamlit.components.v1 as components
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
from theme import apply_theme
from ui_components import ICONS, render_navbar

# Fixed ID is ONLY for a single-user local assignment demo.
# Use an authenticated user ID before supporting multiple users.
DEMO_USER_ID = "healthmate-demo-user"

USER_AVATAR = "assets/user.png"
BOT_AVATAR = "assets/chatbot.png"

apply_theme()
render_navbar(active_page="assistant")

# Auto-expand sidebar on first visit to Health Assistant if it is collapsed
if not st.session_state.get("_assistant_sidebar_opened"):
    st.session_state["_assistant_sidebar_opened"] = True
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            const btn = doc.querySelector('[data-testid="stExpandSidebarButton"] button, button[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button');
            if (btn) { btn.click(); }
        })();
        </script>
        """,
        height=0,
    )

# ==========================================
# SESSION STATE
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "message_sources" not in st.session_state:
    st.session_state.message_sources = {}

init_memory_db()

# ==========================================
# LEFT SIDEBAR
# ==========================================
with st.sidebar:
    if st.button(
        "＋  New Chat",
        key="assistant_new_chat",
        type="primary",
        use_container_width=True,
    ):
        st.session_state.messages = []
        st.session_state.message_sources = {}
        st.rerun()

    st.divider()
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

    st.subheader("Indexed PDFs")
    try:
        indexed_documents = list_indexed_documents()
        if indexed_documents:
            for item in indexed_documents:
                st.markdown(
                    f'<div class="hm-card-sm" style="margin-bottom:0.45rem; padding:0.65rem 0.85rem;">'
                    f'<div style="display:flex; align-items:center; gap:0.55rem; font-size:0.86rem; font-weight:600;">'
                    f'<span style="color:var(--accent-primary); display:flex;">{ICONS["document"]}</span>'
                    f'<span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">{item["filename"]}</span>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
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

    if st.button(
        "Delete all saved memories",
        key="assistant_delete_memories",
        use_container_width=True,
    ):
        deleted_count = delete_user_memories(DEMO_USER_ID)
        st.success(f"Deleted {deleted_count} saved memory item(s).")

    st.divider()
    st.caption(
        "HealthMate provides educational information, not diagnosis or treatment. "
        "Do not upload documents containing another person's private information."
    )

# ==========================================
# MAIN WORKSPACE HEADER
# ==========================================
st.markdown(
    f'<div class="hm-card-sm" style="margin-bottom: 1.25rem; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.75rem;">'
    f'<div style="display:flex; align-items:center; gap:0.85rem;">'
    f'<div class="hm-icon-well" style="width:44px; height:44px;">{ICONS["stethoscope"]}</div>'
    f"<div>"
    f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; font-size:1.25rem; color:var(--text-primary);">AI Health Assistant</div>'
    f'<div style="font-size:0.88rem; color:var(--text-secondary);">Educational health Q&amp;A powered by Gemini and your indexed PDFs</div>'
    f"</div></div>"
    f'<span class="hm-badge">Educational Prototype</span>'
    f"</div>",
    unsafe_allow_html=True,
)

# ==========================================
# SUGGESTED QUESTIONS (EMPTY STATE)
# ==========================================
quick_prompt = None

if len(st.session_state.messages) == 0:
    st.markdown(
        '<div style="font-weight:600; font-size:1.05rem; margin: 0.4rem 0 0.8rem 0; color:var(--text-primary);">'
        "What can I help you explore today?"
        "</div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(key="hm_quick_card_sleep"):
            sleep_clicked = st.button(
                "😴  Sleep Habits\n\nGet practical tips for better sleep quality",
                key="quick_sleep",
                use_container_width=True,
            )

        with st.container(key="hm_quick_card_bmi"):
            bmi_clicked = st.button(
                "⚖️  Understanding BMI\n\nLearn how BMI is calculated and interpreted",
                key="quick_bmi",
                use_container_width=True,
            )

    with col2:
        with st.container(key="hm_quick_card_water"):
            water_clicked = st.button(
                "💧  Daily Hydration\n\nLearn about healthy daily water intake",
                key="quick_water",
                use_container_width=True,
            )

        with st.container(key="hm_quick_card_exercise"):
            exercise_clicked = st.button(
                "🏃  Everyday Exercise\n\nExplore simple movement and fitness routines",
                key="quick_exercise",
                use_container_width=True,
            )

    if sleep_clicked:
        quick_prompt = "What are some simple tips for getting better sleep?"
    elif bmi_clicked:
        quick_prompt = "What is BMI and how is it calculated?"
    elif water_clicked:
        quick_prompt = "How much water should a person drink each day?"
    elif exercise_clicked:
        quick_prompt = "What are some simple exercises for staying healthy?"

# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================
for idx, message in enumerate(st.session_state.messages):
    if message["role"] == "user":
        with st.chat_message("user", avatar=USER_AVATAR):
            st.markdown(message["content"])
    else:
        with st.chat_message("assistant", avatar=BOT_AVATAR):
            st.markdown(message["content"])
            saved_sources = st.session_state.message_sources.get(idx)
            if saved_sources:
                with st.expander("📚 Sources retrieved from your medical PDFs"):
                    for source in saved_sources:
                        st.markdown(
                            f"- **{source['source']}** — page {source['page']}"
                        )

# ==========================================
# USER INPUT
# ==========================================
prompt = st.chat_input(
    "Ask HealthMate anything about your health or uploaded PDFs...",
    key="assistant_chat_input",
)

# ==========================================
# HANDLE INPUT
# ==========================================
if prompt or quick_prompt:
    user_prompt = prompt if prompt else quick_prompt

    st.session_state.messages.append({
        "role": "user",
        "content": user_prompt,
    })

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

    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(user_prompt)

    with st.chat_message("assistant", avatar=BOT_AVATAR):
        loading_placeholder = st.empty()
        loading_placeholder.markdown(
            '<div class="hm-thinking">● HealthMate is thinking...</div>',
            unsafe_allow_html=True,
        )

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

        response = st.write_stream(response_stream())

        if source_references:
            with st.expander("📚 Sources retrieved from your medical PDFs"):
                for source in source_references:
                    st.markdown(
                        f"- **{source['source']}** — page {source['page']}"
                    )

    assistant_idx = len(st.session_state.messages)
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
    })
    if source_references:
        st.session_state.message_sources[assistant_idx] = source_references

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
