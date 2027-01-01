from datetime import datetime

from PySide6.QtCore import Qt, Signal, QTimer, QRectF, QPointF, QSize
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QBrush, QLinearGradient
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QScrollArea,
    QMessageBox,
    QSizePolicy,
)

from database import queries as q
from .theme import (
    COLORS,
    make_icon,
    make_pixmap,
    add_shadow,
    build_admin_qss,
    apply_theme,
    current_theme,
    is_dark,
    load_saved_theme,
    save_theme,
)
from .widgets import icon_label, format_top_date, format_top_time
from .dashboard import DashboardPage
from .students import StudentsPage
from .sheikhs import SheikhsPage
from .branches import BranchesPage
from .halaqas import HalaqasPage
from .sessions import SessionsPage
from .attendance import AttendancePage
from .other_tables import UsersPage, PlaceholderPage
from .settings import SettingsPage


NAV_ITEMS = [
    ("dashboard", "Dashboard", "dashboard"),
    ("students", "Students", "students"),
    ("sheikhs", "Sheikhs", "sheikhs"),
    ("halaqas", "Halaqas", "halaqas"),
    ("branches", "Branches", "branches"),
    ("sessions", "Sessions", "sessions"),
    ("attendance", "Attendance", "attendance"),
    ("exams", "Exams", "exams"),
    ("books", "Fiqh Books", "books"),
    ("charity", "Charity Events", "charity"),
    ("users", "Users & Roles", "users"),
    ("reports", "Reports", "reports"),
    ("settings", "Settings", "settings"),
]


class LogoWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(92, 62)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        gold = QColor(COLORS["gold"])
        light_gold = QColor(COLORS["gold_light"])
        dark = QColor(COLORS["sidebar_bg"])

        # crescent
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(gold)
        p.drawEllipse(QRectF(33, 3, 30, 30))
        p.setBrush(dark)
        p.drawEllipse(QRectF(41, 1, 27, 27))
        p.setBrush(light_gold)
        p.drawEllipse(QRectF(57, 10, 4, 4))

        # open book
        book = QPainterPath()
        book.moveTo(46, 39)
        book.cubicTo(36, 35, 24, 35, 14, 37)
        book.lineTo(14, 57)
        book.cubicTo(24, 55, 36, 55, 46, 59)
        book.closeSubpath()
        p.setBrush(gold)
        p.drawPath(book)
        book2 = QPainterPath()
        book2.moveTo(46, 39)
        book2.cubicTo(56, 35, 68, 35, 78, 37)
        book2.lineTo(78, 57)
        book2.cubicTo(68, 55, 56, 55, 46, 59)
        book2.closeSubpath()
        p.setBrush(light_gold)
        p.drawPath(book2)
        p.setPen(QPen(dark, 1.2))
        p.drawLine(QPointF(46, 39), QPointF(46, 59))
        for i in range(3):
            y = 43 + i * 4
            p.drawLine(QPointF(20, y), QPointF(41, y + 2))
            p.drawLine(QPointF(51, y + 2), QPointF(72, y))
        p.end()


class TopBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TopBar")
        self.setFixedHeight(74)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(COLORS["topbar_bg"]))
        # subtle skyline pattern
        p.setPen(Qt.PenStyle.NoPen)
        pattern = QColor(COLORS["topbar_pattern"])
        pattern.setAlpha(140)
        p.setBrush(pattern)
        base = h - 2
        step = 64
        for x in range(max(360, int(w * 0.30)), w - 260, step):
            p.drawRect(QRectF(x, base - 22, 26, 22))
            p.drawEllipse(QRectF(x + 4, base - 30, 18, 16))
            p.drawRect(QRectF(x + 32, base - 16, 14, 16))
            p.drawEllipse(QRectF(x + 35, base - 22, 8, 9))
        p.setPen(QPen(QColor(COLORS["border"]), 1))
        p.drawLine(0, h - 1, w, h - 1)
        p.end()


class SwitchPill(QWidget):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(40, 21)
        self.dark = is_dark()
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Switch to light theme" if self.dark else "Switch to dark theme")

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        track_color = QColor(COLORS["primary"] if self.dark else COLORS["sidebar_bg"])
        p.setBrush(track_color)
        p.drawRoundedRect(QRectF(0, 0, 40, 21), 10.5, 10.5)
        knob_x = 21 if self.dark else 2.5
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(knob_x, 2.5, 16, 16))
        p.end()


class AdminWindow(QWidget):
    logout_requested = Signal()

    def __init__(self, user_info=None, parent=None):
        super().__init__(parent)
        self.user_info = self._normalize_user(user_info)
        self.pages = {}
        self.nav_buttons = {}
        self.nav_icons = {key: icon for key, _label, icon in NAV_ITEMS}
        self.current_key = None
        self.chart_type = "line"
        self.theme_mode = apply_theme(load_saved_theme())
        self._load_profile_details()

        self.setWindowTitle("Quran School – Admin Panel")
        self.resize(1500, 940)
        self.setMinimumSize(1180, 720)
        self.setObjectName("AdminRoot")

        self._root_layout = QHBoxLayout(self)
        self._root_layout.setContentsMargins(0, 0, 0, 0)
        self._root_layout.setSpacing(0)
        self._rebuild_ui()

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(15000)

    def _load_profile_details(self):
        person_id = self.user_info.get("person_id")
        person = q.get_person_by_id(person_id) if person_id is not None else None
        if person:
            self.user_info["first_name"] = person[1]
            self.user_info["last_name"] = person[2]
            self.user_info["birth_date"] = person[3]
            self.user_info["phone"] = person[4]

    def _display_name(self):
        first = self.user_info.get("first_name") or ""
        last = self.user_info.get("last_name") or ""
        full = f"{first} {last}".strip()
        return full or self.user_info.get("username") or "Admin User"

    def _rebuild_ui(self):
        key = self.current_key or "dashboard"
        while self._root_layout.count():
            item = self._root_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
        self.nav_buttons = {}
        self.setStyleSheet(build_admin_qss())
        sidebar = self._build_sidebar()
        main = self._build_main()
        self._root_layout.addWidget(sidebar)
        self._root_layout.addWidget(main, 1)
        self.navigate_to(key)
        sidebar.show()
        main.show()
        self._root_layout.activate()

    def set_theme_mode(self, mode):
        if mode not in ("light", "dark"):
            return
        apply_theme(mode)
        self.theme_mode = mode
        save_theme(mode)
        QTimer.singleShot(0, self._rebuild_ui)

    def _toggle_theme(self):
        self.set_theme_mode("light" if current_theme() == "dark" else "dark")

    def _set_chart_type(self, chart_type):
        self.chart_type = chart_type

    def _on_profile_updated(self, data):
        for key in ("username", "person_id", "first_name", "last_name", "phone", "birth_date"):
            if key in data:
                self.user_info[key] = data[key]
        self._update_identity_labels()

    def _update_identity_labels(self):
        if getattr(self, "name_lbl", None) is not None:
            self.name_lbl.setText(self._display_name())
            self.name_lbl.setToolTip(
                f"Signed in as {self.user_info.get('username') or 'admin'}"
            )

    @staticmethod
    def _normalize_user(user_info):
        if isinstance(user_info, dict):
            return {
                "id": user_info.get("id"),
                "username": user_info.get("username", "admin"),
                "person_id": user_info.get("person_id"),
                "role": str(user_info.get("role", "ADMIN")).upper(),
            }
        if isinstance(user_info, (tuple, list)):
            return {
                "id": user_info[0] if len(user_info) > 0 else None,
                "person_id": user_info[1] if len(user_info) > 1 else None,
                "username": user_info[2] if len(user_info) > 2 else "admin",
                "role": str(user_info[4] if len(user_info) > 4 else "ADMIN").upper(),
            }
        return {"id": None, "username": "admin", "person_id": None, "role": "ADMIN"}

    # ------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(236)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 16, 14, 14)
        layout.setSpacing(8)

        logo = LogoWidget()
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)
        title = QLabel("Quran School")
        title.setObjectName("SidebarTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("Knowledge · Guidance · Faith")
        subtitle.setObjectName("SidebarSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(6)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background-color: rgba(255,255,255,28); border:none;")
        layout.addWidget(divider)
        layout.addSpacing(2)

        section = QLabel("MAIN MENU")
        section.setObjectName("SidebarSection")
        section.setStyleSheet("padding-left: 8px;")
        layout.addWidget(section)

        nav_scroll = QScrollArea()
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setFrameShape(QFrame.Shape.NoFrame)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        nav_scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollArea > QWidget > QWidget { background: transparent; }"
            "QScrollBar:vertical { width: 4px; background: transparent; }"
            "QScrollBar::handle:vertical { background: rgba(255,255,255,55); border-radius: 2px; }"
        )
        nav_widget = QWidget()
        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(2)

        for key, label_text, icon_name in NAV_ITEMS:
            btn = QPushButton(f"  {label_text.replace('&', '&&')}")
            btn.setObjectName("NavButton")
            btn.setProperty("active", "false")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(38)
            btn.setIconSize(QSize(18, 18))
            btn.setIcon(make_icon(icon_name, "#cfe0d6", 18))
            btn.clicked.connect(lambda _=False, k=key: self.navigate_to(k))
            self.nav_buttons[key] = btn
            nav_layout.addWidget(btn)
        nav_layout.addStretch(1)
        nav_scroll.setWidget(nav_widget)
        layout.addWidget(nav_scroll, 1)

        logout_btn = QPushButton("  Logout")
        logout_btn.setObjectName("LogoutButton")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setFixedHeight(42)
        logout_btn.setIconSize(QSize(17, 17))
        logout_btn.setIcon(make_icon("logout", COLORS["gold_light"], 17))
        logout_btn.clicked.connect(self._handle_logout)
        layout.addWidget(logout_btn)

        return sidebar

    # ------------------------------------------------------------------
    def _build_main(self):
        # Pages stack
        main = QWidget()
        layout = QVBoxLayout(main)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Top bar
        top = TopBar()
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(24, 0, 22, 0)
        top_layout.setSpacing(12)

        avatar = QLabel()
        avatar.setFixedSize(44, 44)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setPixmap(make_pixmap("user", COLORS["primary"], 22))
        avatar.setStyleSheet(
            f"background-color: {COLORS['avatar_bg']}; border: 1px solid {COLORS['avatar_border']}; border-radius: 22px;"
        )
        top_layout.addWidget(avatar)

        user_box = QVBoxLayout()
        user_box.setSpacing(1)
        username = self.user_info.get("username") or "admin"
        role = (self.user_info.get("role") or "admin").lower()
        display_name = self._display_name()
        role_text = "Administrator" if role == "admin" else role.title()
        self.name_lbl = QLabel(display_name)
        self.name_lbl.setObjectName("AdminName")
        self.name_lbl.setToolTip(f"Signed in as {username}")
        self.role_lbl = QLabel(role_text)
        self.role_lbl.setObjectName("AdminRole")
        user_box.addWidget(self.name_lbl)
        user_box.addWidget(self.role_lbl)
        top_layout.addLayout(user_box)
        top_layout.addStretch(1)

        # Date
        date_icon = icon_label("calendar", COLORS["primary"], 18)
        top_layout.addWidget(date_icon)
        self.date_label = QLabel(format_top_date(datetime.now()))
        self.date_label.setObjectName("TopMeta")
        top_layout.addWidget(self.date_label)

        sep1 = QFrame()
        sep1.setFixedSize(1, 26)
        sep1.setStyleSheet(f"background-color: {COLORS['topbar_sep']}; border:none;")
        top_layout.addSpacing(6)
        top_layout.addWidget(sep1)
        top_layout.addSpacing(6)

        # Time
        clock_icon = icon_label("clock", COLORS["primary"], 18)
        top_layout.addWidget(clock_icon)
        self.time_label = QLabel(format_top_time(datetime.now()))
        self.time_label.setObjectName("TopMeta")
        top_layout.addWidget(self.time_label)

        sep2 = QFrame()
        sep2.setFixedSize(1, 26)
        sep2.setStyleSheet(f"background-color: {COLORS['topbar_sep']}; border:none;")
        top_layout.addSpacing(6)
        top_layout.addWidget(sep2)
        top_layout.addSpacing(6)

        # Interactive light / dark theme switch
        sun_color = COLORS["muted"] if is_dark() else COLORS["orange"]
        moon_color = COLORS["gold_light"] if is_dark() else COLORS["sidebar_bg"]
        sun_icon = icon_label("sun", sun_color, 18)
        moon_icon = icon_label("moon", moon_color, 16)
        self.theme_pill = SwitchPill()
        self.theme_pill.clicked.connect(self._toggle_theme)
        top_layout.addWidget(sun_icon)
        top_layout.addWidget(self.theme_pill)
        top_layout.addWidget(moon_icon)

        layout.addWidget(top)

        # Pages stack
        self.stack = QStackedWidget()
        settings_page = SettingsPage(self.user_info)
        settings_page.theme_change_requested.connect(self.set_theme_mode)
        settings_page.profile_updated.connect(self._on_profile_updated)
        self.settings_page = settings_page
        self.pages = {
            "dashboard": DashboardPage(
                self.navigate_to,
                chart_type=self.chart_type,
                on_chart_type_change=self._set_chart_type,
            ),
            "students": StudentsPage(),
            "sheikhs": SheikhsPage(),
            "branches": BranchesPage(),
            "halaqas": HalaqasPage(),
            "sessions": SessionsPage(),
            "attendance": AttendancePage(),
            "exams": PlaceholderPage(
                "Exams",
                "Exam management",
                "Exam schedules, grading and results are handled in a separate module and are not part of this admin build.",
                "exams",
            ),
            "books": PlaceholderPage(
                "Fiqh Books",
                "Fiqh book library",
                "The fiqh books module is managed separately and is not available in this admin build.",
                "books",
            ),
            "charity": PlaceholderPage(
                "Charity Events",
                "Charity events and organizers",
                "Charity events are managed by another module and are not available in this admin build.",
                "charity",
            ),
            "users": UsersPage(current_user_id=self.user_info.get("id")),
            "reports": PlaceholderPage(
                "Reports",
                "School reports",
                "Detailed reports will be available when the reporting module is connected.",
                "reports",
            ),
            "settings": settings_page,
        }
        for key, _label, _icon in NAV_ITEMS:
            self.stack.addWidget(self.pages[key])
        layout.addWidget(self.stack, 1)
        return main

    # ------------------------------------------------------------------
    def navigate_to(self, key, action=None):
        if key not in self.pages:
            return
        self.current_key = key
        page = self.pages[key]
        self.stack.setCurrentWidget(page)

        for nav_key, btn in self.nav_buttons.items():
            active = nav_key == key
            btn.setProperty("active", "true" if active else "false")
            color = "#ffffff" if active else "#cfe0d6"
            btn.setIcon(make_icon(self.nav_icons[nav_key], color, 18))
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        if key == "dashboard":
            page.refresh()
        elif hasattr(page, "load_data"):
            page.load_data(page.current_search())

        if action == "add" and hasattr(page, "open_add"):
            page.open_add()

    def _update_clock(self):
        now = datetime.now()
        self.date_label.setText(format_top_date(now))
        self.time_label.setText(format_top_time(now))

    def _handle_logout(self):
        answer = QMessageBox.question(
            self,
            "Logout",
            "Are you sure you want to log out?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.logout_requested.emit()
