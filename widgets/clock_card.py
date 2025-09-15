"""Clock and date display card."""

from datetime import datetime
from PyQt6.QtWidgets import QLabel, QVBoxLayout
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, QTimer

from .base_card import DraggableResizableCard


class ClockCard(DraggableResizableCard):
    """Clock and date display card with customizable formatting."""
    
    def __init__(self, parent=None):
        self.show_seconds = False
        self.use_24_hour = True
        # Initialize labels to None first
        self.time_label = None
        self.date_label = None
        super().__init__("Clock", "🕐", parent)
        # Call setup_content after base initialization
        self.setup_content()
        self.setup_timer()
    
    def setup_style(self):
        """Override to prevent applying theme before content is created."""
        # Don't call parent setup_style yet - we'll do it after setup_content
        pass
    
    def setup_content(self):
        """Setup the clock card content."""
        # Time display
        self.time_label = QLabel("00:00")
        self.time_label.setFont(QFont("Segoe UI", 36, QFont.Weight.Bold))
        self.time_label.setStyleSheet("""
            color: white;
            text-shadow: 0px 2px 8px rgba(0, 0, 0, 0.7);
            background: transparent;
        """)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Date display
        self.date_label = QLabel("Monday, January 1, 2024")
        self.date_label.setFont(QFont("Segoe UI", 14))
        self.date_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.9);
            text-shadow: 0px 1px 4px rgba(0, 0, 0, 0.5);
            background: transparent;
            margin-top: 8px;
        """)
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Add to layout
        self.content_layout.addWidget(self.time_label)
        self.content_layout.addWidget(self.date_label)
        
        # Now that content exists, apply the default theme
        super().setup_style()
        
        # Initial update
        self.update_display()
    
    def setup_timer(self):
        """Setup the update timer."""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.timer.start(1000)  # Update every second
    
    def update_display(self):
        """Update the time and date display."""
        if not self.time_label or not self.date_label:
            return
            
        now = datetime.now()
        
        # Format time based on settings
        if self.use_24_hour:
            time_format = "%H:%M:%S" if self.show_seconds else "%H:%M"
        else:
            time_format = "%I:%M:%S %p" if self.show_seconds else "%I:%M %p"
        
        self.time_label.setText(now.strftime(time_format))
        self.date_label.setText(now.strftime("%A, %B %d, %Y"))
    
    def set_time_format(self, show_seconds=None, use_24_hour=None):
        """Update time format settings."""
        if show_seconds is not None:
            self.show_seconds = show_seconds
        if use_24_hour is not None:
            self.use_24_hour = use_24_hour
        self.update_display()
    
    def apply_theme(self, theme, transparency, accent_color, font_size):
        """Apply theme to the clock card."""
        # Call parent theme application
        super().apply_theme(theme, transparency, accent_color, font_size)
        
        # Only update labels if they exist
        if not self.time_label or not self.date_label:
            return
        
        # Update text colors based on theme
        text_color = "black" if theme == "Light Glass" else "white"
        shadow_color = "255, 255, 255" if theme == "Light Glass" else "0, 0, 0"
        
        self.time_label.setStyleSheet(f"""
            color: {text_color};
            text-shadow: 0px 2px 8px rgba({shadow_color}, 0.7);
            background: transparent;
        """)
        
        secondary_opacity = "0.7" if theme == "Light Glass" else "0.9"
        secondary_color = "64, 64, 64" if theme == "Light Glass" else "255, 255, 255"
        self.date_label.setStyleSheet(f"""
            color: rgba({secondary_color}, {secondary_opacity});
            text-shadow: 0px 1px 4px rgba({shadow_color}, 0.5);
            background: transparent;
            margin-top: 8px;
        """)
