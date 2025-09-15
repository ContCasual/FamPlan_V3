"""Enhanced calendar widget with event management and multiple view modes."""

import json
import sys
from datetime import datetime, timedelta, date
from pathlib import Path
from typing import Dict, List, Any
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QGridLayout, QSizePolicy, QDialog, QLineEdit,
    QComboBox, QFormLayout, QDialogButtonBox, QMessageBox, QTextEdit
)
from PyQt6.QtCore import Qt, QDate, QRect, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QBrush, QPalette


class EventData:
    """Data structure for calendar events."""
    
    def __init__(self, title: str, date: str, time: str = "", category: str = "General", 
                 description: str = "", event_id: str = None):
        self.title = title
        self.date = date  # Format: YYYY-MM-DD
        self.time = time
        self.category = category
        self.description = description
        self.id = event_id or f"{date}_{title}_{datetime.now().timestamp()}"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'title': self.title,
            'date': self.date,
            'time': self.time,
            'category': self.category,
            'description': self.description
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(
            title=data['title'],
            date=data['date'],
            time=data.get('time', ''),
            category=data.get('category', 'General'),
            description=data.get('description', ''),
            event_id=data.get('id')
        )


class EventManager:
    """Manages calendar events with persistent storage."""
    
    def __init__(self, data_file: str = "calendar_events.json"):
        self.data_file = Path(data_file)
        self.events: Dict[str, List[EventData]] = {}
        self.load_events()
    
    def load_events(self):
        """Load events from JSON file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for date_str, events_list in data.items():
                        self.events[date_str] = [
                            EventData.from_dict(event_data) 
                            for event_data in events_list
                        ]
            except Exception as e:
                print(f"Error loading events: {e}")
                self.events = {}
    
    def save_events(self):
        """Save events to JSON file."""
        try:
            data = {}
            for date_str, events_list in self.events.items():
                data[date_str] = [event.to_dict() for event in events_list]
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving events: {e}")
    
    def add_event(self, event: EventData):
        """Add an event for a specific date."""
        if event.date not in self.events:
            self.events[event.date] = []
        self.events[event.date].append(event)
        self.save_events()
    
    def get_events_for_date(self, date_str: str) -> List[EventData]:
        """Get all events for a specific date."""
        return self.events.get(date_str, [])
    
    def remove_event(self, event_id: str, date_str: str):
        """Remove an event by ID."""
        if date_str in self.events:
            self.events[date_str] = [
                event for event in self.events[date_str] 
                if event.id != event_id
            ]
            if not self.events[date_str]:
                del self.events[date_str]
            self.save_events()
    
    def update_event(self, event: EventData):
        """Update an existing event."""
        # Remove from old date if it exists
        for date_str, events_list in self.events.items():
            for i, existing_event in enumerate(events_list):
                if existing_event.id == event.id:
                    events_list.pop(i)
                    if not events_list:
                        del self.events[date_str]
                    break
        
        # Add to new date
        self.add_event(event)


class EventDialog(QDialog):
    """Dialog for adding/editing calendar events."""
    
    def __init__(self, parent=None, event: EventData = None, selected_date: str = None):
        super().__init__(parent)
        self.event = event
        self.selected_date = selected_date or datetime.now().strftime("%Y-%m-%d")
        self.setWindowTitle("Add Event" if not event else "Edit Event")
        self.setModal(True)
        self.setFixedSize(400, 350)
        self.setup_ui()
        
        if event:
            self.load_event_data()
    
    def setup_ui(self):
        """Setup the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Form layout
        form_layout = QFormLayout()
        
        # Title
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Event title")
        form_layout.addRow("Title:", self.title_edit)
        
        # Date
        self.date_edit = QLineEdit(self.selected_date)
        form_layout.addRow("Date (YYYY-MM-DD):", self.date_edit)
        
        # Time
        self.time_edit = QLineEdit()
        self.time_edit.setPlaceholderText("e.g., 9:00 AM - 10:00 AM")
        form_layout.addRow("Time:", self.time_edit)
        
        # Category
        self.category_combo = QComboBox()
        categories = ["General", "Work", "Personal", "Health", "Family", "Travel", "Birthday"]
        self.category_combo.addItems(categories)
        form_layout.addRow("Category:", self.category_combo)
        
        # Description
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        self.description_edit.setPlaceholderText("Optional description")
        form_layout.addRow("Description:", self.description_edit)
        
        layout.addLayout(form_layout)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            Qt.Orientation.Horizontal
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def load_event_data(self):
        """Load existing event data into the form."""
        self.title_edit.setText(self.event.title)
        self.date_edit.setText(self.event.date)
        self.time_edit.setText(self.event.time)
        
        # Set category
        index = self.category_combo.findText(self.event.category)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)
        
        self.description_edit.setPlainText(self.event.description)
    
    def get_event_data(self) -> EventData:
        """Get event data from the form."""
        return EventData(
            title=self.title_edit.text().strip(),
            date=self.date_edit.text().strip(),
            time=self.time_edit.text().strip(),
            category=self.category_combo.currentText(),
            description=self.description_edit.toPlainText().strip(),
            event_id=self.event.id if self.event else None
        )


class EventBlock(QFrame):
    """Individual event block with color coding."""
    
    clicked = pyqtSignal(object)  # Emits the EventData object
    
    def __init__(self, event: EventData, parent=None):
        super().__init__(parent)
        self.event = event
        self.color = self.get_category_color(event.category)
        self.setup_ui()
    
    def get_category_color(self, category: str) -> str:
        """Get color for event category."""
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
        """Setup the event block UI."""
        self.setFixedHeight(45)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.color};
                border-radius: 6px;
                margin: 1px;
            }}
            QFrame:hover {{
                background-color: {self.darken_color(self.color)};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)
        
        # Event title
        title_label = QLabel(self.event.title)
        title_label.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        title_label.setStyleSheet("color: white; background: transparent;")
        title_label.setWordWrap(True)
        layout.addWidget(title_label)
        
        # Time if available
        if self.event.time:
            time_label = QLabel(self.event.time)
            time_label.setFont(QFont("Segoe UI", 8))
            time_label.setStyleSheet("color: rgba(255, 255, 255, 0.9); background: transparent;")
            layout.addWidget(time_label)
    
    def darken_color(self, color: str) -> str:
        """Darken a color for hover effect."""
        try:
            # Simple darkening by reducing each RGB component
            color = color.lstrip('#')
            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            darkened = tuple(max(0, int(c * 0.8)) for c in rgb)
            return f"#{darkened[0]:02x}{darkened[1]:02x}{darkened[2]:02x}"
        except:
            return color
    
    def mousePressEvent(self, event):
        """Handle click events."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.event)
        super().mousePressEvent(event)


class DayColumn(QFrame):
    """Individual day column showing date and events."""
    
    event_clicked = pyqtSignal(object, str)  # event, date
    add_event_requested = pyqtSignal(str)   # date
    
    def __init__(self, date_obj: datetime, is_today: bool = False, parent=None):
        super().__init__(parent)
        self.date_obj = date_obj
        self.date_str = date_obj.strftime("%Y-%m-%d")
        self.is_today = is_today
        self.events: List[EventData] = []
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the day column UI."""
        self.setMinimumWidth(120)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 12, 8, 12)
        layout.setSpacing(8)
        
        # Header with day name and date
        header_layout = QVBoxLayout()
        
        # Day name
        day_name = QLabel(self.date_obj.strftime("%a"))
        day_name.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        day_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        day_name.setStyleSheet("color: #666; background: transparent;")
        header_layout.addWidget(day_name)
        
        # Date number with today highlighting
        date_num = QLabel(str(self.date_obj.day))
        date_font = QFont("Segoe UI", 18, QFont.Weight.Bold)
        date_num.setFont(date_font)
        date_num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if self.is_today:
            date_num.setStyleSheet("""
                QLabel {
                    color: white;
                    background-color: #ff4757;
                    border-radius: 15px;
                    min-width: 30px;
                    max-width: 30px;
                    min-height: 30px;
                    max-height: 30px;
                }
            """)
        else:
            date_num.setStyleSheet("color: #333; background: transparent;")
        
        header_layout.addWidget(date_num)
        layout.addLayout(header_layout)
        
        # Add event button
        add_btn = QPushButton("+")
        add_btn.setFixedSize(24, 24)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4A9EFF;
                color: white;
                border-radius: 12px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #357ABD;
            }
        """)
        add_btn.clicked.connect(lambda: self.add_event_requested.emit(self.date_str))
        layout.addWidget(add_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Events container
        self.events_container = QVBoxLayout()
        self.events_container.setSpacing(3)
        layout.addLayout(self.events_container)
        
        layout.addStretch()
    
    def add_event(self, event: EventData):
        """Add an event to this day."""
        self.events.append(event)
        event_block = EventBlock(event)
        event_block.clicked.connect(lambda e: self.event_clicked.emit(e, self.date_str))
        self.events_container.addWidget(event_block)
    
    def clear_events(self):
        """Clear all events from this day."""
        self.events.clear()
        while self.events_container.count():
            child = self.events_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
    
    def refresh_events(self, events: List[EventData]):
        """Refresh the events display."""
        self.clear_events()
        for event in events:
            self.add_event(event)


class EnhancedFamilyCalendar(QWidget):
    """Enhanced calendar widget with event management and multiple views."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_date = datetime.now()
        self.view_mode = "week"  # "week", "4week", "month"
        self.event_manager = EventManager()
        self.setup_ui()
        self.populate_calendar()
    
    def setup_ui(self):
        """Setup the main calendar UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Header with navigation and view controls
        header_layout = QHBoxLayout()
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(8)
        
        prev_btn = QPushButton("‹")
        prev_btn.setFixedSize(35, 35)
        prev_btn.setFont(QFont("Segoe UI", 18))
        prev_btn.clicked.connect(self.previous_period)
        prev_btn.setStyleSheet(self.get_nav_button_style())
        nav_layout.addWidget(prev_btn)
        
        next_btn = QPushButton("›")
        next_btn.setFixedSize(35, 35)
        next_btn.setFont(QFont("Segoe UI", 18))
        next_btn.clicked.connect(self.next_period)
        next_btn.setStyleSheet(self.get_nav_button_style())
        nav_layout.addWidget(next_btn)
        
        header_layout.addLayout(nav_layout)
        header_layout.addStretch()
        
        # View mode buttons
        view_layout = QHBoxLayout()
        view_layout.setSpacing(4)
        
        week_btn = QPushButton("Week")
        week_btn.clicked.connect(lambda: self.set_view_mode("week"))
        week_btn.setStyleSheet(self.get_view_button_style("week"))
        view_layout.addWidget(week_btn)
        
        four_week_btn = QPushButton("4 Weeks")
        four_week_btn.clicked.connect(lambda: self.set_view_mode("4week"))
        four_week_btn.setStyleSheet(self.get_view_button_style("4week"))
        view_layout.addWidget(four_week_btn)
        
        month_btn = QPushButton("Month")
        month_btn.clicked.connect(lambda: self.set_view_mode("month"))
        month_btn.setStyleSheet(self.get_view_button_style("month"))
        view_layout.addWidget(month_btn)
        
        header_layout.addLayout(view_layout)
        
        layout.addLayout(header_layout)
        
        # Calendar content with scrolling
        self.scroll_area = QScrollArea()
        self.content_widget = QWidget()
        self.content_layout = QHBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(10, 10, 10, 10)
        self.content_layout.setSpacing(12)
        
        self.scroll_area.setWidget(self.content_widget)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        layout.addWidget(self.scroll_area)
        
        # Overall styling
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                font-family: "Segoe UI";
            }
        """)
    
    def get_nav_button_style(self) -> str:
        """Get navigation button styling."""
        return """
            QPushButton {
                border: 1px solid #ddd;
                border-radius: 17px;
                background: white;
                color: #2d3436;
            }
            QPushButton:hover { background: #f8f9fa; }
        """
    
    def get_view_button_style(self, view: str) -> str:
        """Get view button styling based on active state."""
        if view == self.view_mode:
            return """
                QPushButton {
                    background-color: #4A9EFF;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-weight: bold;
                }
            """
        else:
            return """
                QPushButton {
                    background-color: white;
                    color: #2d3436;
                    border: 1px solid #ddd;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover { background: #f8f9fa; }
            """
    
    def set_view_mode(self, mode: str):
        """Set the calendar view mode."""
        self.view_mode = mode
        self.populate_calendar()
        # Refresh view buttons
        for btn in self.findChildren(QPushButton):
            if btn.text() in ["Week", "4 Weeks", "Month"]:
                if btn.text() == "Week" and mode == "week":
                    btn.setStyleSheet(self.get_view_button_style("week"))
                elif btn.text() == "4 Weeks" and mode == "4week":
                    btn.setStyleSheet(self.get_view_button_style("4week"))
                elif btn.text() == "Month" and mode == "month":
                    btn.setStyleSheet(self.get_view_button_style("month"))
                else:
                    btn.setStyleSheet(self.get_view_button_style(""))
    
    def get_period_dates(self) -> List[datetime]:
        """Get dates for the current view period."""
        if self.view_mode == "week":
            # 7 days starting from Monday
            days_since_monday = self.current_date.weekday()
            monday = self.current_date - timedelta(days=days_since_monday)
            return [monday + timedelta(days=i) for i in range(7)]
        
        elif self.view_mode == "4week":
            # 4 weeks (28 days) starting from Monday
            days_since_monday = self.current_date.weekday()
            monday = self.current_date - timedelta(days=days_since_monday)
            return [monday + timedelta(days=i) for i in range(28)]
        
        elif self.view_mode == "month":
            # Current month view
            first_day = self.current_date.replace(day=1)
            if first_day.month == 12:
                next_month = first_day.replace(year=first_day.year + 1, month=1)
            else:
                next_month = first_day.replace(month=first_day.month + 1)
            
            # Start from Monday of the week containing the first day
            days_since_monday = first_day.weekday()
            start_date = first_day - timedelta(days=days_since_monday)
            
            dates = []
            current = start_date
            while current < next_month or len(dates) < 35:  # Ensure we have complete weeks
                dates.append(current)
                current += timedelta(days=1)
                if len(dates) >= 42:  # Maximum 6 weeks
                    break
            
            return dates
        
        return []
    
    def clear_calendar(self):
        """Clear existing calendar content."""
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
    
    def populate_calendar(self):
        """Populate the calendar with current period's days."""
        self.clear_calendar()
        
        dates = self.get_period_dates()
        today = datetime.now().date()
        
        if self.view_mode in ["week", "4week"]:
            # Linear layout for week and 4-week views
            for date_obj in dates:
                is_today = date_obj.date() == today
                day_column = DayColumn(date_obj, is_today)
                day_column.event_clicked.connect(self.handle_event_click)
                day_column.add_event_requested.connect(self.handle_add_event)
                
                # Load events for this date
                events = self.event_manager.get_events_for_date(date_obj.strftime("%Y-%m-%d"))
                day_column.refresh_events(events)
                
                self.content_layout.addWidget(day_column)
        
        elif self.view_mode == "month":
            # Grid layout for month view
            grid_widget = QWidget()
            grid_layout = QGridLayout(grid_widget)
            grid_layout.setSpacing(8)
            
            for i, date_obj in enumerate(dates):
                row = i // 7
                col = i % 7
                
                is_today = date_obj.date() == today
                day_column = DayColumn(date_obj, is_today)
                day_column.event_clicked.connect(self.handle_event_click)
                day_column.add_event_requested.connect(self.handle_add_event)
                
                # Load events for this date
                events = self.event_manager.get_events_for_date(date_obj.strftime("%Y-%m-%d"))
                day_column.refresh_events(events)
                
                grid_layout.addWidget(day_column, row, col)
            
            self.content_layout.addWidget(grid_widget)
    
    def handle_event_click(self, event: EventData, date_str: str):
        """Handle clicking on an event."""
        dialog = EventDialog(self, event, date_str)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_event = dialog.get_event_data()
            self.event_manager.update_event(updated_event)
            self.populate_calendar()
    
    def handle_add_event(self, date_str: str):
        """Handle adding a new event."""
        dialog = EventDialog(self, None, date_str)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_event = dialog.get_event_data()
            if new_event.title:  # Only add if title is provided
                self.event_manager.add_event(new_event)
                self.populate_calendar()
    
    def previous_period(self):
        """Navigate to previous period."""
        if self.view_mode == "week":
            self.current_date -= timedelta(days=7)
        elif self.view_mode == "4week":
            self.current_date -= timedelta(days=28)
        elif self.view_mode == "month":
            if self.current_date.month == 1:
                self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        self.populate_calendar()
    
    def next_period(self):
        """Navigate to next period."""
        if self.view_mode == "week":
            self.current_date += timedelta(days=7)
        elif self.view_mode == "4week":
            self.current_date += timedelta(days=28)
        elif self.view_mode == "month":
            if self.current_date.month == 12:
                self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        self.populate_calendar()
    
    def apply_theme(self, theme_data):
        """Apply theme styling to match the app's theme system."""
        bg_color = theme_data.get('bg_color', '#f8f9fa')
        text_color = theme_data.get('text_color', '#2d3436')
        card_bg = theme_data.get('card_bg', 'white')
        
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {bg_color};
                font-family: "Segoe UI";
                color: {text_color};
            }}
            QLabel {{
                color: {text_color};
            }}
        """)


# Make the enhanced calendar available as ModernFamilyCalendar for compatibility
ModernFamilyCalendar = EnhancedFamilyCalendar


# Example usage
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = EnhancedFamilyCalendar()
    window.show()
    sys.exit(app.exec())
