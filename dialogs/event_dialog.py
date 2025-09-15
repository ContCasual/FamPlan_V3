"""Event dialog for adding and editing calendar events."""

from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDialogButtonBox,
)
from PyQt6.QtCore import Qt


class EventDialog(QDialog):
    """Dialog for adding or editing a calendar event."""

    def __init__(self, parent=None, event_data: dict | None = None):
        super().__init__(parent)
        self.event_data = event_data or {}
        self.setWindowTitle("Add Event" if not event_data else "Edit Event")
        self.setModal(True)
        self.setFixedSize(360, 260)
        self.setup_ui()

        if event_data:
            self.load_event_data()

    def setup_ui(self):
        """Create the dialog UI components."""
        main_layout = QVBoxLayout(self)

        # Form layout for input fields
        form_layout = QFormLayout()

        # Title input
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Event title")
        form_layout.addRow("Title:", self.title_edit)

        # Time input
        self.time_edit = QLineEdit()
        self.time_edit.setPlaceholderText("9:00 AM - 10:30 AM")
        form_layout.addRow("Time:", self.time_edit)

        # Category selection
        self.category_combo = QComboBox()
        self.category_combo.addItems([
            "General", "Appointment", "Birthday", "Work", "Health", "Family"
        ])
        form_layout.addRow("Category:", self.category_combo)

        main_layout.addLayout(form_layout)

        # Dialog buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            Qt.Orientation.Horizontal,
            self
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        main_layout.addWidget(buttons)

    def load_event_data(self):
        """Populate the dialog with existing event data."""
        self.title_edit.setText(self.event_data.get('title', ''))
        self.time_edit.setText(self.event_data.get('time', ''))
        category = self.event_data.get('category', 'General')
        index = self.category_combo.findText(category)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)

    def get_event_data(self) -> dict:
        """Return the data entered by the user as a dictionary."""
        data = {
            'title': self.title_edit.text().strip(),
            'time': self.time_edit.text().strip(),
            'category': self.category_combo.currentText(),
        }
        # Preserve ID if it exists (for editing existing events)
        if 'id' in self.event_data:
            data['id'] = self.event_data['id']
        return data
