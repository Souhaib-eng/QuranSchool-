from PySide6.QtWidgets import QLineEdit, QDialog, QMessageBox

from database import queries as q
from .widgets import CrudPage, FormDialog


class BranchDialog(FormDialog):
    def __init__(self, parent=None, branch=None):
        self.branch = branch
        super().__init__("Edit Branch" if branch else "Add Branch", parent, width=440)
        self.set_validator(self.validate)

        self.name_edit = QLineEdit(branch[1] if branch else "")
        self.name_edit.setPlaceholderText("Branch name")
        self.address_edit = QLineEdit(branch[2] if branch else "")
        self.address_edit.setPlaceholderText("Street, district, city")
        self.phone_edit = QLineEdit(branch[3] if branch else "")
        self.phone_edit.setPlaceholderText("e.g. 0550001001")
        self.add_row("Branch Name", self.name_edit)
        self.add_row("Address", self.address_edit)
        self.add_row("Phone", self.phone_edit)

    def validate(self):
        if not self.name_edit.text().strip():
            return "Branch name is required."
        if not self.address_edit.text().strip():
            return "Address is required."
        return None

    def data(self):
        return {
            "name": self.name_edit.text().strip(),
            "address": self.address_edit.text().strip(),
            "phone": self.phone_edit.text().strip(),
        }


class BranchesPage(CrudPage):
    COLUMNS = ["ID", "Branch Name", "Address", "Phone"]

    def __init__(self, parent=None):
        super().__init__(
            title="Branches",
            subtitle="Manage school branches and their contact information",
            columns=self.COLUMNS,
            fetch_rows=self._fetch,
            search_placeholder="Search branches...",
            add_text="Add Branch",
            allow_delete=True,
            search_server=False,
            column_modes=["content", "stretch", "stretch", "content"],
            parent=parent,
        )

    def _fetch(self, search):
        rows = list(q.get_all_branches() or [])
        if search:
            needle = search.lower()
            rows = [r for r in rows if any(needle in str(v).lower() for v in r)]
        return rows

    def format_row(self, raw):
        _id, name, address, phone = raw
        return [_id, name, address, phone]

    def open_add(self):
        dlg = BranchDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.add_branch(dlg.data())
        if not result:
            QMessageBox.warning(self, "Add Branch", "The branch could not be added. The name may already exist.")
            return
        self.status_message("Branch added successfully")
        self.load_data(self.current_search())

    def open_edit(self, raw):
        dlg = BranchDialog(self, branch=raw)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        result = q.update_branch(raw[0], dlg.data())
        if not result:
            QMessageBox.warning(self, "Edit Branch", "The branch could not be updated. The name may already exist.")
            return
        self.status_message("Branch updated successfully")
        self.load_data(self.current_search())

    def delete_label(self, raw):
        return f'branch "{raw[1]}"'

    def perform_delete(self, raw):
        return q.delete_branch(raw[0])
