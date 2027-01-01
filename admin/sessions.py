from PySide6.QtWidgets import QSpinBox, QDialog, QMessageBox

from database import queries as q
from .widgets import (
    CrudPage,
    FormDialog,
    make_combo,
    make_time_edit,
    fmt_time,
)


class SessionDialog(FormDialog):
    def __init__(self, parent=None, session_row=None, halaqas=None, next_no=1):
        self.session_row = session_row
        self.halaqas = halaqas or []
        super().__init__("Edit Session" if session_row else "Schedule Session", parent, width=460)
        self.set_validator(self.validate)

        halaqa_items = [(f"#{r[0]} · {r[1]}", r[0]) for r in self.halaqas]
        if session_row:
            halaqa_id, session_no, start_time, end_time, capacity = session_row
        else:
            halaqa_id = halaqa_items[0][1] if halaqa_items else None
            session_no = next_no
            start_time = "08:00"
            end_time = "09:30"
            capacity = 20

        self.halaqa_combo = make_combo(halaqa_items, halaqa_id)
        self.no_spin = QSpinBox()
        self.no_spin.setRange(1, 99999)
        self.no_spin.setValue(int(session_no))
        self.start_edit = make_time_edit(start_time)
        self.end_edit = make_time_edit(end_time)
        self.capacity_spin = QSpinBox()
        self.capacity_spin.setRange(1, 500)
        self.capacity_spin.setValue(int(capacity))

        self.add_row("Halaqa", self.halaqa_combo)
        self.add_row("Session Number", self.no_spin)
        self.add_row("Start Time", self.start_edit)
        self.add_row("End Time", self.end_edit)
        self.add_row("Capacity", self.capacity_spin)

    def validate(self):
        if self.halaqa_combo.currentData() is None:
            return "Please select a halaqa."
        if self.start_edit.time() >= self.end_edit.time():
            return "Start time must be before the end time."
        if self.capacity_spin.value() < 1:
            return "Capacity must be greater than zero."
        return None

    def data(self):
        return {
            "halaqa_id": self.halaqa_combo.currentData(),
            "session_no": int(self.no_spin.value()),
            "start_time": self.start_edit.time().toString("HH:mm"),
            "end_time": self.end_edit.time().toString("HH:mm"),
            "capacity": int(self.capacity_spin.value()),
        }


class SessionsPage(CrudPage):
    COLUMNS = ["Session No", "Halaqa", "Start Time", "End Time", "Capacity"]

    def __init__(self, parent=None):
        self.halaqa_map = {}
        super().__init__(
            title="Sessions",
            subtitle="Schedule recurring class sessions for halaqas",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search sessions...",
            add_text="Schedule Session",
            allow_delete=True,
            search_server=False,
            column_modes=["content", "stretch", "content", "content", "content"],
            parent=parent,
        )

    def _fetch(self, search):
        self.halaqa_map = {r[0]: r[1] for r in (q.get_all_halaqas() or [])}
        rows = list(q.get_all_sessions() or [])
        rows.sort(key=lambda r: (int(r[1]), int(r[0])))
        if search:
            needle = search.lower()
            rows = [
                r for r in rows
                if needle in " ".join([
                    str(r[1]), str(self.halaqa_map.get(r[0], "")),
                    fmt_time(r[2]), fmt_time(r[3]), str(r[4]),
                ]).lower()
            ]
        return rows

    def format_row(self, raw):
        halaqa_id, session_no, start_time, end_time, capacity = raw
        return [
            session_no,
            self.halaqa_map.get(halaqa_id, f"Halaqa #{halaqa_id}"),
            fmt_time(start_time),
            fmt_time(end_time),
            capacity,
        ]

    def open_add(self):
        halaqas = list(q.get_all_halaqas() or [])
        if not halaqas:
            QMessageBox.warning(self, "Schedule Session", "Create a halaqa before scheduling a session.")
            return
        sessions = list(q.get_all_sessions() or [])
        next_no = max([int(s[1]) for s in sessions], default=0) + 1
        dlg = SessionDialog(self, halaqas=halaqas, next_no=next_no)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.add_session(dlg.data())
        if not result:
            QMessageBox.warning(self, "Schedule Session", "The session could not be scheduled. The session number may already be used.")
            return
        self.status_message("Session scheduled successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        halaqas = list(q.get_all_halaqas() or [])
        dlg = SessionDialog(self, session_row=raw, halaqas=halaqas)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        data = dlg.data()
        result = q.update_session(raw[0], raw[1], data)
        if not result:
            QMessageBox.warning(self, "Edit Session", "The session could not be updated. The session number may already be used.")
            return
        self.status_message("Session updated successfully")
        self.load_data(self.current_search())

    def delete_label(self, raw):
        return f"session {raw[1]} of {self.halaqa_map.get(raw[0], 'this halaqa')}"

    def perform_delete(self, raw):
        return q.delete_session(raw[0], raw[1])
