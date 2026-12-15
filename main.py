
"""Main application entry point for HealthMate and MediSync AI."""

import streamlit as st

home = st.Page(
    "home.py",
    title="Home",
    icon="🏠",
    default=True
)

chatbot = st.Page(
    "app.py",
    title="AI Health Assistant",
    icon="💬"
)

medisync = st.Page(
    "medisync.py",
    title="Medical Document Analysis",
    icon="📋"
)

navigation = st.navigation(
    {
        "Overview": [home],
        "AI Healthcare Tools": [chatbot, medisync]
    }
)

navigation.run()
