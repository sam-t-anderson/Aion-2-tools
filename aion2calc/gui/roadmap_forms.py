"""Roadmap reports' forms on the native Live Meter page (meter.js ``roadmapFields``, 0.2.560).

The fields come from the app (``/api/roadmap-diagnostics`` → ``forms``, app/roadmap_reports.py), so both pages ask
the same questions: a choice is a drop-down, a number or text a line edit.
"""
from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout, QLineEdit, QWidget

NONE = "—"


class FieldForm(QWidget):
    """One form's fields; ``values()`` gives the answers given, by field id."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("plain")
        self.form = QFormLayout(self)
        self.form.setContentsMargins(0, 0, 0, 0)
        self.inputs: dict = {}

    def show_fields(self, fields) -> None:
        while self.form.rowCount():
            self.form.removeRow(0)
        self.inputs = {}
        for field in fields or []:
            if not isinstance(field, dict) or not field.get("id"):
                continue
            label = str(field.get("label") or field["id"]) + (" *" if field.get("required") else "")
            if field.get("type") == "choice":
                widget = QComboBox()
                widget.addItem(NONE, "")
                for option in field.get("options") or []:
                    widget.addItem(str(option), str(option))
            else:
                widget = QLineEdit()
                widget.setMaxLength(300)
                if field.get("type") == "number":
                    widget.setPlaceholderText("a number")
                elif field.get("hint"):
                    widget.setPlaceholderText(f"e.g. {field['hint']}")
            widget.setAccessibleName(label)
            self.form.addRow(label, widget)
            self.inputs[field["id"]] = widget

    def values(self) -> dict:
        out = {}
        for key, widget in self.inputs.items():
            value = widget.currentData() if isinstance(widget, QComboBox) else widget.text().strip()
            if value:
                out[key] = value
        return out


def due_words(due) -> str:
    """The notes a capture asks for (meter.js ``#mroadmapdue``)."""
    asks = [str(d.get("ask") or "") for d in due or [] if isinstance(d, dict)]
    return ("Asked: " + " ".join(a for a in asks if a)) if any(asks) else ""
