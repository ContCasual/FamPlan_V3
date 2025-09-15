"""
Modern Family Calendar Widget - Qt Compatible Version with consistent popup styling
"""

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
from PyQt6.QtCore import Qt, QDate, QRect, pyqtSignal, QTimer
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
        self.callbacks = []
        self.load_events()
    
    def add_callback(self, callback):
        if callback not in self.callbacks:
            self.callbacks.append(callback)
    
    def remove_callback(self, callback):
        if callback in self.callbacks:
            self.callbacks.remove(callback)
    
    def _notify_callbacks(self):
        for callback in self.callbacks:
            try:
                callback()
            except Exception:
                pass
    
    def load_events(self):
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for date_str, events_list in data.items():
                        self.events[date_str] = [
                            EventData.from_dict(event_data) 
                            for event_data in events_list
                        ]
            except Exception:
                self.events = {}
    
    def save_events(self):
        try:
            data = {}
            for date_str, events_list in self.events.items():
                data[date_str] = [event.to_dict() for event in events_list]
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass
    
    def add_event(self, event: EventData):
        if event.date not in self.events:
            self.events[event.date] = []
        self.events[event.date].append(event)
        self.save_events()
        self._notify_callbacks()
    
    def get_events_for_date(self, date_str: str) -> List[EventData]:
        return self.events.get(date_str, [])
    
    def remove_event(self, event_id: str, date_str: str):
        if date_str in self.events:
            self.events[date_str] = [
                event for event in self.events[date_str] 
                if event.id != event_id
            ]
            if not self.events[date_str]:
                del self.events[date_str]
            self.save_events()
            self._notify_callbacks()
    
    def update_event(self, event: EventData):
        # Find and remove the old event
        dates_to_clean = []
        
        for date_str, events_list in list(self.events.items()):
            for i, existing_event in enumerate(events_list):
                if existing_event.id == event.id:
                    events_list.pop(i)
                    if not events_list:
                        dates_to_clean.append(date_str)
                    break
        
        # Clean up empty date entries
        for date_str in dates_to_clean:
            del self.events[date_str]
        
        # Add the updated event
        if event.date not in self.events:
            self.events[event.date] = []
        self.events[event.date].append(event)
        self.save_events()
        self._notify_callbacks()


class EventDialog(QDialog):
    """Dialog for adding/editing calendar events with consistent theming."""
    
    def __init__(self, parent=None, event: EventData = None, selected_date: str = None):
        super().__init__(parent)
        self.event = event
        self.selected_date = selected_date or datetime.now().strftime("%Y-%m-%d")
        
        # Configure dialog for frameless, rounded appearance
        self.setModal(True)
        self.setFixedSize(450, 450)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setup_ui()
        
        if event:
            self.load_event_data()
    
    def setup_ui(self):
        # Main layout with no margins (container will handle spacing)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create rounded container
        container = QFrame()
        container.setObjectName("main_container")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(30, 30, 30, 30)
        container_layout.setSpacing(25)
        
        # Header
        header_text = "Edit Event" if self.event else "Add Event"
        header_label = QLabel(header_text)
        header_label.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_label.setObjectName("header_label")
        container_layout.addWidget(header_label)
        
        # Form layout
        form_layout = QFormLayout()
        form_layout.setSpacing(25)
        form_layout.setVerticalSpacing(22)
        form_layout.setHorizontalSpacing(18)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        
        # Title
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Event title")
        self.title_edit.setFixedHeight(42)
        self.title_edit.setObjectName("form_input")
        form_layout.addRow("Title:", self.title_edit)
        
        # Date
        self.date_edit = QLineEdit(self.selected_date)
        self.date_edit.setFixedHeight(42)
        self.date_edit.setObjectName("form_input")
        form_layout.addRow("Date:", self.date_edit)
        
        # Time
        self.time_edit = QLineEdit()
        self.time_edit.setPlaceholderText("e.g., 9:00 AM - 10:00 AM")
        self.time_edit.setFixedHeight(42)
        self.time_edit.setObjectName("form_input")
        form_layout.addRow("Time:", self.time_edit)
        
        # Category
        self.category_combo = QComboBox()
        categories = ["General", "Work", "Personal", "Health", "Family", "Travel", "Birthday"]
        self.category_combo.addItems(categories)
        self.category_combo.setFixedHeight(42)
        self.category_combo.setObjectName("form_combo")
        form_layout.addRow("Category:", self.category_combo)
        
        # Description
        self.description_edit = QTextEdit()
        self.description_edit.setFixedHeight(75)
        self.description_edit.setPlaceholderText("Optional description")
        self.description_edit.setObjectName("form_textarea")
        form_layout.addRow("Description:", self.description_edit)
        
        container_layout.addLayout(form_layout)
        
        # Spacer - increased to prevent button overlap
        container_layout.addSpacing(30)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setFixedHeight(42)
        cancel_btn.setMinimumWidth(120)
        cancel_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        cancel_btn.setObjectName("cancel_button")
        cancel_btn.clicked.connect(self.reject)
        
        ok_btn = QPushButton("✓ OK")
        ok_btn.setFixedHeight(42)
        ok_btn.setMinimumWidth(120)
        ok_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        ok_btn.setObjectName("ok_button")
        ok_btn.clicked.connect(self.accept)
        
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(ok_btn)
        button_layout.addStretch()
        
        container_layout.addLayout(button_layout)
        
        # Add container to main layout
        main_layout.addWidget(container)
        
        # Apply styling
        self.apply_consistent_styling()
    
    def apply_consistent_styling(self):
        """Apply consistent dark theme styling matching the grocery popup."""
        self.setStyleSheet("""
            QDialog {
                background-color: transparent;
            }
            
            QFrame#main_container {
                background-color: #2A2A2A;
                border: 2px solid #404040;
                border-radius: 18px;
            }
            
            QLabel#header_label {
                color: #FFFFFF;
                background: transparent;
                margin-bottom: 8px;
                font-weight: bold;
            }
            
            QLabel {
                color: #B0B0B0;
                background: transparent;
                font-weight: 600;
                font-size: 13px;
                min-width: 80px;
                padding-top: 2px;
            }
            
            QLineEdit#form_input, QTextEdit#form_textarea {
                background-color: #1C1C1C;
                border: 2px solid #404040;
                border-radius: 12px;
                color: #E0E0E0;
                padding: 12px 16px;
                font-size: 14px;
                font-family: "Segoe UI";
                selection-background-color: #4A9EFF;
                outline: none;
            }
            
            QLineEdit#form_input:focus, QTextEdit#form_textarea:focus {
                border-color: #4A9EFF;
                outline: none;
                background-color: #1E1E1E;
            }
            
            QLineEdit#form_input::placeholder, QTextEdit#form_textarea::placeholder {
                color: #666666;
            }
            
            QComboBox#form_combo {
                background-color: #1C1C1C;
                border: 2px solid #404040;
                border-radius: 12px;
                color: #E0E0E0;
                padding: 12px 16px;
                font-size: 14px;
                font-family: "Segoe UI";
                min-width: 160px;
                selection-background-color: #4A9EFF;
                outline: none;
            }
            
            QComboBox#form_combo:focus {
                border-color: #4A9EFF;
                background-color: #1E1E1E;
                outline: none;
            }
            
            QComboBox#form_combo::drop-down {
                border: none;
                background: transparent;
                width: 0px;
                margin: 0px;
            }
            
            QComboBox#form_combo::down-arrow {
                image: none;
                border: none;
                background: transparent;
                width: 0px;
                height: 0px;
            }
            
            QComboBox#form_combo QAbstractItemView {
                background-color: #2A2A2A;
                border: 2px solid #404040;
                border-radius: 10px;
                color: #E0E0E0;
                selection-background-color: #4A9EFF;
                outline: none;
                padding: 6px;
                margin-top: 2px;
            }
            
            QComboBox#form_combo QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                margin: 1px;
            }
            
            QComboBox#form_combo QAbstractItemView::item:hover {
                background-color: #404040;
            }
            
            QComboBox#form_combo QAbstractItemView::item:selected {
                background-color: #4A9EFF;
                color: white;
            }
            
            QPushButton#cancel_button {
                background-color: #4A4A4A;
                color: #E0E0E0;
                border: 2px solid #5A5A5A;
                border-radius: 12px;
                font-weight: 600;
                padding: 12px 24px;
            }
            
            QPushButton#cancel_button:hover {
                background-color: #5A5A5A;
                border-color: #6A6A6A;
            }
            
            QPushButton#cancel_button:pressed {
                background-color: #3A3A3A;
                border-color: #4A4A4A;
            }
            
            QPushButton#ok_button {
                background-color: #4A9EFF;
                color: #FFFFFF;
                border: 2px solid #4A9EFF;
                border-radius: 12px;
                font-weight: 600;
                padding: 12px 24px;
            }
            
            QPushButton#ok_button:hover {
                background-color: #5BA9FF;
                border-color: #5BA9FF;
            }
            
            QPushButton#ok_button:pressed {
                background-color: #3A8EEF;
                border-color: #3A8EEF;
            }
        """)
    
    def load_event_data(self):
        self.title_edit.setText(self.event.title)
        self.date_edit.setText(self.event.date)
        self.time_edit.setText(self.event.time)
        
        index = self.category_combo.findText(self.event.category)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)
        
        self.description_edit.setPlainText(self.event.description)
    
    def get_event_data(self) -> EventData:
        return EventData(
            title=self.title_edit.text().strip(),
            date=self.date_edit.text().strip(),
            time=self.time_edit.text().strip(),
            category=self.category_combo.currentText(),
            description=self.description_edit.toPlainText().strip(),
            event_id=self.event.id if self.event else None
        )


class EventBlock(QFrame):
    """Event block with Qt-compatible styling."""
    
    clicked = pyqtSignal(object)
    long_pressed = pyqtSignal(object)
    
    def __init__(self, event: EventData, parent=None):
        super().__init__(parent)
        self.event = event
        self.color = self.get_category_color(event.category)
        self.press_start_time = None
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
        self.setMinimumHeight(45)
        self.setMaximumHeight(50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)
        
        # Event title
        title_label = QLabel(self.event.title)
        title_label.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        title_label.setStyleSheet("color: white; background: transparent;")
        title_label.setWordWrap(True)
        title_label.setMinimumHeight(16)
        layout.addWidget(title_label)
        
        # Time if available
        if self.event.time:
            time_label = QLabel(self.event.time)
            time_label.setFont(QFont("Segoe UI", 8))
            time_label.setStyleSheet("color: rgba(255, 255, 255, 0.9); background: transparent;")
            time_label.setMinimumHeight(12)
            layout.addWidget(time_label)
        
        self.apply_styling()
    
    def apply_styling(self):
        self.setStyleSheet(f"""
            EventBlock {{
                background-color: {self.color};
                border-radius: 6px;
                margin: 1px;
            }}
            EventBlock:hover {{
                background-color: {self.darken_color(self.color)};
            }}
        """)
    
    def darken_color(self, color: str) -> str:
        try:
            color = color.lstrip('#')
            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            darkened = tuple(max(0, int(c * 0.8)) for c in rgb)
            return f"#{darkened[0]:02x}{darkened[1]:02x}{darkened[2]:02x}"
        except:
            return color
    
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


class DayColumn(QFrame):
    """Individual day column with Qt-compatible styling."""
    
    event_clicked = pyqtSignal(object, str)
    event_long_pressed = pyqtSignal(object, str)
    add_event_requested = pyqtSignal(str)
    
    def __init__(self, date_obj: datetime, is_today: bool = False, parent=None):
        super().__init__(parent)
        self.date_obj = date_obj
        self.date_str = date_obj.strftime("%Y-%m-%d")
        self.is_today = is_today
        self.events: List[EventData] = []
        self.theme_data = None
        self.long_press_timer = QTimer()
        self.long_press_timer.timeout.connect(self.on_long_press)
        self.long_press_timer.setSingleShot(True)
        self.is_long_press = False
        self.setup_ui()
    
    def setup_ui(self):
        self.setMinimumWidth(120)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 12, 8, 12)
        layout.setSpacing(8)
        
        # Header with day name and date
        header_layout = QVBoxLayout()
        
        # Day name
        day_name = QLabel(self.date_obj.strftime("%a"))
        day_name.setObjectName("day_label")
        day_name.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        day_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(day_name)
        
        # Date number
        date_num = QLabel(str(self.date_obj.day))
        date_num.setObjectName("date_label")
        date_font = QFont("Segoe UI", 18, QFont.Weight.Bold)
        date_num.setFont(date_font)
        date_num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(date_num)
        
        layout.addLayout(header_layout)
        
        # Events container
        self.events_container = QVBoxLayout()
        self.events_container.setSpacing(3)
        layout.addLayout(self.events_container)
        
        layout.addStretch()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            clicked_widget = self.childAt(event.pos())
            if not clicked_widget or not isinstance(clicked_widget.parent(), EventBlock):
                self.is_long_press = False
                self.long_press_timer.start(800)
                event.accept()
                return
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.long_press_timer.stop()
            event.accept()
        else:
            super().mouseReleaseEvent(event)
    
    def on_long_press(self):
        if not self.is_long_press:
            self.is_long_press = True
            self.add_event_requested.emit(self.date_str)
    
    def apply_theme(self, theme_data):
        self.theme_data = theme_data
        
        # Extract theme colors
        if isinstance(theme_data, dict):
            bg_color = theme_data.get('bg_color', '#1C1C1C')
            card_bg = theme_data.get('card_bg', '#1C1C1C')
            text_color = theme_data.get('text_color', '#E0E0E0')
            text_secondary = theme_data.get('text_secondary', '#A0A0A0')
            border_color = theme_data.get('border_color', '#333333')
        else:
            bg_color = '#1C1C1C'
            card_bg = '#1C1C1C'
            text_color = '#E0E0E0'
            text_secondary = '#A0A0A0'
            border_color = '#333333'
        
        # Day column styling
        self.setStyleSheet(f"""
            DayColumn {{
                background-color: {card_bg};
                border: 1px solid {border_color};
                border-radius: 12px;
            }}
        """)
        
        # Update labels
        for label in self.findChildren(QLabel):
            if "day_label" in str(label.objectName()):
                label.setStyleSheet(f"color: {text_secondary}; background: transparent;")
            elif "date_label" in str(label.objectName()):
                if self.is_today:
                    label.setStyleSheet(f"""
                        QLabel {{
                            color: white;
                            background-color: #4A9EFF;
                            border-radius: 20px;
                            min-width: 40px;
                            max-width: 40px;
                            min-height: 40px;
                            max-height: 40px;
                        }}
                    """)
                else:
                    label.setStyleSheet(f"color: {text_color}; background: transparent;")
    
    def add_event(self, event: EventData):
        self.events.append(event)
        event_block = EventBlock(event)
        event_block.clicked.connect(lambda e: self.event_clicked.emit(e, self.date_str))
        event_block.long_pressed.connect(lambda e: self.event_long_pressed.emit(e, self.date_str))
        self.events_container.addWidget(event_block)
    
    def clear_events(self):
        self.events.clear()
        while self.events_container.count():
            child = self.events_container.takeAt(0)
            if child.widget():
                widget = child.widget()
                if hasattr(widget, 'clicked'):
                    widget.clicked.disconnect()
                if hasattr(widget, 'long_pressed'):
                    widget.long_pressed.disconnect()
                widget.deleteLater()
    
    def refresh_events(self, events: List[EventData]):
        self.clear_events()
        for event in events:
            self.add_event(event)


# Global event manager instance
_global_event_manager = None

def get_global_event_manager():
    global _global_event_manager
    if _global_event_manager is None:
        _global_event_manager = EventManager()
    return _global_event_manager


class ModernFamilyCalendar(QWidget):
    """Calendar widget with Qt-compatible styling."""
    
    date_changed = pyqtSignal(QDate)
    events_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_date = datetime.now()
        self.view_mode = "week"  # "week", "4week", "month"
        self.event_manager = get_global_event_manager()
        self.current_theme_data = None
        self.dialog_open = False
        self.setup_ui()
        self.populate_calendar()
        
        self.event_manager.add_callback(self.on_events_changed_externally)
    
    def on_events_changed_externally(self):
        if not self.dialog_open:
            self.populate_calendar()
            self.events_changed.emit()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Header with navigation and view controls
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        # Navigation buttons - Fixed sizing
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(8)
        
        self.prev_btn = QPushButton("‹")
        self.prev_btn.setFixedSize(40, 40)
        self.prev_btn.setFont(QFont("Segoe UI", 18))
        self.prev_btn.clicked.connect(self.previous_period)
        nav_layout.addWidget(self.prev_btn)
        
        self.next_btn = QPushButton("›")
        self.next_btn.setFixedSize(40, 40)
        self.next_btn.setFont(QFont("Segoe UI", 18))
        self.next_btn.clicked.connect(self.next_period)
        nav_layout.addWidget(self.next_btn)
        
        header_layout.addLayout(nav_layout)
        header_layout.addStretch()
        
        # Add Event button
        self.add_event_btn = QPushButton("+ Add Event")
        self.add_event_btn.setFixedHeight(40)
        self.add_event_btn.setMinimumWidth(120)
        self.add_event_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.add_event_btn.clicked.connect(self.handle_add_event)
        header_layout.addWidget(self.add_event_btn)
        
        header_layout.addSpacing(15)
        
        # View mode buttons - Fixed sizing
        view_layout = QHBoxLayout()
        view_layout.setSpacing(4)
        
        self.week_btn = QPushButton("Week")
        self.week_btn.setFixedSize(70, 40)
        self.week_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.week_btn.clicked.connect(lambda: self.set_view_mode("week"))
        view_layout.addWidget(self.week_btn)
        
        self.four_week_btn = QPushButton("4 Weeks")
        self.four_week_btn.setFixedSize(80, 40)
        self.four_week_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.four_week_btn.clicked.connect(lambda: self.set_view_mode("4week"))
        view_layout.addWidget(self.four_week_btn)
        
        self.month_btn = QPushButton("Month")
        self.month_btn.setFixedSize(70, 40)
        self.month_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.month_btn.clicked.connect(lambda: self.set_view_mode("month"))
        view_layout.addWidget(self.month_btn)
        
        # Today button
        self.today_btn = QPushButton("Today")
        self.today_btn.setFixedSize(70, 40)
        self.today_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.today_btn.clicked.connect(self.go_to_today)
        view_layout.addWidget(self.today_btn)
        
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
    
    def go_to_today(self):
        self.current_date = datetime.now()
        self.populate_calendar()
    
    def set_view_mode(self, mode: str):
        self.view_mode = mode
        self.update_view_buttons()
        self.populate_calendar()
    
    def update_view_buttons(self):
        if self.current_theme_data:
            self.apply_theme(self.current_theme_data)
    
    def get_period_dates(self) -> List[datetime]:
        if self.view_mode == "week":
            days_since_monday = self.current_date.weekday()
            monday = self.current_date - timedelta(days=days_since_monday)
            return [monday + timedelta(days=i) for i in range(7)]
        
        elif self.view_mode == "4week":
            days_since_monday = self.current_date.weekday()
            monday = self.current_date - timedelta(days=days_since_monday)
            return [monday + timedelta(days=i) for i in range(28)]
        
        elif self.view_mode == "month":
            days_since_monday = self.current_date.weekday()
            monday = self.current_date - timedelta(days=days_since_monday)
            return [monday + timedelta(days=i) for i in range(35)]
        
        return []
    
    def clear_calendar(self):
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                widget = child.widget()
                for day_column in widget.findChildren(DayColumn):
                    if hasattr(day_column, 'event_clicked'):
                        day_column.event_clicked.disconnect()
                    if hasattr(day_column, 'event_long_pressed'):
                        day_column.event_long_pressed.disconnect()
                    if hasattr(day_column, 'add_event_requested'):
                        day_column.add_event_requested.disconnect()
                widget.deleteLater()
    
    def populate_calendar(self):
        self.clear_calendar()
        
        dates = self.get_period_dates()
        today = datetime.now().date()
        
        if self.view_mode == "week":
            # Linear layout for week view
            for date_obj in dates:
                is_today = date_obj.date() == today
                day_column = DayColumn(date_obj, is_today)
                day_column.event_clicked.connect(self.handle_event_click)
                day_column.event_long_pressed.connect(self.handle_event_long_press)
                day_column.add_event_requested.connect(self.handle_add_event_for_date)
                
                if self.current_theme_data:
                    day_column.apply_theme(self.current_theme_data)
                
                events = self.event_manager.get_events_for_date(date_obj.strftime("%Y-%m-%d"))
                day_column.refresh_events(events)
                
                self.content_layout.addWidget(day_column)
        
        elif self.view_mode == "4week":
            # Grid layout for 4-week view
            grid_widget = QWidget()
            grid_layout = QGridLayout(grid_widget)
            grid_layout.setSpacing(8)
            
            for i, date_obj in enumerate(dates):
                row = i // 7
                col = i % 7
                
                is_today = date_obj.date() == today
                day_column = DayColumn(date_obj, is_today)
                day_column.event_clicked.connect(self.handle_event_click)
                day_column.event_long_pressed.connect(self.handle_event_long_press)
                day_column.add_event_requested.connect(self.handle_add_event_for_date)
                
                if self.current_theme_data:
                    day_column.apply_theme(self.current_theme_data)
                
                events = self.event_manager.get_events_for_date(date_obj.strftime("%Y-%m-%d"))
                day_column.refresh_events(events)
                
                grid_layout.addWidget(day_column, row, col)
            
            self.content_layout.addWidget(grid_widget)
        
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
                day_column.event_long_pressed.connect(self.handle_event_long_press)
                day_column.add_event_requested.connect(self.handle_add_event_for_date)
                
                if self.current_theme_data:
                    day_column.apply_theme(self.current_theme_data)
                
                events = self.event_manager.get_events_for_date(date_obj.strftime("%Y-%m-%d"))
                day_column.refresh_events(events)
                
                grid_layout.addWidget(day_column, row, col)
            
            self.content_layout.addWidget(grid_widget)
    
    def handle_event_click(self, event: EventData, date_str: str):
        if self.dialog_open:
            return
        
        self.dialog_open = True
        try:
            dialog = EventDialog(self, event, date_str)
            result = dialog.exec()
            if result == QDialog.DialogCode.Accepted:
                updated_event = dialog.get_event_data()
                self.event_manager.update_event(updated_event)
                self.populate_calendar()
        finally:
            self.dialog_open = False
    
    def handle_event_long_press(self, event: EventData, date_str: str):
        if self.dialog_open:
            return
            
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
                self.event_manager.remove_event(event.id, date_str)
                self.populate_calendar()
        finally:
            self.dialog_open = False
    
    def handle_add_event(self):
        if self.dialog_open:
            return
        today = datetime.now().strftime("%Y-%m-%d")
        self.handle_add_event_for_date(today)
    
    def handle_add_event_for_date(self, date_str: str):
        if self.dialog_open:
            return
            
        self.dialog_open = True
        try:
            dialog = EventDialog(self, None, date_str)
            result = dialog.exec()
            if result == QDialog.DialogCode.Accepted:
                new_event = dialog.get_event_data()
                if new_event.title:
                    self.event_manager.add_event(new_event)
                    self.populate_calendar()
        finally:
            self.dialog_open = False
    
    def previous_period(self):
        if self.view_mode == "week":
            self.current_date -= timedelta(days=7)
        elif self.view_mode == "4week":
            self.current_date -= timedelta(days=28)
        elif self.view_mode == "month":
            if self.current_date.month == 1:
                self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
            else:
                try:
                    self.current_date = self.current_date.replace(month=self.current_date.month - 1)
                except ValueError:
                    self.current_date = self.current_date.replace(day=1, month=self.current_date.month - 1)
        self.populate_calendar()
    
    def next_period(self):
        if self.view_mode == "week":
            self.current_date += timedelta(days=7)
        elif self.view_mode == "4week":
            self.current_date += timedelta(days=28)
        elif self.view_mode == "month":
            if self.current_date.month == 12:
                self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
            else:
                try:
                    self.current_date = self.current_date.replace(month=self.current_date.month + 1)
                except ValueError:
                    self.current_date = self.current_date.replace(day=1, month=self.current_date.month + 1)
        self.populate_calendar()
    
    def apply_theme(self, theme_data):
        """Apply theme styling with Qt-compatible properties only."""
        self.current_theme_data = theme_data
        
        # Extract theme colors
        if isinstance(theme_data, dict):
            bg_color = theme_data.get('bg_color', '#1C1C1C')
            card_bg = theme_data.get('card_bg', '#1C1C1C')
            text_color = theme_data.get('text_color', '#E0E0E0')
            border_color = theme_data.get('border_color', '#333333')
            hover_color = theme_data.get('hover_color', '#3A3A3A')
        else:
            bg_color = '#1C1C1C'
            card_bg = '#1C1C1C'
            text_color = '#E0E0E0'
            border_color = '#333333'
            hover_color = '#3A3A3A'
        
        # Check if this is being used in dashboard context
        has_shadow = self.graphicsEffect() is not None
        
        if has_shadow:
            calendar_bg = card_bg
            calendar_border = f"border: 2px solid {border_color};"
        else:
            calendar_bg = "transparent"
            calendar_border = "border: none;"
        
        # Main calendar styling - Only Qt-supported properties
        self.setStyleSheet(f"""
            ModernFamilyCalendar {{
                background-color: {calendar_bg};
                {calendar_border}
            }}
            
            QPushButton {{
                background-color: {card_bg};
                border: 2px solid {border_color};
                border-radius: 8px;
                color: {text_color};
                font-weight: 600;
                padding: 8px 12px;
                min-height: 24px;
            }}
            
            QPushButton:hover {{
                background-color: {hover_color};
                border-color: #4A9EFF;
            }}
            
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
        """)
        
        # View buttons styling - removed unsupported properties
        active_style = f"""
            QPushButton {{
                background-color: #4A9EFF;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 12px;
                font-weight: bold;
                min-height: 24px;
            }}
            QPushButton:hover {{
                background-color: #3A8EEF;
            }}
        """
        
        inactive_style = f"""
            QPushButton {{
                background-color: {card_bg};
                color: {text_color};
                border: 2px solid {border_color};
                border-radius: 8px;
                padding: 8px 12px;
                min-height: 24px;
            }}
            QPushButton:hover {{ 
                background-color: {hover_color}; 
                border-color: #4A9EFF;
            }}
        """
        
        # Navigation buttons styling
        nav_button_style = f"""
            QPushButton {{
                background-color: {card_bg};
                color: {text_color};
                border: 2px solid {border_color};
                border-radius: 8px;
                font-size: 18px;
                font-weight: bold;
                min-width: 40px;
                max-width: 40px;
                min-height: 40px;
                max-height: 40px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
                border-color: #4A9EFF;
            }}
        """
        
        # Apply styles to specific buttons
        self.week_btn.setStyleSheet(active_style if self.view_mode == "week" else inactive_style)
        self.four_week_btn.setStyleSheet(active_style if self.view_mode == "4week" else inactive_style)
        self.month_btn.setStyleSheet(active_style if self.view_mode == "month" else inactive_style)
        
        # Apply navigation button styling
        self.prev_btn.setStyleSheet(nav_button_style)
        self.next_btn.setStyleSheet(nav_button_style)
        
        # Apply standard button styling to Today and Add Event buttons
        self.today_btn.setStyleSheet(inactive_style)
        self.add_event_btn.setStyleSheet(inactive_style)
        
        # Update day columns
        for day_column in self.findChildren(DayColumn):
            day_column.apply_theme(theme_data)


# For compatibility
EnhancedFamilyCalendar = ModernFamilyCalendar

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ModernFamilyCalendar()
    window.show()
    sys.exit(app.exec())
