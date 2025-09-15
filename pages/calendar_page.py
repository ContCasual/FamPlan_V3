"""Calendar page with focused view - Updated for instant synchronization."""

from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QSizePolicy,
    QGraphicsDropShadowEffect,
)
from PyQt6.QtGui import QFont, QColor

# Import the enhanced calendar
from famplan.widgets.unified_calendar import ModernFamilyCalendar


class CalendarPage(QWidget):
    """Dedicated calendar page with enhanced calendar widget and instant synchronization."""

    def __init__(self):
        super().__init__()
        self.calendar_widget = ModernFamilyCalendar()
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        """Setup the calendar page UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Calendar widget - takes up all the space
        self.calendar_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        layout.addWidget(self.calendar_widget)

        # Don't add shadow to calendar in full-screen calendar page - let it integrate with background

    def connect_signals(self):
        """Connect signals for instant updates."""
        # Connect to calendar's events_changed signal to handle external updates
        self.calendar_widget.events_changed.connect(self.on_events_updated)
    
    def on_events_updated(self):
        """Handle when events are updated (for potential future use)."""
        # This could be used to update other UI elements if needed
        # For now, the calendar updates itself automatically
        pass

    def go_to_today(self):
        """Navigate calendar to today's date."""
        self.calendar_widget.current_date = datetime.now()
        self.calendar_widget.populate_calendar()

    def apply_theme(self, theme_data):
        """Apply theme to the calendar page."""
        # Merge with default theme to ensure all required keys exist
        default_theme = {
            'bg_color': '#1a1a1a',
            'card_bg': '#2d2d2d',
            'border_color': '#404040',
            'text_color': '#ffffff',
            'text_secondary': '#b0b0b0',
            'accent_color': '#4A9EFF',
            'button_bg': '#3d3d3d',
            'button_hover': '#4d4d4d'
        }
        complete_theme = {**default_theme, **theme_data}
        
        self.setStyleSheet(
            f"""
            CalendarPage {{
                background-color: {complete_theme['bg_color']};
            }}
            QLabel {{
                color: {complete_theme['text_color']};
            }}
            QPushButton {{
                background-color: {complete_theme['card_bg']};
                border: 2px solid {complete_theme['border_color']};
                border-radius: 8px;
                color: {complete_theme['text_color']};
                font-weight: 600;
                padding: 8px 16px;
            }}
            QPushButton:hover {{
                background-color: {complete_theme['text_secondary']};
                border-color: {complete_theme['accent_color']};
            }}
        """
        )

        # Apply theme to calendar widget
        if hasattr(self.calendar_widget, 'apply_theme'):
            try:
                self.calendar_widget.apply_theme(complete_theme)
            except Exception as e:
                print(f"Error applying theme to calendar: {e}")
                # Fallback for older calendar
                pass
