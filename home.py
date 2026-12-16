"""Redesigned Home landing page for HealthMate AI."""

import streamlit as st
from theme import apply_theme
from ui_components import ICONS, render_hero_illustration, render_navbar

apply_theme()
render_navbar(active_page="home")

# ==========================================
# HERO SECTION
# ==========================================
hero_left, hero_right = st.columns([1.25, 1.0], vertical_alignment="center", gap="large")

with hero_left:
    st.markdown(
        '<div style="padding: 0.5rem 0;">'
        '<span class="hm-badge">Educational Healthcare Workspace</span>'
        '<h1 class="hm-hero-title" style="margin-top: 0.9rem;">Health information,<br>simplified.</h1>'
        '<p class="hm-hero-subtitle">'
        "An AI learning and document-management space for everyday healthcare information. "
        "Use synthetic educational documents only — not a diagnostic or treatment tool."
        "</p>"
        "</div>",
        unsafe_allow_html=True,
    )

with hero_right:
    render_hero_illustration()

st.markdown('<div style="height: 0.9rem;"></div>', unsafe_allow_html=True)

# ==========================================
# FEATURE CARDS
# ==========================================
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown(
        f'<div class="hm-card hm-card-hover">'
        f'<div class="hm-feature-header">'
        f'<div class="hm-icon-well">{ICONS["stethoscope"]}</div>'
        f"<div>"
        f'<h2 class="hm-feature-title">AI Health Assistant</h2>'
        f'<div style="font-size:0.86rem; color:var(--text-secondary);">Conversational Gemini &amp; RAG Workspace</div>'
        f"</div></div>"
        f'<ul class="hm-feature-list">'
        f"<li>• Chat with the Gemini-powered assistant</li>"
        f"<li>• Explore uploaded educational documents</li>"
        f"<li>• RAG-based retrieval with source references</li>"
        f"</ul></div>",
        unsafe_allow_html=True,
    )
    st.markdown('<div style="height: 0.7rem;"></div>', unsafe_allow_html=True)
    if st.button(
        "Open Health Assistant  →",
        key="home_open_assistant",
        type="primary",
        use_container_width=True,
    ):
        st.switch_page("health_assistant.py")

with col2:
    st.markdown(
        f'<div class="hm-card hm-card-hover">'
        f'<div class="hm-feature-header">'
        f'<div class="hm-icon-well">{ICONS["layers"]}</div>'
        f"<div>"
        f'<h2 class="hm-feature-title">MediSync AI</h2>'
        f'<div style="font-size:0.86rem; color:var(--text-secondary);">Structured Extraction &amp; Human Verification</div>'
        f"</div></div>"
        f'<ul class="hm-feature-list">'
        f"<li>• Groq-powered document extraction (PDF &amp; TXT)</li>"
        f"<li>• Human-in-the-Loop verification &amp; editing</li>"
        f"<li>• Validated JSON and CSV export</li>"
        f"</ul></div>",
        unsafe_allow_html=True,
    )
    st.markdown('<div style="height: 0.7rem;"></div>', unsafe_allow_html=True)
    if st.button(
        "Open MediSync AI  →",
        key="home_open_medisync",
        type="primary",
        use_container_width=True,
    ):
        st.switch_page("medisync.py")

st.markdown('<div style="height: 1.5rem;"></div>', unsafe_allow_html=True)
st.caption(
    "Powered by Python · Streamlit · Gemini · Groq · LangChain · LangGraph · ChromaDB · SQLite · Pydantic"
)
