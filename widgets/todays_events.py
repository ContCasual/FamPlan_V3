"""
Today's Events Widget - Shows only today's events in a clean, hierarchical format
"""

from datetime import datetime, date
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, 
    QSizePolicy, QScrollArea, QSpacerItem
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor

from famplan.widgets.unified_calendar import get_global_event_manager, EventData, EventDialog


class TodayEventItem(QFrame):
    """Individual event item for today's view."""
    
    clicked = pyqtSignal(object)
    long_pressed = pyqtSignal(object)
    
    def __init__(self, event: EventData, parent=None):
        super().__init__(parent)
        self.event = event
        self.color = self.get_category_color(event.category)
        self.long_press_timer = QTimer()
        self.long_press_timer.timeout.connect(self.on_long_press)
        self.long_press_timer.setSingleShot(True)
        self.is_long_press = False
        self.setup_ui()
    
    def get_category_color(self, category: str) -> str:
        colors = {
            "General": "#74b9ff",
            "Work": "#fdcb6e", 
            "Personal": "#a29bfe",
            "Health": "#00cec9",
            "Family": "#fd79a8",
            "Travel": "#55a3ff",
            "Birthday": "#ff7675"
        }
        return colors.get(category, "#74b9ff")
    
    def setup_ui(self):
        self.setMinimumHeight(60)
        self.setMaximumHeight(80)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Color indicator bar
        color_bar = QFrame()
        color_bar.setFixedWidth(4)
        color_bar.setStyleSheet(f"background-color: {self.color}; border-radius: 2px;")
        main_layout.addWidget(color_bar)
        
        # Content area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(15, 8, 15, 8)
        content_layout.setSpacing(4)
        
        # Title and time layout
        title_layout = QHBoxLayout()
        title_layout.setSpacing(10)
        
        # Event title
        title_label = QLabel(self.event.title)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        title_label.setObjectName("event_title")
        title_layout.addWidget(title_label)
        
        title_layout.addStretch()
        
        # Time if available
        if self.event.time:
            time_label = QLabel(self.event.time)
            time_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Normal))
            time_label.setObjectName("event_time")
            title_layout.addWidget(time_label)
        
        content_layout.addLayout(title_layout)
        
        # Category and description
        if self.event.category != "General" or self.event.description:
            details_layout = QHBoxLayout()
            details_layout.setSpacing(15)
            
            # Category
            if self.event.category != "General":
                category_label = QLabel(self.event.category)
                category_label.setFont(QFont("Segoe UI", 9))
                category_label.setObjectName("event_category")
                details_layout.addWidget(category_label)
            
            # Description (truncated)
            if self.event.description:
                desc_text = self.event.description
                if len(desc_text) > 50:
                    desc_text = desc_text[:47] + "..."
                desc_label = QLabel(desc_text)
                desc_label.setFont(QFont("Segoe UI", 9))
                desc_label.setObjectName("event_description")
                details_layout.addWidget(desc_label)
            
            details_layout.addStretch()
            content_layout.addLayout(details_layout)
        
        main_layout.addWidget(content_widget)
        
        self.apply_styling()
    
    def apply_styling(self):
        self.setStyleSheet(f"""
            TodayEventItem {{
                background-color: transparent;
                border: none;
                border-radius: 8px;
            }}
            TodayEventItem:hover {{
                background-color: rgba(255, 255, 255, 0.05);
            }}
        """)
    
    def apply_theme(self, theme_data):
        if isinstance(theme_data, dict):
            text_color = theme_data.get('text_color', '#E0E0E0')
            text_secondary = theme_data.get('text_secondary', '#A0A0A0')
            hover_bg = theme_data.get('hover_color', 'rgba(255, 255, 255, 0.05)')
        else:
            text_color = '#E0E0E0'
            text_secondary = '#A0A0A0'
            hover_bg = 'rgba(255, 255, 255, 0.05)'
        
        self.setStyleSheet(f"""
            TodayEventItem {{
                background-color: transparent;
                border: none;
                border-radius: 8px;
            }}
            TodayEventItem:hover {{
                background-color: {hover_bg};
            }}
        """)
        
        # Update label colors
        for label in self.findChildren(QLabel):
            obj_name = label.objectName()
            if obj_name == "event_title":
                label.setStyleSheet(f"color: {text_color}; background: transparent;")
            elif obj_name == "event_time":
                label.setStyleSheet(f"color: {self.color}; background: transparent; font-weight: 600;")
            elif obj_name in ["event_category", "event_description"]:
                label.setStyleSheet(f"color: {text_secondary}; background: transparent;")
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_long_press = False
            self.long_press_timer.start(800)
            event.accept()
        else:
            super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.long_press_timer.stop()
            if not self.is_long_press:
                self.clicked.emit(self.event)
            event.accept()
        else:
            super().mouseReleaseEvent(event)
    
    def on_long_press(self):
        if not self.is_long_press:
            self.is_long_press = True
            self.long_pressed.emit(self.event)


class TodaysEventsWidget(QFrame):
    """Widget showing today's events in a clean, hierarchical format."""
    
    events_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.event_manager = get_global_event_manager()
        self.current_theme_data = None
        self.dialog_open = False
        self.setup_ui()
        self.refresh_events()
        
        # Listen for external event changes
        self.event_manager.add_callback(self.on_events_changed_externally)
    
    def on_events_changed_externally(self):
        if not self.dialog_open:
            self.refresh_events()
            self.events_changed.emit()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(15)
        
        # Title
        title_label = QLabel("Today's Events")
        title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title_label.setObjectName("title_label")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Add event button
        self.add_event_btn = QPushButton("+ Add Event")
        self.add_event_btn.setFixedHeight(35)
        self.add_event_btn.setMinimumWidth(100)
        self.add_event_btn.clicked.connect(self.handle_add_event)
        header_layout.addWidget(self.add_event_btn)
        
        layout.addLayout(header_layout)
        
        # Events container with scrolling
        self.scroll_area = QScrollArea()
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.events_widget = QWidget()
        self.events_layout = QVBoxLayout(self.events_widget)
        self.events_layout.setContentsMargins(0, 0, 0, 0)
        self.events_layout.setSpacing(8)
        
        self.scroll_area.setWidget(self.events_widget)
        layout.addWidget(self.scroll_area)
    
    def parse_time(self, time_str: str):
        """Parse time string to extract start time for sorting."""
        if not time_str:
            return (24, 0)  # Put events without time at the end
        
        # Try to extract time from various formats
        time_str = time_str.strip().lower()
        
        # Look for patterns like "9:00 AM", "14:30", "9 AM", etc.
        import re
        
        # Pattern for "9:00 AM" or "9:00 PM"
        match = re.search(r'(\d{1,2}):(\d{2})\s*(am|pm)', time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2))
            am_pm = match.group(3)
            if am_pm == 'pm' and hour != 12:
                hour += 12
            elif am_pm == 'am' and hour == 12:
                hour = 0
            return (hour, minute)
        
        # Pattern for "9 AM" or "9 PM"
        match = re.search(r'(\d{1,2})\s*(am|pm)', time_str)
        if match:
            hour = int(match.group(1))
            am_pm = match.group(2)
            if am_pm == 'pm' and hour != 12:
                hour += 12
            elif am_pm == 'am' and hour == 12:
                hour = 0
            return (hour, 0)
        
        # Pattern for 24-hour format "14:30"
        match = re.search(r'(\d{1,2}):(\d{2})', time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2))
            return (hour, minute)
        
        # Pattern for hour only "14"
        match = re.search(r'(\d{1,2})', time_str)
        if match:
            hour = int(match.group(1))
            return (hour, 0)
        
        return (24, 0)  # Unparseable time goes to end
    
    def refresh_events(self):
        """Refresh the events list for today."""
        # Clear existing events
        while self.events_layout.count():
            child = self.events_layout.takeAt(0)
            if child.widget():
                widget = child.widget()
                if hasattr(widget, 'clicked'):
                    widget.clicked.disconnect()
                if hasattr(widget, 'long_pressed'):
                    widget.long_pressed.disconnect()
                widget.deleteLater()
        
        # Get today's events
        today_str = datetime.now().strftime("%Y-%m-%d")
        events = self.event_manager.get_events_for_date(today_str)
        
        if not events:
            # Show subtle empty state message
            empty_container = QWidget()
            empty_layout = QVBoxLayout(empty_container)
            empty_layout.setContentsMargins(0, 40, 0, 40)
            
            empty_label = QLabel("No events scheduled for today")
            empty_label.setFont(QFont("Segoe UI", 11))
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setObjectName("empty_state_label")
            empty_layout.addWidget(empty_label)
            
            # Add a subtle suggestion
            suggestion_label = QLabel("Click '+ Add Event' to get started")
            suggestion_label.setFont(QFont("Segoe UI", 9))
            suggestion_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            suggestion_label.setObjectName("suggestion_label")
            empty_layout.addWidget(suggestion_label)
            
            self.events_layout.addWidget(empty_container)
            spacer = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
            self.events_layout.addItem(spacer)
            return
        
        # Sort events by time
        events.sort(key=lambda e: self.parse_time(e.time))
        
        # Add timed events first
        timed_events = [e for e in events if e.time.strip()]
        untimed_events = [e for e in events if not e.time.strip()]
        
        # Add timed events
        for event in timed_events:
            event_item = TodayEventItem(event)
            event_item.clicked.connect(self.handle_event_click)
            event_item.long_pressed.connect(self.handle_event_long_press)
            
            if self.current_theme_data:
                event_item.apply_theme(self.current_theme_data)
            
            self.events_layout.addWidget(event_item)
        
        # Add separator if we have both timed and untimed events
        if timed_events and untimed_events:
            separator = QFrame()
            separator.setFrameShape(QFrame.Shape.HLine)
            separator.setFixedHeight(1)
            separator.setStyleSheet("background-color: rgba(255, 255, 255, 0.1); border: none;")
            self.events_layout.addWidget(separator)
        
        # Add untimed events
        for event in untimed_events:
            event_item = TodayEventItem(event)
            event_item.clicked.connect(self.handle_event_click)
            event_item.long_pressed.connect(self.handle_event_long_press)
            
            if self.current_theme_data:
                event_item.apply_theme(self.current_theme_data)
            
            self.events_layout.addWidget(event_item)
        
        # Add stretch at the end
        self.events_layout.addStretch()
    
    def handle_event_click(self, event: EventData):
        """Handle event click to edit."""
        if self.dialog_open:
            return
        
        self.dialog_open = True
        try:
            dialog = EventDialog(self, event, event.date)
            result = dialog.exec()
            if result == dialog.DialogCode.Accepted:
                updated_event = dialog.get_event_data()
                self.event_manager.update_event(updated_event)
                self.refresh_events()
        finally:
            self.dialog_open = False
    
    def handle_event_long_press(self, event: EventData):
        """Handle event long press to delete."""
        if self.dialog_open:
            return
        
        from PyQt6.QtWidgets import QMessageBox
        
        self.dialog_open = True
        try:
            reply = QMessageBox.question(
                self, 
                "Delete Event", 
                f"Are you sure you want to delete the event:\n\n'{event.title}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.event_manager.remove_event(event.id, event.date)
                self.refresh_events()
        finally:
            self.dialog_open = False
    
    def handle_add_event(self):
        """Handle adding a new event for today."""
        if self.dialog_open:
            return
        
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        self.dialog_open = True
        try:
            dialog = EventDialog(self, None, today_str)
            result = dialog.exec()
            if result == dialog.DialogCode.Accepted:
                new_event = dialog.get_event_data()
                if new_event.title:
                    self.event_manager.add_event(new_event)
                    self.refresh_events()
        finally:
            self.dialog_open = False
    
    def apply_theme(self, theme_data):
        """Apply theme to the widget - simplified to match unified lists."""
        self.current_theme_data = theme_data
        
        # Don't apply custom styling here - let the main app handle it
        # Update existing event items
        for event_item in self.findChildren(TodayEventItem):
            event_item.apply_theme(theme_data)
