"""Comprehensive theming system for the Family Planner application."""

from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt


class UnifiedThemeManager:
    """Centralized theme management for consistent styling across all components."""
    
    def __init__(self):
        self.current_theme = "dark"
        self.themes = {
            "dark": {
                "bg_primary": "#1A1A1A",
                "bg_secondary": "#2D2D2D", 
                "bg_card": "#2A2A2A",
                "bg_elevated": "#3A3A3A",
                "text_primary": "#FFFFFF",
                "text_secondary": "#B0B0B0",
                "text_muted": "#808080",
                "accent_primary": "#4A9EFF",
                "accent_secondary": "#00D4AA",
                "border_primary": "#404040",
                "border_secondary": "#505050",
                "hover_color": "#3D3D3D",
                "success_color": "#00C851",
                "warning_color": "#FFB74D",
                "error_color": "#FF5252",
                "shadow_color": "rgba(0, 0, 0, 0.4)",
                "overlay_color": "rgba(0, 0, 0, 0.7)"
            },
            "light": {
                "bg_primary": "#FFFFFF",
                "bg_secondary": "#F8F9FA",
                "bg_card": "#FFFFFF",
                "bg_elevated": "#F5F5F5",
                "text_primary": "#212121",
                "text_secondary": "#424242",
                "text_muted": "#757575",
                "accent_primary": "#2196F3",
                "accent_secondary": "#00BCD4",
                "border_primary": "#E0E0E0",
                "border_secondary": "#BDBDBD",
                "hover_color": "#F0F0F0",
                "success_color": "#4CAF50",
                "warning_color": "#FF9800",
                "error_color": "#F44336",
                "shadow_color": "rgba(0, 0, 0, 0.15)",
                "overlay_color": "rgba(0, 0, 0, 0.5)"
            }
        }
    
    def get_theme(self):
        """Get current theme colors."""
        return self.themes[self.current_theme]
    
    def set_theme(self, theme_name):
        """Set the current theme."""
        if theme_name in self.themes:
            self.current_theme = theme_name
    
    def get_application_stylesheet(self):
        """Get comprehensive application-wide stylesheet."""
        theme = self.get_theme()
        
        return f"""
        /* ===== MAIN APPLICATION STYLING ===== */
        QMainWindow, QWidget {{
            background-color: {theme['bg_primary']};
            color: {theme['text_primary']};
            font-family: "Segoe UI", Arial, sans-serif;
            font-size: 13px;
        }}
        
        /* ===== LABELS ===== */
        QLabel {{
            color: {theme['text_primary']};
            background-color: transparent;
        }}
        
        QLabel[role="secondary"] {{
            color: {theme['text_secondary']};
        }}
        
        QLabel[role="muted"] {{
            color: {theme['text_muted']};
        }}
        
        /* ===== BUTTONS ===== */
        QPushButton {{
            background-color: {theme['bg_elevated']};
            border: 1px solid {theme['border_primary']};
            border-radius: 8px;
            padding: 8px 16px;
            color: {theme['text_primary']};
            font-weight: 600;
            font-size: 13px;
            min-height: 24px;
        }}
        
        QPushButton:hover {{
            background-color: {theme['hover_color']};
            border-color: {theme['border_secondary']};
        }}
        
        QPushButton:pressed {{
            background-color: {theme['border_primary']};
        }}
        
        QPushButton:disabled {{
            background-color: {theme['bg_secondary']};
            color: {theme['text_muted']};
            border-color: {theme['border_primary']};
        }}
        
        QPushButton[role="primary"] {{
            background-color: {theme['accent_primary']};
            border-color: {theme['accent_primary']};
            color: white;
        }}
        
        QPushButton[role="primary"]:hover {{
            background-color: {theme['accent_secondary']};
            border-color: {theme['accent_secondary']};
        }}
        
        QPushButton[role="danger"] {{
            background-color: {theme['error_color']};
            border-color: {theme['error_color']};
            color: white;
        }}
        
        QPushButton[role="danger"]:hover {{
            background-color: #E53E3E;
            border-color: #E53E3E;
        }}
        
        /* ===== INPUT FIELDS ===== */
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: {theme['bg_card']};
            border: 2px solid {theme['border_primary']};
            border-radius: 8px;
            padding: 8px 12px;
            color: {theme['text_primary']};
            font-size: 13px;
            selection-background-color: {theme['accent_primary']};
        }}
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {theme['accent_primary']};
            outline: none;
        }}
        
        QLineEdit:disabled, QTextEdit:disabled {{
            background-color: {theme['bg_secondary']};
            color: {theme['text_muted']};
        }}
        
        /* ===== COMBO BOXES ===== */
        QComboBox {{
            background-color: {theme['bg_card']};
            border: 2px solid {theme['border_primary']};
            border-radius: 8px;
            padding: 8px 12px;
            color: {theme['text_primary']};
            min-width: 120px;
        }}
        
        QComboBox:hover {{
            border-color: {theme['border_secondary']};
        }}
        
        QComboBox:focus {{
            border-color: {theme['accent_primary']};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        
        QComboBox::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid {theme['text_secondary']};
            margin-right: 8px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {theme['bg_elevated']};
            border: 2px solid {theme['border_primary']};
            border-radius: 8px;
            selection-background-color: {theme['accent_primary']};
            selection-color: white;
            outline: none;
        }}
        
        /* ===== CHECKBOXES ===== */
        QCheckBox {{
            color: {theme['text_primary']};
            spacing: 8px;
        }}
        
        QCheckBox::indicator {{
            width: 18px;
            height: 18px;
            border-radius: 4px;
            border: 2px solid {theme['border_secondary']};
            background-color: {theme['bg_card']};
        }}
        
        QCheckBox::indicator:hover {{
            border-color: {theme['accent_primary']};
        }}
        
        QCheckBox::indicator:checked {{
            background-color: {theme['accent_primary']};
            border-color: {theme['accent_primary']};
            image: none;
        }}
        
        QCheckBox::indicator:checked:hover {{
            background-color: {theme['accent_secondary']};
        }}
        
        /* ===== SCROLL BARS ===== */
        QScrollBar:vertical {{
            background-color: {theme['bg_secondary']};
            width: 12px;
            border-radius: 6px;
            margin: 0px;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {theme['border_secondary']};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {theme['text_muted']};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            background-color: {theme['bg_secondary']};
            height: 12px;
            border-radius: 6px;
            margin: 0px;
        }}
        
        QScrollBar::handle:horizontal {{
            background-color: {theme['border_secondary']};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background-color: {theme['text_muted']};
        }}
        
        /* ===== SCROLL AREAS ===== */
        QScrollArea {{
            background: transparent;
            border: none;
        }}
        
        QScrollArea > QWidget > QWidget {{
            background: transparent;
        }}
        
        /* ===== FRAMES ===== */
        QFrame {{
            background-color: {theme['bg_card']};
            border: 1px solid {theme['border_primary']};
            border-radius: 12px;
        }}
        
        QFrame[role="elevated"] {{
            background-color: {theme['bg_elevated']};
            border: 1px solid {theme['border_secondary']};
        }}
        
        /* ===== MESSAGE BOXES AND DIALOGS ===== */
        QDialog {{
            background-color: {theme['bg_primary']};
            border: 2px solid {theme['border_secondary']};
            border-radius: 16px;
        }}
        
        QMessageBox {{
            background-color: {theme['bg_primary']};
            border: 2px solid {theme['accent_primary']};
            border-radius: 16px;
            min-width: 350px;
        }}
        
        QMessageBox QLabel {{
            color: {theme['text_primary']};
            font-size: 14px;
            padding: 16px;
        }}
        
        QMessageBox QPushButton {{
            min-width: 80px;
            padding: 10px 20px;
            margin: 4px;
            border-radius: 8px;
        }}
        
        /* ===== TOOLTIPS ===== */
        QToolTip {{
            background-color: {theme['bg_elevated']};
            color: {theme['text_primary']};
            border: 1px solid {theme['border_secondary']};
            border-radius: 6px;
            padding: 6px 10px;
            font-size: 12px;
        }}
        """
    
    def get_card_stylesheet(self, elevated=False):
        """Get stylesheet for card components."""
        theme = self.get_theme()
        bg_color = theme['bg_elevated'] if elevated else theme['bg_card']
        
        return f"""
            background-color: {bg_color};
            border: 2px solid {theme['border_primary']};
            border-radius: 16px;
            padding: 16px;
        """
    
    def apply_to_dialog(self, dialog):
        """Apply theme to a specific dialog."""
        dialog.setStyleSheet(self.get_application_stylesheet())
    
    def create_themed_message_box(self, parent, title, text, icon=QMessageBox.Icon.Information):
        """Create a themed message box."""
        msg_box = QMessageBox(parent)
        msg_box.setWindowTitle(title)
        msg_box.setText(text)
        msg_box.setIcon(icon)
        
        # Apply theme
        self.apply_to_dialog(msg_box)
        
        # Remove window frame for seamless look
        msg_box.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        
        return msg_box


# Global theme manager instance
theme_manager = UnifiedThemeManager()


def apply_global_theme(app, theme_name="dark"):
    """Apply theme globally to the application."""
    theme_manager.set_theme(theme_name)
    app.setStyleSheet(theme_manager.get_application_stylesheet())


def get_theme_colors():
    """Get current theme colors for components."""
    return theme_manager.get_theme()


def create_themed_dialog(parent, title="Dialog"):
    """Create a pre-themed dialog."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
    theme_manager.apply_to_dialog(dialog)
    return dialog
