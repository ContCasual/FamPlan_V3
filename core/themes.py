"""
Fixed themes.py module with proper exports, structure, and popup menu support.

This should be placed at: famplan/core/themes.py
"""

from dataclasses import dataclass
from typing import Dict, Any
from PyQt6.QtGui import QColor, QFont, QAction
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QMenu, QApplication


@dataclass
class ThemeColors:
    """Extended theme color configuration with popup support."""
    bg_color: str
    card_bg: str
    text_color: str
    text_secondary: str
    border_color: str
    hover_color: str
    sidebar_bg: str
    sidebar_active: str
    
    # Popup/Dialog specific colors
    dialog_bg: str
    dialog_border: str
    input_bg: str
    input_border: str
    input_focus_border: str
    input_text: str
    input_placeholder: str
    button_bg: str
    button_hover: str
    button_pressed: str
    button_text: str
    tab_active_bg: str
    tab_inactive_bg: str
    list_item_selected: str
    list_item_hover: str
    scrollbar_bg: str
    scrollbar_handle: str
    
    # Status colors
    success_color: str
    warning_color: str
    error_color: str
    info_color: str
    
    is_dark: bool


class ThemeManager(QObject):
    """Enhanced theme manager with popup support and signals."""
    
    theme_changed = pyqtSignal(bool)  # is_dark_mode
    
    DARK_THEME = ThemeColors(
        # Original colors
        bg_color="#1C1C1C",
        card_bg="#1C1C1C",
        text_color="#E0E0E0",
        text_secondary="#A0A0A0",
        border_color="#333333",
        hover_color="#3A3A3A",
        sidebar_bg="#2C2C2C",
        sidebar_active="#3A3A3A",
        
        # Dialog colors
        dialog_bg="#2A2A2A",
        dialog_border="#404040",
        input_bg="#3A3A3A",
        input_border="#4A4A4A",
        input_focus_border="#4A9EFF",
        input_text="#E0E0E0",
        input_placeholder="#808080",
        button_bg="#4A9EFF",
        button_hover="#5BA9FF",
        button_pressed="#3A8EEF",
        button_text="#FFFFFF",
        tab_active_bg="rgba(74, 158, 255, 0.2)",
        tab_inactive_bg="transparent",
        list_item_selected="rgba(74, 158, 255, 0.3)",
        list_item_hover="rgba(255, 255, 255, 0.1)",
        scrollbar_bg="#3A3A3A",
        scrollbar_handle="#5A5A5A",
        
        # Status colors
        success_color="#4CAF50",
        warning_color="#FF9800",
        error_color="#F44336",
        info_color="#2196F3",
        
        is_dark=True
    )
    
    LIGHT_THEME = ThemeColors(
        # Original colors
        bg_color="#E8E8E8",
        card_bg="#E8E8E8",
        text_color="#000000",
        text_secondary="#444444",
        border_color="#DDDDDD",
        hover_color="#DDDDDD",
        sidebar_bg="#FFFFFF",
        sidebar_active="#E8F4FD",
        
        # Dialog colors
        dialog_bg="#FAFBFC",
        dialog_border="#E1E8ED",
        input_bg="#FFFFFF",
        input_border="#E1E8ED",
        input_focus_border="#4A9EFF",
        input_text="#2C3E50",
        input_placeholder="#9CA3AF",
        button_bg="#4A9EFF",
        button_hover="#3A8EEF",
        button_pressed="#2A7EDF",
        button_text="#FFFFFF",
        tab_active_bg="rgba(74, 158, 255, 0.15)",
        tab_inactive_bg="transparent",
        list_item_selected="rgba(74, 158, 255, 0.2)",
        list_item_hover="rgba(0, 0, 0, 0.05)",
        scrollbar_bg="#F8F9FA",
        scrollbar_handle="#CED4DA",
        
        # Status colors
        success_color="#27AE60",
        warning_color="#F39C12",
        error_color="#E74C3C",
        info_color="#3498DB",
        
        is_dark=False
    )
    
    def __init__(self, is_dark_mode: bool = True):
        """Initialize theme manager."""
        super().__init__()
        self._is_dark_mode = is_dark_mode
    
    @property
    def is_dark_mode(self) -> bool:
        """Get current theme mode."""
        return self._is_dark_mode
    
    @is_dark_mode.setter
    def is_dark_mode(self, value: bool):
        """Set theme mode."""
        if self._is_dark_mode != value:
            self._is_dark_mode = value
            self.theme_changed.emit(value)
    
    def toggle_theme(self):
        """Toggle between light and dark themes."""
        self.is_dark_mode = not self.is_dark_mode
    
    def get_current_theme(self) -> ThemeColors:
        """Get current theme colors."""
        return self.DARK_THEME if self._is_dark_mode else self.LIGHT_THEME
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert current theme to dictionary."""
        theme = self.get_current_theme()
        return {
            "bg_color": theme.bg_color,
            "card_bg": theme.card_bg,
            "text_color": theme.text_color,
            "text_secondary": theme.text_secondary,
            "border_color": theme.border_color,
            "hover_color": theme.hover_color,
            "sidebar_bg": theme.sidebar_bg,
            "sidebar_active": theme.sidebar_active,
            "is_dark": theme.is_dark,
        }
    
    def get_main_stylesheet(self) -> str:
        """Get main application stylesheet."""
        theme = self.get_current_theme()
        
        return f"""
            QMainWindow {{
                background-color: {theme.bg_color};
            }}
            QWidget {{
                background-color: {theme.bg_color};
                color: {theme.text_color};
                font-family: "Segoe UI";
                text-decoration: none;
            }}
            QLabel {{
                color: {theme.text_color};
                text-decoration: none;
            }}
            QPushButton {{
                background-color: {theme.card_bg};
                border: 2px solid {theme.border_color};
                border-radius: 8px;
                padding: 8px 16px;
                color: {theme.text_color};
                font-weight: 600;
                text-decoration: none;
            }}
            QPushButton:hover {{
                background-color: {theme.hover_color};
                border-color: #4A9EFF;
                text-decoration: none;
            }}
            QLineEdit, QTextEdit {{
                background-color: {theme.card_bg};
                color: {theme.text_color};
                border: 1px solid {theme.border_color};
                border-radius: 6px;
                padding: 4px;
                text-decoration: none;
            }}
            QCalendarWidget QAbstractItemView:enabled {{
                color: {theme.text_color};
                background-color: {theme.bg_color};
            }}
            QCalendarWidget QTableView {{
                gridline-color: {theme.border_color};
            }}
            QCalendarWidget QWidget#qt_calendar_calendarview {{
                background-color: {theme.bg_color};
            }}
            QCalendarWidget QTableView::item:selected {{
                background-color: transparent;
                color: {theme.text_color};
                font-size: 16px;
                font-weight: bold;
                text-decoration: none;
            }}
            QListWidget {{
                background-color: transparent;
                border: none;
                padding: 5px;
            }}
            QListWidget::item {{
                padding: 6px 8px;
                border-radius: 4px;
                margin: 1px 0px;
                text-decoration: none;
            }}
            QListWidget::item:hover {{
                background-color: {theme.hover_color};
                text-decoration: none;
            }}
        """
    
    def get_popup_menu_stylesheet(self) -> str:
        """Get modern popup menu styling."""
        theme = self.get_current_theme()
        
        return f"""
            QMenu {{
                background-color: {theme.dialog_bg};
                border: 2px solid {theme.dialog_border};
                border-radius: 12px;
                padding: 8px 4px;
                color: {theme.text_color};
                font-family: "Segoe UI";
                font-size: 11px;
                font-weight: 500;
                min-width: 200px;
                max-width: 300px;
            }}
            
            QMenu::item {{
                background-color: transparent;
                padding: 12px 20px 12px 16px;
                margin: 2px 4px;
                border-radius: 8px;
                color: {theme.text_color};
                border: none;
                min-height: 20px;
            }}
            
            QMenu::item:selected {{
                background-color: {theme.button_bg};
                color: {theme.button_text};
                font-weight: 600;
            }}
            
            QMenu::item:disabled {{
                color: {theme.text_secondary};
                background-color: transparent;
            }}
            
            QMenu::separator {{
                height: 2px;
                background-color: {theme.dialog_border};
                margin: 8px 12px;
                border-radius: 1px;
            }}
            
            QMenu::indicator {{
                width: 18px;
                height: 18px;
                margin-left: 8px;
                margin-right: 8px;
                border-radius: 3px;
            }}
            
            QMenu::indicator:checked {{
                background-color: {theme.button_bg};
                border: 2px solid {theme.button_bg};
            }}
            
            QMenu::indicator:unchecked {{
                background-color: transparent;
                border: 2px solid {theme.border_color};
            }}
            
            QMenu QMenu {{
                border: 2px solid {theme.dialog_border};
                border-radius: 8px;
                margin-top: 4px;
            }}
        """
    
    def apply_popup_theme(self, menu: QMenu):
        """Apply popup theme to a QMenu instance."""
        # Set font
        font = QFont("Segoe UI", 11, QFont.Weight.Medium)
        menu.setFont(font)
        
        # Apply stylesheet
        menu.setStyleSheet(self.get_popup_menu_stylesheet())
    
    def create_themed_menu(self, title: str = "", parent=None) -> QMenu:
        """Create a new QMenu with theme applied."""
        menu = QMenu(title, parent)
        self.apply_popup_theme(menu)
        return menu
    
    def get_dialog_stylesheet(self) -> str:
        """Get comprehensive stylesheet for dialogs and popups."""
        theme = self.get_current_theme()
        
        return f"""
            /* Dialog Base */
            QDialog {{
                background-color: {theme.dialog_bg};
                color: {theme.text_color};
                border: 2px solid {theme.dialog_border};
                border-radius: 12px;
            }}
            
            /* Labels */
            QDialog QLabel {{
                color: {theme.text_color};
                font-weight: 500;
                background: transparent;
            }}
            
            /* Input Fields */
            QDialog QLineEdit, QDialog QTextEdit, QDialog QSpinBox {{
                background-color: {theme.input_bg};
                border: 2px solid {theme.input_border};
                border-radius: 8px;
                padding: 8px 12px;
                color: {theme.input_text};
                selection-background-color: {theme.button_bg};
            }}
            
            QDialog QLineEdit:focus, QDialog QTextEdit:focus, QDialog QSpinBox:focus {{
                border-color: {theme.input_focus_border};
                outline: none;
            }}
            
            QDialog QLineEdit::placeholder {{
                color: {theme.input_placeholder};
            }}
            
            /* ComboBox */
            QDialog QComboBox {{
                background-color: {theme.input_bg};
                border: 2px solid {theme.input_border};
                border-radius: 8px;
                padding: 8px 12px;
                color: {theme.input_text};
                min-width: 120px;
            }}
            
            QDialog QComboBox:focus {{
                border-color: {theme.input_focus_border};
            }}
            
            QDialog QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            
            QDialog QComboBox QAbstractItemView {{
                background-color: {theme.input_bg};
                border: 2px solid {theme.input_border};
                border-radius: 8px;
                color: {theme.input_text};
                selection-background-color: {theme.button_bg};
                outline: none;
            }}
            
            /* Buttons */
            QDialog QPushButton {{
                background-color: {theme.button_bg};
                color: {theme.button_text};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
                min-width: 80px;
                min-height: 16px;
            }}
            
            QDialog QPushButton:hover {{
                background-color: {theme.button_hover};
            }}
            
            QDialog QPushButton:pressed {{
                background-color: {theme.button_pressed};
            }}
            
            QDialog QPushButton:disabled {{
                background-color: {theme.border_color};
                color: {theme.text_secondary};
            }}
            
            /* Tab Widget */
            QDialog QTabWidget::pane {{
                border: 2px solid {theme.dialog_border};
                border-radius: 8px;
                background-color: {theme.input_bg};
            }}
            
            QDialog QTabBar::tab {{
                background-color: {theme.tab_inactive_bg};
                color: {theme.text_secondary};
                border: 2px solid {theme.dialog_border};
                border-bottom: none;
                border-radius: 8px 8px 0px 0px;
                padding: 8px 16px;
                margin-right: 2px;
            }}
            
            QDialog QTabBar::tab:selected {{
                background-color: {theme.tab_active_bg};
                color: {theme.text_color};
                border-color: {theme.input_focus_border};
                font-weight: 600;
            }}
            
            QDialog QTabBar::tab:hover:!selected {{
                background-color: {theme.hover_color};
                color: {theme.text_color};
            }}
            
            /* List Widget */
            QDialog QListWidget {{
                background-color: {theme.input_bg};
                border: 2px solid {theme.input_border};
                border-radius: 8px;
                color: {theme.text_color};
                outline: none;
                padding: 4px;
            }}
            
            QDialog QListWidget::item {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                padding: 8px;
                margin: 2px;
            }}
            
            QDialog QListWidget::item:selected {{
                background-color: {theme.list_item_selected};
                color: {theme.text_color};
            }}
            
            QDialog QListWidget::item:hover:!selected {{
                background-color: {theme.list_item_hover};
            }}
            
            /* Scroll Bars */
            QDialog QScrollBar:vertical {{
                background-color: {theme.scrollbar_bg};
                width: 12px;
                border-radius: 6px;
                margin: 0px;
            }}
            
            QDialog QScrollBar::handle:vertical {{
                background-color: {theme.scrollbar_handle};
                border-radius: 6px;
                margin: 2px;
                min-height: 20px;
            }}
            
            QDialog QScrollBar::handle:vertical:hover {{
                background-color: {theme.button_bg};
            }}
            
            QDialog QScrollBar::add-line:vertical, QDialog QScrollBar::sub-line:vertical {{
                height: 0px;
                background: none;
            }}
            
            QDialog QScrollBar:horizontal {{
                background-color: {theme.scrollbar_bg};
                height: 12px;
                border-radius: 6px;
                margin: 0px;
            }}
            
            QDialog QScrollBar::handle:horizontal {{
                background-color: {theme.scrollbar_handle};
                border-radius: 6px;
                margin: 2px;
                min-width: 20px;
            }}
            
            QDialog QScrollBar::handle:horizontal:hover {{
                background-color: {theme.button_bg};
            }}
            
            QDialog QScrollBar::add-line:horizontal, QDialog QScrollBar::sub-line:horizontal {{
                width: 0px;
                background: none;
            }}
            
            /* Dialog Button Box */
            QDialog QDialogButtonBox {{
                background: transparent;
            }}
            
            QDialog QDialogButtonBox QPushButton {{
                min-width: 100px;
                margin: 0px 4px;
            }}
            
            /* Status Colors */
            QDialog .success {{
                color: {theme.success_color};
            }}
            
            QDialog .warning {{
                color: {theme.warning_color};
            }}
            
            QDialog .error {{
                color: {theme.error_color};
            }}
            
            QDialog .info {{
                color: {theme.info_color};
            }}
        """
    
    def get_message_box_stylesheet(self) -> str:
        """Get stylesheet specifically for message boxes."""
        theme = self.get_current_theme()
        
        return f"""
            QMessageBox {{
                background-color: {theme.dialog_bg};
                color: {theme.text_color};
                border: 2px solid {theme.dialog_border};
                border-radius: 12px;
            }}
            
            QMessageBox QLabel {{
                color: {theme.text_color};
                background: transparent;
                padding: 16px;
            }}
            
            QMessageBox QPushButton {{
                background-color: {theme.button_bg};
                color: {theme.button_text};
                border: none;
                border-radius: 8px;
                padding: 8px 24px;
                font-weight: 600;
                min-width: 80px;
            }}
            
            QMessageBox QPushButton:hover {{
                background-color: {theme.button_hover};
            }}
            
            QMessageBox QPushButton:pressed {{
                background-color: {theme.button_pressed};
            }}
        """
    
    def get_header_button_style(self) -> str:
        """Get header button stylesheet."""
        theme = self.get_current_theme()
        
        return f"""
            QPushButton {{
                background-color: {theme.card_bg if theme.is_dark else '#FFFFFF'};
                border: 1px solid {theme.border_color};
                border-radius: 8px;
                color: {theme.text_color};
                font-weight: bold;
                margin: 2px;
            }}
            QPushButton:hover {{
                background-color: {theme.hover_color};
            }}
        """
    
    def get_sidebar_style(self) -> str:
        """Get sidebar stylesheet."""
        theme = self.get_current_theme()
        
        return f"""
            QFrame {{
                background-color: {theme.sidebar_bg};
                border: none;
            }}
            QPushButton {{
                background-color: transparent !important;
                border: none !important;
                border-radius: 12px !important;
                color: {theme.text_secondary} !important;
                font-size: 24px !important;
                padding: 16px !important;
                margin: 4px !important;
            }}
            QPushButton:hover {{
                background-color: {theme.hover_color} !important;
                color: {theme.text_color} !important;
            }}
            QPushButton:checked {{
                background-color: {theme.bg_color} !important;
                color: {theme.text_color} !important;
                font-weight: bold !important;
            }}
        """

    @staticmethod
    def get_card_theme(theme_name: str, transparency: int, accent_color: QColor) -> str:
        """Get card theme stylesheet for existing card widgets."""
        if theme_name == "Light Glass":
            bg_alpha = min(255, transparency)
            return f"""
                QFrame {{
                    background-color: rgba(255, 255, 255, {bg_alpha/255:.2f});
                    border: 2px solid {accent_color.name()};
                    border-radius: 20px;
                }}
            """
        else:  # Dark Glass
            bg_alpha = min(255, transparency)
            return f"""
                QFrame {{
                    background-color: rgba(28, 28, 28, {bg_alpha/255:.2f});
                    border: 2px solid {accent_color.name()};
                    border-radius: 20px;
                }}
            """
    
    @staticmethod
    def get_text_color(theme_name: str) -> str:
        """Get text color for theme."""
        return "#000000" if theme_name == "Light Glass" else "#E0E0E0"
    
    @staticmethod
    def get_calendar_theme(theme_name: str, transparency: int, accent_color: QColor) -> str:
        """Get calendar theme stylesheet."""
        if theme_name == "Light Glass":
            return f"""
                QCalendarWidget {{
                    background-color: rgba(255, 255, 255, 0.9);
                    color: #333333;
                    border: 1px solid {accent_color.name()};
                    border-radius: 10px;
                }}
                QCalendarWidget QTableView {{
                    selection-background-color: {accent_color.name()};
                    gridline-color: rgba(200, 200, 200, 0.5);
                }}
            """
        else:  # Dark Glass
            return f"""
                QCalendarWidget {{
                    background-color: rgba(45, 45, 45, 0.9);
                    color: #E0E0E0;
                    border: 1px solid {accent_color.name()};
                    border-radius: 10px;
                }}
                QCalendarWidget QTableView {{
                    selection-background-color: {accent_color.name()};
                    gridline-color: rgba(100, 100, 100, 0.5);
                }}
            """
    
    def apply_dialog_theme(self, dialog):
        """Apply theme to a specific dialog instance."""
        dialog.setStyleSheet(self.get_dialog_stylesheet())
    
    def apply_message_box_theme(self, message_box):
        """Apply theme to a message box instance."""
        message_box.setStyleSheet(self.get_message_box_stylesheet())


# Utility functions for easy integration
def apply_theme_to_dialog(dialog, theme_manager: ThemeManager):
    """Convenience function to apply theme to any dialog."""
    dialog.setStyleSheet(theme_manager.get_dialog_stylesheet())


def apply_theme_to_message_box(message_box, theme_manager: ThemeManager):
    """Convenience function to apply theme to message boxes."""
    message_box.setStyleSheet(theme_manager.get_message_box_stylesheet())


def apply_theme_to_popup_menu(menu: QMenu, theme_manager: ThemeManager):
    """Convenience function to apply theme to popup menus."""
    theme_manager.apply_popup_theme(menu)


def create_themed_context_menu(parent, theme_manager: ThemeManager, title: str = "Context Menu") -> QMenu:
    """Create a pre-themed context menu."""
    menu = theme_manager.create_themed_menu(title, parent)
    return menu


# Helper functions for common popup menu patterns
def add_context_menu_to_widget(widget, theme_manager: ThemeManager, 
                               actions: list = None, callback=None):
    """Add a context menu to any widget with common actions."""
    def show_context_menu(position):
        menu = create_themed_context_menu(widget, theme_manager)
        
        if actions:
            for action_data in actions:
                if isinstance(action_data, str):
                    if action_data == "---":
                        menu.addSeparator()
                    else:
                        menu.addAction(action_data)
                elif isinstance(action_data, dict):
                    action = menu.addAction(action_data.get("text", "Action"))
                    if "shortcut" in action_data:
                        action.setShortcut(action_data["shortcut"])
                    if "callback" in action_data:
                        action.triggered.connect(action_data["callback"])
                    if "checkable" in action_data:
                        action.setCheckable(action_data["checkable"])
                        action.setChecked(action_data.get("checked", False))
        else:
            # Default actions
            edit_action = menu.addAction("Edit")
            menu.addSeparator()
            delete_action = menu.addAction("Delete")
            
            if callback:
                edit_action.triggered.connect(lambda: callback("edit"))
                delete_action.triggered.connect(lambda: callback("delete"))
        
        menu.exec(widget.mapToGlobal(position))
    
    widget.setContextMenuPolicy(widget.CustomContextMenu)
    widget.customContextMenuRequested.connect(show_context_menu)


# Make sure all classes and functions are properly exported
__all__ = [
    'ThemeColors',
    'ThemeManager', 
    'apply_theme_to_dialog',
    'apply_theme_to_message_box',
    'apply_theme_to_popup_menu',
    'create_themed_context_menu',
    'add_context_menu_to_widget'
]
