"""Tasks Widget - Enhanced version with edit profile functionality and points system."""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                            QLabel, QFrame, QScrollArea, QPushButton, QMenu, 
                            QDialog, QLineEdit, QDialogButtonBox,
                            QComboBox, QApplication, QMessageBox, QTabWidget,
                            QListWidget, QListWidgetItem, QTextEdit, QSpinBox)
from PyQt6.QtGui import QFont, QDrag, QPainter, QPixmap, QAction, QColor, QPalette
from PyQt6.QtCore import Qt, pyqtSignal, QMimeData, QTimer, QPoint, QObject, QSettings
import weakref
import sys


class EditProfileDialog(QDialog):
    """Dialog for editing profile details including tasks management."""
    
    def __init__(self, member_data, parent=None, is_light_mode=False):
        super().__init__(parent)
        self.member_data = member_data.copy()  # Work with a copy
        self.is_light_mode = is_light_mode
        self.setWindowTitle(f"Edit {member_data['name']}'s Profile")
        self.setModal(True)
        self.setFixedSize(600, 700)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Apply theme styling
        if self.is_light_mode:
            self.setStyleSheet("""
                QDialog {
                    background-color: #FAFBFC;
                    color: #2C3E50;
                }
                QLabel {
                    color: #2C3E50;
                    font-weight: 500;
                }
                QLineEdit, QComboBox, QSpinBox {
                    background-color: white;
                    border: 2px solid #E1E8ED;
                    border-radius: 8px;
                    padding: 8px 12px;
                    color: #2C3E50;
                }
                QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                    border-color: #3498DB;
                }
                QListWidget {
                    background-color: white;
                    border: 2px solid #E1E8ED;
                    border-radius: 8px;
                    padding: 8px;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background-color: #2A2D3E;
                    color: #E8E8F0;
                }
                QLineEdit, QComboBox, QSpinBox, QListWidget {
                    background-color: #3A3F5A;
                    border: 2px solid #4A4A4A;
                    color: #E8E8F0;
                }
            """)
        
        # Basic info section
        info_layout = QHBoxLayout()
        
        # Name input
        name_layout = QVBoxLayout()
        name_layout.addWidget(QLabel("Name:"))
        self.name_input = QLineEdit(self.member_data['name'])
        self.name_input.setFont(QFont("Segoe UI", 12))
        name_layout.addWidget(self.name_input)
        info_layout.addLayout(name_layout)
        
        # Color selection
        color_layout = QVBoxLayout()
        color_layout.addWidget(QLabel("Color:"))
        self.color_combo = QComboBox()
        self.color_combo.setFont(QFont("Segoe UI", 12))
        colors = [
            ('#4A90E2', 'Ocean Blue'),
            ('#50C878', 'Emerald Green'), 
            ('#9B59B6', 'Purple'),
            ('#E67E22', 'Orange'),
            ('#F39C12', 'Golden'),
            ('#E74C3C', 'Coral'),
            ('#8E44AD', 'Lavender'),
            ('#3498DB', 'Sky Blue')
        ]
        current_color = self.member_data.get('color', '#4A90E2')
        for i, (color_code, color_name) in enumerate(colors):
            self.color_combo.addItem(color_name, color_code)
            if color_code == current_color:
                self.color_combo.setCurrentIndex(i)
        color_layout.addWidget(self.color_combo)
        info_layout.addLayout(color_layout)
        
        # Points per task
        points_layout = QVBoxLayout()
        points_layout.addWidget(QLabel("Points per Task:"))
        self.points_spinbox = QSpinBox()
        self.points_spinbox.setRange(1, 50)
        self.points_spinbox.setValue(self.member_data.get('points_per_task', 5))
        self.points_spinbox.setFont(QFont("Segoe UI", 12))
        points_layout.addWidget(self.points_spinbox)
        info_layout.addLayout(points_layout)
        
        layout.addLayout(info_layout)
        
        # Tasks management section
        tasks_label = QLabel("Tasks Management")
        tasks_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(tasks_label)
        
        # Tab-based task editing
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont("Segoe UI", 11))
        
        self.task_lists = {}
        for tab_name in ['Morning', 'Afternoon', 'Evening', 'Chores']:
            # Create list widget for each tab
            task_list = QListWidget()
            task_list.setFont(QFont("Segoe UI", 11))
            task_list.setDragDropMode(QListWidget.DragDropMode.InternalMove)
            
            # Add existing tasks
            tasks = self.member_data.get('tasks', {}).get(tab_name, [])
            for task in tasks:
                item = QListWidgetItem(f"{task['icon']} {task['name']}")
                item.setData(Qt.ItemDataRole.UserRole, task)
                task_list.addItem(item)
            
            # Create tab content with list and buttons
            tab_widget = QWidget()
            tab_layout = QVBoxLayout(tab_widget)
            
            # Add/remove buttons
            button_layout = QHBoxLayout()
            add_btn = QPushButton("Add Task")
            add_btn.clicked.connect(lambda checked, tl=task_list, tn=tab_name: self.add_task(tl, tn))
            remove_btn = QPushButton("Remove Task")
            remove_btn.clicked.connect(lambda checked, tl=task_list: self.remove_task(tl))
            
            button_layout.addWidget(add_btn)
            button_layout.addWidget(remove_btn)
            button_layout.addStretch()
            
            tab_layout.addLayout(button_layout)
            tab_layout.addWidget(task_list)
            
            self.task_lists[tab_name] = task_list
            self.tab_widget.addTab(tab_widget, tab_name)
        
        layout.addWidget(self.tab_widget)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def add_task(self, task_list, tab_name):
        dialog = AddTaskDialog(self, self.is_light_mode)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            task_data = dialog.get_task_data()
            item = QListWidgetItem(f"{task_data['icon']} {task_data['name']}")
            item.setData(Qt.ItemDataRole.UserRole, task_data)
            task_list.addItem(item)
    
    def remove_task(self, task_list):
        current_item = task_list.currentItem()
        if current_item:
            reply = QMessageBox.question(
                self, "Remove Task", 
                "Are you sure you want to remove this task?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                task_list.takeItem(task_list.row(current_item))
    
    def get_updated_data(self):
        # Get basic info
        self.member_data['name'] = self.name_input.text()
        self.member_data['color'] = self.color_combo.currentData()
        self.member_data['points_per_task'] = self.points_spinbox.value()
        
        # Get tasks from each tab
        for tab_name, task_list in self.task_lists.items():
            tasks = []
            for i in range(task_list.count()):
                item = task_list.item(i)
                task_data = item.data(Qt.ItemDataRole.UserRole)
                if task_data:
                    tasks.append(task_data)
            self.member_data['tasks'][tab_name] = tasks
        
        return self.member_data


class AddTaskDialog(QDialog):
    """Dialog for adding new tasks."""
    
    def __init__(self, parent=None, is_light_mode=False):
        super().__init__(parent)
        self.is_light_mode = is_light_mode
        self.setWindowTitle("Add New Task")
        self.setModal(True)
        self.setFixedSize(350, 200)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Apply theme
        if self.is_light_mode:
            self.setStyleSheet("""
                QDialog {
                    background-color: #FAFBFC;
                    color: #2C3E50;
                }
                QLineEdit {
                    background-color: white;
                    border: 2px solid #E1E8ED;
                    border-radius: 8px;
                    padding: 8px 12px;
                    color: #2C3E50;
                }
                QLineEdit:focus {
                    border-color: #3498DB;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background-color: #2A2D3E;
                    color: #E8E8F0;
                }
                QLineEdit {
                    background-color: #3A3F5A;
                    border: 2px solid #4A4A4A;
                    color: #E8E8F0;
                }
            """)
        
        # Task name input
        layout.addWidget(QLabel("Task Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter task name...")
        self.name_input.setFont(QFont("Segoe UI", 12))
        layout.addWidget(self.name_input)
        
        # Icon input
        layout.addWidget(QLabel("Icon (emoji):"))
        self.icon_input = QLineEdit()
        self.icon_input.setPlaceholderText("Enter emoji...")
        self.icon_input.setFont(QFont("Segoe UI", 12))
        layout.addWidget(self.icon_input)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_task_data(self):
        return {
            'name': self.name_input.text(),
            'icon': self.icon_input.text() or '📝',
            'completed': False
        }


class AddProfileDialog(QDialog):
    """Simple dialog for adding new profiles with pastel colors."""
    
    def __init__(self, parent=None, is_light_mode=False):
        super().__init__(parent)
        self.is_light_mode = is_light_mode
        self.setWindowTitle("Add New Profile")
        self.setModal(True)
        self.setFixedSize(320, 280)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Apply theme styling to dialog
        if self.is_light_mode:
            self.setStyleSheet("""
                QDialog {
                    background-color: #FAFBFC;
                    color: #2C3E50;
                }
                QLabel {
                    color: #2C3E50;
                    font-weight: 500;
                }
                QLineEdit, QComboBox, QSpinBox {
                    background-color: white;
                    border: 2px solid #E1E8ED;
                    border-radius: 8px;
                    padding: 8px 12px;
                    color: #2C3E50;
                }
                QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
                    border-color: #3498DB;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background-color: #2A2D3E;
                    color: #E8E8F0;
                }
                QLineEdit, QComboBox, QSpinBox {
                    background-color: #3A3F5A;
                    border: 2px solid #4A4A4A;
                    color: #E8E8F0;
                }
            """)
        
        # Name input
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter name...")
        self.name_input.setFont(QFont("Segoe UI", 12))
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_input)
        
        # Color selection
        self.color_combo = QComboBox()
        self.color_combo.setFont(QFont("Segoe UI", 12))
        colors = [
            ('#4A90E2', 'Ocean Blue'),
            ('#50C878', 'Emerald Green'), 
            ('#9B59B6', 'Purple'),
            ('#E67E22', 'Orange'),
            ('#F39C12', 'Golden'),
            ('#E74C3C', 'Coral'),
            ('#8E44AD', 'Lavender'),
            ('#3498DB', 'Sky Blue')
        ]
        for color_code, color_name in colors:
            self.color_combo.addItem(color_name, color_code)
        layout.addWidget(QLabel("Color:"))
        layout.addWidget(self.color_combo)
        
        # Points per task
        layout.addWidget(QLabel("Points per Task:"))
        self.points_spinbox = QSpinBox()
        self.points_spinbox.setRange(1, 50)
        self.points_spinbox.setValue(5)
        self.points_spinbox.setFont(QFont("Segoe UI", 12))
        layout.addWidget(self.points_spinbox)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_data(self):
        return {
            'name': self.name_input.text(),
            'color': self.color_combo.currentData(),
            'stars': 0,
            'coins': 0,
            'points_per_task': self.points_spinbox.value(),
            'tasks': {
                'Morning': [],
                'Afternoon': [],
                'Evening': [],
                'Chores': []
            }
        }


class TaskItem(QFrame):
    """Individual draggable task item with Qt-compatible styling."""
    
    task_completed = pyqtSignal(str, str, bool, int)  # member, task, completed, points
    
    def __init__(self, member_name, task_name, task_icon, completed=False):
        super().__init__()
        self.member_name = member_name
        self.task_name = task_name
        self.task_icon = task_icon
        self.completed = completed
        self.drag_start_pos = QPoint()
        self.base_style = ""
        self._is_being_destroyed = False
        self._is_light_mode = False
        
        self.setup_ui()
        
    def setup_ui(self):
        self.setFixedHeight(56)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Icon container
        icon_container = QWidget()
        icon_container.setFixedSize(32, 32)
        icon_layout = QHBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.icon_label = QLabel(self.task_icon)
        self.icon_label.setFont(QFont("Segoe UI Emoji", 20))
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(self.icon_label)
        
        layout.addWidget(icon_container)
        
        # Task name
        name_container = QWidget()
        name_layout = QHBoxLayout(name_container)
        name_layout.setContentsMargins(0, 0, 0, 0)
        
        self.name_label = QLabel(self.task_name)
        self.name_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Medium))
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self.name_label.setWordWrap(False)
        self.name_label.setMinimumWidth(120)
        
        name_layout.addWidget(self.name_label)
        layout.addWidget(name_container, 1)
        
        # Status indicator
        status_container = QWidget()
        status_container.setFixedSize(24, 24)
        status_layout = QHBoxLayout(status_container)
        status_layout.setContentsMargins(0, 0, 0, 0)
        status_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.status_label = QLabel()
        self.status_label.setFont(QFont("Segoe UI", 14))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_layout.addWidget(self.status_label)
        
        layout.addWidget(status_container)
        
        # Drag handle
        drag_container = QWidget()
        drag_container.setFixedSize(20, 32)
        drag_layout = QHBoxLayout(drag_container)
        drag_layout.setContentsMargins(0, 0, 0, 0)
        drag_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.drag_handle = QLabel("⋮⋮")
        self.drag_handle.setFont(QFont("Segoe UI", 11))
        self.drag_handle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drag_layout.addWidget(self.drag_handle)
        
        layout.addWidget(drag_container)
        
        self.update_completion_style()
        
    def closeEvent(self, event):
        self._is_being_destroyed = True
        super().closeEvent(event)
        
    def deleteLater(self):
        self._is_being_destroyed = True
        super().deleteLater()
        
    def update_completion_style(self):
        if self._is_being_destroyed:
            return
            
        if self.completed:
            if self._is_light_mode:
                self.name_label.setStyleSheet("""
                    text-decoration: line-through; 
                    color: rgba(108, 117, 125, 0.7);
                    font-weight: 400;
                """)
                self.icon_label.setStyleSheet("opacity: 0.5;")
                self.drag_handle.setStyleSheet("color: rgba(108, 117, 125, 0.4);")
            else:
                self.name_label.setStyleSheet("""
                    text-decoration: line-through; 
                    color: rgba(255, 255, 255, 0.6);
                    font-weight: 400;
                """)
                self.icon_label.setStyleSheet("opacity: 0.6;")
                self.drag_handle.setStyleSheet("color: rgba(255, 255, 255, 0.3);")
            
            self.status_label.setText("✓")
            self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        else:
            if self._is_light_mode:
                self.name_label.setStyleSheet("""
                    text-decoration: none; 
                    color: #2C3E50;
                    font-weight: 500;
                """)
                self.status_label.setStyleSheet("color: rgba(108, 117, 125, 0.6);")
                self.drag_handle.setStyleSheet("color: rgba(108, 117, 125, 0.6);")
            else:
                self.name_label.setStyleSheet("""
                    text-decoration: none; 
                    color: rgba(255, 255, 255, 0.9);
                    font-weight: 500;
                """)
                self.status_label.setStyleSheet("color: rgba(255, 255, 255, 0.5);")
                self.drag_handle.setStyleSheet("color: rgba(255, 255, 255, 0.5);")
            
            self.status_label.setText("◯")
            self.icon_label.setStyleSheet("opacity: 1.0;")
    
    def set_base_style(self, style, is_light_mode=False):
        if self._is_being_destroyed:
            return
            
        self._is_light_mode = is_light_mode
        self.base_style = style
        self.setStyleSheet(style)
        self.update_completion_style()
            
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_pos = event.pos()
        super().mousePressEvent(event)
        
    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.MouseButton.LeftButton):
            return
            
        if (event.pos() - self.drag_start_pos).manhattanLength() < QApplication.startDragDistance():
            return
            
        self.start_drag()
        
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if (event.pos() - self.drag_start_pos).manhattanLength() < 10:
                self.completed = not self.completed
                self.update_completion_style()
                # Emit with points value (will be set by parent)
                self.task_completed.emit(self.member_name, self.task_name, self.completed, 0)
        super().mouseReleaseEvent(event)
        
    def start_drag(self):
        if self._is_being_destroyed:
            return
            
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(f"{self.member_name}|{self.task_name}|{self.task_icon}")
        drag.setMimeData(mime_data)
        
        # Create drag pixmap without unsupported effects
        pixmap = QPixmap(self.size())
        pixmap.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # Simple opacity effect
        painter.setOpacity(0.85)
        self.render(painter)
        painter.end()
        
        drag.setPixmap(pixmap)
        drag.setHotSpot(QPoint(self.width() // 2, self.height() // 2))
        
        # Apply dragging state style
        self.setStyleSheet(self.base_style + """
            TaskItem {
                opacity: 0.5;
            }
        """)
        
        result = drag.exec(Qt.DropAction.MoveAction)
        
        if not self._is_being_destroyed:
            self.setStyleSheet(self.base_style)
            self.update_completion_style()


class SafeTimer(QObject):
    """Safe timer that checks object validity before executing callbacks."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._execute_callback)
        self._callback = None
        self._target_ref = None
        
    def start_safe(self, msec, target_obj, callback):
        self._target_ref = weakref.ref(target_obj)
        self._callback = callback
        self.timer.start(msec)
        
    def _execute_callback(self):
        if self._target_ref is not None:
            target = self._target_ref()
            if target is not None and self._callback is not None:
                try:
                    self._callback()
                except RuntimeError:
                    pass


class MemberCard(QFrame):
    """Family member card with Qt-compatible styling and edit functionality."""
    
    task_completed = pyqtSignal(str, str, bool, int)  # member, task, completed, points
    task_dropped = pyqtSignal(str, str, str, str)
    delete_requested = pyqtSignal(str)
    profile_updated = pyqtSignal(str, dict)  # member_name, updated_data
    
    def __init__(self, member_data):
        super().__init__()
        self.member_data = member_data
        self.task_items = {}
        self.base_style = ""
        self._is_being_destroyed = False
        self._is_light_mode = False
        self.safe_timer = SafeTimer(self)
        
        self.setup_ui()
        
    def closeEvent(self, event):
        self._is_being_destroyed = True
        super().closeEvent(event)
        
    def deleteLater(self):
        self._is_being_destroyed = True
        super().deleteLater()
        
    def setup_ui(self):
        self.setFrameStyle(QFrame.Shape.Box)
        self.setMinimumWidth(360)
        self.setMaximumWidth(420)
        self.setMinimumHeight(520)
        self.setAcceptDrops(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)
        
        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        # Name and edit button
        name_edit_layout = QVBoxLayout()
        name_edit_layout.setSpacing(8)
        
        self.name_label = QLabel(self.member_data['name'])
        self.name_label.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        name_edit_layout.addWidget(self.name_label)
        
        # Edit button
        self.edit_btn = QPushButton("✏️ Edit Profile")
        self.edit_btn.setFont(QFont("Segoe UI", 10))
        self.edit_btn.setFixedHeight(30)
        self.edit_btn.clicked.connect(self.edit_profile)
        name_edit_layout.addWidget(self.edit_btn)
        
        header_layout.addLayout(name_edit_layout)
        header_layout.addStretch()
        
        # Stats
        stats_widget = QWidget()
        stats_layout = QVBoxLayout(stats_widget)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(4)
        
        self.star_label = QLabel(f"⭐ {self.member_data.get('stars', 0)}")
        self.star_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.star_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        stats_layout.addWidget(self.star_label)
        
        self.coin_label = QLabel(f"🪙 {self.member_data.get('coins', 0)}")
        self.coin_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.coin_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        stats_layout.addWidget(self.coin_label)
        
        header_layout.addWidget(stats_widget)
        layout.addLayout(header_layout)
        
        self.create_tab_navigation(layout)
        
    def edit_profile(self):
        current_theme = self.get_current_theme()
        is_light = not current_theme.get('is_dark', True) if current_theme else False
        
        dialog = EditProfileDialog(self.member_data, self, is_light)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_updated_data()
            if updated_data['name'].strip():
                old_name = self.member_data['name']
                self.member_data = updated_data
                self.profile_updated.emit(old_name, updated_data)
                self.refresh_ui()
            else:
                QMessageBox.warning(self, "Warning", "Please enter a name!")
    
    def refresh_ui(self):
        """Refresh the UI with updated member data."""
        self.name_label.setText(self.member_data['name'])
        self.star_label.setText(f"⭐ {self.member_data.get('stars', 0)}")
        self.coin_label.setText(f"🪙 {self.member_data.get('coins', 0)}")
        
        # Recreate tabs with new tasks
        self.create_tab_navigation_content()
    
    def get_current_theme(self):
        """Get current theme - placeholder for theme detection."""
        if self._is_light_mode:
            return {
                'bg_color': '#F5F6FA',
                'card_bg': '#FFFFFF', 
                'text_color': '#2C3E50',
                'accent_color': '#3498DB',
                'is_dark': False
            }
        else:
            return {
                'bg_color': '#1A1D29',
                'card_bg': '#2A2D3E',
                'text_color': '#E8E8F0', 
                'accent_color': '#4A90E2',
                'is_dark': True
            }
        
    def create_tab_navigation_content(self):
        """Recreate tab content with current task data."""
        # Clear existing task items
        for tab_name in self.task_items:
            for task_item in self.task_items[tab_name]:
                if not task_item._is_being_destroyed:
                    task_item.deleteLater()
        self.task_items.clear()
        
        # Recreate task items for each tab
        for tab_name in self.tabs.keys():
            self.task_items[tab_name] = []
            tasks = self.member_data.get('tasks', {}).get(tab_name, [])
            
            # Get the tab's content widget and layout
            tab_scroll = self.tabs[tab_name]
            tab_content = tab_scroll.widget()
            tab_layout = tab_content.layout()
            
            # Clear existing widgets (except stretch)
            while tab_layout.count() > 1:
                item = tab_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # Add new task items
            for task in tasks:
                task_item = TaskItem(
                    self.member_data['name'],
                    task['name'],
                    task['icon'],
                    task.get('completed', False)
                )
                task_item.task_completed.connect(self.handle_task_completion)
                self.task_items[tab_name].append(task_item)
                tab_layout.insertWidget(tab_layout.count() - 1, task_item)  # Insert before stretch
    
    def handle_task_completion(self, member_name, task_name, completed, points_placeholder):
        """Handle task completion with points calculation."""
        points_per_task = self.member_data.get('points_per_task', 5)
        points_earned = points_per_task if completed else -points_per_task
        
        # Update stars (points) in member data
        current_stars = self.member_data.get('stars', 0)
        new_stars = max(0, current_stars + points_earned)  # Don't go below 0
        self.member_data['stars'] = new_stars
        
        # Update UI
        self.star_label.setText(f"⭐ {new_stars}")
        
        # Emit the signal with actual points
        self.task_completed.emit(member_name, task_name, completed, points_earned)
        
    def create_tab_navigation(self, layout):
        self.tab_data = {
            'Morning': {
                'icon': '☀️',  # Sun icon for morning
                'name': 'Morning', 
                'fallback': 'M',
                'alt_icons': ['🌞', '🌅', '🌄']  # Alternative options
            },
            'Afternoon': {
                'icon': '🌤️',  # Sun with clouds for afternoon  
                'name': 'Afternoon', 
                'fallback': 'A',
                'alt_icons': ['☁️', '☀️', '🌞']  # Alternative options
            }, 
            'Evening': {
                'icon': '🌙',  # Moon icon for evening
                'name': 'Evening', 
                'fallback': 'E',
                'alt_icons': ['⭐', '🌛', '🌆']  # Alternative options
            },
            'Chores': {
                'icon': '🧹',  # Wooden broom for chores
                'name': 'Chores', 
                'fallback': 'C',
                'alt_icons': ['🏠', '🧽', '🧼']  # Alternative cleaning icons
            }
        }
        
        # Tab navigation container
        nav_container = QWidget()
        nav_container.setFixedHeight(90)
        nav_layout = QHBoxLayout(nav_container)
        nav_layout.setContentsMargins(20, 15, 20, 15)
        nav_layout.setSpacing(20)
        
        self.tab_buttons = {}
        self.current_tab = 'Morning'
        
        for tab_name, tab_info in self.tab_data.items():
            button = QPushButton()
            button.setFixedSize(60, 60)
            button.clicked.connect(lambda checked, name=tab_name: self.switch_tab(name))
            button.setToolTip(tab_info['name'])
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            
            # Create icon label with manual positioning adjustments per icon
            icon_label = QLabel(tab_info['icon'], button)
            icon_label.setFont(QFont("Segoe UI Emoji", 24))
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Manual positioning adjustments for different emojis
            if tab_name == 'Morning':  # ☀️
                icon_label.setGeometry(3, 2, 60, 60)  # Move up more
            elif tab_name == 'Afternoon':  # 🌤️
                icon_label.setGeometry(3, 7, 60, 60)  # Move left and up more
            elif tab_name == 'Evening':  # 🌙
                icon_label.setGeometry(1, -1, 60, 60)
            elif tab_name == 'Chores':  # 🧹
                icon_label.setGeometry(0, -1, 60, 60)
            else:
                icon_label.setGeometry(0, 0, 60, 60)
                
            icon_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            
            # Store reference to icon label for styling updates
            button.icon_label = icon_label
            
            self.tab_buttons[tab_name] = button
            nav_layout.addWidget(button)
        
        nav_layout.addStretch()
        layout.addWidget(nav_container)
        
        # Content area
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)
        
        # Create scroll areas for each tab
        self.tabs = {}
        for tab_name in self.tab_data.keys():
            tab_scroll = QScrollArea()
            tab_scroll.setWidgetResizable(True)
            tab_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            tab_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            tab_scroll.setFrameStyle(QFrame.Shape.NoFrame)
            
            tab_content = QWidget()
            tab_layout = QVBoxLayout(tab_content)
            tab_layout.setContentsMargins(12, 12, 12, 12)
            tab_layout.setSpacing(6)
            
            # Add tasks
            self.task_items[tab_name] = []
            tasks = self.member_data.get('tasks', {}).get(tab_name, [])
            
            for task in tasks:
                task_item = TaskItem(
                    self.member_data['name'],
                    task['name'],
                    task['icon'],
                    task.get('completed', False)
                )
                task_item.task_completed.connect(self.handle_task_completion)
                self.task_items[tab_name].append(task_item)
                tab_layout.addWidget(task_item)
            
            tab_layout.addStretch()
            tab_scroll.setWidget(tab_content)
            self.tabs[tab_name] = tab_scroll
            
            self.content_layout.addWidget(tab_scroll)
            tab_scroll.hide()
        
        # Show the default tab
        if self.current_tab in self.tabs:
            self.tabs[self.current_tab].show()
            
        layout.addWidget(self.content_widget, 1)
        
    def switch_tab(self, tab_name):
        if self._is_being_destroyed:
            return
            
        # Hide current tab
        if self.current_tab in self.tabs:
            self.tabs[self.current_tab].hide()
        
        # Show new tab
        if tab_name in self.tabs:
            self.tabs[tab_name].show()
            self.current_tab = tab_name
            
        self.update_tab_button_styles()
        
    def update_tab_button_styles(self):
        if not hasattr(self, 'tab_buttons') or self._is_being_destroyed:
            return
        
        color = self.member_data.get('color', '#4A90E2')
        
        def hex_to_rgba(hex_color, alpha=0.1):
            hex_color = hex_color.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {alpha})"
        
        # Get theme-appropriate text color
        if self._is_light_mode:
            text_color = '#2C3E50'
            inactive_border = '#E1E8ED'
            inactive_bg = 'transparent'
        else:
            text_color = '#FFFFFF'
            inactive_border = '#4A4A4A'
            inactive_bg = 'transparent'
        
        for tab_name, button in self.tab_buttons.items():
            base_button_style = f"""
                QPushButton {{
                    border-radius: 30px;
                    margin: 0px;
                    min-width: 60px;
                    max-width: 60px;
                    min-height: 60px;
                    max-height: 60px;
                    padding: 0px;
                    background-color: transparent;
                }}
            """
            
            if tab_name == self.current_tab:
                # Active tab - colored border with light background
                button.setStyleSheet(base_button_style + f"""
                    QPushButton {{
                        border: 3px solid {color};
                        background-color: {hex_to_rgba(color, 0.1)};
                    }}
                    QPushButton:hover {{
                        background-color: {hex_to_rgba(color, 0.2)};
                        border: 3px solid {color};
                    }}
                    QPushButton:pressed {{
                        background-color: {hex_to_rgba(color, 0.3)};
                        border: 3px solid {color};
                    }}
                """)
                # Set icon color
                if hasattr(button, 'icon_label'):
                    button.icon_label.setStyleSheet(f"color: {color};")
            else:
                # Inactive tabs - subtle border
                button.setStyleSheet(base_button_style + f"""
                    QPushButton {{
                        border: 2px solid {inactive_border};
                        background-color: {inactive_bg};
                        opacity: 0.7;
                    }}
                    QPushButton:hover {{
                        border: 2px solid {color};
                        background-color: {hex_to_rgba(color, 0.05)};
                        opacity: 1.0;
                    }}
                    QPushButton:pressed {{
                        border: 3px solid {color};
                        background-color: {hex_to_rgba(color, 0.15)};
                        opacity: 1.0;
                    }}
                """)
                # Set icon color
                if hasattr(button, 'icon_label'):
                    button.icon_label.setStyleSheet(f"color: {text_color};")
    
    def set_theme_styles(self, base_style, is_light_mode=False):
        if self._is_being_destroyed:
            return
            
        self._is_light_mode = is_light_mode
        self.base_style = base_style
        self.setStyleSheet(base_style)
        
    def dragEnterEvent(self, event):
        if self._is_being_destroyed:
            event.ignore()
            return
            
        if event.mimeData().hasText():
            event.acceptProposedAction()
            color = self.member_data.get('color', '#4A90E2')
            self.setStyleSheet(self.base_style + f"""
                MemberCard {{
                    border: 3px solid {color};
                }}
            """)
            
    def dragMoveEvent(self, event):
        if self._is_being_destroyed:
            event.ignore()
            return
            
        if event.mimeData().hasText():
            event.acceptProposedAction()
            
    def dragLeaveEvent(self, event):
        if not self._is_being_destroyed:
            self.setStyleSheet(self.base_style)
        
    def dropEvent(self, event):
        if self._is_being_destroyed:
            event.ignore()
            return
            
        if event.mimeData().hasText():
            data = event.mimeData().text().split('|')
            if len(data) == 3:
                from_member, task_name, task_icon = data
                color = self.member_data.get('color', '#4A90E2')
                self.setStyleSheet(self.base_style + f"""
                    MemberCard {{
                        border: 3px solid {color};
                    }}
                """)
                self.task_dropped.emit(from_member, self.member_data['name'], task_name, task_icon)
                
                self.safe_timer.start_safe(150, self, lambda: self.setStyleSheet(self.base_style))
            event.acceptProposedAction()
        else:
            if not self._is_being_destroyed:
                self.setStyleSheet(self.base_style)


class TasksWidget(QWidget):
    """Enhanced tasks widget with Qt-compatible styling, editing, and points system."""
    
    task_completed = pyqtSignal(str, str, bool, int)  # member, task, completed, points
    theme_changed = pyqtSignal(bool)
    
    def __init__(self, parent=None, theme_manager=None):
        super().__init__(parent)
        self.family_data = []
        self.member_cards = []
        
        if theme_manager is None:
            try:
                from .themes import ThemeManager
                self.theme_manager = ThemeManager(is_dark_mode=True)
            except ImportError:
                self.theme_manager = None
                self.is_light_mode = self._detect_system_theme()
                self.current_theme = self._get_theme()
        else:
            self.theme_manager = theme_manager
            
        self.setup_ui()
        self.load_sample_data()
        
        if hasattr(QApplication.instance(), 'paletteChanged'):
            QApplication.instance().paletteChanged.connect(self._on_system_theme_changed)
        
    def _detect_system_theme(self):
        try:
            app = QApplication.instance()
            if app:
                palette = app.palette()
                window_color = palette.color(QPalette.ColorRole.Window)
                return window_color.value() > 127
        except:
            pass
        return False
    
    def _on_system_theme_changed(self, palette):
        if self.theme_manager:
            return
        new_light_mode = self._detect_system_theme()
        if new_light_mode != self.is_light_mode:
            self.set_light_mode(new_light_mode)
            self.theme_changed.emit(new_light_mode)
    
    def get_current_theme(self):
        if self.theme_manager:
            theme = self.theme_manager.get_current_theme()
            return {
                'bg_color': theme.bg_color,
                'card_bg': theme.card_bg,
                'text_color': theme.text_color,
                'accent_color': '#4A9EFF',
                'secondary_text': theme.text_secondary,
                'border_color': theme.border_color,
                'hover_color': theme.hover_color,
                'is_dark': theme.is_dark
            }
        else:
            return self._get_theme()
        
    def _get_theme(self):
        if hasattr(self, 'is_light_mode') and self.is_light_mode:
            return {
                'bg_color': '#F5F6FA',
                'card_bg': '#FFFFFF',
                'text_color': '#2C3E50',
                'accent_color': '#3498DB',
                'secondary_text': '#6C757D',
                'border_color': '#E9ECEF',
                'hover_color': '#F1F3F4',
                'is_dark': False
            }
        else:
            return {
                'bg_color': '#1A1D29',
                'card_bg': '#2A2D3E',
                'text_color': '#E8E8F0',
                'accent_color': '#4A90E2',
                'secondary_text': '#B8BCC8',
                'border_color': '#3A3F5A',
                'hover_color': '#434861',
                'is_dark': True
            }
            
    def set_light_mode(self, is_light_mode):
        if self.theme_manager:
            self.theme_manager.is_dark_mode = not is_light_mode
        else:
            self.is_light_mode = is_light_mode
        self.apply_current_theme()
    
    def apply_current_theme(self):
        current_theme = self.get_current_theme()
        self.apply_theme(current_theme)
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Family Tasks")
        title.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Add button
        self.add_btn = QPushButton("+ Add Profile")
        self.add_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.add_btn.setFixedHeight(44)
        self.add_btn.clicked.connect(self.add_profile)
        header_layout.addWidget(self.add_btn)
        
        main_layout.addLayout(header_layout)
        
        # Scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self.scroll_widget = QWidget()
        self.grid_layout = QGridLayout(self.scroll_widget)
        self.grid_layout.setSpacing(24)
        
        self.scroll.setWidget(self.scroll_widget)
        main_layout.addWidget(self.scroll)
        
        self.apply_current_theme()
        
    def load_sample_data(self):
        self.family_data = [
            {
                'name': 'Nico',
                'color': '#4A90E2',
                'stars': 120,
                'coins': 45,
                'points_per_task': 5,
                'tasks': {
                    'Morning': [
                        {'name': 'Brush teeth', 'icon': '🪥', 'completed': True},
                        {'name': 'Make bed', 'icon': '🛏️', 'completed': False},
                        {'name': 'Get dressed', 'icon': '👕', 'completed': True}
                    ],
                    'Afternoon': [
                        {'name': 'Homework', 'icon': '📚', 'completed': False},
                        {'name': 'Pack backpack', 'icon': '🎒', 'completed': False}
                    ],
                    'Evening': [
                        {'name': 'Put away toys', 'icon': '🧸', 'completed': False}
                    ],
                    'Chores': [
                        {'name': 'Take out trash', 'icon': '🗑️', 'completed': False},
                        {'name': 'Feed pet', 'icon': '🐕', 'completed': True}
                    ]
                }
            },
            {
                'name': 'Daisy',
                'color': '#50C878',
                'stars': 75,
                'coins': 30,
                'points_per_task': 3,
                'tasks': {
                    'Morning': [
                        {'name': 'Brush teeth', 'icon': '🪥', 'completed': True},
                        {'name': 'Make bed', 'icon': '🛏️', 'completed': False},
                        {'name': 'Eat breakfast', 'icon': '🥣', 'completed': True}
                    ],
                    'Afternoon': [
                        {'name': 'Practice piano', 'icon': '🎹', 'completed': False},
                        {'name': 'Read book', 'icon': '📖', 'completed': True}
                    ],
                    'Evening': [
                        {'name': 'Brush teeth', 'icon': '🪥', 'completed': False}
                    ],
                    'Chores': [
                        {'name': 'Do laundry', 'icon': '👕', 'completed': False},
                        {'name': 'Walk the dog', 'icon': '🐕', 'completed': False}
                    ]
                }
            }
        ]
        self.refresh_cards()
        
    def add_profile(self):
        current_theme = self.get_current_theme()
        is_light = not current_theme.get('is_dark', True)
        dialog = AddProfileDialog(self, is_light)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if data['name'].strip():
                self.family_data.append(data)
                self.refresh_cards()
            else:
                QMessageBox.warning(self, "Warning", "Please enter a name!")
        
    def refresh_cards(self):
        for card in self.member_cards:
            card.deleteLater()
        self.member_cards.clear()
        
        # Clear layout
        while self.grid_layout.count():
            child = self.grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Create new cards
        for i, member_data in enumerate(self.family_data):
            card = MemberCard(member_data)
            card.task_completed.connect(self.handle_task_completed)
            card.task_dropped.connect(self.handle_task_dropped)
            card.delete_requested.connect(self.handle_delete_profile)
            card.profile_updated.connect(self.handle_profile_updated)
            
            self.member_cards.append(card)
            row = i // 2
            col = i % 2
            self.grid_layout.addWidget(card, row, col)
            
        self.apply_theme_to_cards()
        
    def handle_profile_updated(self, old_name, updated_data):
        """Handle profile update from edit dialog."""
        # Find and update the data
        for i, member_data in enumerate(self.family_data):
            if member_data['name'] == old_name:
                self.family_data[i] = updated_data
                break
        
        # Refresh the entire UI to show changes
        self.refresh_cards()
        
    def handle_task_completed(self, member, task, completed, points):
        """Handle task completion and update data."""
        # Update the task completion status in data
        for member_data in self.family_data:
            if member_data['name'] == member:
                for period, tasks in member_data.get('tasks', {}).items():
                    for task_item in tasks:
                        if task_item['name'] == task:
                            task_item['completed'] = completed
                            break
                break
        
        # Emit the signal for external handling
        self.task_completed.emit(member, task, completed, points)
        
    def handle_task_dropped(self, from_member, to_member, task_name, task_icon):
        """Handle task dropped between members."""
        # Find and remove task from source
        task_data = None
        for member_data in self.family_data:
            if member_data['name'] == from_member:
                for period, tasks in member_data['tasks'].items():
                    for i, task in enumerate(tasks):
                        if task['name'] == task_name:
                            task_data = tasks.pop(i)
                            break
                    if task_data:
                        break
                break
        
        # Add to destination (Morning tab by default)
        if task_data:
            for member_data in self.family_data:
                if member_data['name'] == to_member:
                    if 'Morning' not in member_data['tasks']:
                        member_data['tasks']['Morning'] = []
                    member_data['tasks']['Morning'].append(task_data)
                    break
            
            self.refresh_cards()
            
    def handle_delete_profile(self, member_name):
        """Handle profile deletion request."""
        reply = QMessageBox.question(
            self, "Delete Profile", 
            f"Are you sure you want to delete {member_name}'s profile?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.family_data = [d for d in self.family_data if d['name'] != member_name]
            self.refresh_cards()
        
    def apply_theme(self, theme_data):
        """Apply theme to the main widget."""
        self.current_theme = theme_data
        
        bg_color = theme_data.get('bg_color', '#1A1D29')
        text_color = theme_data.get('text_color', '#E8E8F0')
        accent_color = theme_data.get('accent_color', '#4A90E2')
        
        # Convert hex to rgba
        def hex_to_rgba(hex_color, alpha=1.0):
            hex_color = hex_color.lstrip('#')
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return f"rgba({r}, {g}, {b}, {alpha})"
        
        accent_rgba_hover = hex_to_rgba(accent_color, 0.88)
        accent_rgba_pressed = hex_to_rgba(accent_color, 0.75)
        
        # Apply widget-level styling
        self.setStyleSheet(f"""
            TasksWidget {{
                background-color: {bg_color};
                color: {text_color};
            }}
            QLabel {{
                color: {text_color};
                background: transparent;
            }}
            QScrollArea {{
                background-color: {bg_color};
                border: none;
            }}
            QScrollArea > QWidget {{
                background-color: {bg_color};
            }}
            QScrollArea QWidget {{
                background-color: transparent;
            }}
            QPushButton {{
                background-color: {accent_color};
                color: white;
                border: none;
                border-radius: 22px;
                padding: 14px 28px;
                font-weight: bold;
                font-size: 14px;
                min-height: 16px;
            }}
            QPushButton:hover {{
                background-color: {accent_rgba_hover};
            }}
            QPushButton:pressed {{
                background-color: {accent_rgba_pressed};
            }}
        """)
        
        self.apply_theme_to_cards()
        
    def apply_theme_to_cards(self):
        """Apply theme to all member cards."""
        for card in self.member_cards:
            if not card._is_being_destroyed:
                self._apply_card_theme(card)

    def _apply_card_theme(self, card):
        """Apply theme to a specific card."""
        if card._is_being_destroyed:
            return
            
        current_theme = self.get_current_theme()
        color = card.member_data.get('color', current_theme.get('accent_color', '#4A90E2'))
        bg_color = current_theme.get('bg_color', '#1A1D29')
        is_dark = current_theme.get('is_dark', True)
        
        # Color utility functions
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        def hex_to_rgba(hex_color, alpha=0.1):
            rgb = hex_to_rgb(hex_color)
            return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {alpha})"
        
        def get_contrast_color(hex_color):
            rgb = hex_to_rgb(hex_color)
            luminance = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255
            return '#FFFFFF' if luminance < 0.6 else '#2C3E50'
        
        # Create card styling
        card_bg_color = hex_to_rgba(color, 0.15) if is_dark else hex_to_rgba(color, 0.08)
        border_color = hex_to_rgba(color, 0.3)
        card_text_color = get_contrast_color(color) if not is_dark else '#FFFFFF'
        
        # Edit button styling
        edit_btn_color = hex_to_rgba(color, 0.2)
        edit_btn_hover = hex_to_rgba(color, 0.3)
        
        # Modern card styling with Qt-compatible properties
        base_style = f"""
            MemberCard {{
                background-color: {card_bg_color};
                border: 2px solid {border_color};
                border-radius: 24px;
                padding: 0px;
            }}
            MemberCard QLabel {{
                color: {card_text_color};
                background: transparent;
            }}
            MemberCard QScrollArea {{
                background-color: transparent;
                border: none;
                padding: 0px;
                margin: 0px;
            }}
            MemberCard QScrollArea > QWidget {{
                background-color: transparent;
            }}
            MemberCard QPushButton {{
                background-color: {edit_btn_color};
                color: {card_text_color};
                border: 1px solid {border_color};
                border-radius: 15px;
                padding: 6px 12px;
                font-size: 10px;
                font-weight: bold;
            }}
            MemberCard QPushButton:hover {{
                background-color: {edit_btn_hover};
                border: 2px solid {color};
            }}
            MemberCard QPushButton:pressed {{
                background-color: {hex_to_rgba(color, 0.4)};
            }}
        """
        
        # Task item styling
        task_bg = hex_to_rgba('#FFFFFF', 0.1) if is_dark else hex_to_rgba('#000000', 0.04)
        task_border = hex_to_rgba(card_text_color, 0.15)
        task_hover = hex_to_rgba(color, 0.2) if is_dark else hex_to_rgba(color, 0.1)
        
        task_style = f"""
            TaskItem {{
                background-color: {task_bg};
                border: 1px solid {task_border};
                border-radius: 16px;
                margin: 3px 2px;
                min-height: 56px;
                max-height: 56px;
                padding: 0px;
            }}
            TaskItem:hover {{
                background-color: {task_hover};
                border: 2px solid {hex_to_rgba(color, 0.4)};
            }}
            TaskItem:pressed {{
                background-color: {hex_to_rgba(color, 0.15)};
            }}
            TaskItem QLabel {{
                background: transparent;
                color: {card_text_color};
            }}
        """
        
        # Apply styles to the card
        card.set_theme_styles(base_style, not is_dark)
        
        # Apply styling to all task items
        for tab_name, task_items in card.task_items.items():
            for task_item in task_items:
                if not task_item._is_being_destroyed:
                    task_item.set_base_style(task_style, not is_dark)
        
        # Update tab button styles
        card.update_tab_button_styles()


# For standalone testing
if __name__ == "__main__":
    import sys
    
    app = QApplication(sys.argv)
    
    main_window = QWidget()
    main_window.setWindowTitle("Enhanced TasksWidget - With Profile Editing & Points")
    main_window.setGeometry(100, 100, 1400, 900)
    
    layout = QVBoxLayout(main_window)
    layout.setContentsMargins(0, 0, 0, 0)
    
    tasks_widget = TasksWidget()
    layout.addWidget(tasks_widget)
    
    main_window.show()
    sys.exit(app.exec())
