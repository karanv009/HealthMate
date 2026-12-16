"""Global theme state and centralized CSS variable injection for HealthMate AI."""

from pathlib import Path
import streamlit as st

THEMES = {
    "light": {
        "name": "Premium Teal",
        "bg_main": "#E8EFF1",
        "bg_card": "#F3F7F8",
        "bg_recessed": "#DFE8EB",
        "accent_primary": "#176B87",
        "accent_primary_hover": "#12576E",
        "accent_secondary": "#7898A3",
        "text_primary": "#102F40",
        "text_secondary": "#526B78",
        "text_on_accent": "#FFFFFF",
        "shadow_dark": "#C5D3D9",
        "shadow_light": "#FFFFFF",
        "border_subtle": "rgba(120, 152, 163, 0.22)",
        "user_bubble_bg": "#E2EFF3",
        "user_bubble_border": "rgba(23, 107, 135, 0.26)",
        "status_approved_fg": "#15803D",
        "status_approved_bg": "rgba(21, 128, 61, 0.12)",
        "status_approved_border": "rgba(21, 128, 61, 0.30)",
        "status_rejected_fg": "#B91C1C",
        "status_rejected_bg": "rgba(185, 28, 28, 0.10)",
        "status_rejected_border": "rgba(185, 28, 28, 0.28)",
        "status_pending_fg": "#B45309",
        "status_pending_bg": "rgba(180, 83, 9, 0.11)",
        "status_pending_border": "rgba(180, 83, 9, 0.28)",
    },
    "dark": {
        "name": "Midnight Navy",
        "bg_main": "#0F172A",
        "bg_card": "#1E293B",
        "bg_recessed": "#233548",
        "accent_primary": "#38BDF8",
        "accent_primary_hover": "#0EA5E9",
        "accent_secondary": "#4599A6",
        "text_primary": "#F1F5F9",
        "text_secondary": "#94A3B8",
        "text_on_accent": "#0B1324",
        "shadow_dark": "#080E1A",
        "shadow_light": "#2B3D52",
        "border_subtle": "rgba(148, 163, 184, 0.16)",
        "user_bubble_bg": "#233548",
        "user_bubble_border": "rgba(56, 189, 248, 0.28)",
        "status_approved_fg": "#4ADE80",
        "status_approved_bg": "rgba(74, 222, 128, 0.14)",
        "status_approved_border": "rgba(74, 222, 128, 0.32)",
        "status_rejected_fg": "#F87171",
        "status_rejected_bg": "rgba(248, 113, 113, 0.14)",
        "status_rejected_border": "rgba(248, 113, 113, 0.32)",
        "status_pending_fg": "#FBBF24",
        "status_pending_bg": "rgba(251, 191, 36, 0.14)",
        "status_pending_border": "rgba(251, 191, 36, 0.32)",
    },
}

_STYLES_PATH = Path(__file__).parent / "styles.css"


def init_theme() -> str:
    """Ensure theme state is initialized to Premium Teal ('light') by default."""
    if "theme" not in st.session_state or st.session_state.theme not in THEMES:
        st.session_state.theme = "light"
    return st.session_state.theme


def get_theme() -> str:
    """Return active theme key ('light' or 'dark')."""
    return init_theme()


def get_theme_tokens() -> dict[str, str]:
    """Return color tokens for the currently active theme."""
    return THEMES[get_theme()]


def is_dark_theme() -> bool:
    """Return True when Midnight Navy (dark) theme is active."""
    return get_theme() == "dark"


def toggle_theme() -> None:
    """Toggle between Premium Teal ('light') and Midnight Navy ('dark')."""
    current = get_theme()
    st.session_state.theme = "dark" if current == "light" else "light"


def _load_css() -> str:
    """Read shared CSS stylesheet from disk."""
    if _STYLES_PATH.exists():
        return _STYLES_PATH.read_text(encoding="utf-8")
    return ""


def apply_theme() -> None:
    """Inject active theme CSS variables and shared neumorphic styles."""
    theme_key = get_theme()
    tokens = THEMES[theme_key]
    base_css = _load_css()

    # Dark-mode adjustments for canvas-based Glide Data Grid (st.data_editor / st.dataframe)
    dark_table_css = ""
    if theme_key == "dark":
        dark_table_css = """
        [data-testid="stDataFrame"] canvas,
        [data-testid="stDataEditor"] canvas {
            filter: invert(0.88) hue-rotate(180deg) brightness(1.04) contrast(0.95);
        }
        [data-testid="stSidebar"] [data-testid="stBaseButton-headerNoPadding"] {
            color: var(--text-primary) !important;
        }
        """

    css_vars = f"""
    :root {{
        --bg-main: {tokens["bg_main"]};
        --bg-card: {tokens["bg_card"]};
        --bg-recessed: {tokens["bg_recessed"]};
        --accent-primary: {tokens["accent_primary"]};
        --accent-primary-hover: {tokens["accent_primary_hover"]};
        --accent-secondary: {tokens["accent_secondary"]};
        --text-primary: {tokens["text_primary"]};
        --text-secondary: {tokens["text_secondary"]};
        --text-on-accent: {tokens["text_on_accent"]};
        --shadow-dark: {tokens["shadow_dark"]};
        --shadow-light: {tokens["shadow_light"]};
        --border-subtle: {tokens["border_subtle"]};
        --user-bubble-bg: {tokens["user_bubble_bg"]};
        --user-bubble-border: {tokens["user_bubble_border"]};
        --status-approved-fg: {tokens["status_approved_fg"]};
        --status-approved-bg: {tokens["status_approved_bg"]};
        --status-approved-border: {tokens["status_approved_border"]};
        --status-rejected-fg: {tokens["status_rejected_fg"]};
        --status-rejected-bg: {tokens["status_rejected_bg"]};
        --status-rejected-border: {tokens["status_rejected_border"]};
        --status-pending-fg: {tokens["status_pending_fg"]};
        --status-pending-bg: {tokens["status_pending_bg"]};
        --status-pending-border: {tokens["status_pending_border"]};
        --primary-color: {tokens["accent_primary"]};
        --background-color: {tokens["bg_main"]};
        --secondary-background-color: {tokens["bg_card"]};
        --text-color: {tokens["text_primary"]};
        color-scheme: {theme_key};
    }}
    """

    st.markdown(
        f"<style>{css_vars}\n{base_css}\n{dark_table_css}</style>",
        unsafe_allow_html=True,
    )
