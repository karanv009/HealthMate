import streamlit as st
from chatbot import stream_health_assistant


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
                st.session_state.messages
            ):

                if first_chunk[0]:

                    loading_placeholder.empty()

                    first_chunk[0] = False

                yield chunk


        response = st.write_stream(
            response_stream()
        )


    # ======================================
    # SAVE ASSISTANT RESPONSE
    # ======================================

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })