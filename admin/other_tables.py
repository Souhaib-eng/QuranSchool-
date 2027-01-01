import hashlib

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QDialog,
    QMessageBox,
    QFrame,
)

from database import queries as q
from .theme import COLORS, make_pixmap, add_shadow
from .widgets import (
    CrudPage,
    FormDialog,
    make_combo,
    icon_label,
    card_frame,
    styled_button,
)


class UserDialog(FormDialog):
    def __init__(self, parent=None, user_row=None):
        self.user_row = user_row
        super().__init__("Edit User" if user_row else "Add User", parent, width=450)
        self.set_validator(self.validate)

        if user_row:
            _id, person_id, username, _password_hash, role, is_active, _must_change, _created_at = user_row
            self.username_edit = QLineEdit(username)
            self.role_field = QLineEdit(role.title())
            self.role_field.setReadOnly(True)
            self.role_field.setStyleSheet(
                f"background:{COLORS['primary_soft']}; color:{COLORS['muted']};"
            )
            self.password_edit = QLineEdit()
            self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.password_edit.setPlaceholderText("Leave blank to keep current password")
            self.confirm_edit = QLineEdit()
            self.confirm_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_edit.setPlaceholderText("Repeat new password")
            self.add_row("Username", self.username_edit)
            self.add_row("Role", self.role_field)
            self.add_row("New Password", self.password_edit)
            self.add_row("Confirm Password", self.confirm_edit)
        else:
            self.username_edit = QLineEdit()
            self.username_edit.setPlaceholderText("Between 3 and 50 characters")
            self.password_edit = QLineEdit()
            self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.password_edit.setPlaceholderText("At least 8 characters")
            self.confirm_edit = QLineEdit()
            self.confirm_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.role_combo = make_combo([("Admin", "ADMIN"), ("Sheikh", "SHEIKH")], "SHEIKH")
            self.person_spin = QSpinBox()
            self.person_spin.setRange(1, 999999)
            self.add_row("Username", self.username_edit)
            self.add_row("Password", self.password_edit)
            self.add_row("Confirm Password", self.confirm_edit)
            self.add_row("Role", self.role_combo)
            self.add_row("Person ID", self.person_spin)

    def validate(self):
        username = self.username_edit.text().strip()
        if len(username) < 3 or len(username) > 50:
            return "Username must be between 3 and 50 characters."
        password = self.password_edit.text()
        confirm = self.confirm_edit.text()
        if self.user_row:
            if password and len(password) < 8:
                return "New password must be at least 8 characters."
            if password != confirm:
                return "Password and confirmation do not match."
        else:
            if len(password) < 8:
                return "Password must be at least 8 characters."
            if password != confirm:
                return "Password and confirmation do not match."
            person_id = int(self.person_spin.value())
            if person_id <= 0:
                return "Person ID is required."
            if q.get_person_by_id(person_id) is None:
                return f"Person ID {person_id} does not exist."
        return None

    def add_data(self):
        return {
            "username": self.username_edit.text().strip(),
            "password_hash": hashlib.sha256(self.password_edit.text().encode()).hexdigest(),
            "person_id": int(self.person_spin.value()),
            "role": self.role_combo.currentData(),
        }

    def edit_data(self):
        return {
            "username": self.username_edit.text().strip(),
            "password": self.password_edit.text(),
        }


class UsersPage(CrudPage):
    COLUMNS = ["ID", "Username", "Role", "Person ID", "Status"]

    def __init__(self, parent=None, current_user_id=None):
        self.current_user_id = current_user_id
        super().__init__(
            title="Users & Roles",
            subtitle="Manage account credentials and access status",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search users...",
            add_text="Add User",
            allow_delete=True,
            search_server=False,
            column_modes=["content", "stretch", "content", "content", "content"],
            parent=parent,
        )
        self.delete_btn.setText("Deactivate")
        self.delete_btn.setToolTip("Deactivate the selected user account")

    def _fetch(self, search):
        rows = list(q.get_all_users() or [])
        if search:
            needle = search.lower()
            rows = [
                r for r in rows
                if needle in f"{r[0]} {r[2]} {r[4]} {'active' if r[5] else 'inactive'}".lower()
            ]
        return rows

    def format_row(self, raw):
        _id, person_id, username, _hash, role, is_active, _must_change, _created_at = raw
        return [
            _id,
            username,
            role.title() if role else "",
            person_id if person_id is not None else "—",
            "Active" if is_active else "Inactive",
        ]

    def style_row(self, row_index, raw):
        item = self.table.item(row_index, 4)
        if item:
            item.setForeground(QColor(COLORS["primary"] if raw[5] else COLORS["muted"]))

    def _selection_changed(self):
        raw = self.selected_raw()
        has = raw is not None
        self.edit_btn.setEnabled(has)
        can_deactivate = bool(has and raw[5] and raw[0] != self.current_user_id)
        self.delete_btn.setEnabled(can_deactivate)
        if has and raw[0] == self.current_user_id:
            self.delete_btn.setToolTip("You cannot deactivate your own account")
        elif has and not raw[5]:
            self.delete_btn.setToolTip("Account is already inactive")
        else:
            self.delete_btn.setToolTip("Deactivate the selected user account")

    def open_add(self):
        dlg = UserDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        data = dlg.add_data()
        result = q.create_user_account(
            data["username"], data["password_hash"], data["person_id"], data["role"]
        )
        if not result:
            QMessageBox.warning(self, "Add User", "The user could not be created. The username may already exist or the person ID is invalid.")
            return
        self.status_message("User created successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        dlg = UserDialog(self, user_row=raw)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        data = dlg.edit_data()
        changed = False
        if data["username"] != raw[2]:
            res = q.update_user_account_username(raw[0], data["username"])
            if not res:
                QMessageBox.warning(self, "Edit User", "The username could not be updated. It may already be taken.")
                return
            changed = True
        if data["password"]:
            new_hash = hashlib.sha256(data["password"].encode()).hexdigest()
            res = q.update_user_account_password(raw[0], new_hash)
            if not res:
                QMessageBox.warning(self, "Edit User", "The password could not be updated.")
                return
            changed = True
        if changed:
            self.status_message("User updated successfully")
        else:
            self.status_message("No changes were made")
        self.load_data(self.current_search())

    def _on_delete(self):
        raw = self.selected_raw()
        if raw is None:
            return
        answer = QMessageBox.question(
            self,
            "Deactivate User",
            f'Deactivate the account "{raw[2]}"?\nThe user will no longer be able to log in.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        result = q.deactivate_user_account(raw[0])
        if not result:
            QMessageBox.warning(self, "Deactivate User", "The account could not be deactivated.")
            return
        self.status_message("User account deactivated")
        self.load_data(self.current_search())


class PlaceholderPage(QWidget):
    def __init__(self, title, subtitle, message, icon_name="sparkle", parent=None):
        super().__init__(parent)
        self.setObjectName("PageRoot")
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 20)
        root.setSpacing(14)

        titles = QVBoxLayout()
        titles.setSpacing(3)
        title_lbl = QLabel(title)
        title_lbl.setObjectName("PageTitle")
        sub_lbl = QLabel(subtitle)
        sub_lbl.setObjectName("PageSubtitle")
        titles.addWidget(title_lbl)
        titles.addWidget(sub_lbl)
        root.addLayout(titles)

        card = card_frame(shadow=True)
        card.setMaximumWidth(620)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(36, 40, 36, 40)
        card_layout.setSpacing(12)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge = QLabel()
        badge.setFixedSize(64, 64)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setPixmap(make_pixmap(icon_name, COLORS["primary"], 30))
        badge.setStyleSheet(
            f"background-color:{COLORS['primary_soft']}; border-radius:32px;"
        )
        heading = QLabel(title)
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet(
            f"font-size:18px; font-weight:700; color:{COLORS['text_dark']};"
        )
        body = QLabel(message)
        body.setAlignment(Qt.AlignmentFlag.AlignCenter)
        body.setWordWrap(True)
        body.setStyleSheet(f"color:{COLORS['muted']}; font-size:13px;")
        card_layout.addWidget(badge, alignment=Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(heading)
        card_layout.addWidget(body)
        root.addWidget(card, alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        root.addStretch(1)
