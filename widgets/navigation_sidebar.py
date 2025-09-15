"""Simplified icon-only sidebar navigation."""

from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt, pyqtSignal


class NavigationSidebar(QFrame):
    """Icon-only sidebar navigation component."""

    page_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.current_page = "dashboard"
        self.buttons = {}
        self.current_theme_data = None

        self.setFixedWidth(80)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        # Pages configuration - icons only
        self.pages = [
            ("dashboard", "🏠"),
            ("calendar", "📅"),
            ("tasks", "✅"),
            ("shopping", "🛒"),
            ("notes", "📝"),
            ("weather", "🌤️"),
            ("media", "🎵"),
            ("settings", "⚙️"),
        ]

        self.setup_ui()
        self.apply_styling()

    def setup_ui(self):
        """Setup the sidebar UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 16, 0, 16)  # Remove side margins for full width
        layout.setSpacing(8)

        # Logo at the top - same size as other icons
        logo_label = self.create_logo_widget()
        layout.addWidget(logo_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(16)

        # Navigation buttons - icons only
        for page_id, icon in self.pages:
            button = QPushButton(icon)
            button.setCheckable(True)
            button.setFixedHeight(64)  # Only fix height, let width fill
            button.setObjectName(page_id)
            button.setFont(QFont("Segoe UI Emoji", 24))
            button.clicked.connect(
                lambda checked, pid=page_id: self.set_active_page(pid)
            )
            self.buttons[page_id] = button
            layout.addWidget(button)  # Remove center alignment for full width

        # Set initial active page
        if self.current_page in self.buttons:
            self.buttons[self.current_page].setChecked(True)

        layout.addStretch()

    def create_logo_widget(self):
        """Create logo widget for sidebar - same size as other icons."""
        logo_label = QLabel()
        logo_label.setFixedSize(80, 80)  # Same size as navigation buttons
        
        # Try multiple potential paths for the logo
        possible_paths = [
            Path(__file__).resolve().parent.parent / "resources" / "icons" / "Logo_Icon.png",
            Path(__file__).resolve().parent / "resources" / "icons" / "Logo_Icon.png", 
            Path("resources/icons/Logo_Icon.png"),
            Path("famplan/resources/icons/Logo_Icon.png"),
            Path("./resources/icons/Logo_Icon.png")
        ]
        
        logo_loaded = False
        for logo_path in possible_paths:
            if logo_path.exists():
                pixmap = QPixmap(str(logo_path))
                if not pixmap.isNull():
                    # Scale to fit the same size as navigation icons
                    scaled_pixmap = pixmap.scaled(
                        48, 48, 
                        Qt.AspectRatioMode.KeepAspectRatio, 
                        Qt.TransformationMode.SmoothTransformation
                    )
                    logo_label.setPixmap(scaled_pixmap)
                    logo_loaded = True
                    break
        
        if not logo_loaded:
            # Fallback to emoji if no logo found - same size as nav icons
            logo_label.setText("👨‍👩‍👧‍👦")
            logo_label.setFont(QFont("Segoe UI Emoji", 24))  # Same font size as nav buttons
            
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("background: transparent;")  # Ensure no background
        return logo_label

    def apply_styling(self):
        """Apply basic styling to the sidebar."""
        self.setStyleSheet(
            """
            NavigationSidebar {
                background-color: #2A2A2A;
                border: none;
            }
            QPushButton {
                background: transparent;
                border: none;
                border-radius: 15px;
                color: rgba(255, 255, 255, 0.8);
                text-align: center;
                margin: 0px 8px;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.1);
            }
            QPushButton:checked {
                background-color: #1C1C1C;
                color: white;
                border-radius: 0px;
                margin: 0px;
            }
        """
        )

    def set_active_page(self, page_id):
        """Set the active page and update button states."""
        if page_id == self.current_page or page_id not in self.buttons:
            return

        # Update button states
        if self.current_page in self.buttons:
            self.buttons[self.current_page].setChecked(False)

        self.buttons[page_id].setChecked(True)

        # Update current page
        self.current_page = page_id

        # Reapply theme if we have theme data
        if self.current_theme_data:
            self.apply_theme(self.current_theme_data)

        # Emit signal
        self.page_changed.emit(page_id)

    def get_current_page(self):
        """Get the current active page ID."""
        return self.current_page

    def request_exit(self):
        """Request application exit."""
        parent_widget = self.parent()
        while parent_widget:
            if hasattr(parent_widget, "safe_exit"):
                parent_widget.safe_exit()
                return
            parent_widget = parent_widget.parent()

    def apply_theme(self, theme_data):
        """Apply theme styling to sidebar."""
        self.current_theme_data = theme_data

        if theme_data.get("is_dark", True):
            # Dark theme
            sidebar_bg = "#2A2A2A"
            button_color = "rgba(255, 255, 255, 0.8)"
            hover_bg = "rgba(255, 255, 255, 0.1)"
            # Use actual page background color
            active_bg = theme_data.get("bg_color", "#1C1C1C")
        else:
            # Light theme
            sidebar_bg = "#FFFFFF"
            button_color = "rgba(0, 0, 0, 0.6)"
            hover_bg = "rgba(0, 0, 0, 0.05)"
            # Use actual page background color
            active_bg = theme_data.get("bg_color", "#F5F5F5")

        self.setStyleSheet(
            f"""
            NavigationSidebar {{
                background-color: {sidebar_bg};
                border: none;
            }}
            QPushButton {{
                background: transparent;
                border: none;
                border-radius: 15px;
                color: {button_color};
                text-align: center;
                margin: 0px 8px;
            }}
            QPushButton:hover {{
                background: {hover_bg};
            }}
            QPushButton:checked {{
                background-color: {active_bg};
                color: white;
                border-radius: 0px;
                margin: 0px;
            }}
        """
        )

    def get_buttons(self):
        """Get all navigation buttons for external styling."""
        return self.buttons
