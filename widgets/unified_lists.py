"""Unified list widgets with persistent data, real-time sync, and quick-add grocery popup."""

import json
import os
from typing import Dict, List, Any
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QScrollArea, QLineEdit, QSizePolicy, QMessageBox, QMenu, QDialog, QListWidget
)
from PyQt6.QtGui import QFont, QAction, QIcon, QPainter, QPen, QBrush, QColor
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize, QObject, QEvent

# --- DataManager ---

class DataManager(QObject):
    list_changed = pyqtSignal(str)

    def __init__(self, data_file="list_data.json"):
        super().__init__()
        self.data_file = data_file
        self.data = self.load_data()

    def load_data(self) -> Dict[str, List[Dict[str, Any]]]:
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"Shopping": [], "To-Do": []}

    def save_data(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def get_list_data(self, list_name: str) -> List[Dict[str, Any]]:
        return self.data.get(list_name, [])

    def update_list_data(self, list_name: str, items: List[Dict[str, Any]]):
        self.data[list_name] = items
        self.save_data()
        self.list_changed.emit(list_name)

    def get_next_id(self) -> int:
        max_id = 0
        for items in self.data.values():
            for item in items:
                max_id = max(max_id, item.get("id", 0))
        return max_id + 1

# --- IconLoader ---

class IconLoader:
    def __init__(self, assets_path="famplan/resources/icons"):
        self.assets_path = Path(assets_path)

    def load_icon(self, filename, size=24):
        icon_path = self.assets_path / filename
        if icon_path.exists():
            icon = QIcon(str(icon_path))
            if not icon.isNull():
                return icon
        return QIcon()

    def get_delete_icon(self, size=24):
        for name in ["delete", "trash"]:
            for ext in [".svg", ".png"]:
                icon = self.load_icon(f"{name}{ext}", size)
                if not icon.isNull():
                    return icon
        return QIcon()

    def get_add_icon(self, size=24):
        for name in ["add", "plus"]:
            for ext in [".svg", ".png"]:
                icon = self.load_icon(f"{name}{ext}", size)
                if not icon.isNull():
                    return icon
        return QIcon()

# --- CircularCheckBox ---

class CircularCheckBox(QWidget):
    toggled = pyqtSignal(bool)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.checked = False
        self.setFixedSize(24, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.checked_color = QColor(76, 175, 80)
        self.unchecked_bg = QColor(255, 255, 255)
        self.unchecked_border = QColor(200, 200, 200)
        self.checkmark_color = QColor(255, 255, 255)

    def setChecked(self, checked):
        if self.checked != checked:
            self.checked = checked
            self.update()
            self.toggled.emit(checked)

    def isChecked(self):
        return self.checked

    def toggle(self):
        self.setChecked(not self.checked)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle()
        super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        center_x = rect.width() // 2
        center_y = rect.height() // 2
        radius = min(rect.width(), rect.height()) // 2 - 2
        if self.checked:
            painter.setBrush(QBrush(self.checked_color))
            painter.setPen(QPen(self.checked_color, 2))
            painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)
            painter.setPen(QPen(self.checkmark_color, 2))
            check_size = radius // 2
            painter.drawLine(center_x - check_size//2, center_y,
                             center_x - check_size//4, center_y + check_size//2)
            painter.drawLine(center_x - check_size//4, center_y + check_size//2,
                             center_x + check_size//2, center_y - check_size//2)
        else:
            painter.setBrush(QBrush(self.unchecked_bg))
            painter.setPen(QPen(self.unchecked_border, 2))
            painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)

# --- EditableListItem ---

class EditableListItem(QWidget):
    item_changed = pyqtSignal()
    item_deleted = pyqtSignal(object)
    LONG_PRESS_THRESHOLD_MS = 650

    def __init__(self, item_data: Dict[str, Any], icon_loader: IconLoader):
        super().__init__()
        self.item_data = item_data
        self.is_editing = False
        self.icon_loader = icon_loader

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(44)
        self.long_press_timer = QTimer(self)
        self.long_press_timer.setSingleShot(True)
        self.long_press_timer.timeout.connect(self._on_long_press)
        self._press_pos = None
        self.setup_ui()
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(10)

        self.checkbox = CircularCheckBox()
        self.checkbox.setChecked(self.item_data.get("completed", False))
        self.checkbox.toggled.connect(self.toggle_completed)
        layout.addWidget(self.checkbox)

        self.text_label = QLabel(self.item_data.get("text", ""))
        self.text_label.setFont(QFont("Segoe UI", 14))
        self.text_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(self.text_label, 1)

        self.text_editor = QLineEdit(self.item_data.get("text", ""))
        self.text_editor.setFont(QFont("Segoe UI", 14))
        self.text_editor.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.text_editor.returnPressed.connect(self.finish_editing)
        self.text_editor.editingFinished.connect(self.finish_editing)
        self.text_editor.hide()
        layout.addWidget(self.text_editor, 1)

        self.delete_button = QPushButton()
        self.delete_button.setFixedSize(26, 26)
        self.delete_button.setToolTip("Delete item")
        delete_icon = self.icon_loader.get_delete_icon(14)
        if delete_icon.isNull():
            self.delete_button.setText("🗑️")
            self.delete_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        else:
            self.delete_button.setIcon(delete_icon)
            self.delete_button.setIconSize(QSize(14, 14))
        self.delete_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                border: none;
                border-radius: 13px;
                color: white;
                min-width: 26px; min-height: 26px;
                max-width: 26px; max-height: 26px;
                padding: 0;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
        """)
        self.delete_button.clicked.connect(self.delete_item)
        layout.addWidget(self.delete_button)

        self.update_text_style()

    def event(self, event):
        if event.type() == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self._press_pos = event.pos()
                self.long_press_timer.start(self.LONG_PRESS_THRESHOLD_MS)
        elif event.type() == QEvent.Type.MouseButtonRelease:
            self.long_press_timer.stop()
            if self.is_editing:
                pass
            elif self._press_pos and (event.pos() - self._press_pos).manhattanLength() < 8:
                if not self.is_editing:
                    self.checkbox.toggle()
            self._press_pos = None
        elif event.type() == QEvent.Type.MouseMove:
            if self._press_pos and (event.pos() - self._press_pos).manhattanLength() > 12:
                self.long_press_timer.stop()
        return super().event(event)

    def _on_long_press(self):
        if not self.is_editing:
            self.start_editing()

    def show_context_menu(self, position):
        menu = QMenu(self)
        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self.delete_item)
        menu.addAction(delete_action)
        if not self.is_editing:
            edit_action = QAction("Edit", self)
            edit_action.triggered.connect(self.start_editing)
            menu.addAction(edit_action)
        menu.exec(self.mapToGlobal(position))

    def start_editing(self, event=None):
        if self.is_editing:
            return
        self.is_editing = True
        self.text_label.hide()
        self.text_editor.setText(self.item_data.get("text", ""))
        self.text_editor.show()
        self.text_editor.setFocus()
        self.text_editor.selectAll()

    def finish_editing(self):
        if not self.is_editing:
            return
        new_text = self.text_editor.text().strip()
        if new_text and new_text != self.item_data.get("text", ""):
            self.item_data["text"] = new_text
            self.text_label.setText(new_text)
            self.item_changed.emit()
        self.is_editing = False
        self.text_editor.hide()
        self.text_label.show()

    def delete_item(self):
        reply = QMessageBox.question(
            self,
            "Delete Item",
            f"Are you sure you want to delete '{self.item_data.get('text', 'this item')}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.item_deleted.emit(self)

    def toggle_completed(self, checked):
        self.item_data["completed"] = checked
        self.update_text_style()
        self.item_changed.emit()

    def update_text_style(self):
        if self.item_data.get("completed", False):
            self.text_label.setStyleSheet("text-decoration: line-through; opacity: 0.6;")
        else:
            self.text_label.setStyleSheet("")

# --- AdvancedUnifiedListWidget ---

class AdvancedUnifiedListWidget(QFrame):
    def __init__(self, title, icon, data_manager=None, assets_path="famplan/resources/icons"):
        super().__init__()
        self.title = title
        self.icon = icon

        # Enforce: if data_manager is None, use global singleton. If it's not a DataManager, raise.
        if data_manager is None:
            data_manager = get_global_data_manager()
        if isinstance(data_manager, str):
            raise TypeError("data_manager must be a DataManager instance, not a string.")
        self.data_manager = data_manager
        self.icon_loader = IconLoader(assets_path)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        header = QLabel(f"{icon} {title}")
        header.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header_layout.addWidget(header)
        header_layout.addStretch()

        self.add_top_btn = QPushButton()
        self.add_top_btn.setFixedSize(26, 26)
        self.add_top_btn.setToolTip("Quick add common grocery items")
        add_icon = self.icon_loader.get_add_icon(14)
        if add_icon.isNull():
            self.add_top_btn.setText("+")
            self.add_top_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        else:
            self.add_top_btn.setIcon(add_icon)
            self.add_top_btn.setIconSize(QSize(14, 14))
        self.add_top_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                border: none;
                border-radius: 13px;
                color: white;
                min-width: 26px; min-height: 26px;
                max-width: 26px; max-height: 26px;
                padding: 0;
            }
            QPushButton:hover {
                background-color: #1565c0;
            }
            QPushButton:pressed {
                background-color: #1976d2;
            }
        """)
        self.add_top_btn.clicked.connect(self.show_quick_add_groceries)
        header_layout.addWidget(self.add_top_btn, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(header_layout)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameStyle(QFrame.Shape.NoFrame)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        layout.addWidget(self.scroll)

        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(4)
        self.scroll_layout.addStretch()
        self.scroll.setWidget(self.scroll_content)

        self.new_item_edit = QLineEdit()
        self.new_item_edit.setPlaceholderText(f"Add new {title.lower()} item...")
        self.new_item_edit.setFont(QFont("Segoe UI", 12))
        self.new_item_edit.setFixedHeight(36)
        self.new_item_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border-color: #2196F3;
            }
        """)
        self.new_item_edit.returnPressed.connect(self.add_item)
        layout.addWidget(self.new_item_edit)

        self.items = []
        self.data_manager.list_changed.connect(self.on_list_changed)
        self.load_items()

    def focus_input(self):
        self.new_item_edit.setFocus()

    def load_items(self):
        for data in self.data_manager.get_list_data(self.title):
            self.add_item_widget(data)

    def reload_items(self):
        for item in self.items:
            item.setParent(None)
        self.items = []
        while self.scroll_layout.count() > 1:
            widget = self.scroll_layout.takeAt(0).widget()
            if widget:
                widget.deleteLater()
        self.load_items()

    def on_list_changed(self, list_name):
        if list_name == self.title:
            self.reload_items()

    def add_item(self):
        text = self.new_item_edit.text().strip()
        if not text:
            return
        new_id = self.data_manager.get_next_id()
        item_data = {
            "id": new_id,
            "text": text,
            "completed": False,
            "created_at": datetime.now().isoformat(),
        }
        self.add_item_widget(item_data)
        self.save_items()
        self.new_item_edit.clear()

    def add_item_widget(self, item_data: dict):
        item = EditableListItem(item_data, self.icon_loader)
        item.item_changed.connect(self.save_items)
        item.item_deleted.connect(self.remove_item)
        self.items.append(item)
        self.scroll_layout.insertWidget(self.scroll_layout.count() - 1, item)

    def remove_item(self, item: 'EditableListItem'):
        self.items.remove(item)
        item.setParent(None)
        self.save_items()

    def save_items(self):
        self.data_manager.update_list_data(self.title, [i.item_data for i in self.items])

    def show_quick_add_groceries(self):
        """Show a popup with common grocery items for quick adding - with header-style theming."""
        grocery_items = [
            "Milk", "Eggs", "Bread", "Chicken Breast", "Whole Chicken", 
            "Strawberries", "Raspberries", "Grapes", "Apples", "Bananas",
            "Ham", "Butter", "Cheese", "Yoghurt", "Tomatoes", "Onions",
            "Potatoes", "Carrots", "Peppers", "Cucumber", "Lettuce",
            "Broccoli", "Spinach", "Avocado", "Lemons", "Oranges",
            "Rice", "Pasta", "Porridge Oats", "Plain Flour", "Caster Sugar", 
            "Salt", "Black Pepper", "Olive Oil", "Vegetable Oil", "Mince",
            "Salmon", "Bacon", "Garlic", "Ginger", "Mushrooms", 
            "Sweet Potatoes", "Green Beans", "Courgette", "Aubergine",
            "Spring Onions", "Cheddar Cheese", "Biscuits", "Tea Bags",
            "Coffee", "Tinned Tomatoes", "Kidney Beans", "Chickpeas",
            "Pasta Sauce", "Soy Sauce", "Worcestershire Sauce", "Mayonnaise",
            "Ketchup", "Brown Sauce", "Marmite", "Jam", "Honey", "Cereal"
        ]
        
        # Sort alphabetically for easy browsing
        grocery_items.sort()
        
        # Create frameless dialog like header popup
        dlg = QDialog(self)
        dlg.setWindowTitle("")
        dlg.setModal(True)
        dlg.setFixedSize(450, 600)
        dlg.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        
        # Create main container widget
        container = QWidget(dlg)
        container.setGeometry(0, 0, 450, 600)
        
        # Apply themed styling to dialog and container
        self._apply_grocery_dialog_theme(dlg, container)
        
        # Setup container layout
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header section
        header_label = QLabel("Quick Add - Common Groceries")
        header_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header_label)
        
        instruction_label = QLabel("Select a grocery item to add:")
        instruction_label.setFont(QFont("Segoe UI", 12))
        instruction_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(instruction_label)
        
        # List widget
        lw = QListWidget()
        lw.setAlternatingRowColors(True)
        lw.setFont(QFont("Segoe UI", 11))
        for item in grocery_items:
            lw.addItem(item)
        layout.addWidget(lw)
        
        # Button layout at bottom
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(100, 35)
        cancel_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        
        add_btn = QPushButton("Add Selected Item")
        add_btn.setFixedSize(140, 35)
        add_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        add_btn.setEnabled(False)
        
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(add_btn)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # Apply themed styling to all elements
        self._apply_grocery_element_themes(header_label, instruction_label, lw, add_btn, cancel_btn)
        
        def on_selection_changed():
            add_btn.setEnabled(lw.currentRow() >= 0)
        lw.currentRowChanged.connect(on_selection_changed)
        
        def add_selected():
            row = lw.currentRow()
            if 0 <= row < len(grocery_items):
                item_text = grocery_items[row]
                self.new_item_edit.setText(item_text)
                self.add_item()
                dlg.accept()
        
        def on_double_click():
            if lw.currentRow() >= 0:
                add_selected()
            
        add_btn.clicked.connect(add_selected)
        lw.itemDoubleClicked.connect(on_double_click)
        cancel_btn.clicked.connect(dlg.reject)
        
        # Auto-select first item and enable button
        if lw.count() > 0:
            lw.setCurrentRow(0)
            add_btn.setEnabled(True)
            
        dlg.exec()

    def _apply_grocery_dialog_theme(self, dialog, container):
        """Apply header-style theming to grocery dialog."""
        # Check if we have a theme manager (like header does)
        if hasattr(self, 'theme_manager') and self.theme_manager:
            theme = self.theme_manager.get_current_theme()
            dialog.setStyleSheet(f"""
                QDialog {{
                    background-color: {theme.dialog_bg};
                    border: 2px solid {theme.dialog_border};
                    border-radius: 16px;
                }}
            """)
            container.setStyleSheet("background-color: transparent;")
        else:
            # Apply default dark theme matching header style
            dialog.setStyleSheet("""
                QDialog {
                    background-color: #2A2A2A;
                    border: 2px solid #404040;
                    border-radius: 16px;
                }
            """)
            container.setStyleSheet("background-color: transparent;")

    def _apply_grocery_element_themes(self, header_label, instruction_label, list_widget, add_btn, cancel_btn):
        """Apply themed styling to grocery dialog elements."""
        # Check if we have a theme manager
        if hasattr(self, 'theme_manager') and self.theme_manager:
            theme = self.theme_manager.get_current_theme()
            
            # Label styling
            header_label.setStyleSheet(f"color: {theme.text_color}; background: transparent;")
            instruction_label.setStyleSheet(f"color: {theme.text_secondary}; background: transparent;")
            
            # List widget styling
            list_widget.setStyleSheet(f"""
                QListWidget {{
                    background-color: {theme.bg_color};
                    border: 1px solid {theme.border_color};
                    border-radius: 8px;
                    color: {theme.text_color};
                    selection-background-color: {theme.button_bg};
                    selection-color: {theme.button_text};
                    outline: none;
                    padding: 4px;
                }}
                QListWidget::item {{
                    padding: 8px 12px;
                    border-radius: 4px;
                    margin: 1px;
                }}
                QListWidget::item:hover {{
                    background-color: {theme.hover_color};
                }}
                QListWidget::item:selected {{
                    background-color: {theme.button_bg};
                    color: {theme.button_text};
                }}
            """)
            
            # Button styling - both use neutral style like header
            button_style = f"""
                QPushButton {{
                    background-color: {theme.border_color};
                    color: {theme.text_color};
                    border: none;
                    border-radius: 8px;
                    font-weight: 600;
                }}
                QPushButton:hover:enabled {{
                    background-color: {theme.hover_color};
                }}
                QPushButton:disabled {{
                    background-color: {theme.border_color};
                    color: {theme.text_secondary};
                    opacity: 0.6;
                }}
            """
            
            add_btn.setStyleSheet(button_style)
            cancel_btn.setStyleSheet(button_style)
            
        else:
            # Apply default dark theme
            header_label.setStyleSheet("color: #E0E0E0; background: transparent;")
            instruction_label.setStyleSheet("color: #A0A0A0; background: transparent;")
            
            # List widget default dark styling
            list_widget.setStyleSheet("""
                QListWidget {
                    background-color: #1C1C1C;
                    border: 1px solid #404040;
                    border-radius: 8px;
                    color: #E0E0E0;
                    selection-background-color: #4A9EFF;
                    selection-color: #FFFFFF;
                    outline: none;
                    padding: 4px;
                }
                QListWidget::item {
                    padding: 8px 12px;
                    border-radius: 4px;
                    margin: 1px;
                }
                QListWidget::item:hover {
                    background-color: #333333;
                }
                QListWidget::item:selected {
                    background-color: #4A9EFF;
                    color: #FFFFFF;
                }
            """)
            
            # Button styling - neutral like header
            button_style = """
                QPushButton {
                    background-color: #4A4A4A;
                    color: #E0E0E0;
                    border: none;
                    border-radius: 8px;
                    font-weight: 600;
                }
                QPushButton:hover:enabled {
                    background-color: #5A5A5A;
                }
                QPushButton:disabled {
                    background-color: #4A4A4A;
                    color: #666666;
                    opacity: 0.6;
                }
            """
            
            add_btn.setStyleSheet(button_style)
            cancel_btn.setStyleSheet(button_style)

# --- Singleton/global DataManager ---

_global_data_manager = None
def get_global_data_manager():
    global _global_data_manager
    if _global_data_manager is None:
        _global_data_manager = DataManager("family_planner_data.json")
    return _global_data_manager

# --- API for importers ---

UnifiedListWidget = AdvancedUnifiedListWidget
ListItem = EditableListItem
AdvancedListWidget = AdvancedUnifiedListWidget
EditableItem = EditableListItem

__all__ = [
    'UnifiedListWidget',
    'AdvancedUnifiedListWidget',
    'EditableListItem',
    'ListItem',
    'CircularCheckBox',
    'DataManager',
    'IconLoader',
    'get_global_data_manager',
    'AdvancedListWidget',
    'EditableItem'
]
