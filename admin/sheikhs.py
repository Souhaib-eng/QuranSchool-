from PySide6.QtCore import QDate
from PySide6.QtWidgets import QLineEdit, QCheckBox, QWidget, QHBoxLayout, QDialog, QMessageBox

from database import queries as q
from .theme import COLORS
from .widgets import (
    CrudPage,
    FormDialog,
    make_combo,
    make_date_edit,
    fmt_date,
)


class SheikhDialog(FormDialog):
    def __init__(self, parent=None, sheikh=None):
        self.sheikh = sheikh
        super().__init__("Edit Sheikh" if sheikh else "Add Sheikh", parent, width=470)
        self.set_validator(self.validate)

        if sheikh:
            _, name, gender, start_date, teaches_quran, teaches_fiqh, _person_id = sheikh
            self.name_edit = QLineEdit(name or "")
            self.gender_combo = make_combo([("Male", "M"), ("Female", "F")], gender)
            self.start_edit = make_date_edit(start_date)
            self.start_edit.setMaximumDate(QDate.currentDate())
            self.quran_check = QCheckBox("Teaches Quran")
            self.fiqh_check = QCheckBox("Teaches Fiqh")
            self.quran_check.setChecked(bool(teaches_quran))
            self.fiqh_check.setChecked(bool(teaches_fiqh))
            checks = QWidget()
            check_layout = QHBoxLayout(checks)
            check_layout.setContentsMargins(0, 0, 0, 0)
            check_layout.addWidget(self.quran_check)
            check_layout.addWidget(self.fiqh_check)
            check_layout.addStretch(1)
            self.add_row("Full Name", self.name_edit)
            self.add_row("Gender", self.gender_combo)
            self.add_row("Start Date", self.start_edit)
            self.add_row("Subjects", checks)
        else:
            self.first_edit = QLineEdit()
            self.first_edit.setPlaceholderText("First name")
            self.last_edit = QLineEdit()
            self.last_edit.setPlaceholderText("Last name")
            self.gender_combo = make_combo([("Male", "M"), ("Female", "F")], "M")
            self.birth_edit = make_date_edit(QDate(1985, 1, 1))
            self.birth_edit.setMaximumDate(QDate.currentDate())
            self.phone_edit = QLineEdit()
            self.phone_edit.setPlaceholderText("e.g. 0551234567")
            self.start_edit = make_date_edit()
            self.start_edit.setMaximumDate(QDate.currentDate())
            self.quran_check = QCheckBox("Teaches Quran")
            self.fiqh_check = QCheckBox("Teaches Fiqh")
            self.quran_check.setChecked(True)
            checks = QWidget()
            check_layout = QHBoxLayout(checks)
            check_layout.setContentsMargins(0, 0, 0, 0)
            check_layout.addWidget(self.quran_check)
            check_layout.addWidget(self.fiqh_check)
            check_layout.addStretch(1)
            self.add_row("First Name", self.first_edit)
            self.add_row("Last Name", self.last_edit)
            self.add_row("Gender", self.gender_combo)
            self.add_row("Birth Date", self.birth_edit)
            self.add_row("Phone", self.phone_edit)
            self.add_row("Start Date", self.start_edit)
            self.add_row("Subjects", checks)

    def validate(self):
        if not self.quran_check.isChecked() and not self.fiqh_check.isChecked():
            return "A sheikh must teach Quran, Fiqh, or both."
        if self.sheikh:
            if not self.name_edit.text().strip():
                return "Sheikh name is required."
            if self.start_edit.date() > QDate.currentDate():
                return "Start date cannot be in the future."
        else:
            if not self.first_edit.text().strip() or not self.last_edit.text().strip():
                return "First name and last name are required."
            if self.birth_edit.date() > QDate.currentDate():
                return "Birth date cannot be in the future."
            if self.start_edit.date() > QDate.currentDate():
                return "Start date cannot be in the future."
            if self.start_edit.date() < self.birth_edit.date():
                return "Start date cannot be before the birth date."
        return None

    def person_and_sheikh_data(self):
        first = self.first_edit.text().strip()
        last = self.last_edit.text().strip()
        person_data = {
            "first_name": first,
            "last_name": last,
            "birth_date": self.birth_edit.date().toString("yyyy-MM-dd"),
            "phone": self.phone_edit.text().strip(),
        }
        sheikh_data = {
            "name": f"{first} {last}".strip(),
            "gender": self.gender_combo.currentData(),
            "start_date": self.start_edit.date().toString("yyyy-MM-dd"),
            "teaches_quran": bool(self.quran_check.isChecked()),
            "teaches_fiqh": bool(self.fiqh_check.isChecked()),
        }
        return person_data, sheikh_data

    def update_data(self):
        return {
            "name": self.name_edit.text().strip(),
            "gender": self.gender_combo.currentData(),
            "start_date": self.start_edit.date().toString("yyyy-MM-dd"),
            "teaches_quran": bool(self.quran_check.isChecked()),
            "teaches_fiqh": bool(self.fiqh_check.isChecked()),
        }


class SheikhsPage(CrudPage):
    COLUMNS = ["ID", "Sheikh Name", "Gender", "Start Date", "Teaches Quran", "Teaches Fiqh"]

    def __init__(self, parent=None):
        super().__init__(
            title="Sheikhs",
            subtitle="Manage teachers and their subjects",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search sheikhs by name...",
            add_text="Add Sheikh",
            allow_delete=True,
            search_server=True,
            column_modes=["content", "stretch", "content", "content", "content", "content"],
            parent=parent,
        )

    def _fetch(self, search):
        if search:
            rows = q.search_sheikhs_by_name(search)
        else:
            rows = q.get_all_sheikhs()
        return list(rows or [])

    def format_row(self, raw):
        _id, name, gender, start_date, teaches_quran, teaches_fiqh, _person_id = raw
        return [
            _id,
            name,
            "Male" if gender == "M" else "Female",
            fmt_date(start_date),
            "Yes" if teaches_quran else "No",
            "Yes" if teaches_fiqh else "No",
        ]

    def open_add(self):
        dlg = SheikhDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        person_data, sheikh_data = dlg.person_and_sheikh_data()
        result = q.add_sheikh(person_data, sheikh_data)
        if not result:
            QMessageBox.warning(self, "Add Sheikh", "The sheikh could not be added. Please check the entered data and database connection.")
            return
        self.status_message("Sheikh added successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        dlg = SheikhDialog(self, sheikh=raw)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.update_sheikh(raw[0], dlg.update_data())
        if not result:
            QMessageBox.warning(self, "Edit Sheikh", "The sheikh could not be updated. Please check the entered data.")
            return
        self.status_message("Sheikh updated successfully")
        self.load_data(self.current_search())

    def delete_label(self, raw):
        return f'sheikh "{raw[1]}"'

    def perform_delete(self, raw):
        return q.delete_sheikh(raw[0])
