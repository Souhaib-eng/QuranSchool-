from PySide6.QtCore import Qt, QByteArray, QSettings
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QGraphicsDropShadowEffect

LIGHT_COLORS = {
    "sidebar_bg": "#0b3d2e",
    "sidebar_dark": "#072c21",
    "sidebar_hover": "#14513e",
    "sidebar_active": "#1f5a47",
    "sidebar_text": "#e9f2ec",
    "sidebar_muted": "#a9c4b7",
    "gold": "#c9a24b",
    "gold_light": "#e8d3a1",
    "gold_soft": "#f7efdc",
    "primary": "#287a62",
    "primary_dark": "#1e604d",
    "primary_soft": "#eef6f1",
    "content_bg": "#f4f6f2",
    "card": "#ffffff",
    "border": "#e1e8e1",
    "divider": "#edf1ed",
    "text": "#243b32",
    "text_dark": "#17372c",
    "muted": "#7e8f85",
    "cream": "#f8f4e9",
    "danger": "#bf4b4b",
    "danger_soft": "#fbeeee",
    "blue": "#2f6f9f",
    "blue_soft": "#eef4fb",
    "orange": "#c98a3d",
    "orange_soft": "#fbefe1",
    "purple": "#7b5ea7",
    "teal": "#2e8b7a",
    "chart_green": "#2f8c6c",
    # top bar / chrome
    "topbar_bg": "#f7f5ec",
    "topbar_pattern": "#eee7d3",
    "topbar_sep": "#dfe5df",
    "avatar_bg": "#e5efe8",
    "avatar_border": "#cfdfd3",
    # inputs and tables
    "input_bg": "#f9fbf9",
    "input_focus_bg": "#ffffff",
    "combo_popup_bg": "#ffffff",
    "table_bg": "#ffffff",
    "table_alt": "#fafcfa",
    "table_header_bg": "#f4f7f3",
    "table_header_text": "#63756b",
    "table_selection_bg": "#e5f1ea",
    "scrollbar_handle": "#cbd8d0",
    "dialog_bg": "#f7f9f6",
    "checkbox_border": "#c4d2c9",
    "checkbox_bg": "#ffffff",
    "secondary_bg": "#ffffff",
    "secondary_hover_border": "#bfd4c8",
    "secondary_disabled_bg": "#f7f9f7",
    "secondary_disabled_text": "#b5c0b9",
    "danger_border": "#efcece",
    "danger_hover_bg": "#f5dcdc",
    "danger_disabled_bg": "#fbf5f5",
    "danger_disabled_text": "#d7b6b6",
    "danger_disabled_border": "#f2e4e4",
    "quick_bg": "#ffffff",
    "quick_hover_border": "#bdd3c6",
    # cards & charts
    "stat_border": "#dce6dc",
    "stat_title": "#52665b",
    "chart_grid": "#e7ede8",
    "chart_label": "#6f8177",
    "chart_track": "#edf2ee",
    "chart_point_bg": "#ffffff",
    "chart_empty": "#8b9a91",
    "ring_track": "#e8f1eb",
    # stat card fills
    "stat_students_bg": "#eef6f0",
    "stat_students_wave": "#e1efe6",
    "stat_sheikhs_bg": "#fbf5e8",
    "stat_sheikhs_wave": "#f3e7ce",
    "stat_halaqas_bg": "#eff7f2",
    "stat_halaqas_wave": "#e0eee6",
    "stat_sessions_bg": "#eff4fb",
    "stat_sessions_wave": "#e0eaf6",
    "stat_students_accent": "#2f6f5a",
    "stat_sheikhs_accent": "#a47c35",
    "stat_halaqas_accent": "#2f8c6c",
    "stat_sessions_accent": "#2f6f9f",
    # verse card
    "verse_grad_top": "#f1f5e9",
    "verse_grad_bottom": "#fbf7eb",
    "verse_border": "#d8e0ce",
    "verse_quote": "#2d4d40",
    "verse_ref": "#72857a",
    "verse_arch": "#9bb4a0",
    "verse_mosque": "#7d9c85",
    "verse_light": "#96b19a",
    "verse_arch_cut": "#f6f3e8",
}

DARK_COLORS = {
    "sidebar_bg": "#071c16",
    "sidebar_dark": "#04130f",
    "sidebar_hover": "#0f3328",
    "sidebar_active": "#144536",
    "sidebar_text": "#e6f0ea",
    "sidebar_muted": "#95b3a5",
    "gold": "#d2ad5a",
    "gold_light": "#ead7a8",
    "gold_soft": "#2e2c20",
    "primary": "#3b9a7d",
    "primary_dark": "#2f8369",
    "primary_soft": "#17362d",
    "content_bg": "#0f1714",
    "card": "#16211d",
    "border": "#26362f",
    "divider": "#20302a",
    "text": "#dbe7e0",
    "text_dark": "#f1f7f3",
    "muted": "#8ea59a",
    "cream": "#1a241f",
    "danger": "#e07070",
    "danger_soft": "#3a2020",
    "blue": "#6aa9d8",
    "blue_soft": "#182b3a",
    "orange": "#d9a05b",
    "orange_soft": "#3a2a1a",
    "purple": "#a58bd0",
    "teal": "#4bb3a0",
    "chart_green": "#46b893",
    "topbar_bg": "#121c18",
    "topbar_pattern": "#1f332b",
    "topbar_sep": "#2a3b34",
    "avatar_bg": "#1c362c",
    "avatar_border": "#2f5144",
    "input_bg": "#131f1a",
    "input_focus_bg": "#182923",
    "combo_popup_bg": "#182622",
    "table_bg": "#16211d",
    "table_alt": "#192722",
    "table_header_bg": "#1b2b25",
    "table_header_text": "#a9c2b6",
    "table_selection_bg": "#21473a",
    "scrollbar_handle": "#3c564b",
    "dialog_bg": "#14201b",
    "checkbox_border": "#3f5a4e",
    "checkbox_bg": "#12201a",
    "secondary_bg": "#1a2b24",
    "secondary_hover_border": "#3a6a58",
    "secondary_disabled_bg": "#15211c",
    "secondary_disabled_text": "#5b7066",
    "danger_border": "#5b3131",
    "danger_hover_bg": "#4a2525",
    "danger_disabled_bg": "#2a1e1e",
    "danger_disabled_text": "#7a5b5b",
    "danger_disabled_border": "#3a2929",
    "quick_bg": "#1a2923",
    "quick_hover_border": "#3a6a58",
    "stat_border": "#2c4238",
    "stat_title": "#a8c0b4",
    "chart_grid": "#243a31",
    "chart_label": "#9ab2a6",
    "chart_track": "#22362e",
    "chart_point_bg": "#16211d",
    "chart_empty": "#7f988c",
    "ring_track": "#243a31",
    "stat_students_bg": "#173126",
    "stat_students_wave": "#1e4032",
    "stat_sheikhs_bg": "#2f2a1c",
    "stat_sheikhs_wave": "#3d3622",
    "stat_halaqas_bg": "#17342c",
    "stat_halaqas_wave": "#1f4539",
    "stat_sessions_bg": "#172a3a",
    "stat_sessions_wave": "#1e374c",
    "stat_students_accent": "#6bc7a6",
    "stat_sheikhs_accent": "#e0b45e",
    "stat_halaqas_accent": "#5fd0a4",
    "stat_sessions_accent": "#7bb6e8",
    "verse_grad_top": "#1e3329",
    "verse_grad_bottom": "#24291f",
    "verse_border": "#33493e",
    "verse_quote": "#d7e6dc",
    "verse_ref": "#98b0a4",
    "verse_arch": "#7fa896",
    "verse_mosque": "#4d7761",
    "verse_light": "#466858",
    "verse_arch_cut": "#1e2c24",
}

THEMES = {"light": LIGHT_COLORS, "dark": DARK_COLORS}
COLORS = dict(LIGHT_COLORS)
_current_theme = "light"

_SETTINGS_ORG = "QuranSchool"
_SETTINGS_APP = "QuranSchoolAdmin"


def current_theme():
    return _current_theme


def is_dark():
    return _current_theme == "dark"


def apply_theme(mode):
    global _current_theme
    if mode not in THEMES:
        mode = "light"
    COLORS.clear()
    COLORS.update(THEMES[mode])
    _current_theme = mode
    return mode


def load_saved_theme():
    try:
        settings = QSettings(_SETTINGS_ORG, _SETTINGS_APP)
        mode = str(settings.value("theme", "light")).lower()
    except Exception:
        mode = "light"
    return mode if mode in THEMES else "light"


def save_theme(mode):
    if mode not in THEMES:
        return
    try:
        settings = QSettings(_SETTINGS_ORG, _SETTINGS_APP)
        settings.setValue("theme", mode)
    except Exception:
        pass

_ICON_BODIES = {
    "dashboard": '<rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/>',
    "students": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "sheikhs": '<path d="M2 9l10-5 10 5-10 5L2 9z"/><path d="M6 11.5V16c3 2.4 9 2.4 12 0v-4.5"/><path d="M22 9v6"/>',
    "halaqas": '<circle cx="12" cy="8" r="3.2"/><path d="M5.5 21v-1.6a6.5 6.5 0 0 1 13 0V21"/><path d="M3 10.5a2.6 2.6 0 0 1 2.2-2.6"/><path d="M21 10.5a2.6 2.6 0 0 0-2.2-2.6"/>',
    "sessions": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/><path d="M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
    "attendance": '<rect x="5" y="4" width="14" height="18" rx="2"/><path d="M9 2h6v4H9z"/><path d="M9 13l2 2 4-4"/>',
    "branches": '<path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 21v-4h6v4"/><path d="M9 9h.01M12 9h.01M15 9h.01M9 13h.01M12 13h.01M15 13h.01"/>',
    "exams": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
    "books": '<path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H11v17H4.5A2.5 2.5 0 0 0 2 22V5.5z"/><path d="M22 5.5A2.5 2.5 0 0 0 19.5 3H13v17h6.5A2.5 2.5 0 0 1 22 22V5.5z"/>',
    "charity": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/>',
    "users": '<path d="M12 2l8 4v6c0 5-3.4 8.5-8 10-4.6-1.5-8-5-8-10V6l8-4z"/><path d="M9 12l2 2 4-4"/>',
    "reports": '<path d="M3 3v18h18"/><rect x="7" y="10" width="3" height="8" rx="1"/><rect x="12" y="6" width="3" height="12" rx="1"/><rect x="17" y="13" width="3" height="5" rx="1"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.2a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.2A1.7 1.7 0 0 0 4.7 9a1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.9.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.2a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.9v.1a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.2a1.7 1.7 0 0 0-1.4 1z"/>',
    "logout": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
    "edit": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>',
    "trash": '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/>',
    "refresh": '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/><path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/>',
    "chevron": '<path d="M9 18l6-6-6-6"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    "bolt": '<path d="M13 2L3 14h8l-1 8 11-13h-8l0-7z"/>',
    "trophy": '<path d="M8 21h8M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M7 6H4a2 2 0 0 0 2 4h1M17 6h3a2 2 0 0 1-2 4h-1"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/>',
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "x": '<path d="M18 6L6 18M6 6l12 12"/>',
    "shield": '<path d="M12 2l8 4v6c0 5-3.4 8.5-8 10-4.6-1.5-8-5-8-10V6l8-4z"/>',
    "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.2a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "location": '<path d="M21 10c0 7-9 12-9 12S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "filter": '<path d="M22 3H2l8 9.5V19l4 2v-8.5L22 3z"/>',
    "sparkle": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3z"/>',
    "arrow_right": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}

_icon_cache = {}


def make_icon(name, color=None, size=20):
    color = color or COLORS["text"]
    key = (name, color, size)
    if key in _icon_cache:
        return _icon_cache[key]
    body = _ICON_BODIES.get(name, _ICON_BODIES["sparkle"])
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round">{body}</svg>'
    )
    renderer = QSvgRenderer(QByteArray(svg.encode()))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(painter)
    painter.end()
    icon = QIcon(pixmap)
    _icon_cache[key] = icon
    return icon


def make_pixmap(name, color=None, size=20):
    return make_icon(name, color, size).pixmap(size, size)


def add_shadow(widget, blur=24, offset_y=5, alpha=22):
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, offset_y)
    effect.setColor(QColor(10, 50, 35, alpha))
    widget.setGraphicsEffect(effect)
    return effect


def build_admin_qss(colors=None):
    c = colors or COLORS
    return f"""
* {{
    font-family: Arial;
}}
QWidget#AdminRoot, QWidget#PageRoot {{
    background-color: {c['content_bg']};
}}
QScrollArea {{
    border: none;
    background: transparent;
}}
QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
QFrame#Card {{
    background-color: {c['card']};
    border: 1px solid {c['border']};
    border-radius: 14px;
}}
QLabel {{
    color: {c['text']};
    font-size: 13px;
}}
QLabel#PageTitle {{
    font-size: 24px;
    font-weight: 700;
    color: {c['text_dark']};
}}
QLabel#PageSubtitle {{
    font-size: 12px;
    color: {c['muted']};
}}
QLabel#CardTitle {{
    font-size: 15px;
    font-weight: 700;
    color: {c['text_dark']};
}}
QLabel#Muted {{
    color: {c['muted']};
    font-size: 12px;
}}
QLabel#FieldLabel {{
    color: {c['text']};
    font-size: 12px;
    font-weight: 700;
}}
QLabel#ErrorLabel {{
    color: {c['danger']};
    font-size: 12px;
}}
QLabel#SuccessLabel {{
    color: {c['primary']};
    font-size: 12px;
    font-weight: 700;
}}
QLabel#CountBadge {{
    background-color: {c['primary_soft']};
    color: {c['primary']};
    border-radius: 10px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
}}
QFrame#Sidebar {{
    background-color: {c['sidebar_bg']};
    border: none;
}}
QFrame#TopBar {{
    background-color: {c['topbar_bg']};
    border-bottom: 1px solid {c['border']};
}}
QLabel#SidebarTitle {{
    color: #ffffff;
    font-size: 20px;
    font-weight: 700;
}}
QLabel#SidebarSubtitle {{
    color: {c['gold_light']};
    font-size: 10px;
}}
QLabel#SidebarSection {{
    color: {c['sidebar_muted']};
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QPushButton#NavButton {{
    background: transparent;
    color: {c['sidebar_text']};
    border: none;
    border-radius: 8px;
    text-align: left;
    padding: 10px 12px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#NavButton:hover {{
    background-color: {c['sidebar_hover']};
    color: #ffffff;
}}
QPushButton#NavButton[active="true"] {{
    background-color: {c['sidebar_active']};
    color: #ffffff;
    font-weight: 700;
    border-left: 3px solid {c['gold']};
}}
QPushButton#LogoutButton {{
    background: transparent;
    color: {c['sidebar_text']};
    border: 1px solid rgba(255, 255, 255, 38);
    border-radius: 8px;
    text-align: left;
    padding: 10px 12px;
    font-size: 13px;
}}
QPushButton#LogoutButton:hover {{
    background-color: {c['sidebar_hover']};
    color: #ffffff;
}}
QLabel#AdminName {{
    font-size: 15px;
    font-weight: 700;
    color: {c['text_dark']};
}}
QLabel#AdminRole {{
    font-size: 11px;
    color: {c['muted']};
}}
QLabel#TopMeta {{
    font-size: 12px;
    color: {c['text']};
}}
QPushButton[role="primary"] {{
    background-color: {c['primary']};
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 9px 16px;
    font-size: 13px;
    font-weight: 700;
}}
QPushButton[role="primary"]:hover {{
    background-color: {c['primary_dark']};
}}
QPushButton[role="primary"]:pressed {{
    background-color: {c['primary_dark']};
}}
QPushButton[role="secondary"] {{
    background-color: {c['secondary_bg']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 12px;
    font-weight: 700;
}}
QPushButton[role="secondary"]:hover {{
    background-color: {c['primary_soft']};
    border-color: {c['secondary_hover_border']};
}}
QPushButton[role="secondary"]:disabled {{
    color: {c['secondary_disabled_text']};
    background-color: {c['secondary_disabled_bg']};
}}
QPushButton[role="danger"] {{
    background-color: {c['danger_soft']};
    color: {c['danger']};
    border: 1px solid {c['danger_border']};
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 12px;
    font-weight: 700;
}}
QPushButton[role="danger"]:hover {{
    background-color: {c['danger_hover_bg']};
}}
QPushButton[role="danger"]:disabled {{
    color: {c['danger_disabled_text']};
    background-color: {c['danger_disabled_bg']};
    border-color: {c['danger_disabled_border']};
}}
QPushButton[role="ghost"] {{
    background: transparent;
    color: {c['primary']};
    border: none;
    padding: 6px 8px;
    font-size: 12px;
    font-weight: 700;
}}
QPushButton[role="ghost"]:hover {{
    color: {c['primary_dark']};
}}
QPushButton[role="quick"] {{
    background-color: {c['quick_bg']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 9px;
    text-align: left;
    padding: 9px 12px;
    font-size: 12px;
    font-weight: 700;
}}
QPushButton[role="quick"]:hover {{
    background-color: {c['primary_soft']};
    border-color: {c['quick_hover_border']};
}}
QLineEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {c['input_bg']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    padding: 8px 10px;
    color: {c['text']};
    font-size: 13px;
    min-height: 18px;
}}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus {{
    border: 1px solid {c['primary']};
    background-color: {c['input_focus_bg']};
}}
QLineEdit#SearchInput {{
    padding-left: 2px;
}}
QComboBox::drop-down, QDateEdit::drop-down, QTimeEdit::drop-down {{
    border: none;
    width: 22px;
}}
QComboBox QAbstractItemView {{
    background-color: {c['combo_popup_bg']};
    border: 1px solid {c['border']};
    selection-background-color: {c['primary_soft']};
    selection-color: {c['text_dark']};
    outline: none;
    padding: 4px;
}}
QSpinBox::up-button, QSpinBox::down-button {{
    width: 16px;
    border: none;
    background: transparent;
}}
QTableWidget {{
    background-color: {c['table_bg']};
    alternate-background-color: {c['table_alt']};
    border: none;
    gridline-color: {c['divider']};
    selection-background-color: {c['table_selection_bg']};
    selection-color: {c['text_dark']};
    outline: none;
    font-size: 12px;
    color: {c['text']};
}}
QTableWidget::item {{
    padding: 8px 10px;
    border-bottom: 1px solid {c['divider']};
}}
QHeaderView::section {{
    background-color: {c['table_header_bg']};
    color: {c['table_header_text']};
    border: none;
    border-bottom: 1px solid {c['border']};
    padding: 10px;
    font-size: 11px;
    font-weight: 700;
}}
QTableCornerButton::section {{
    background-color: {c['table_header_bg']};
    border: none;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 9px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: {c['scrollbar_handle']};
    border-radius: 4px;
    min-height: 28px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 9px;
    margin: 2px;
}}
QScrollBar::handle:horizontal {{
    background: {c['scrollbar_handle']};
    border-radius: 4px;
    min-width: 28px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}
QDialog {{
    background-color: {c['dialog_bg']};
}}
QMessageBox {{
    background-color: {c['dialog_bg']};
}}
QCheckBox {{
    color: {c['text']};
    spacing: 8px;
    font-size: 13px;
}}
QCheckBox::indicator {{
    width: 17px;
    height: 17px;
    border: 1px solid {c['checkbox_border']};
    border-radius: 4px;
    background: {c['checkbox_bg']};
}}
QCheckBox::indicator:checked {{
    background-color: {c['primary']};
    border-color: {c['primary']};
}}
QToolTip {{
    background-color: {c['sidebar_bg']};
    color: #ffffff;
    border: none;
    padding: 5px 8px;
}}
"""


ADMIN_QSS = build_admin_qss()
