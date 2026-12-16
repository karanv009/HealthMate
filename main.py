"""Entry point and multipage navigation for HealthMate AI."""

import streamlit as st
from theme import init_theme


def run_app() -> None:
    st.set_page_config(
        page_title="HealthMate AI",
        page_icon="🩺",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    init_theme()

    home = st.Page(
        "home.py",
        title="Home",
        icon="🏠",
        default=True,
    )

    chatbot = st.Page(
        "health_assistant.py",
        title="AI Health Assistant",
        icon="💬",
    )

    medisync = st.Page(
        "medisync.py",
        title="Medical Document Analysis",
        icon="📋",
    )

    navigation = st.navigation(
        {
            "Overview": [home],
            "AI Healthcare Tools": [chatbot, medisync],
        },
        position="hidden",
    )

    navigation.run()


if __name__ == "__main__":
    run_app()
