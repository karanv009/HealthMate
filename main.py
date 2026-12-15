
import streamlit as st


def run_app():

    home = st.Page(
        "home.py",
        title="Home",
        icon="🏠",
        default=True
    )

    chatbot = st.Page(
        "health_assistant.py",
        title="AI Health Assistant",
        icon="💬"
    )

    medisync = st.Page(
        "medisync.py",
        title="Medical Document Analysis",
        icon="📋"
    )

    navigation = st.navigation({
        "Overview": [home],
        "AI Healthcare Tools": [chatbot, medisync]
    })

    navigation.run()


if __name__ == "__main__":
    run_app()
