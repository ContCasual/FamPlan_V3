"""
Shopping widgets with enhanced functionality merged with original structure.
Combines the best features from both implementations in a single file.
Fixed for kiosk mode compatibility and other issues.
"""

import json
import os
import logging
import tempfile
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame, 
    QPushButton, QTextEdit, QCheckBox, QScrollArea, QGroupBox,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QMenu,
    QSizePolicy
)
from PyQt6.QtGui import QFont, QPalette, QAction, QPainter, QPen, QBrush, QColor, QIcon
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize

logger = logging.getLogger(__name__)

# Import unified lists with fallback
try:
    from famplan.widgets.unified_lists import (
        AdvancedUnifiedListWidget,
        get_global_data_manager
    )
    UNIFIED_LISTS_AVAILABLE = True
    logger.info("Unified lists widgets loaded successfully")
except ImportError as e:
    logger.warning(f"Unified lists not available: {e}")
    UNIFIED_LISTS_AVAILABLE = False

    def get_global_data_manager():
        return None


class ShoppingDataManager:
    """Manages persistent data storage specifically for shopping lists."""

    def __init__(self, data_file="shopping_data.json"):
        self.data_file = self._get_safe_data_path(data_file)
        self.data = self.load_data()

    def _get_safe_data_path(self, data_file: str) -> Path:
        """Get a safe data path that works in kiosk mode."""
        # Try primary location first
        try:
            primary_path = Path.home() / ".famplan" / data_file
            primary_path.parent.mkdir(exist_ok=True)
            # Test write access
            test_file = primary_path.parent / ".test_write"
            test_file.write_text("test")
            test_file.unlink()
            logger.info(f"Using primary data path: {primary_path}")
            return primary_path
        except (PermissionError, OSError) as e:
            logger.warning(f"Cannot use primary data directory: {e}")

        # Fallback to temp directory
        try:
            temp_dir = Path(tempfile.gettempdir()) / "famplan_temp"
            temp_dir.mkdir(exist_ok=True)
            fallback_path = temp_dir / data_file
            logger.info(f"Using fallback data path: {fallback_path}")
            return fallback_path
        except Exception as e:
            logger.error(f"Cannot create fallback directory: {e}")
            # Last resort - use current directory
            return Path(data_file)

    def load_data(self) -> Dict[str, Any]:
        """Load shopping data from file with error handling."""
        if self.data_file.exists():
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    logger.info("Shopping data loaded successfully")
                    return data
            except (json.JSONDecodeError, FileNotFoundError, PermissionError) as e:
                logger.warning(f"Could not load shopping data: {e}")

        # Default data with some sample items
        default_data = {
            "items": [
                {"id": 1, "text": "Milk", "completed": False, "created_at": datetime.now().isoformat()},
                {"id": 2, "text": "Bread", "completed": False, "created_at": datetime.now().isoformat()},
                {"id": 3, "text": "Eggs", "completed": True, "created_at": datetime.now().isoformat()}
            ],
            "next_id": 4,
            "categories": {
                "Essentials": ["Milk", "Bread", "Eggs", "Butter", "Cheese"],
                "Fresh Produce": ["Bananas", "Apples", "Carrots", "Onions", "Potatoes", "Tomatoes"],
                "Meat & Fish": ["Chicken Breast", "Salmon", "Ground Beef", "Prawns"],
                "Pantry": ["Rice", "Pasta", "Flour", "Sugar", "Olive Oil", "Salt"],
                "Beverages": ["Orange Juice", "Coffee", "Tea", "Sparkling Water"]
            }
        }
        logger.info("Using default shopping data")
        return default_data

    def save_data(self) -> bool:
        """Save shopping data to file with error handling."""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except (PermissionError, OSError) as e:
            logger.error(f"Could not save shopping data: {e}")
            return False

    def get_items(self) -> List[Dict[str, Any]]:
        """Get all shopping items."""
        return self.data.get("items", [])

    def add_item(self, text: str) -> Dict[str, Any]:
        """Add a new shopping item."""
        item = {
            "id": self.data.get("next_id", 1),
            "text": text,
            "completed": False,
            "created_at": datetime.now().isoformat()
        }
        self.data["items"].append(item)
        self.data["next_id"] = self.data.get("next_id", 1) + 1
        self.save_data()
        return item

    def update_item(self, item_id: int, **kwargs) -> bool:
        """Update an existing item."""
        items = self.data.get("items", [])
        for item in items:
            if item["id"] == item_id:
                item.update(kwargs)
                return self.save_data()
        return False

    def delete_item(self, item_id: int) -> bool:
        """Delete an item."""
        original_count = len(self.data.get("items", []))
        self.data["items"] = [item for item in self.data.get("items", []) if item["id"] != item_id]
        if len(self.data["items"]) < original_count:
            return self.save_data()
        return False

    def clear_completed(self) -> bool:
        """Remove all completed items."""
        self.data["items"] = [item for item in self.data.get("items", []) if not item.get("completed", False)]
        return self.save_data()

    def get_categories(self) -> Dict[str, List[str]]:
        """Get quick-add categories."""
        return self.data.get("categories", {})


class CircularCheckBox(QWidget):
    """Enhanced circular checkbox with better theming and error handling."""

    toggled = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.checked = False
        self.setFixedSize(28, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Theme colors with safe defaults
        self.checked_color = QColor(76, 175, 80)  # Material Green
        self.unchecked_bg = QColor(255, 255, 255)
        self.unchecked_border = QColor(200, 200, 200)
        self.checkmark_color = QColor(255, 255, 255)
        self.hover_color = QColor(230, 230, 230)
        self.is_hovered = False

    def setChecked(self, checked: bool):
        if self.checked != checked:
            self.checked = checked
            self.update()
            self.toggled.emit(checked)

    def isChecked(self) -> bool:
        return self.checked

    def toggle(self):
        self.setChecked(not self.checked)

    def setTheme(self, is_dark_mode: bool):
        """Update colors based on theme."""
        try:
            if is_dark_mode:
                self.unchecked_bg = QColor(45, 45, 45)
                self.unchecked_border = QColor(100, 100, 100)
                self.hover_color = QColor(60, 60, 60)
            else:
                self.unchecked_bg = QColor(255, 255, 255)
                self.unchecked_border = QColor(200, 200, 200)
                self.hover_color = QColor(240, 240, 240)
            self.update()
        except Exception as e:
            logger.warning(f"Error applying theme to checkbox: {e}")

    def enterEvent(self, event):
        self.is_hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.is_hovered = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle()
        super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        try:
            # Calculate circle dimensions
            rect = self.rect()
            center_x = rect.width() // 2
            center_y = rect.height() // 2
            radius = min(rect.width(), rect.height()) // 2 - 3

            if self.checked:
                # Filled circle for checked state
                painter.setBrush(QBrush(self.checked_color))
                painter.setPen(QPen(self.checked_color, 2))
                painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)

                # Draw checkmark
                painter.setPen(QPen(self.checkmark_color, 3))
                check_size = radius // 2
                painter.drawLine(
                    center_x - check_size//2, center_y,
                    center_x - check_size//4, center_y + check_size//2
                )
                painter.drawLine(
                    center_x - check_size//4, center_y + check_size//2,
                    center_x + check_size//2, center_y - check_size//2
                )
            else:
                # Empty circle for unchecked state
                bg_color = self.hover_color if self.is_hovered else self.unchecked_bg
                painter.setBrush(QBrush(bg_color))
                painter.setPen(QPen(self.unchecked_border, 2))
                painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)
        except Exception as e:
            logger.warning(f"Error in checkbox paint event: {e}")


class ShoppingListItem(QFrame):
    """Enhanced shopping list item with edit, delete, and better UX."""

    item_changed = pyqtSignal(int)  # item_id
    item_deleted = pyqtSignal(int)  # item_id

    def __init__(self, item_data: Dict[str, Any], data_manager: ShoppingDataManager, parent=None):
        super().__init__(parent)
        self.item_data = item_data
        self.data_manager = data_manager
        self.is_editing = False
        self.setup_ui()

    def setup_ui(self):
        """Setup the item UI with enhanced styling."""
        self.setFrameStyle(QFrame.Shape.NoFrame)
        self.setObjectName("shopping_list_item")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(58)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # Circular checkbox
        self.checkbox = CircularCheckBox()
        self.checkbox.setChecked(self.item_data.get("completed", False))
        self.checkbox.toggled.connect(self.on_check_changed)
        layout.addWidget(self.checkbox)

        # Item text (label and editor)
        text_container = QWidget()
        text_layout = QVBoxLayout(text_container)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(0)

        # Text label with safer event handling
        self.text_label = QLabel(self.item_data.get("text", ""))
        self.text_label.setFont(QFont("Segoe UI", 14))
        self.text_label.setWordWrap(True)
        self.text_label.setObjectName("item_text")
        # Safer event assignment
        self.text_label.mouseDoubleClickEvent = lambda event: self.start_editing()
        text_layout.addWidget(self.text_label)

        # Text editor (hidden by default)
        self.text_editor = QLineEdit(self.item_data.get("text", ""))
        self.text_editor.setFont(QFont("Segoe UI", 14))
        self.text_editor.setObjectName("item_editor")
        self.text_editor.returnPressed.connect(self.finish_editing)
        self.text_editor.editingFinished.connect(self.finish_editing)
        self.text_editor.hide()
        text_layout.addWidget(self.text_editor)

        layout.addWidget(text_container, 1)

        # Action buttons
        self.create_action_buttons(layout)

        # Set initial style
        self.update_text_style()

        # Context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def create_action_buttons(self, layout):
        """Create edit and delete buttons."""
        actions_container = QWidget()
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(8)

        # Edit button
        self.edit_btn = QPushButton("Edit")
        self.edit_btn.setFixedSize(50, 36)
        self.edit_btn.setToolTip("Edit item (or double-click)")
        self.edit_btn.setObjectName("edit_btn")
        self.edit_btn.clicked.connect(self.start_editing)
        actions_layout.addWidget(self.edit_btn)

        # Delete button
        self.delete_btn = QPushButton("X")
        self.delete_btn.setFixedSize(36, 36)
        self.delete_btn.setToolTip("Delete item")
        self.delete_btn.setObjectName("delete_btn")
        self.delete_btn.clicked.connect(self.confirm_delete)
        actions_layout.addWidget(self.delete_btn)

        layout.addWidget(actions_container)

    def start_editing(self):
        """Start editing the item text."""
        if self.is_editing:
            return

        try:
            self.is_editing = True
            self.text_label.hide()
            self.text_editor.show()
            self.text_editor.setFocus()
            self.text_editor.selectAll()

            # Change edit button to save
            self.edit_btn.setText("Save")
            self.edit_btn.setToolTip("Save changes")
        except Exception as e:
            logger.warning(f"Error starting edit: {e}")
            self.is_editing = False

    def finish_editing(self):
        """Finish editing and save changes."""
        if not self.is_editing:
            return

        try:
            new_text = self.text_editor.text().strip()
            if new_text and new_text != self.item_data.get("text", ""):
                self.item_data["text"] = new_text
                self.text_label.setText(new_text)
                self.data_manager.update_item(self.item_data["id"], text=new_text)
                self.item_changed.emit(self.item_data["id"])

            self.is_editing = False
            self.text_editor.hide()
            self.text_label.show()

            # Reset edit button
            self.edit_btn.setText("Edit")
            self.edit_btn.setToolTip("Edit item (or double-click)")
        except Exception as e:
            logger.warning(f"Error finishing edit: {e}")
            self.is_editing = False

    def confirm_delete(self):
        """Show confirmation dialog before deleting."""
        try:
            reply = QMessageBox.question(
                self, "Delete Item",
                f"Delete '{self.item_data.get('text', 'this item')}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                if self.data_manager.delete_item(self.item_data["id"]):
                    self.item_deleted.emit(self.item_data["id"])
        except Exception as e:
            logger.warning(f"Error in delete confirmation: {e}")

    def on_check_changed(self, checked: bool):
        """Handle checkbox state change."""
        try:
            self.item_data["completed"] = checked
            self.data_manager.update_item(self.item_data["id"], completed=checked)
            self.update_text_style()
            self.item_changed.emit(self.item_data["id"])
        except Exception as e:
            logger.warning(f"Error changing check state: {e}")

    def update_text_style(self):
        """Update text styling based on completion state."""
        try:
            if self.item_data.get("completed", False):
                self.text_label.setProperty("completed", True)
            else:
                self.text_label.setProperty("completed", False)
            self.text_label.style().polish(self.text_label)
        except Exception as e:
            logger.warning(f"Error updating text style: {e}")

    def show_context_menu(self, position):
        """Show context menu with item actions."""
        try:
            menu = QMenu(self)

            # Edit action
            edit_action = QAction("Edit", self)
            edit_action.triggered.connect(self.start_editing)
            menu.addAction(edit_action)

            # Delete action
            delete_action = QAction("Delete", self)
            delete_action.triggered.connect(self.confirm_delete)
            menu.addAction(delete_action)

            menu.addSeparator()

            # Toggle completion
            if self.item_data.get("completed", False):
                toggle_action = QAction("Mark as Incomplete", self)
                toggle_action.triggered.connect(lambda: self.checkbox.setChecked(False))
            else:
                toggle_action = QAction("Mark as Complete", self)
                toggle_action.triggered.connect(lambda: self.checkbox.setChecked(True))
            menu.addAction(toggle_action)

            menu.exec(self.mapToGlobal(position))
        except Exception as e:
            logger.warning(f"Error showing context menu: {e}")

    def apply_theme(self, theme_data: Dict[str, Any]):
        """Apply theme to the item with error handling."""
        try:
            is_dark = theme_data.get("is_dark", False)
            self.checkbox.setTheme(is_dark)

            if is_dark:
                item_bg = "#3a3a3a"
                item_hover = "#404040"
                text_color = "#ffffff"
                completed_color = "#888888"
                button_bg = "#555555"
                button_hover = "#666666"
                editor_bg = "#404040"
                editor_border = "#666666"
            else:
                item_bg = "#ffffff"
                item_hover = "#f8f9fa"
                text_color = "#333333"
                completed_color = "#888888"
                button_bg = "#f0f0f0"
                button_hover = "#e0e0e0"
                editor_bg = "#ffffff"
                editor_border = "#cccccc"

            self.setStyleSheet(f"""
                QFrame#shopping_list_item {{
                    background-color: {item_bg};
                    border-radius: 8px;
                    margin: 2px;
                }}

                QFrame#shopping_list_item:hover {{
                    background-color: {item_hover};
                }}

                QLabel#item_text {{
                    color: {text_color};
                    background-color: transparent;
                    border: none;
                    padding: 4px 0;
                }}

                QLabel#item_text[completed="true"] {{
                    color: {completed_color};
                    text-decoration: line-through;
                }}

                QLineEdit#item_editor {{
                    background-color: {editor_bg};
                    border: 2px solid {editor_border};
                    border-radius: 6px;
                    color: {text_color};
                    padding: 6px 8px;
                }}

                QLineEdit#item_editor:focus {{
                    border-color: #4CAF50;
                }}

                QPushButton#edit_btn, QPushButton#delete_btn {{
                    background-color: {button_bg};
                    border: 1px solid {editor_border};
                    border-radius: 18px;
                    color: {text_color};
                    font-size: 12px;
                    font-weight: bold;
                }}

                QPushButton#edit_btn:hover, QPushButton#delete_btn:hover {{
                    background-color: {button_hover};
                }}

                QPushButton#delete_btn:hover {{
                    background-color: #ff6b6b;
                    color: white;
                }}
            """)
        except Exception as e:
            logger.warning(f"Error applying theme to item: {e}")


class StatusIndicator(QLabel):
    """Visual status indicator for browser and connection state."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(20, 20)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.set_status("unknown")

    def set_status(self, status: str):
        """Set visual status indicator."""
        try:
            status_config = {
                "connected": {"text": "●", "color": "#4caf50", "tooltip": "Connected and working"},
                "warning": {"text": "●", "color": "#ff9800", "tooltip": "Warning - limited functionality"},
                "error": {"text": "●", "color": "#f44336", "tooltip": "Error - not working"},
                "unknown": {"text": "●", "color": "#9e9e9e", "tooltip": "Status unknown"}
            }

            config = status_config.get(status, status_config["unknown"])
            self.setText(config["text"])
            self.setStyleSheet(f"color: {config['color']}; font-size: 16px; font-weight: bold;")
            self.setToolTip(config["tooltip"])
        except Exception as e:
            logger.warning(f"Error setting status indicator: {e}")


class EnhancedShoppingList(QFrame):
    """Enhanced shopping list merged with original functionality."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data_manager = ShoppingDataManager()
        self.item_widgets = {}  # item_id -> widget mapping
        self.current_theme_data = {}
        self.setup_ui()
        self.load_items()

    # ... (rest of EnhancedShoppingList unchanged)

    # (For brevity, no changes to EnhancedShoppingList, same as your source file)

    # ---- [Add the unchanged EnhancedShoppingList code here from above] ----

    # ... (rest of EnhancedShoppingList unchanged)

class ShoppingListPanel(QFrame):
    """Shopping list panel with enhanced functionality merged from both implementations."""

    def __init__(self, enabled_websites=None, parent=None):
        super().__init__(parent)
        self.current_store_id = 'sainsburys'
        self.enabled_websites = enabled_websites or {}
        self.current_theme_data = {}
        self.setup_ui()

    def setup_ui(self):
        """Setup the shopping list panel."""
        # self.setFixedWidth(450)  # Slightly wider for enhanced list (REMOVED for kiosk compatibility)
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        self.setObjectName("shopping_panel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header section
        self.create_header_section(layout)

        # Enhanced shopping list
        self.shopping_list = EnhancedShoppingList()
        layout.addWidget(self.shopping_list)

        # Status section
        self.create_status_section(layout)

    def create_header_section(self, layout):
        """Create the header with title and subtitle."""
        header_layout = QVBoxLayout()

        title = QLabel("Shopping List")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title.setObjectName("main_title")
        header_layout.addWidget(title)

        subtitle = QLabel("Manage your shopping items with smart features")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setWordWrap(True)
        subtitle.setObjectName("subtitle")
        header_layout.addWidget(subtitle)

        layout.addLayout(header_layout)

    def create_status_section(self, layout):
        """Create minimal status section."""
        status_layout = QHBoxLayout()

        # Status indicator
        self.status_indicator = StatusIndicator()
        status_layout.addWidget(self.status_indicator)

        # Instructions
        self.instructions_label = QLabel("Enhanced shopping list ready")
        self.instructions_label.setFont(QFont("Segoe UI", 11))
        self.instructions_label.setWordWrap(True)
        self.instructions_label.setObjectName("instructions")
        status_layout.addWidget(self.instructions_label)

        status_layout.addStretch()
        layout.addLayout(status_layout)

    def update_enabled_websites(self, enabled_websites_dict):
        """Update enabled websites."""
        self.enabled_websites = enabled_websites_dict

    def update_status(self, status: str, details: str = None):
        """Update status."""
        try:
            self.status_indicator.set_status(status)
            if details:
                self.instructions_label.setText(details)
            else:
                status_messages = {
                    "connected": "Enhanced shopping list ready",
                    "warning": "Shopping list working with warnings",
                    "error": "Shopping list has errors",
                    "unknown": "Shopping list status unknown"
                }
                self.instructions_label.setText(status_messages.get(status, "Shopping list ready"))
        except Exception as e:
            logger.warning(f"Error updating status: {e}")

    def get_selected_store_id(self) -> str:
        """Get selected store ID."""
        return self.current_store_id

    def apply_theme(self, theme_data):
        """Apply theme to panel and shopping list."""
        try:
            self.current_theme_data = theme_data
            is_dark = theme_data.get("is_dark", False)

            if is_dark:
                bg_color = "#2b2b2b"
                text_color = "#ffffff"
                border_color = "#555555"
            else:
                bg_color = "#f8f9fa"
                text_color = "#212529"
                border_color = "#dee2e6"

            self.setStyleSheet(f"""
                QFrame#shopping_panel {{
                    background-color: {bg_color};
                    border-right: 3px solid {border_color};
                    color: {text_color};
                }}

                QLabel#main_title, QLabel#subtitle, QLabel#instructions {{
                    color: {text_color};
                    background-color: transparent;
                    border: none;
                }}
            """)

            # Apply theme to shopping list
            self.shopping_list.apply_theme(theme_data)
        except Exception as e:
            logger.warning(f"Error applying theme to panel: {e}")
