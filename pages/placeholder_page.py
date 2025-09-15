"""Placeholder page for unimplemented features."""

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt


class PlaceholderPage(QWidget):
    """Placeholder page for unimplemented features."""

    def __init__(self, page_name, icon):
        super().__init__()
        self.page_name = page_name
        self.icon = icon
        self.setup_ui()

    def setup_ui(self):
        """Setup placeholder UI."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Icon
        icon_label = QLabel(self.icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 64))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        # Title
        title_label = QLabel(f"{self.page_name}")
        title_label.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel("Coming Soon")
        desc_label.setFont(QFont("Segoe UI", 16))
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc_label)

    def apply_theme(self, theme_data):
        """Apply theme to placeholder page."""
        self.setStyleSheet(
            f"""
            PlaceholderPage {{
                background-color: {theme_data['bg_color']};
            }}
            QLabel {{
                color: {theme_data['text_color']};
            }}
        """
        )
