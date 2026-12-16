"""Reusable neumorphic UI components and minimalist SVG icons for HealthMate AI."""

import html
import streamlit as st
from theme import get_theme_tokens, is_dark_theme, toggle_theme


ICONS = {
    "stethoscope": (
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>'
        '<path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/>'
        '<circle cx="20" cy="10" r="2"/>'
        "</svg>"
    ),
    "layers": (
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 12 12 17 22 12"/>'
        '<polyline points="2 17 12 22 22 17"/>'
        "</svg>"
    ),
    "appointment": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3" y="4" width="18" height="18" rx="3"/>'
        '<line x1="16" y1="2" x2="16" y2="6"/>'
        '<line x1="8" y1="2" x2="8" y2="6"/>'
        '<line x1="3" y1="10" x2="21" y2="10"/>'
        "</svg>"
    ),
    "lab_test": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 3h6"/>'
        '<path d="M10 3v6.5L5.2 17.7A2 2 0 0 0 6.9 20.5h10.2a2 2 0 0 0 1.7-2.8L14 9.5V3"/>'
        '<path d="M7.5 15h9"/>'
        "</svg>"
    ),
    "medication": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/>'
        '<path d="m8.5 8.5 7 7"/>'
        "</svg>"
    ),
    "lifestyle": (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>'
        "</svg>"
    ),
    "document": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<polyline points="14 2 14 8 20 8"/>'
        '<line x1="16" y1="13" x2="8" y2="13"/>'
        '<line x1="16" y1="17" x2="8" y2="17"/>'
        "</svg>"
    ),
    "check": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="20 6 9 17 4 12"/>'
        "</svg>"
    ),
    "clock": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<polyline points="12 6 12 12 16 14"/>'
        "</svg>"
    ),
    "x_circle": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<line x1="15" y1="9" x2="9" y2="15"/>'
        '<line x1="9" y1="9" x2="15" y2="15"/>'
        "</svg>"
    ),
}


def _brand_logo_svg(accent_color: str) -> str:
    """Return minimalist medical cross logo SVG."""
    return (
        f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="9" y="3" width="6" height="18" rx="2" fill="{accent_color}"/>'
        f'<rect x="3" y="9" width="18" height="6" rx="2" fill="{accent_color}"/>'
        f"</svg>"
    )


def render_navbar(active_page: str) -> None:
    """Render the global top navigation bar with brand, page links, and theme toggle."""
    if active_page != "assistant":
        st.session_state.pop("_assistant_sidebar_opened", None)
        st.markdown(
            "<style>"
            '[data-testid="stSidebar"], '
            '[data-testid="stSidebarCollapsedControl"], '
            '[data-testid="stExpandSidebarButton"] { display: none !important; }'
            "</style>",
            unsafe_allow_html=True,
        )
    tokens = get_theme_tokens()
    dark_mode = is_dark_theme()

    nav_items = [
        ("home", "Home", "home.py"),
        ("assistant", "Health Assistant", "health_assistant.py"),
        ("medisync", "MediSync AI", "medisync.py"),
    ]

    with st.container(key="hm_navbar"):
        col_brand, col_nav1, col_nav2, col_nav3, col_spacer, col_toggle = st.columns(
            [2.4, 1.15, 1.55, 1.35, 1.4, 0.75],
            vertical_alignment="center",
        )

        with col_brand:
            st.markdown(
                f'<div class="hm-brand">'
                f'<div class="hm-brand-icon">{_brand_logo_svg(tokens["accent_primary"])}</div>'
                f'<span class="hm-brand-name">HealthMate AI</span>'
                f"</div>",
                unsafe_allow_html=True,
            )

        nav_cols = [col_nav1, col_nav2, col_nav3]
        for col, (page_key, label, target_file) in zip(nav_cols, nav_items):
            with col:
                btn_type = "primary" if active_page == page_key else "secondary"
                if st.button(
                    label,
                    key=f"nav_btn_{active_page}_{page_key}",
                    type=btn_type,
                    use_container_width=True,
                ):
                    if active_page != page_key:
                        st.switch_page(target_file)

        with col_spacer:
            st.empty()

        with col_toggle:
            icon = "☀️" if dark_mode else "🌙"
            tooltip = (
                "Switch to Premium Teal (Light theme)"
                if dark_mode
                else "Switch to Midnight Navy (Dark theme)"
            )
            with st.container(key=f"hm_theme_toggle_wrap_{active_page}"):
                st.button(
                    icon,
                    key=f"theme_toggle_{active_page}",
                    help=tooltip,
                    on_click=toggle_theme,
                    use_container_width=True,
                )


def render_hero_illustration() -> None:
    """Render the theme-adaptive 3D medical document + teal cross illustration."""
    dark = is_dark_theme()
    if dark:
        circle_bg = "#1A293D"
        circle_accent = "#243B55"
        doc_top = "#28394F"
        doc_mid = "#1E293B"
        doc_bot = "#162030"
        doc_edge = "#111A29"
        doc_stroke = "#374C66"
        badge_bg = "#152232"
        line_main = "#647D94"
        line_sub = "#476078"
        cross_hi = "#7DD3FC"
        cross_top = "#38BDF8"
        cross_mid = "#0EA5E9"
        cross_bot = "#0284C7"
        cross_side = "#0369A1"
        shadow_doc = "#050A14"
        shadow_cross = "#040812"
    else:
        circle_bg = "#DCE8EC"
        circle_accent = "#BFE0EA"
        doc_top = "#FFFFFF"
        doc_mid = "#F2F7F9"
        doc_bot = "#E1EBEF"
        doc_edge = "#C7D7DE"
        doc_stroke = "#FFFFFF"
        badge_bg = "#E6F0F3"
        line_main = "#7898A3"
        line_sub = "#9BB4BE"
        cross_hi = "#5BB5CE"
        cross_top = "#288BA8"
        cross_mid = "#176B87"
        cross_bot = "#0F4D63"
        cross_side = "#0B3B4C"
        shadow_doc = "#9CB3BD"
        shadow_cross = "#0E4A5E"

    svg_markup = (
        '<div style="display:flex; justify-content:center; align-items:center; padding:0.25rem 0;">'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 330" style="width:100%; max-width:390px; height:auto;" fill="none">'
        "<defs>"
        f'<filter id="hmDocShadow" x="-15%" y="-10%" width="140%" height="140%"><feDropShadow dx="10" dy="16" stdDeviation="14" flood-color="{shadow_doc}" flood-opacity="0.45"/></filter>'
        f'<filter id="hmCrossShadow" x="-20%" y="-20%" width="150%" height="150%"><feDropShadow dx="8" dy="12" stdDeviation="12" flood-color="{shadow_cross}" flood-opacity="0.34"/></filter>'
        f'<linearGradient id="hmTealGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{cross_top}"/><stop offset="55%" stop-color="{cross_mid}"/><stop offset="100%" stop-color="{cross_bot}"/></linearGradient>'
        f'<linearGradient id="hmDocGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{doc_top}"/><stop offset="65%" stop-color="{doc_mid}"/><stop offset="100%" stop-color="{doc_bot}"/></linearGradient>'
        "</defs>"
        f'<circle cx="215" cy="165" r="126" fill="{circle_bg}" opacity="0.55"/>'
        f'<circle cx="288" cy="112" r="68" fill="{circle_accent}" opacity="0.32"/>'
        '<g transform="translate(202, 34)" filter="url(#hmCrossShadow)">'
        f'<path d="M58 6 C58 2 62 0 66 0 H108 C114 0 118 4 118 10 V54 H162 C168 54 172 58 172 64 V106 C172 112 168 116 162 116 H118 V160 C118 166 114 170 108 170 H66 C60 170 56 166 56 160 V116 H12 C6 116 2 112 2 106 V64 C2 58 6 54 12 54 H56 V10 C56 8 57 7 58 6 Z" transform="translate(9, 9)" fill="{cross_side}"/>'
        '<rect x="56" y="0" width="60" height="168" rx="14" fill="url(#hmTealGrad)"/>'
        '<rect x="2" y="54" width="168" height="60" rx="14" fill="url(#hmTealGrad)"/>'
        f'<rect x="60" y="4" width="52" height="15" rx="7.5" fill="{cross_hi}" opacity="0.32"/>'
        f'<rect x="6" y="58" width="44" height="12" rx="6" fill="{cross_hi}" opacity="0.26"/>'
        "</g>"
        '<g transform="translate(82, 52) rotate(-5)" filter="url(#hmDocShadow)">'
        f'<rect x="8" y="10" width="186" height="228" rx="22" fill="{doc_edge}"/>'
        f'<rect x="0" y="0" width="186" height="228" rx="22" fill="url(#hmDocGrad)" stroke="{doc_stroke}" stroke-width="2"/>'
        f'<rect x="62" y="28" width="62" height="62" rx="16" fill="{badge_bg}" stroke="{doc_stroke}" stroke-width="1.5"/>'
        '<rect x="86" y="40" width="14" height="38" rx="4" fill="url(#hmTealGrad)"/>'
        '<rect x="74" y="52" width="38" height="14" rx="4" fill="url(#hmTealGrad)"/>'
        f'<rect x="30" y="114" width="126" height="12" rx="6" fill="{line_main}" opacity="0.52"/>'
        f'<rect x="30" y="138" width="102" height="10" rx="5" fill="{line_sub}" opacity="0.48"/>'
        f'<rect x="30" y="160" width="118" height="10" rx="5" fill="{line_sub}" opacity="0.42"/>'
        f'<rect x="30" y="182" width="84" height="10" rx="5" fill="{line_sub}" opacity="0.36"/>'
        f'<rect x="30" y="200" width="56" height="11" rx="5.5" fill="{cross_mid}" opacity="0.30"/>'
        "</g>"
        "</svg>"
        "</div>"
    )
    st.markdown(svg_markup, unsafe_allow_html=True)


def render_workflow_stepper(current_stage: int, completed_stages: set[int] | None = None) -> None:
    """Render the 4-stage MediSync workflow indicator: Upload -> Extract -> Review -> Export."""
    completed = completed_stages or set()
    stages = [
        (1, "Upload"),
        (2, "Extract"),
        (3, "Review"),
        (4, "Export"),
    ]

    parts = ['<div class="hm-stepper" role="progressbar" aria-label="MediSync Workflow">']
    for idx, (num, label) in enumerate(stages):
        if num in completed and num != current_stage:
            state_cls = "done"
            badge_text = "✓"
        elif num == current_stage:
            state_cls = "active"
            badge_text = str(num)
        else:
            state_cls = ""
            badge_text = str(num)

        parts.append(
            f'<div class="hm-step {state_cls}">'
            f'<span class="hm-step-num">{badge_text}</span>'
            f'<span class="hm-step-label">{html.escape(label)}</span>'
            f"</div>"
        )
        if idx < len(stages) - 1:
            parts.append('<div class="hm-step-line"></div>')

    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_kpi_card(label: str, value: int | str, icon_key: str, tone: str = "neutral") -> None:
    """Render a compact neumorphic KPI card with status-aware icon coloring."""
    tokens = get_theme_tokens()
    tone_colors = {
        "neutral": (tokens["accent_primary"], tokens["bg_recessed"]),
        "approved": (tokens["status_approved_fg"], tokens["status_approved_bg"]),
        "rejected": (tokens["status_rejected_fg"], tokens["status_rejected_bg"]),
        "pending": (tokens["status_pending_fg"], tokens["status_pending_bg"]),
    }
    fg, bg = tone_colors.get(tone, tone_colors["neutral"])
    icon_svg = ICONS.get(icon_key, ICONS["document"])

    st.markdown(
        f'<div class="hm-kpi-card">'
        f'<div style="width:42px; height:42px; border-radius:12px; background:{bg}; color:{fg}; display:flex; align-items:center; justify-content:center; flex-shrink:0;">{icon_svg}</div>'
        f"<div>"
        f'<div class="hm-kpi-value">{html.escape(str(value))}</div>'
        f'<div class="hm-kpi-label">{html.escape(label)}</div>'
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_category_cards(counts: dict[str, int], has_extraction: bool) -> None:
    """Render the four MediSync category cards with live or pre-extraction counts."""
    tokens = get_theme_tokens()
    categories = [
        ("Medication", "Medications", "Prescribed items", "medication"),
        ("Appointment", "Appointments", "Visits & follow-ups", "appointment"),
        ("Lab Test", "Lab Tests", "Tests & results", "lab_test"),
        ("Lifestyle", "Lifestyle", "Daily habits & goals", "lifestyle"),
    ]

    cols = st.columns(4)
    for col, (key, title, subtitle, icon_key) in zip(cols, categories):
        with col:
            count_display = str(counts.get(key, 0)) if has_extraction else "—"
            icon_svg = ICONS[icon_key]
            st.markdown(
                f'<div class="hm-card-sm">'
                f'<div style="display:flex; align-items:center; justify-content:space-between; gap:0.6rem;">'
                f'<div style="display:flex; align-items:center; gap:0.7rem;">'
                f'<div class="hm-icon-well" style="width:40px; height:40px; border-radius:11px; color:{tokens["accent_primary"]};">{icon_svg}</div>'
                f"<div>"
                f'<div style="font-weight:700; font-size:0.95rem; color:var(--text-primary);">{html.escape(title)}</div>'
                f'<div style="font-size:0.78rem; color:var(--text-secondary);">{html.escape(subtitle)}</div>'
                f"</div>"
                f"</div>"
                f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.25rem; color:{tokens["accent_primary"]};">{html.escape(count_display)}</div>'
                f"</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
