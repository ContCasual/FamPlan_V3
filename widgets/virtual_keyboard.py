"""
Virtual keyboard widget for FamPlan touchscreen interfaces - STABLE VERSION
Provides a full QWERTY keyboard with number pad, symbols, and special keys.
FIXED: Prevents focus stealing and keyboard flickering issues.
"""

import sys
import logging
from typing import Optional, Dict, Any, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame, 
    QPushButton, QApplication, QSizePolicy, QSpacerItem, QButtonGroup
)
from PyQt6.QtGui import QFont, QIcon, QPalette, QColor, QPainter, QLinearGradient
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer, QPropertyAnimation, QEasingCurve, QRect

logger = logging.getLogger(__name__)


class KeyboardKey(QPushButton):
    """Custom keyboard key optimized for touch interaction with focus stability."""
    
    key_pressed = pyqtSignal(str)
    key_held = pyqtSignal(str)
    
    def __init__(self, text: str, key_value: str = None, key_type: str = "normal", parent=None):
        super().__init__(text, parent)
        
        self.key_value = key_value or text
        self.key_type = key_type
        self.is_pressed_state = False
        self.hold_timer = QTimer()
        
        self.setup_key()
        self.apply_key_styling()
    
    def setup_key(self):
        """Setup key properties for touch interaction."""
        min_size = self.get_key_size()
        self.setMinimumSize(min_size)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # FIXED: Prevent keys from stealing focus
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, True)
        
        self.hold_timer.timeout.connect(self.on_key_held)
        self.hold_timer.setSingleShot(False)
        
        # FIXED: Don't use clicked signal to avoid focus issues
        # We'll handle this in mouse events instead
    
    def get_key_size(self) -> QSize:
        """Get appropriate size based on key type."""
        if self.key_type == "space":
            return QSize(200, 50)
        elif self.key_type == "modifier":
            return QSize(80, 50)
        elif self.key_type == "special":
            return QSize(60, 50)
        else:
            return QSize(50, 50)
    
    def apply_key_styling(self):
        """Apply touch-friendly styling."""
        base_style = """
            QPushButton {
                border: 2px solid #d0d0d0;
                border-radius: 8px;
                font-weight: bold;
                margin: 2px;
            }
            QPushButton:pressed {
                background-color: #007acc;
                color: white;
                border: 2px solid #005fa3;
            }
            QPushButton:hover {
                border: 2px solid #007acc;
            }
        """
        
        type_styles = {
            "normal": """
                QPushButton {
                    background-color: #ffffff;
                    color: #333333;
                    font-size: 16px;
                }
            """,
            "modifier": """
                QPushButton {
                    background-color: #e8e8e8;
                    color: #333333;
                    font-size: 14px;
                }
            """,
            "special": """
                QPushButton {
                    background-color: #f0f0f0;
                    color: #666666;
                    font-size: 12px;
                }
            """,
            "space": """
                QPushButton {
                    background-color: #ffffff;
                    color: #666666;
                    font-size: 14px;
                }
            """
        }
        
        style = base_style + type_styles.get(self.key_type, "")
        self.setStyleSheet(style)
    
    def on_key_held(self):
        """Handle key being held for repeating keys."""
        if self.key_value in ['\b', '\n', ' ']:
            self.key_held.emit(self.key_value)
    
    def mousePressEvent(self, event):
        """FIXED: Handle mouse press without stealing focus."""
        # Don't call super() to avoid focus changes
        self.is_pressed_state = True
        
        # Start visual press state
        self.setDown(True)
        
        if self.key_value in ['\b']:
            self.hold_timer.start(500)
        
        # Accept the event but don't change focus
        event.accept()
    
    def mouseReleaseEvent(self, event):
        """FIXED: Handle mouse release and emit key press."""
        # Clear visual state
        self.setDown(False)
        self.is_pressed_state = False
        self.hold_timer.stop()
        
        # Only emit if release is over the button
        if self.rect().contains(event.pos()):
            self.key_pressed.emit(self.key_value)
        
        event.accept()
    
    def enterEvent(self, event):
        """Handle mouse enter for hover effects."""
        self.update()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave."""
        self.update()
        super().leaveEvent(event)


class VirtualKeyboard(QWidget):
    """
    FIXED: Virtual keyboard widget with stable focus behavior.
    Prevents focus stealing and keyboard flickering.
    """
    
    # Signals
    text_entered = pyqtSignal(str)
    key_pressed = pyqtSignal(str)
    backspace_pressed = pyqtSignal()
    enter_pressed = pyqtSignal()
    keyboard_hidden = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # FIXED: Prevent keyboard from taking focus
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        
        # Keyboard state
        self.shift_pressed = False
        self.caps_lock = False
        self.current_layout = "qwerty"
        
        # Key references
        self.shift_keys = []
        self.all_keys = []
        
        # FIXED: Flag to prevent unwanted hiding
        self.user_initiated_hide = False
        
        self.setup_ui()
        self.apply_keyboard_styling()
        
        logger.debug("Virtual keyboard initialized with stable focus behavior")
    
    def setup_ui(self):
        """Setup the keyboard UI."""
        # FIXED: More conservative window flags
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)
        
        self.create_header(main_layout)
        self.create_keyboard_layouts(main_layout)
        self.show_qwerty_layout()
    
    def create_header(self, layout):
        """Create keyboard header with controls."""
        header_frame = QFrame()
        header_frame.setFixedHeight(40)
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                margin-bottom: 5px;
            }
        """)
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        title_label = QLabel("Virtual Keyboard")
        title_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #333; border: none;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Layout switch buttons
        self.qwerty_btn = self.create_header_button("ABC", self.show_qwerty_layout)
        self.numbers_btn = self.create_header_button("123", self.show_numbers_layout)
        self.symbols_btn = self.create_header_button("#+=", self.show_symbols_layout)
        
        header_layout.addWidget(self.qwerty_btn)
        header_layout.addWidget(self.numbers_btn)
        header_layout.addWidget(self.symbols_btn)
        
        # Close button
        close_btn = self.create_header_button("×", self.hide_keyboard)
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff4444;
                color: white;
                border: none;
                border-radius: 15px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #ff6666;
            }
            QPushButton:pressed {
                background-color: #cc3333;
            }
        """)
        header_layout.addWidget(close_btn)
        
        layout.addWidget(header_frame)
    
    def create_header_button(self, text: str, callback) -> QPushButton:
        """Create a header button with proper focus handling."""
        btn = QPushButton(text)
        btn.setFixedSize(40, 30)
        btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # FIXED: No focus
        
        # FIXED: Use custom click handling
        btn.mousePressEvent = lambda event: self.header_button_pressed(btn, callback, event)
        
        btn.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
            QPushButton:pressed {
                background-color: #007acc;
                color: white;
            }
        """)
        
        return btn
    
    def header_button_pressed(self, button: QPushButton, callback, event):
        """Handle header button press without focus changes."""
        button.setDown(True)
        QTimer.singleShot(100, lambda: (button.setDown(False), callback()))
        event.accept()
    
    def create_keyboard_layouts(self, layout):
        """Create all keyboard layout containers."""
        self.layout_container = QWidget()
        self.layout_stack = QVBoxLayout(self.layout_container)
        self.layout_stack.setContentsMargins(0, 0, 0, 0)
        
        self.qwerty_widget = self.create_qwerty_layout()
        self.numbers_widget = self.create_numbers_layout()
        self.symbols_widget = self.create_symbols_layout()
        
        self.layout_stack.addWidget(self.qwerty_widget)
        self.layout_stack.addWidget(self.numbers_widget)
        self.layout_stack.addWidget(self.symbols_widget)
        
        layout.addWidget(self.layout_container)
    
    def create_qwerty_layout(self) -> QWidget:
        """Create QWERTY keyboard layout."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(3)
        
        # Row 1: Numbers
        row1 = QHBoxLayout()
        number_keys = "1234567890"
        for char in number_keys:
            key = KeyboardKey(char, char, "normal")
            key.key_pressed.connect(self.on_key_press)
            self.all_keys.append(key)
            row1.addWidget(key)
        
        backspace_key = KeyboardKey("⌫", "\b", "special")
        backspace_key.key_pressed.connect(self.on_backspace)
        backspace_key.key_held.connect(self.on_backspace)
        row1.addWidget(backspace_key)
        
        layout.addLayout(row1)
        
        # Row 2: QWERTYUIOP
        row2 = QHBoxLayout()
        qwerty_row1 = "qwertyuiop"
        for char in qwerty_row1:
            key = KeyboardKey(char.upper(), char, "normal")
            key.key_pressed.connect(self.on_key_press)
            self.all_keys.append(key)
            row2.addWidget(key)
        
        layout.addLayout(row2)
        
        # Row 3: ASDFGHJKL
        row3 = QHBoxLayout()
        qwerty_row2 = "asdfghjkl"
        for char in qwerty_row2:
            key = KeyboardKey(char.upper(), char, "normal")
            key.key_pressed.connect(self.on_key_press)
            self.all_keys.append(key)
            row3.addWidget(key)
        
        layout.addLayout(row3)
        
        # Row 4: Shift, ZXCVBNM, Enter
        row4 = QHBoxLayout()
        
        shift_key = KeyboardKey("⇧", "shift", "modifier")
        shift_key.setCheckable(True)
        shift_key.key_pressed.connect(self.on_shift_press)
        self.shift_keys.append(shift_key)
        row4.addWidget(shift_key)
        
        qwerty_row3 = "zxcvbnm"
        for char in qwerty_row3:
            key = KeyboardKey(char.upper(), char, "normal")
            key.key_pressed.connect(self.on_key_press)
            self.all_keys.append(key)
            row4.addWidget(key)
        
        enter_key = KeyboardKey("⏎", "\n", "modifier")
        enter_key.key_pressed.connect(self.on_enter)
        row4.addWidget(enter_key)
        
        layout.addLayout(row4)
        
        # Row 5: Space and punctuation
        row5 = QHBoxLayout()
        
        punctuation = [",", ".", "?", "!", "'"]
        for char in punctuation:
            key = KeyboardKey(char, char, "special")
            key.key_pressed.connect(self.on_key_press)
            row5.addWidget(key)
        
        space_key = KeyboardKey("Space", " ", "space")
        space_key.key_pressed.connect(self.on_key_press)
        row5.addWidget(space_key)
        
        more_punct = [":", ";", "@", "#"]
        for char in more_punct:
            key = KeyboardKey(char, char, "special")
            key.key_pressed.connect(self.on_key_press)
            row5.addWidget(key)
        
        layout.addLayout(row5)
        
        return widget
    
    def create_numbers_layout(self) -> QWidget:
        """Create numbers layout."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(3)
        
        numbers = [
            ["1", "2", "3"],
            ["4", "5", "6"], 
            ["7", "8", "9"],
            [".", "0", "⌫"]
        ]
        
        for row in numbers:
            row_layout = QHBoxLayout()
            for char in row:
                if char == "⌫":
                    key = KeyboardKey(char, "\b", "special")
                    key.key_pressed.connect(self.on_backspace)
                    key.key_held.connect(self.on_backspace)
                else:
                    key = KeyboardKey(char, char, "normal")
                    key.key_pressed.connect(self.on_key_press)
                
                row_layout.addWidget(key)
            layout.addLayout(row_layout)
        
        # Symbols row
        symbols_row = QHBoxLayout()
        symbols = ["+", "-", "*", "/", "=", "(", ")", "%"]
        for char in symbols:
            key = KeyboardKey(char, char, "special")
            key.key_pressed.connect(self.on_key_press)
            symbols_row.addWidget(key)
        
        layout.addLayout(symbols_row)
        
        # Space and Enter
        bottom_row = QHBoxLayout()
        
        space_key = KeyboardKey("Space", " ", "space")
        space_key.key_pressed.connect(self.on_key_press)
        bottom_row.addWidget(space_key)
        
        enter_key = KeyboardKey("⏎", "\n", "modifier")
        enter_key.key_pressed.connect(self.on_enter)
        bottom_row.addWidget(enter_key)
        
        layout.addLayout(bottom_row)
        
        return widget
    
    def create_symbols_layout(self) -> QWidget:
        """Create symbols layout."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(3)
        
        symbol_rows = [
            ["!", "@", "#", "$", "%", "^", "&", "*"],
            ["(", ")", "[", "]", "{", "}", "<", ">"],
            ["+", "-", "=", "_", "|", "\\", "/", "?"],
            ["~", "`", "'", '"', ":", ";", ",", "."]
        ]
        
        for row in symbol_rows:
            row_layout = QHBoxLayout()
            for char in row:
                key = KeyboardKey(char, char, "special")
                key.key_pressed.connect(self.on_key_press)
                row_layout.addWidget(key)
            layout.addLayout(row_layout)
        
        # Bottom row
        bottom_row = QHBoxLayout()
        
        backspace_key = KeyboardKey("⌫", "\b", "special")
        backspace_key.key_pressed.connect(self.on_backspace)
        backspace_key.key_held.connect(self.on_backspace)
        bottom_row.addWidget(backspace_key)
        
        space_key = KeyboardKey("Space", " ", "space")
        space_key.key_pressed.connect(self.on_key_press)
        bottom_row.addWidget(space_key)
        
        enter_key = KeyboardKey("⏎", "\n", "modifier")
        enter_key.key_pressed.connect(self.on_enter)
        bottom_row.addWidget(enter_key)
        
        layout.addLayout(bottom_row)
        
        return widget
    
    def show_qwerty_layout(self):
        """Show QWERTY layout."""
        self.current_layout = "qwerty"
        self.qwerty_widget.setVisible(True)
        self.numbers_widget.setVisible(False)
        self.symbols_widget.setVisible(False)
        self.update_layout_buttons()
    
    def show_numbers_layout(self):
        """Show numbers layout."""
        self.current_layout = "numbers"
        self.qwerty_widget.setVisible(False)
        self.numbers_widget.setVisible(True)
        self.symbols_widget.setVisible(False)
        self.update_layout_buttons()
    
    def show_symbols_layout(self):
        """Show symbols layout."""
        self.current_layout = "symbols"
        self.qwerty_widget.setVisible(False)
        self.numbers_widget.setVisible(False)
        self.symbols_widget.setVisible(True)
        self.update_layout_buttons()
    
    def update_layout_buttons(self):
        """Update layout button states."""
        self.qwerty_btn.setStyleSheet(self.get_layout_button_style(self.current_layout == "qwerty"))
        self.numbers_btn.setStyleSheet(self.get_layout_button_style(self.current_layout == "numbers"))
        self.symbols_btn.setStyleSheet(self.get_layout_button_style(self.current_layout == "symbols"))
    
    def get_layout_button_style(self, active: bool) -> str:
        """Get styling for layout buttons."""
        if active:
            return """
                QPushButton {
                    background-color: #007acc;
                    color: white;
                    border: 1px solid #005fa3;
                    border-radius: 4px;
                    font-size: 10px;
                    font-weight: bold;
                }
            """
        else:
            return """
                QPushButton {
                    background-color: #e0e0e0;
                    border: 1px solid #c0c0c0;
                    border-radius: 4px;
                    font-size: 10px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
            """
    
    def on_key_press(self, key_value: str):
        """Handle key press."""
        if key_value.isalpha():
            if self.shift_pressed or self.caps_lock:
                key_value = key_value.upper()
            else:
                key_value = key_value.lower()
            
            if self.shift_pressed and not self.caps_lock:
                self.shift_pressed = False
                self.update_shift_keys()
        
        self.text_entered.emit(key_value)
        self.key_pressed.emit(key_value)
    
    def on_shift_press(self, key_value: str):
        """Handle shift key press."""
        self.shift_pressed = not self.shift_pressed
        self.update_shift_keys()
        self.update_letter_case()
    
    def on_backspace(self):
        """Handle backspace press."""
        self.backspace_pressed.emit()
        self.text_entered.emit("\b")
    
    def on_enter(self):
        """Handle enter press."""
        self.enter_pressed.emit()
        self.text_entered.emit("\n")
    
    def update_shift_keys(self):
        """Update shift key visual state."""
        for shift_key in self.shift_keys:
            shift_key.setChecked(self.shift_pressed)
    
    def update_letter_case(self):
        """Update letter key displays."""
        show_upper = self.shift_pressed or self.caps_lock
        
        for key in self.all_keys:
            if key.key_value.isalpha():
                if show_upper:
                    key.setText(key.key_value.upper())
                else:
                    key.setText(key.key_value.lower())
    
    def hide_keyboard(self):
        """Hide the keyboard."""
        self.user_initiated_hide = True
        self.hide()
        self.keyboard_hidden.emit()
        logger.debug("Keyboard hidden by user")
    
    def apply_keyboard_styling(self):
        """Apply overall keyboard styling."""
        self.setStyleSheet("""
            VirtualKeyboard {
                background-color: #f8f8f8;
                border: 2px solid #d0d0d0;
                border-radius: 12px;
            }
        """)
        self.setFixedSize(800, 320)
    
    def showEvent(self, event):
        """FIXED: Handle show event without stealing focus or disrupting window state."""
        super().showEvent(event)
        
        # FIXED: Just position, don't mess with focus or activation
        if self.parent():
            parent_rect = self.parent().geometry()
            x = parent_rect.x() + (parent_rect.width() - self.width()) // 2
            y = parent_rect.y() + parent_rect.height() - self.height() - 50
            self.move(x, y)
        
        # Reset user hide flag
        self.user_initiated_hide = False
        
        logger.debug("Virtual keyboard shown and positioned")
    
    def hideEvent(self, event):
        """Handle hide event."""
        super().hideEvent(event)
        
        # Only emit signal if this was user-initiated
        if hasattr(self, 'user_initiated_hide') and self.user_initiated_hide:
            logger.debug("Keyboard hidden by user action")
        else:
            logger.debug("Keyboard hidden programmatically")
    
    def mousePressEvent(self, event):
        """FIXED: Handle mouse press without changing focus."""
        # Accept the event but don't change focus or call super()
        event.accept()
    
    def focusInEvent(self, event):
        """FIXED: Ignore focus events to prevent stealing focus."""
        # Don't accept focus - ignore the event
        event.ignore()
    
    def focusOutEvent(self, event):
        """FIXED: Ignore focus out events."""
        # Don't handle focus out
        event.ignore()
