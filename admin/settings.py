import hashlib

from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QFormLayout,
    QFrame,
    QScrollArea,
)

from database import queries as q
from .theme import COLORS, make_pixmap, current_theme
from .widgets import (
    card_frame,
    icon_label,
    styled_button,
    make_date_edit,
)


class ModeCard(QFrame):
    clicked = Signal(str)

    def __init__(self, mode, title, description, icon_name, active=False, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.active = active
        self.setObjectName("ModeCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(88)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        border = COLORS["primary"] if active else COLORS["border"]
        bg = COLORS["primary_soft"] if active else COLORS["card"]
        self.setStyleSheet(
            f"QFrame#ModeCard {{ background-color: {bg}; border: "
            f"{'2px' if active else '1px'} solid {border}; border-radius: 10px; }}"
            f"QFrame#ModeCard:hover {{ border-color: {COLORS['primary']}; }}"
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)

        badge = QLabel()
        badge.setFixedSize(40, 40)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_color = COLORS["primary"] if active else COLORS["muted"]
        badge.setPixmap(make_pixmap(icon_name, icon_color, 20))
        badge.setStyleSheet(
            f"background-color: {COLORS['primary_soft'] if active else COLORS['content_bg']};"
            "border-radius: 20px;"
        )
        layout.addWidget(badge)

        texts = QVBoxLayout()
        texts.setSpacing(2)
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            f"color: {COLORS['text_dark']}; font-size: 13px; font-weight: 700; background: transparent;"
        )
        desc_lbl = QLabel(description)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet(
            f"color: {COLORS['muted']}; font-size: 11px; background: transparent;"
        )
        texts.addWidget(title_lbl)
        texts.addWidget(desc_lbl)
        for child in (badge, title_lbl, desc_lbl):
            child.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        layout.addLayout(texts, 1)

        self.check_lbl = QLabel()
        self.check_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.check_lbl.setFixedSize(24, 24)
        self.check_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if active:
            self.check_lbl.setPixmap(make_pixmap("check", COLORS["primary"], 16))
            self.check_lbl.setStyleSheet(
                f"background-color: {COLORS['primary_soft']}; border-radius: 12px;"
            )
        layout.addWidget(self.check_lbl)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.mode)
        super().mouseReleaseEvent(event)


class SettingsPage(QWidget):
    theme_change_requested = Signal(str)
    profile_updated = Signal(dict)

    def __init__(self, user_info=None, parent=None):
        super().__init__(parent)
        self.setObjectName("PageRoot")
        self.user_info = dict(user_info or {})
        self.person = None
        self._load_account()
        self._build_ui()

    # ------------------------------------------------------------------
    def _load_account(self):
        uid = self.user_info.get("id")
        row = q.get_user_by_id(uid) if uid is not None else None
        if row:
            _id, person_id, username, _password_hash, role, is_active, _must_change, _created_at = row
            self.user_info.update(
                id=_id,
                username=username,
                person_id=person_id,
                role=role,
                is_active=is_active,
            )
        person_id = self.user_info.get("person_id")
        self.person = q.get_person_by_id(person_id) if person_id else None
        if self.person:
            self.user_info["first_name"] = self.person[1]
            self.user_info["last_name"] = self.person[2]
            self.user_info["birth_date"] = self.person[3]
            self.user_info["phone"] = self.person[4]

    def _display_name(self):
        first = self.user_info.get("first_name") or ""
        last = self.user_info.get("last_name") or ""
        name = f"{first} {last}".strip()
        return name or self.user_info.get("username") or "Admin User"

    @staticmethod
    def _set_status(label, message, ok=True):
        label.setText(message)
        color = COLORS["primary"] if ok else COLORS["danger"]
        label.setStyleSheet(
            f"color: {color}; font-size: 12px; font-weight: {'700' if ok else '500'};"
        )
        label.setVisible(bool(message))

    # ------------------------------------------------------------------
    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 20)
        outer.setSpacing(14)

        titles = QVBoxLayout()
        titles.setSpacing(3)
        title_lbl = QLabel("Settings")
        title_lbl.setObjectName("PageTitle")
        sub_lbl = QLabel("Manage your profile, appearance and account security")
        sub_lbl.setObjectName("PageSubtitle")
        titles.addWidget(title_lbl)
        titles.addWidget(sub_lbl)
        outer.addLayout(titles)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        content.setObjectName("PageRoot")
        columns = QHBoxLayout(content)
        columns.setContentsMargins(0, 0, 0, 0)
        columns.setSpacing(16)

        left_col = QVBoxLayout()
        left_col.setSpacing(14)
        right_col = QVBoxLayout()
        right_col.setSpacing(14)
        columns.addLayout(left_col, 3)
        columns.addLayout(right_col, 2)

        left_col.addWidget(self._build_profile_card())
        left_col.addStretch(1)

        right_col.addWidget(self._build_appearance_card())
        right_col.addWidget(self._build_security_card())
        right_col.addStretch(1)

        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

    def _build_profile_card(self):
        card = card_frame(shadow=True)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(8)
        header.addWidget(icon_label("user", COLORS["primary"], 18))
        heading = QLabel("Profile Information")
        heading.setObjectName("CardTitle")
        header.addWidget(heading)
        header.addStretch(1)
        layout.addLayout(header)

        # Account summary strip
        summary = QHBoxLayout()
        summary.setSpacing(12)
        avatar = QLabel()
        avatar.setFixedSize(48, 48)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setPixmap(make_pixmap("user", COLORS["primary"], 24))
        avatar.setStyleSheet(
            f"background-color: {COLORS['primary_soft']}; border: 1px solid {COLORS['border']};"
            "border-radius: 24px;"
        )
        summary.addWidget(avatar)
        name_box = QVBoxLayout()
        name_box.setSpacing(1)
        self.name_heading = QLabel(self._display_name())
        self.name_heading.setStyleSheet(
            f"color: {COLORS['text_dark']}; font-size: 16px; font-weight: 700;"
        )
        role = (self.user_info.get("role") or "admin").lower()
        self.sub_heading = QLabel(
            f"@{self.user_info.get('username') or 'admin'} · {role.title()}"
        )
        self.sub_heading.setStyleSheet(f"color: {COLORS['muted']}; font-size: 12px;")
        name_box.addWidget(self.name_heading)
        name_box.addWidget(self.sub_heading)
        summary.addLayout(name_box, 1)
        layout.addLayout(summary)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background-color: {COLORS['divider']}; border: none;")
        layout.addWidget(divider)

        form = QFormLayout()
        form.setContentsMargins(0, 2, 0, 0)
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        has_person = self.person is not None
        self.first_edit = QLineEdit(self.person[1] if self.person else "")
        self.last_edit = QLineEdit(self.person[2] if self.person else "")
        self.phone_edit = QLineEdit(self.person[4] if self.person else "")
        self.birth_edit = make_date_edit(self.person[3] if self.person else None)
        self.birth_edit.setMaximumDate(QDate.currentDate())
        self.username_edit = QLineEdit(self.user_info.get("username") or "")
        self.username_edit.setPlaceholderText("Between 3 and 50 characters")
        self.role_field = QLineEdit((self.user_info.get("role") or "admin").title())
        self.role_field.setReadOnly(True)
        self.role_field.setStyleSheet(
            f"background-color: {COLORS['primary_soft']}; color: {COLORS['muted']};"
        )

        if not has_person:
            for edit in (self.first_edit, self.last_edit, self.phone_edit, self.birth_edit):
                edit.setEnabled(False)
            self.first_edit.setPlaceholderText("No person record linked")
            self.last_edit.setPlaceholderText("No person record linked")

        fields = [
            ("First Name", self.first_edit),
            ("Last Name", self.last_edit),
            ("Phone", self.phone_edit),
            ("Birth Date", self.birth_edit),
            ("Username", self.username_edit),
            ("Role", self.role_field),
        ]
        for label_text, widget in fields:
            lbl = QLabel(label_text)
            lbl.setObjectName("FieldLabel")
            form.addRow(lbl, widget)
        layout.addLayout(form)

        self.profile_status = QLabel("")
        self.profile_status.setWordWrap(True)
        self.profile_status.setVisible(False)
        layout.addWidget(self.profile_status)

        actions = QHBoxLayout()
        actions.addStretch(1)
        self.save_profile_btn = styled_button("Save Profile", "primary", "check")
        self.save_profile_btn.clicked.connect(self._save_profile)
        actions.addWidget(self.save_profile_btn)
        layout.addLayout(actions)
        return card

    def _build_appearance_card(self):
        card = card_frame(shadow=True)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)
        header.addWidget(icon_label("sun", COLORS["orange"], 18))
        heading = QLabel("Appearance")
        heading.setObjectName("CardTitle")
        header.addWidget(heading)
        header.addStretch(1)
        layout.addLayout(header)

        desc = QLabel("Choose how the admin panel looks. Changes apply immediately.")
        desc.setObjectName("Muted")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        modes = QHBoxLayout()
        modes.setSpacing(10)
        active_mode = current_theme()
        self.light_card = ModeCard(
            "light", "Light Mode", "Clean, bright workspace", "sun",
            active=(active_mode == "light"),
        )
        self.dark_card = ModeCard(
            "dark", "Dark Mode", "Low-light, easy on the eyes", "moon",
            active=(active_mode == "dark"),
        )
        for mode_card in (self.light_card, self.dark_card):
            mode_card.clicked.connect(self._theme_selected)
            modes.addWidget(mode_card, 1)
        layout.addLayout(modes)
        return card

    def _build_security_card(self):
        card = card_frame(shadow=True)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)
        header.addWidget(icon_label("shield", COLORS["primary"], 18))
        heading = QLabel("Change Password")
        heading.setObjectName("CardTitle")
        header.addWidget(heading)
        header.addStretch(1)
        layout.addLayout(header)

        desc = QLabel("Use at least 8 characters. You will need it the next time you sign in.")
        desc.setObjectName("Muted")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        form = QFormLayout()
        form.setContentsMargins(0, 2, 0, 0)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.current_pw_edit = QLineEdit()
        self.current_pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.current_pw_edit.setPlaceholderText("Current password")
        self.new_pw_edit = QLineEdit()
        self.new_pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pw_edit.setPlaceholderText("New password")
        self.confirm_pw_edit = QLineEdit()
        self.confirm_pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pw_edit.setPlaceholderText("Repeat new password")

        for label_text, widget in (
            ("Current Password", self.current_pw_edit),
            ("New Password", self.new_pw_edit),
            ("Confirm Password", self.confirm_pw_edit),
        ):
            lbl = QLabel(label_text)
            lbl.setObjectName("FieldLabel")
            form.addRow(lbl, widget)
        layout.addLayout(form)

        self.password_status = QLabel("")
        self.password_status.setWordWrap(True)
        self.password_status.setVisible(False)
        layout.addWidget(self.password_status)

        actions = QHBoxLayout()
        actions.addStretch(1)
        self.update_pw_btn = styled_button("Update Password", "primary", "lock")
        self.update_pw_btn.clicked.connect(self._save_password)
        actions.addWidget(self.update_pw_btn)
        layout.addLayout(actions)
        return card

    # ------------------------------------------------------------------
    def _theme_selected(self, mode):
        if mode != current_theme():
            self.theme_change_requested.emit(mode)

    def _save_profile(self):
        uid = self.user_info.get("id")
        person_id = self.user_info.get("person_id")
        username = self.username_edit.text().strip()
        first = self.first_edit.text().strip()
        last = self.last_edit.text().strip()

        if person_id:
            if not first or not last:
                self._set_status(self.profile_status, "First name and last name are required.", False)
                return
            if self.birth_edit.date() > QDate.currentDate():
                self._set_status(self.profile_status, "Birth date cannot be in the future.", False)
                return
        if len(username) < 3 or len(username) > 50:
            self._set_status(self.profile_status, "Username must be between 3 and 50 characters.", False)
            return
        if uid is None:
            self._set_status(self.profile_status, "Unable to identify the signed-in account.", False)
            return

        existing = q.get_user_by_username(username)
        if existing and existing[0] != uid:
            self._set_status(self.profile_status, "That username is already taken.", False)
            return

        updated_person = None
        if person_id:
            updated_person = q.update_person(
                person_id,
                {
                    "first_name": first,
                    "last_name": last,
                    "phone": self.phone_edit.text().strip(),
                    "birth_date": self.birth_edit.date().toString("yyyy-MM-dd"),
                },
            )
            if not updated_person:
                self._set_status(self.profile_status, "Could not update profile details. Please try again.", False)
                return

        if username != (self.user_info.get("username") or ""):
            res = q.update_user_account_username(uid, username)
            if not res:
                self._set_status(self.profile_status, "Could not update the username. It may already be taken.", False)
                return
            self.user_info["username"] = username

        if updated_person:
            self.person = updated_person
            self.user_info.update(
                first_name=updated_person[1],
                last_name=updated_person[2],
                birth_date=updated_person[3],
                phone=updated_person[4],
            )

        role = (self.user_info.get("role") or "admin").title()
        self.name_heading.setText(self._display_name())
        self.sub_heading.setText(f"@{username} · {role}")
        self._set_status(self.profile_status, "Profile updated successfully.", True)
        self.profile_updated.emit(
            {
                "username": username,
                "person_id": person_id,
                "first_name": self.user_info.get("first_name", ""),
                "last_name": self.user_info.get("last_name", ""),
                "phone": self.user_info.get("phone", ""),
                "birth_date": self.user_info.get("birth_date"),
            }
        )

    def _save_password(self):
        uid = self.user_info.get("id")
        current = self.current_pw_edit.text()
        new = self.new_pw_edit.text()
        confirm = self.confirm_pw_edit.text()

        if not current or not new or not confirm:
            self._set_status(self.password_status, "Please fill in all password fields.", False)
            return
        if len(new) < 8:
            self._set_status(self.password_status, "New password must be at least 8 characters.", False)
            return
        if new != confirm:
            self._set_status(self.password_status, "New password and confirmation do not match.", False)
            return
        if new == current:
            self._set_status(self.password_status, "New password must be different from the current password.", False)
            return

        user = q.get_user_by_id(uid) if uid is not None else None
        if not user:
            self._set_status(self.password_status, "Unable to load the current account.", False)
            return
        stored_hash = user[3]
        current_hash = hashlib.sha256(current.encode()).hexdigest()
        if current_hash != stored_hash:
            self._set_status(self.password_status, "Current password is incorrect.", False)
            return

        new_hash = hashlib.sha256(new.encode()).hexdigest()
        result = q.update_user_account_password(uid, new_hash)
        if not result:
            self._set_status(self.password_status, "Could not update the password. Please try again.", False)
            return
        self.current_pw_edit.clear()
        self.new_pw_edit.clear()
        self.confirm_pw_edit.clear()
        self._set_status(self.password_status, "Password updated successfully.", True)
