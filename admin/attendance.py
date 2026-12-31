from PySide6.QtCore import QDate
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QSpinBox,
    QComboBox,
    QDialog,
    QMessageBox,
)

from database import queries as q
from .theme import COLORS
from .widgets import (
    CrudPage,
    FormDialog,
    make_combo,
    make_date_edit,
    fmt_date,
    fmt_time,
)


class AttendanceDialog(FormDialog):
    def __init__(self, parent=None, attendance_row=None, students=None, halaqas=None, sessions=None):
        self.attendance_row = attendance_row
        self.students = students or []
        self.halaqas = halaqas or []
        self.sessions = sessions or []
        self.sessions_by_halaqa = {}
        for s in self.sessions:
            self.sessions_by_halaqa.setdefault(s[0], []).append(s)
        for items in self.sessions_by_halaqa.values():
            items.sort(key=lambda x: int(x[1]))

        super().__init__("Edit Attendance" if attendance_row else "Record Attendance", parent, width=480)
        self.set_validator(self.validate)

        student_items = [(f"#{r[0]} · {r[1]}", r[0]) for r in self.students]
        halaqa_items = [(f"#{r[0]} · {r[1]}", r[0]) for r in self.halaqas]

        if attendance_row:
            _id, student_id, halaqa_id, session_no, att_date, present, pages = attendance_row
        else:
            student_id = student_items[0][1] if student_items else None
            halaqa_id = halaqa_items[0][1] if halaqa_items else None
            session_no = None
            att_date = QDate.currentDate()
            present = True
            pages = 0

        self.student_combo = make_combo(student_items, student_id)
        self.halaqa_combo = make_combo(halaqa_items, halaqa_id)
        self.session_combo = QComboBox()
        self.date_edit = make_date_edit(att_date)
        self.date_edit.setMaximumDate(QDate.currentDate())
        self.status_combo = make_combo([("Present", True), ("Absent", False)], bool(present))
        self.pages_spin = QSpinBox()
        self.pages_spin.setRange(0, 60)
        self.pages_spin.setValue(int(pages or 0))

        self.halaqa_combo.currentIndexChanged.connect(self._rebuild_sessions)
        self.status_combo.currentIndexChanged.connect(self._status_changed)
        self._rebuild_sessions(session_no)
        self._status_changed()

        self.add_row("Student", self.student_combo)
        self.add_row("Halaqa", self.halaqa_combo)
        self.add_row("Session", self.session_combo)
        self.add_row("Date", self.date_edit)
        self.add_row("Status", self.status_combo)
        self.add_row("Pages Memorized", self.pages_spin)

    def _rebuild_sessions(self, preselect=None):
        halaqa_id = self.halaqa_combo.currentData()
        self.session_combo.blockSignals(True)
        self.session_combo.clear()
        for s in self.sessions_by_halaqa.get(halaqa_id, []):
            self.session_combo.addItem(f"Session {s[1]} · {fmt_time(s[2])} - {fmt_time(s[3])}", s[1])
        if preselect is not None:
            idx = self.session_combo.findData(preselect)
            if idx >= 0:
                self.session_combo.setCurrentIndex(idx)
        self.session_combo.blockSignals(False)

    def _status_changed(self):
        present = bool(self.status_combo.currentData())
        if not present:
            self.pages_spin.setValue(0)
            self.pages_spin.setEnabled(False)
        else:
            self.pages_spin.setEnabled(True)

    def validate(self):
        if self.student_combo.currentData() is None:
            return "Please select a student."
        if self.halaqa_combo.currentData() is None:
            return "Please select a halaqa."
        if self.session_combo.currentData() is None:
            return "The selected halaqa has no sessions. Schedule a session first."
        if self.date_edit.date() > QDate.currentDate():
            return "Attendance date cannot be in the future."
        if not bool(self.status_combo.currentData()) and self.pages_spin.value() != 0:
            return "An absent student cannot have memorized pages."
        return None

    def data(self):
        present = bool(self.status_combo.currentData())
        return {
            "student_id": self.student_combo.currentData(),
            "halaqa_id": self.halaqa_combo.currentData(),
            "session_no": self.session_combo.currentData(),
            "attendance_date": self.date_edit.date().toString("yyyy-MM-dd"),
            "attendance": present,
            "pages_memorized": int(self.pages_spin.value()) if present else 0,
        }


class AttendancePage(CrudPage):
    COLUMNS = ["ID", "Student", "Halaqa", "Session No", "Date", "Status", "Pages"]

    def __init__(self, parent=None):
        self.student_map = {}
        self.halaqa_map = {}
        super().__init__(
            title="Attendance",
            subtitle="Record daily attendance and memorization pages",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search attendance...",
            add_text="Record Attendance",
            allow_delete=False,
            search_server=False,
            column_modes=["content", "stretch", "stretch", "content", "content", "content", "content"],
            parent=parent,
        )

    def _fetch(self, search):
        self.student_map = {r[0]: r[1] for r in (q.get_all_students() or [])}
        self.halaqa_map = {r[0]: r[1] for r in (q.get_all_halaqas() or [])}
        rows = list(q.get_all_attendance() or [])
        rows.sort(key=lambda r: (r[4], r[0]), reverse=True)
        if search:
            needle = search.lower()
            rows = [
                r for r in rows
                if needle in " ".join([
                    str(r[0]), str(self.student_map.get(r[1], "")),
                    str(self.halaqa_map.get(r[2], "")), str(r[3]),
                    fmt_date(r[4]), "present" if r[5] else "absent", str(r[6]),
                ]).lower()
            ]
        return rows

    def format_row(self, raw):
        _id, student_id, halaqa_id, session_no, att_date, present, pages = raw
        return [
            _id,
            self.student_map.get(student_id, f"Student #{student_id}"),
            self.halaqa_map.get(halaqa_id, f"Halaqa #{halaqa_id}"),
            session_no,
            fmt_date(att_date),
            "Present" if present else "Absent",
            pages if present else "—",
        ]

    def style_row(self, row_index, raw):
        item = self.table.item(row_index, 5)
        if item:
            item.setForeground(QColor(COLORS["primary"] if raw[5] else COLORS["danger"]))
            font = QFont("Arial", 10)
            font.setBold(True)
            item.setFont(font)

    def open_add(self):
        students = list(q.get_all_students() or [])
        halaqas = list(q.get_all_halaqas() or [])
        sessions = list(q.get_all_sessions() or [])
        if not students:
            QMessageBox.warning(self, "Record Attendance", "Add a student before recording attendance.")
            return
        if not halaqas or not sessions:
            QMessageBox.warning(self, "Record Attendance", "Create a halaqa and schedule a session before recording attendance.")
            return
        dlg = AttendanceDialog(self, students=students, halaqas=halaqas, sessions=sessions)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.add_attendance(dlg.data())
        if not result:
            QMessageBox.warning(self, "Record Attendance", "The attendance record could not be saved. Please check the selected session and database connection.")
            return
        self.status_message("Attendance recorded successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        students = list(q.get_all_students() or [])
        halaqas = list(q.get_all_halaqas() or [])
        sessions = list(q.get_all_sessions() or [])
        dlg = AttendanceDialog(
            self, attendance_row=raw, students=students,
            halaqas=halaqas, sessions=sessions,
        )
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.update_attendance(raw[0], dlg.data())
        if not result:
            QMessageBox.warning(self, "Edit Attendance", "The attendance record could not be updated. Please check the selected session.")
            return
        self.status_message("Attendance updated successfully")
        self.load_data(self.current_search())
