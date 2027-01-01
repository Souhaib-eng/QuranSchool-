from PySide6.QtWidgets import QLineEdit, QSpinBox, QDialog, QMessageBox

from database import queries as q
from .widgets import CrudPage, FormDialog, make_combo


HALAQA_TYPES = [
    ("Memorization", "MEMORIZATION"),
    ("Tafsir", "TAFSIR"),
    ("Seerah", "SEERAH"),
    ("Fiqh", "FIQH"),
]


class HalaqaDialog(FormDialog):
    def __init__(self, parent=None, halaqa=None, sheikhs=None, branches=None):
        self.halaqa = halaqa
        self.sheikhs = sheikhs or []
        self.branches = branches or []
        super().__init__("Edit Halaqa" if halaqa else "Add Halaqa", parent, width=480)
        self.set_validator(self.validate)

        sheikh_items = [(f"{r[1]}", r[0]) for r in self.sheikhs]
        branch_items = [(f"{r[1]}", r[0]) for r in self.branches]

        self.name_edit = QLineEdit(halaqa[1] if halaqa else "")
        self.name_edit.setPlaceholderText("e.g. Halaqa A")
        self.type_combo = make_combo(HALAQA_TYPES, halaqa[2] if halaqa else "MEMORIZATION")
        self.sheikh_combo = make_combo(sheikh_items, halaqa[3] if halaqa else (sheikh_items[0][1] if sheikh_items else None))
        self.branch_combo = make_combo(branch_items, halaqa[6] if halaqa else (branch_items[0][1] if branch_items else None))
        self.min_age_spin = QSpinBox()
        self.min_age_spin.setRange(0, 100)
        self.min_age_spin.setValue(int(halaqa[4]) if halaqa else 8)
        self.max_age_spin = QSpinBox()
        self.max_age_spin.setRange(0, 100)
        self.max_age_spin.setValue(int(halaqa[5]) if halaqa else 14)

        self.add_row("Halaqa Name", self.name_edit)
        self.add_row("Type", self.type_combo)
        self.add_row("Sheikh", self.sheikh_combo)
        self.add_row("Branch", self.branch_combo)
        self.add_row("Minimum Age", self.min_age_spin)
        self.add_row("Maximum Age", self.max_age_spin)

    def validate(self):
        if not self.name_edit.text().strip():
            return "Halaqa name is required."
        if self.sheikh_combo.currentData() is None:
            return "Please select a sheikh. Add a sheikh first if the list is empty."
        if self.branch_combo.currentData() is None:
            return "Please select a branch. Add a branch first if the list is empty."
        if self.max_age_spin.value() < self.min_age_spin.value():
            return "Maximum age must be greater than or equal to minimum age."
        return None

    def data(self):
        return {
            "name": self.name_edit.text().strip(),
            "type": self.type_combo.currentData(),
            "sheikh_id": self.sheikh_combo.currentData(),
            "min_age": int(self.min_age_spin.value()),
            "max_age": int(self.max_age_spin.value()),
            "branch_id": self.branch_combo.currentData(),
        }


class HalaqasPage(CrudPage):
    COLUMNS = ["ID", "Halaqa Name", "Type", "Sheikh", "Age Range", "Branch"]

    def __init__(self, parent=None):
        self.sheikh_map = {}
        self.branch_map = {}
        super().__init__(
            title="Halaqas",
            subtitle="Manage study circles, their teachers, branches and age ranges",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search halaqas...",
            add_text="Add Halaqa",
            allow_delete=True,
            search_server=False,
            column_modes=["content", "stretch", "content", "stretch", "content", "stretch"],
            parent=parent,
        )

    def _fetch(self, search):
        self.sheikh_map = {r[0]: r[1] for r in (q.get_all_sheikhs() or [])}
        self.branch_map = {r[0]: r[1] for r in (q.get_all_branches() or [])}
        rows = list(q.get_all_halaqas() or [])
        if search:
            needle = search.lower()
            filtered = []
            for r in rows:
                hay = " ".join([
                    str(r[0]), str(r[1]), str(r[2]),
                    str(self.sheikh_map.get(r[3], "")),
                    str(self.branch_map.get(r[6], "")),
                    str(r[4]), str(r[5]),
                ]).lower()
                if needle in hay:
                    filtered.append(r)
            rows = filtered
        return rows

    def format_row(self, raw):
        _id, name, htype, sheikh_id, min_age, max_age, branch_id = raw
        return [
            _id,
            name,
            htype.title() if htype else "",
            self.sheikh_map.get(sheikh_id, "—"),
            f"{min_age} - {max_age} yrs",
            self.branch_map.get(branch_id, "—"),
        ]

    def _fresh_lookups(self):
        sheikhs = list(q.get_all_sheikhs() or [])
        branches = list(q.get_all_branches() or [])
        self.sheikh_map = {r[0]: r[1] for r in sheikhs}
        self.branch_map = {r[0]: r[1] for r in branches}
        return sheikhs, branches

    def open_add(self):
        sheikhs, branches = self._fresh_lookups()
        if not sheikhs:
            QMessageBox.warning(self, "Create Halaqa", "Add a sheikh before creating a halaqa.")
            return
        if not branches:
            QMessageBox.warning(self, "Create Halaqa", "Add a branch before creating a halaqa.")
            return
        dlg = HalaqaDialog(self, sheikhs=sheikhs, branches=branches)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.add_halaqa(dlg.data())
        if not result:
            QMessageBox.warning(self, "Add Halaqa", "The halaqa could not be added. Please check the database connection.")
            return
        self.status_message("Halaqa added successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        sheikhs, branches = self._fresh_lookups()
        dlg = HalaqaDialog(self, halaqa=raw, sheikhs=sheikhs, branches=branches)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.update_halaqa(raw[0], dlg.data())
        if not result:
            QMessageBox.warning(self, "Edit Halaqa", "The halaqa could not be updated. Please check the entered data.")
            return
        self.status_message("Halaqa updated successfully")
        self.load_data(self.current_search())

    def delete_label(self, raw):
        return f'halaqa "{raw[1]}"'

    def perform_delete(self, raw):
        return q.delete_halaqa(raw[0])
