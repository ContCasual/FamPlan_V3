"""Tasks Page - Main page component for famplan app with fixed layout.

This file should be placed at: famplan/pages/tasks_page.py
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                           QPushButton, QScrollArea, QFrame)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, pyqtSignal

# Import TasksWidget from widgets directory
try:
    from famplan.widgets.tasks_widget import TasksWidget
    TASKS_WIDGET_AVAILABLE = True
    print("Successfully imported TasksWidget from famplan.widgets")
except ImportError:
    try:
        from ..widgets.tasks_widget import TasksWidget
        TASKS_WIDGET_AVAILABLE = True
        print("Successfully imported TasksWidget from relative widgets path")
    except ImportError as e:
        print(f"Could not import TasksWidget: {e}")
        TasksWidget = None
        TASKS_WIDGET_AVAILABLE = False


class TasksPage(QWidget):
    """Main tasks page that integrates the TasksWidget with responsive layout."""
    
    navigate_requested = pyqtSignal(str)
    data_changed = pyqtSignal()
    
    def __init__(self, parent=None, is_light_mode=False):
        super().__init__(parent)
        self.is_light_mode = is_light_mode
        self.current_theme = self._get_theme()
        self.tasks_widget = None
        self._is_being_destroyed = False
        self.setup_ui()
        
    def _get_theme(self):
        if self.is_light_mode:
            return {
                'bg_color': '#F8F9FA',
                'text_color': '#2C3E50',
                'accent_color': '#3498DB'
            }
        else:
            return {
                'bg_color': '#2A2D3E',
                'text_color': '#E8E8F0', 
                'accent_color': '#A8D8FF'
            }
            
    def setup_ui(self):
        # Main layout with proper margins and spacing
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)  # Add some padding
        main_layout.setSpacing(0)
        
        # Create a scroll area for the main content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        
        # Create the content widget that will go inside the scroll area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        if TASKS_WIDGET_AVAILABLE and TasksWidget:
            try:
                self.tasks_widget = TasksWidget(self, self.is_light_mode)
                if hasattr(self.tasks_widget, 'task_completed'):
                    self.tasks_widget.task_completed.connect(self._on_data_changed)
                
                # Set size policies to prevent horizontal scrolling
                self.tasks_widget.setSizePolicy(
                    self.tasks_widget.sizePolicy().horizontalPolicy(),
                    self.tasks_widget.sizePolicy().verticalPolicy()
                )
                
                content_layout.addWidget(self.tasks_widget)
                print("TasksWidget created successfully")
            except Exception as e:
                print(f"Error creating TasksWidget: {e}")
                self._create_fallback_content(content_layout)
        else:
            self._create_fallback_content(content_layout)
        
        # Set the content widget to the scroll area
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
        
        self.apply_theme(self.current_theme)
        
    def _create_fallback_content(self, parent_layout):
        fallback_widget = QWidget()
        fallback_layout = QVBoxLayout(fallback_widget)
        fallback_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        error_label = QLabel("Tasks Widget Not Available")
        error_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fallback_layout.addWidget(error_label)
        
        parent_layout.addWidget(fallback_widget)
        
    def _on_data_changed(self):
        if not self._is_being_destroyed:
            self.data_changed.emit()
            
    def apply_theme(self, theme_data):
        if self._is_being_destroyed:
            return
            
        self.current_theme = theme_data
        bg_color = theme_data.get('bg_color', '#2A2D3E')
        
        self.setStyleSheet(f"""
            TasksPage {{
                background-color: {bg_color};
            }}
            QScrollArea {{
                background-color: {bg_color};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {bg_color};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                min-height: 20px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: rgba(255, 255, 255, 0.5);
            }}
        """)
        
        if self.tasks_widget and hasattr(self.tasks_widget, 'apply_theme'):
            try:
                self.tasks_widget.apply_theme(theme_data)
            except Exception as e:
                print(f"Error applying theme: {e}")
                
    def resizeEvent(self, event):
        """Handle window resize events to ensure proper layout."""
        super().resizeEvent(event)
        if self.tasks_widget and hasattr(self.tasks_widget, 'update_layout'):
            try:
                self.tasks_widget.update_layout()
            except Exception as e:
                print(f"Error updating layout on resize: {e}")
