"""Header bar widget for the main application - Fixed with Exit Popup Menu."""

from datetime import datetime
from PyQt6.QtWidgets import QWidget, QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QMessageBox, QApplication
from PyQt6.QtGui import QFont
from PyQt6.QtCore import QTimer, pyqtSignal, Qt


class HeaderBar(QWidget):
    """Top header bar with time, controls, and weather - Qt Compatible with Exit Popup."""
    
    theme_toggle_requested = pyqtSignal()
    orientation_toggle_requested = pyqtSignal()
    exit_confirmed = pyqtSignal()  # New signal for confirmed exit
    
    def __init__(self, theme_manager=None, parent=None):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.setFixedHeight(120)
        self.is_dark_mode = True
        self.is_horizontal_layout = True
        self.setup_ui()
        self.setup_timer()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(20)
        
        # Left side - Time and Date
        time_layout = QVBoxLayout()
        time_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        time_layout.setSpacing(2)
        
        self.time_label = QLabel("00:44")
        self.time_label.setFont(QFont("Segoe UI", 42, QFont.Weight.ExtraLight))
        self.time_label.setStyleSheet("text-decoration: none; border: none; outline: none;")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.time_label.setMinimumWidth(120)
        time_layout.addWidget(self.time_label)
        
        self.date_label = QLabel("31st August 2025")
        self.date_label.setFont(QFont("Segoe UI", 14))
        self.date_label.setStyleSheet("text-decoration: none; border: none; outline: none;")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        time_layout.addWidget(self.date_label)
        layout.addLayout(time_layout)
        
        layout.addStretch()
        
        # Right side - Controls and Weather
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        
        # Controls row
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(8)
        controls_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Orientation toggle
        self.orientation_button = QPushButton("Vertical")
        self.orientation_button.setFixedSize(120, 40)
        self.orientation_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.orientation_button.setStyleSheet(self.get_button_style())
        self.orientation_button.clicked.connect(self.orientation_toggle_requested.emit)
        controls_layout.addWidget(self.orientation_button)
        
        # Theme toggle
        self.theme_button = QPushButton("🌙 Dark")
        self.theme_button.setFixedSize(120, 40)
        self.theme_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.theme_button.setStyleSheet(self.get_button_style())
        self.theme_button.clicked.connect(self.theme_toggle_requested.emit)
        controls_layout.addWidget(self.theme_button)
        
        # Exit button - now with popup confirmation
        self.exit_button = QPushButton("Exit")
        self.exit_button.setFixedSize(80, 40)
        self.exit_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.exit_button.setStyleSheet(self.get_exit_button_style())
        self.exit_button.clicked.connect(self.show_exit_confirmation)  # Changed to internal handler
        controls_layout.addWidget(self.exit_button)
        
        right_layout.addLayout(controls_layout)
        
        # Weather row
        weather_layout = QHBoxLayout()
        weather_layout.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        weather_layout.setSpacing(6)
        weather_layout.setContentsMargins(0, 0, 0, 0)
        
        # Weather icon
        self.weather_icon = QLabel("⛅")
        self.weather_icon.setFont(QFont("Segoe UI Emoji", 16))
        self.weather_icon.setStyleSheet("""
            text-decoration: none; 
            border: none; 
            outline: none;
            margin: 0px;
            padding: 0px;
        """)
        self.weather_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.weather_icon.setFixedSize(20, 20)
        weather_layout.addWidget(self.weather_icon)
        
        # Temperature
        self.temp_label = QLabel("16°")
        self.temp_label.setFont(QFont("Segoe UI", 16))
        self.temp_label.setStyleSheet("""
            text-decoration: none; 
            border: none; 
            outline: none;
            margin: 0px;
            padding: 0px;
        """)
        self.temp_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        weather_layout.addWidget(self.temp_label)
        
        right_layout.addLayout(weather_layout)
        layout.addLayout(right_layout)
        
        # Compatibility aliases
        self.theme_btn = self.theme_button
        self.orientation_btn = self.orientation_button
        self.exit_btn = self.exit_button
    
    def show_exit_confirmation(self):
        """Show modern exit confirmation dialog."""
        from PyQt6.QtWidgets import QDialog
        
        # Create custom dialog
        dialog = QDialog(self)
        dialog.setWindowTitle("")
        dialog.setModal(True)
        dialog.setFixedSize(400, 200)
        dialog.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        
        # Create main container widget
        container = QWidget(dialog)
        container.setGeometry(0, 0, 400, 200)
        
        # Setup container layout for text only
        text_container = QWidget(container)
        text_container.setGeometry(20, 20, 360, 120)
        layout = QVBoxLayout(text_container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        
        # Title
        title_label = QLabel("Exit Family Planner")
        title_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Message
        message_label = QLabel("Are you sure you want to exit the Family Planner?")
        message_label.setFont(QFont("Segoe UI", 12))
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message_label.setWordWrap(True)
        layout.addWidget(message_label)
        
        # Info text
        info_label = QLabel("All unsaved changes will be preserved.")
        info_label.setFont(QFont("Segoe UI", 10))
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)
        
        # Buttons positioned at bottom of dialog
        button_y = 155
        
        no_button = QPushButton("No", container)
        no_button.setGeometry(90, button_y, 80, 30)
        no_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        no_button.clicked.connect(dialog.reject)
        
        yes_button = QPushButton("Yes", container)
        yes_button.setGeometry(230, button_y, 80, 30)
        yes_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        yes_button.clicked.connect(dialog.accept)
        
        # Apply theme styling
        if self.theme_manager:
            self._apply_custom_dialog_theme_fixed(dialog, container, no_button, yes_button, title_label, message_label, info_label)
        else:
            self._apply_default_dialog_theme_fixed(dialog, container, no_button, yes_button, title_label, message_label, info_label)
        
        # Show dialog and handle result
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.exit_confirmed.emit()
    
    def _apply_custom_dialog_theme_fixed(self, dialog, container, no_button, yes_button, title_label, message_label, info_label):
        """Apply theme styling to fixed dialog structure."""
        theme = self.theme_manager.get_current_theme()
        
        # Dialog styling
        dialog.setStyleSheet(f"""
            QDialog {{
                background-color: {theme.dialog_bg};
                border: 2px solid {theme.dialog_border};
                border-radius: 16px;
            }}
        """)
        
        # Container styling
        container.setStyleSheet(f"background-color: transparent;")
        
        # Label styling
        title_label.setStyleSheet(f"color: {theme.text_color}; background: transparent;")
        message_label.setStyleSheet(f"color: {theme.text_color}; background: transparent;")
        info_label.setStyleSheet(f"color: {theme.text_secondary}; background: transparent;")
        
        # Both buttons use neutral styling
        button_style = f"""
            QPushButton {{
                background-color: {theme.border_color};
                color: {theme.text_color};
                border: none;
                border-radius: 8px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {theme.hover_color};
            }}
        """
        
        no_button.setStyleSheet(button_style)
        yes_button.setStyleSheet(button_style)
    
    def _apply_default_dialog_theme_fixed(self, dialog, container, no_button, yes_button, title_label, message_label, info_label):
        """Apply default dark theme to fixed dialog structure."""
        dialog.setStyleSheet("""
            QDialog {
                background-color: #2A2A2A;
                border: 2px solid #404040;
                border-radius: 16px;
            }
        """)
        
        container.setStyleSheet("background-color: transparent;")
        
        title_label.setStyleSheet("color: #E0E0E0; background: transparent;")
        message_label.setStyleSheet("color: #E0E0E0; background: transparent;")
        info_label.setStyleSheet("color: #A0A0A0; background: transparent;")
        
        # Both buttons use neutral styling
        button_style = """
            QPushButton {
                background-color: #4A4A4A;
                color: #E0E0E0;
                border: none;
                border-radius: 8px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #5A5A5A;
            }
        """
        
        no_button.setStyleSheet(button_style)
        yes_button.setStyleSheet(button_style)
    
    
    def _apply_message_box_theme(self, msg_box):
        """Apply theme styling to message box using theme manager."""
        theme = self.theme_manager.get_current_theme()
        
        msg_box.setStyleSheet(f"""
            QMessageBox {{
                background-color: {theme.dialog_bg};
                color: {theme.text_color};
                border: 2px solid {theme.dialog_border};
                border-radius: 12px;
                font-family: "Segoe UI";
                font-size: 12px;
                padding: 20px;
            }}
            
            QMessageBox QLabel {{
                color: {theme.text_color};
                background: transparent;
                padding: 10px;
                font-size: 14px;
            }}
            
            QMessageBox QPushButton {{
                background-color: {theme.button_bg};
                color: {theme.button_text};
                border: none;
                border-radius: 8px;
                padding: 8px 24px;
                font-weight: 600;
                min-width: 80px;
                min-height: 32px;
                margin: 4px;
            }}
            
            QMessageBox QPushButton:hover {{
                background-color: {theme.button_hover};
            }}
            
            QMessageBox QPushButton:pressed {{
                background-color: {theme.button_pressed};
            }}
            
            QMessageBox QPushButton[text="No"] {{
                background-color: {theme.border_color};
                color: {theme.text_color};
            }}
            
            QMessageBox QPushButton[text="No"]:hover {{
                background-color: {theme.hover_color};
            }}
        """)
    
    def _apply_default_message_box_theme(self, msg_box):
        """Apply default dark theme to message box."""
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #2A2A2A;
                color: #E0E0E0;
                border: 2px solid #404040;
                border-radius: 12px;
                font-family: "Segoe UI";
                font-size: 12px;
                padding: 20px;
            }
            
            QMessageBox QLabel {
                color: #E0E0E0;
                background: transparent;
                padding: 10px;
                font-size: 14px;
            }
            
            QMessageBox QPushButton {
                background-color: #4A9EFF;
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                padding: 8px 24px;
                font-weight: 600;
                min-width: 80px;
                min-height: 32px;
                margin: 4px;
            }
            
            QMessageBox QPushButton:hover {
                background-color: #5BA9FF;
            }
            
            QMessageBox QPushButton:pressed {
                background-color: #3A8EEF;
            }
            
            QMessageBox QPushButton[text="No"] {
                background-color: #4A4A4A;
                color: #E0E0E0;
            }
            
            QMessageBox QPushButton[text="No"]:hover {
                background-color: #5A5A5A;
            }
        """)
    
    
    def get_button_style(self):
        """Get Qt-compatible button styling for regular buttons."""
        if self.is_dark_mode:
            return """
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.08);
                    border: 1px solid rgba(255, 255, 255, 0.15);
                    border-radius: 12px;
                    color: white;
                    font-weight: 500;
                    padding: 4px 8px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.15);
                    border: 1px solid rgba(74, 158, 255, 0.6);
                }
                QPushButton:pressed {
                    background-color: rgba(255, 255, 255, 0.2);
                    border: 1px solid rgba(74, 158, 255, 0.8);
                }
            """
        else:
            return """
                QPushButton {
                    background-color: rgba(0, 0, 0, 0.05);
                    border: 1px solid rgba(0, 0, 0, 0.15);
                    border-radius: 12px;
                    color: #2d3436;
                    font-weight: 500;
                    padding: 4px 8px;
                }
                QPushButton:hover {
                    background-color: rgba(0, 0, 0, 0.1);
                    border: 1px solid rgba(74, 158, 255, 0.6);
                }
                QPushButton:pressed {
                    background-color: rgba(0, 0, 0, 0.15);
                    border: 1px solid rgba(74, 158, 255, 0.8);
                }
            """
    
    def get_exit_button_style(self):
        """Get Qt-compatible button styling for exit button with red accent."""
        return """
            QPushButton {
                background-color: rgba(220, 53, 69, 0.1);
                border: 1px solid rgba(220, 53, 69, 0.3);
                border-radius: 12px;
                color: #dc3545;
                font-weight: 600;
                padding: 4px 8px;
            }
            QPushButton:hover {
                background-color: rgba(220, 53, 69, 0.2);
                border: 1px solid rgba(220, 53, 69, 0.6);
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: rgba(220, 53, 69, 0.8);
                border: 1px solid rgba(220, 53, 69, 1.0);
                color: #ffffff;
            }
        """
    
    def setup_timer(self):
        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self.update_time)
        self.clock_timer.start(60000)
        self.update_time()
    
    def update_time(self):
        now = datetime.now()
        self.time_label.setText(now.strftime("%H:%M"))
        
        # Format date as "31st August 2025"
        day = now.day
        if 4 <= day <= 20 or 24 <= day <= 30:
            suffix = "th"
        else:
            suffix = ["st", "nd", "rd"][day % 10 - 1]
        
        date_str = f"{day}{suffix} {now.strftime('%B %Y')}"
        self.date_label.setText(date_str)
    
    def update_theme_button(self, is_dark_mode: bool):
        self.is_dark_mode = is_dark_mode
        self.theme_button.setText("☀️ Light" if is_dark_mode else "🌙 Dark")
        self.orientation_button.setStyleSheet(self.get_button_style())
        self.theme_button.setStyleSheet(self.get_button_style())
    
    def update_orientation_button(self, is_horizontal: bool):
        self.is_horizontal_layout = is_horizontal
        self.orientation_button.setText("Vertical" if is_horizontal else "Horizontal")
    
    def set_orientation_button_visible(self, visible: bool):
        self.orientation_button.setVisible(visible)
    
    def apply_theme(self, theme_data):
        """Apply theme styling using theme data dictionary."""
        bg_color = theme_data.get('bg_color', '#1C1C1C')
        text_color = theme_data.get('text_color', '#E0E0E0')
        border_color = theme_data.get('border_color', '#333333')
        is_dark = theme_data.get('is_dark', True)
        
        self.is_dark_mode = is_dark
        
        # Header background
        self.setStyleSheet(f"""
            HeaderBar {{
                background-color: {bg_color};
                border-bottom: 1px solid {border_color};
            }}
        """)
        
        # Update all button styles
        self.orientation_button.setStyleSheet(self.get_button_style())
        self.theme_button.setStyleSheet(self.get_button_style())
        self.exit_button.setStyleSheet(self.get_exit_button_style())
        
        # Update label styles to match theme
        text_style = f"""
            color: {text_color};
            background-color: transparent;
            text-decoration: none;
            border: none;
            outline: none;
        """
        
        self.time_label.setStyleSheet(text_style)
        self.date_label.setStyleSheet(text_style)
        self.weather_icon.setStyleSheet(text_style)
        self.temp_label.setStyleSheet(text_style)
    
    def update_weather(self, icon: str = "⛅", temperature: str = "16°"):
        self.weather_icon.setText(icon)
        self.temp_label.setText(temperature)
    
    def cleanup(self):
        if hasattr(self, 'clock_timer') and self.clock_timer.isActive():
            self.clock_timer.stop()
    
    def closeEvent(self, event):
        self.cleanup()
        super().closeEvent(event)


# Alternative popup menu version if you prefer a context menu style
class HeaderBarWithPopupMenu(HeaderBar):
    """Header bar with popup menu for exit options."""
    
    def show_exit_confirmation(self):
        """Show exit options as a popup menu."""
        if self.theme_manager:
            menu = self.theme_manager.create_themed_menu("Exit Options", self)
        else:
            from PyQt6.QtWidgets import QMenu
            menu = QMenu("Exit Options", self)
            self._apply_default_menu_theme(menu)
        
        # Add menu options
        exit_action = menu.addAction("Exit Family Planner")
        exit_action.triggered.connect(self._confirm_and_exit)
        
        menu.addSeparator()
        
        cancel_action = menu.addAction("Cancel")
        # Cancel just closes the menu (no action needed)
        
        # Show menu below the exit button
        button_pos = self.exit_button.mapToGlobal(self.exit_button.rect().bottomLeft())
        menu.exec(button_pos)
    
    def _confirm_and_exit(self):
        """Show final confirmation before exiting."""
        reply = QMessageBox.question(
            self,
            "Exit Confirmation",
            "Are you sure you want to exit?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            QApplication.quit()
    
    def _apply_default_menu_theme(self, menu):
        """Apply default theme to menu."""
        menu.setStyleSheet("""
            QMenu {
                background-color: #2A2A2A;
                border: 2px solid #404040;
                border-radius: 8px;
                padding: 4px;
                color: #E0E0E0;
                font-family: "Segoe UI";
                font-size: 12px;
            }
            QMenu::item {
                background-color: transparent;
                padding: 8px 16px;
                margin: 2px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #4A9EFF;
                color: white;
            }
            QMenu::separator {
                height: 1px;
                background-color: #404040;
                margin: 4px 8px;
            }
        """)
