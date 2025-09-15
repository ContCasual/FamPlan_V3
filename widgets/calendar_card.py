"""Calendar widget card with enhanced theming."""

from PyQt6.QtWidgets import QCalendarWidget, QWidget, QToolButton
from PyQt6.QtGui import QColor

from .base_card import DraggableResizableCard
from ..core.themes import ThemeManager


class CalendarCard(DraggableResizableCard):
    """Modern calendar widget with enhanced theming."""
    
    def __init__(self, parent=None):
        # Store that we're a calendar card to handle initialization differently
        self._is_calendar_card = True
        super().__init__("Calendar", "📅", parent)
        self.current_theme_data = {}
        self.setup_content()
    
    def setup_style(self):
        """Override to prevent applying theme before calendar is created."""
        # Calendar theming will be handled in setup_content() and apply_theme()
        pass
    
    def setup_content(self):
        """Setup the calendar card content."""
        self.calendar = QCalendarWidget()
        self.content_layout.addWidget(self.calendar)
        # Apply initial theme after calendar is created
        self.apply_calendar_theme("Dark Glass", 220, QColor(0, 212, 170))
        # Now apply the base card styling
        super().setup_style()
    
    def apply_calendar_theme(self, theme, transparency, accent_color):
        """Apply comprehensive theming to the calendar widget."""
        self.current_theme_data = {
            'theme': theme,
            'transparency': transparency,
            'accent_color': accent_color
        }
        
        calendar_style = ThemeManager.get_calendar_theme(theme, transparency, accent_color)
        self.calendar.setStyleSheet(calendar_style)
        
        # Set custom button text for navigation (best-effort)
        try:
            nav_bar = self.calendar.findChild(QWidget, "qt_calendar_navigationbar")
            if nav_bar:
                prev_button = nav_bar.findChild(QToolButton, "qt_calendar_prevmonth")
                next_button = nav_bar.findChild(QToolButton, "qt_calendar_nextmonth")
                if prev_button:
                    prev_button.setText("‹")
                if next_button:
                    next_button.setText("›")
        except Exception:
            pass
    
    def apply_theme(self, theme, transparency, accent_color, font_size):
        """Apply theme to both card and calendar."""
        # Call parent method for card styling
        super().apply_theme(theme, transparency, accent_color, font_size)
        # Apply calendar-specific theming
        self.apply_calendar_theme(theme, transparency, accent_color)
