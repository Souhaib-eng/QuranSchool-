
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QGraphicsDropShadowEffect,
    QStackedWidget,
)
from PySide6.QtCore import Qt, QByteArray
from PySide6.QtGui import (
    QPixmap,
    QPainter,
    QColor,
    QIcon,
)
from PySide6.QtSvg import QSvgRenderer


# ==========================================
# SVG ICONS
# ==========================================

def create_icon(svg_data, size=20):

    renderer = QSvgRenderer(QByteArray(svg_data.encode()))

    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()

    return QIcon(pixmap)


USER_ICON = """
<svg xmlns="http://www.w3.org/2000/svg"
     width="24" height="24" viewBox="0 0 24 24"
     fill="none" stroke="#39836a"
     stroke-width="1.8" stroke-linecap="round"
     stroke-linejoin="round">
    <circle cx="12" cy="8" r="4"/>
    <path d="M5 21v-2a7 7 0 0 1 14 0v2"/>
</svg>
"""

LOCK_ICON = """
<svg xmlns="http://www.w3.org/2000/svg"
     width="24" height="24" viewBox="0 0 24 24"
     fill="none" stroke="#39836a"
     stroke-width="1.8" stroke-linecap="round"
     stroke-linejoin="round">
    <rect x="4" y="10" width="16" height="11" rx="2"/>
    <path d="M8 10V7a4 4 0 0 1 8 0v3"/>
    <path d="M12 14v3"/>
</svg>
"""


# ==========================================
# LOGIN WINDOW
# ==========================================

class LoginWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Quran School")
        self.resize(1280, 720)
        self.setMinimumSize(900, 600)

        image_path = (
            Path(__file__).parent
            / "assets"
            / "images"
            / "login_background.png"
        )

        self.background = QPixmap(str(image_path))

        self.setup_ui()

    # --------------------------------------
    # BACKGROUND
    # --------------------------------------

    def paintEvent(self, event):

        painter = QPainter(self)

        if not self.background.isNull():

            scaled = self.background.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            painter.fillRect(self.rect(), QColor("#ffffff"))

            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2

            painter.drawPixmap(x, y, scaled)

        else:
            painter.fillRect(self.rect(), QColor("#f5f8f5"))

        painter.end()

    # --------------------------------------
    # MAIN INTERFACE
    # --------------------------------------

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Card
        self.card = QFrame()
        self.card.setFixedSize(430, 510)
        self.card.setObjectName("loginCard")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(0, 0, 0, 35))

        self.card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(38, 30, 38, 30)

        # Pages
        self.pages = QStackedWidget()

        self.login_page = self.create_login_page()
        self.register_page = self.create_register_page()

        self.pages.addWidget(self.login_page)
        self.pages.addWidget(self.register_page)

        card_layout.addWidget(self.pages)

        main_layout.addWidget(self.card)

        self.apply_styles()

    # --------------------------------------
    # INPUT FIELD WITH ICON
    # --------------------------------------

    def create_input(self, placeholder, icon_data, password=False):

        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        field.setFixedHeight(46)

        icon = create_icon(icon_data, 20)

        field.addAction(
            icon,
            QLineEdit.ActionPosition.LeadingPosition
        )

        if password:
            field.setEchoMode(QLineEdit.EchoMode.Password)

        return field

    # --------------------------------------
    # PASSWORD SHOW/HIDE
    # --------------------------------------

    def add_password_toggle(self, field, button):

        button.setCheckable(True)
        button.setObjectName("showPassword")

        def toggle(checked):

            if checked:
                field.setEchoMode(QLineEdit.EchoMode.Normal)
                button.setText("Hide")
            else:
                field.setEchoMode(QLineEdit.EchoMode.Password)
                button.setText("Show")

        button.toggled.connect(toggle)

    # --------------------------------------
    # DECORATIVE HEADER
    # --------------------------------------

    def create_header(self, subtitle_text):

        title = QLabel("Quran School")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel(subtitle_text)
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        line = QFrame()
        line.setFixedSize(65, 3)
        line.setStyleSheet("""
            background-color: #39836a;
            border-radius: 1px;
        """)

        line_layout = QHBoxLayout()
        line_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        line_layout.addWidget(line)

        return title, subtitle, line_layout

    # ======================================
    # LOGIN PAGE
    # ======================================

    def create_login_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(11)

        title, subtitle, line = self.create_header(
            "Welcome back"
        )

        # Username
        username_label = QLabel("Username")

        self.username_input = self.create_input(
            "Enter your username",
            USER_ICON
        )

        # Password
        password_label = QLabel("Password")

        self.password_input = self.create_input(
            "Enter your password",
            LOCK_ICON,
            password=True
        )

        self.login_show_button = QPushButton("Show")
        self.add_password_toggle(
            self.password_input,
            self.login_show_button
        )

        password_layout = QHBoxLayout()
        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.login_show_button)

        # Login
        self.login_button = QPushButton("Login")
        self.login_button.setObjectName("loginButton")
        self.login_button.setFixedHeight(46)
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_button.clicked.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)

        self.login_error = QLabel("")
        self.login_error.setObjectName("loginError")
        self.login_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.login_error.setWordWrap(True)
        self.login_error.setVisible(False)

        # Register
        register_text = QLabel("Don't have an account?")

        self.go_register_button = QPushButton("Register")
        self.go_register_button.setObjectName("registerButton")

        register_layout = QHBoxLayout()
        register_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        register_layout.addWidget(register_text)
        register_layout.addWidget(self.go_register_button)

        # Navigation
        self.go_register_button.clicked.connect(
            lambda: self.pages.setCurrentIndex(1)
        )

        # Layout
        layout.addStretch()

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(line)

        layout.addSpacing(15)

        layout.addWidget(username_label)
        layout.addWidget(self.username_input)

        layout.addWidget(password_label)
        layout.addLayout(password_layout)
        layout.addWidget(self.login_error)

        layout.addSpacing(15)

        layout.addWidget(self.login_button)
        layout.addLayout(register_layout)

        layout.addStretch()

        return page

    # ======================================
    # REGISTRATION PAGE
    # ======================================

    def create_register_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(8)

        title, subtitle, line = self.create_header(
            "Create your account"
        )

        # Person ID
        person_label = QLabel("Person ID")

        self.person_id_input = self.create_input(
            "Enter your person ID",
            USER_ICON
        )

        # Username
        username_label = QLabel("Username")

        self.register_username_input = self.create_input(
            "Choose a username",
            USER_ICON
        )

        # Password
        password_label = QLabel("Password")

        self.register_password_input = self.create_input(
            "Create a password",
            LOCK_ICON,
            password=True
        )

        self.register_show_button = QPushButton("Show")
        self.add_password_toggle(
            self.register_password_input,
            self.register_show_button
        )

        password_layout = QHBoxLayout()
        password_layout.addWidget(self.register_password_input)
        password_layout.addWidget(self.register_show_button)

        # Confirm password
        confirm_label = QLabel("Confirm password")

        self.confirm_password_input = self.create_input(
            "Confirm your password",
            LOCK_ICON,
            password=True
        )

        self.confirm_show_button = QPushButton("Show")
        self.add_password_toggle(
            self.confirm_password_input,
            self.confirm_show_button
        )

        confirm_layout = QHBoxLayout()
        confirm_layout.addWidget(self.confirm_password_input)
        confirm_layout.addWidget(self.confirm_show_button)

        # Register button
        self.submit_register_button = QPushButton("Register")
        self.submit_register_button.setObjectName("loginButton")
        self.submit_register_button.setFixedHeight(43)

        # Back button
        self.back_button = QPushButton("← Back to Login")
        self.back_button.setObjectName("registerButton")

        # Navigation
        self.back_button.clicked.connect(
            lambda: self.pages.setCurrentIndex(0)
        )

        # Layout
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(line)

        layout.addWidget(person_label)
        layout.addWidget(self.person_id_input)

        layout.addWidget(username_label)
        layout.addWidget(self.register_username_input)

        layout.addWidget(password_label)
        layout.addLayout(password_layout)

        layout.addWidget(confirm_label)
        layout.addLayout(confirm_layout)

        layout.addSpacing(5)

        layout.addWidget(self.submit_register_button)

        layout.addWidget(
            self.back_button,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        return page

    # ======================================
    # STYLING
    # ======================================

    def apply_styles(self):

        self.setStyleSheet("""

            QFrame#loginCard {
                background-color: rgba(255, 255, 255, 250);
                border-radius: 20px;
            }

            QLabel {
                color: #34443e;
                font-family: Arial;
                font-size: 13px;
                background: transparent;
            }

            QLabel#title {
                font-size: 28px;
                font-weight: bold;
                color: #205b47;
            }

            QLabel#subtitle {
                color: #829087;
                font-size: 13px;
            }

            QLineEdit {
                background-color: #f8faf8;
                border: 1px solid #dce5df;
                border-radius: 8px;
                padding: 10px;
                color: #263a30;
                font-size: 13px;
                spacing: 8px;
            }

            QLineEdit:focus {
                border: 1px solid #39836a;
                background-color: white;
            }

            QPushButton#showPassword {
                background: transparent;
                color: #287a62;
                border: none;
                padding: 5px;
                font-weight: bold;
            }

            QPushButton#showPassword:hover {
                color: #174d3b;
            }

            QPushButton#loginButton {
                background-color: #287a62;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#loginButton:hover {
                background-color: #1e604d;
            }

            QPushButton#registerButton {
                background: transparent;
                color: #287a62;
                border: none;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton#registerButton:hover {
                color: #174d3b;
                text-decoration: underline;
            }

            QLabel#loginError {
                color: #bf4b4b;
                font-size: 12px;
                background: transparent;
            }

        """)

    # ======================================
    # LOGIN HANDLING
    # ======================================

    def show_login_error(self, message):
        self.login_error.setText(message)
        self.login_error.setVisible(True)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            self.show_login_error("Please enter your username and password.")
            return

        try:
            from authentication.login import authenticate_user
            user = authenticate_user(username, password)
        except Exception as exc:
            print("Login error:", exc)
            user = None

        if not user:
            self.show_login_error("Invalid username or password.")
            self.password_input.clear()
            self.password_input.setFocus()
            return

        self.login_error.setVisible(False)

        from admin.panel import AdminWindow

        self.admin_window = AdminWindow(user)
        self.admin_window.logout_requested.connect(self.return_to_login)
        self.admin_window.show()
        self.hide()

    def return_to_login(self):
        if getattr(self, "admin_window", None) is not None:
            self.admin_window.close()
            self.admin_window.deleteLater()
            self.admin_window = None
        self.password_input.clear()
        self.login_error.setVisible(False)
        self.show()


# ==========================================
# APPLICATION
# ==========================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = LoginWindow()
    window.show()

    sys.exit(app.exec())
