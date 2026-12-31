from PySide6.QtCore import QDate
from PySide6.QtWidgets import QLineEdit, QSpinBox, QDialog, QMessageBox

from database import queries as q
from .theme import COLORS
from .widgets import (
    CrudPage,
    FormDialog,
    make_combo,
    make_date_edit,
    fmt_date,
)


class StudentDialog(FormDialog):
    def __init__(self, parent=None, student=None):
        self.student = student
        super().__init__("Edit Student" if student else "Add Student", parent, width=470)
        self.set_validator(self.validate)

        if student:
            _, name, gender, registration_date, memorized_hizb, _person_id = student
            self.name_edit = QLineEdit(name or "")
            self.name_edit.setPlaceholderText("Full name")
            self.gender_combo = make_combo([("Male", "M"), ("Female", "F")], gender)
            self.registration_edit = make_date_edit(registration_date)
            self.registration_edit.setMaximumDate(QDate.currentDate())
            self.hizb_spin = QSpinBox()
            self.hizb_spin.setRange(0, 60)
            self.hizb_spin.setValue(int(memorized_hizb or 0))
            self.add_row("Full Name", self.name_edit)
            self.add_row("Gender", self.gender_combo)
            self.add_row("Registration Date", self.registration_edit)
            self.add_row("Memorized Hizb (0-60)", self.hizb_spin)
        else:
            self.first_edit = QLineEdit()
            self.first_edit.setPlaceholderText("First name")
            self.last_edit = QLineEdit()
            self.last_edit.setPlaceholderText("Last name")
            self.gender_combo = make_combo([("Male", "M"), ("Female", "F")], "M")
            self.birth_edit = make_date_edit(QDate(2012, 1, 1))
            self.birth_edit.setMaximumDate(QDate.currentDate())
            self.phone_edit = QLineEdit()
            self.phone_edit.setPlaceholderText("e.g. 0551234567")
            self.registration_edit = make_date_edit()
            self.registration_edit.setMaximumDate(QDate.currentDate())
            self.hizb_spin = QSpinBox()
            self.hizb_spin.setRange(0, 60)
            self.add_row("First Name", self.first_edit)
            self.add_row("Last Name", self.last_edit)
            self.add_row("Gender", self.gender_combo)
            self.add_row("Birth Date", self.birth_edit)
            self.add_row("Phone", self.phone_edit)
            self.add_row("Registration Date", self.registration_edit)
            self.add_row("Memorized Hizb (0-60)", self.hizb_spin)

    def validate(self):
        if self.student:
            if not self.name_edit.text().strip():
                return "Student name is required."
            if self.registration_edit.date() > QDate.currentDate():
                return "Registration date cannot be in the future."
        else:
            if not self.first_edit.text().strip() or not self.last_edit.text().strip():
                return "First name and last name are required."
            if self.birth_edit.date() > QDate.currentDate():
                return "Birth date cannot be in the future."
            if self.registration_edit.date() > QDate.currentDate():
                return "Registration date cannot be in the future."
        return None

    def person_and_student_data(self):
        first = self.first_edit.text().strip()
        last = self.last_edit.text().strip()
        person_data = {
            "first_name": first,
            "last_name": last,
            "birth_date": self.birth_edit.date().toString("yyyy-MM-dd"),
            "phone": self.phone_edit.text().strip(),
        }
        student_data = {
            "name": f"{first} {last}".strip(),
            "gender": self.gender_combo.currentData(),
            "registration_date": self.registration_edit.date().toString("yyyy-MM-dd"),
            "memorized_hizb": int(self.hizb_spin.value()),
        }
        return person_data, student_data

    def update_data(self):
        return {
            "name": self.name_edit.text().strip(),
            "gender": self.gender_combo.currentData(),
            "registration_date": self.registration_edit.date().toString("yyyy-MM-dd"),
            "memorized_hizb": int(self.hizb_spin.value()),
        }


class StudentsPage(CrudPage):
    COLUMNS = ["ID", "Student Name", "Gender", "Registration Date", "Memorized Hizb"]

    def __init__(self, parent=None):
        super().__init__(
            title="Students",
            subtitle="Manage enrolled students and their memorization progress",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search students by name...",
            add_text="Add Student",
            allow_delete=True,
            search_server=True,
            column_modes=["content", "stretch", "content", "content", "content"],
            parent=parent,
        )

    def _fetch(self, search):
        if search:
            rows = q.search_students_by_name(search)
        else:
            rows = q.get_all_students()
        return list(rows or [])

    def format_row(self, raw):
        _id, name, gender, registration_date, memorized_hizb, _person_id = raw
        return [
            _id,
            name,
            "Male" if gender == "M" else "Female",
            fmt_date(registration_date),
            f"{memorized_hizb} / 60",
        ]

    def open_add(self):
        dlg = StudentDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        person_data, student_data = dlg.person_and_student_data()
        result = q.add_student(person_data, student_data)
        if not result:
            QMessageBox.warning(self, "Add Student", "The student could not be added. Please check the entered data and database connection.")
            return
        self.status_message("Student added successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        dlg = StudentDialog(self, student=raw)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.update_student(raw[0], dlg.update_data())
        if not result:
            QMessageBox.warning(self, "Edit Student", "The student could not be updated. Please check the entered data.")
            return
        self.status_message("Student updated successfully")
        self.load_data(self.current_search())

    def delete_label(self, raw):
        return f'student "{raw[1]}"'

    def perform_delete(self, raw):
        return q.delete_student(raw[0])
