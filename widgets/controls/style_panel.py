"""Style panel for customizing widget themes and appearance."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSlider, 
    QPushButton, QColorDialog
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QGraphicsDropShadowEffect

from ...constants import STYLE_PANEL_SIZE, AVAILABLE_THEMES


class StylePanel(QWidget):
    """Panel for customizing widget styles."""
    
    style_changed = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(*STYLE_PANEL_SIZE)
        self.setStyleSheet("""
            StylePanel {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(30, 30, 35, 250),
                    stop:1 rgba(20, 20, 25, 240)
                );
                border-radius: 20px;
                border: 2px solid rgba(138, 43, 226, 0.6);
            }
        """)
        self.setup_ui()
        self.hide()
        
        # Add purple glow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(138, 43, 226, 150))
        shadow.setOffset(0, 0)
        self.setGraphicsEffect(shadow)
    
    def setup_ui(self):
        """Setup the style panel UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Title with icon
        title_layout = QHBoxLayout()
        title_icon = QLabel("🎨")
        title_icon.setFont(QFont("Segoe UI Emoji", 20))
        title_layout.addWidget(title_icon)
        
        title = QLabel("Style Settings")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        # Theme selector
        self._add_theme_selector(layout)
        
        # Transparency control
        self._add_transparency_control(layout)
        
        # Accent color picker
        self._add_color_picker(layout)
        
        # Font size control
        self._add_font_size_control(layout)
        
        layout.addStretch()
        
        # Close button
        close_button = QPushButton("✕ Close Panel")
        close_button.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.15);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 15px;
                padding: 12px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.25);
                border: 2px solid rgba(255, 255, 255, 0.5);
            }
        """)
        close_button.clicked.connect(self.hide)
        layout.addWidget(close_button)
    
    def _add_theme_selector(self, layout):
        """Add theme selector widget."""
        theme_container = QWidget()
        theme_layout = QVBoxLayout(theme_container)
        theme_layout.setSpacing(8)
        
        theme_label = QLabel("Theme:")
        theme_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        theme_layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(AVAILABLE_THEMES)
        self.theme_combo.setStyleSheet(self._get_combo_style())
        self.theme_combo.currentTextChanged.connect(self.emit_style_change)
        theme_layout.addWidget(self.theme_combo)
        layout.addWidget(theme_container)
    
    def _add_transparency_control(self, layout):
        """Add transparency slider control."""
        transparency_container = QWidget()
        transparency_layout = QVBoxLayout(transparency_container)
        transparency_layout.setSpacing(8)
        
        transparency_header = QHBoxLayout()
        transparency_label = QLabel("Transparency:")
        transparency_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        transparency_header.addWidget(transparency_label)
        
        self.transparency_value = QLabel("86%")
        self.transparency_value.setStyleSheet("color: #8A2BE2; font-size: 12px; font-weight: bold;")
        transparency_header.addWidget(self.transparency_value)
        transparency_layout.addLayout(transparency_header)
        
        self.transparency_slider = QSlider(Qt.Orientation.Horizontal)
        self.transparency_slider.setRange(100, 255)
        self.transparency_slider.setValue(220)
        self.transparency_slider.setStyleSheet(self._get_slider_style())
        self.transparency_slider.valueChanged.connect(self.update_transparency_label)
        self.transparency_slider.valueChanged.connect(self.emit_style_change)
        transparency_layout.addWidget(self.transparency_slider)
        layout.addWidget(transparency_container)
    
    def _add_color_picker(self, layout):
        """Add accent color picker."""
        color_container = QWidget()
        color_layout = QVBoxLayout(color_container)
        color_layout.setSpacing(8)
        
        color_label = QLabel("Accent Color:")
        color_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        color_layout.addWidget(color_label)
        
        self.accent_color = QColor(0, 212, 170)
        self.color_button = QPushButton("Choose Color")
        self.update_color_button()
        self.color_button.clicked.connect(self.choose_color)
        color_layout.addWidget(self.color_button)
        layout.addWidget(color_container)
    
    def _add_font_size_control(self, layout):
        """Add font size slider control."""
        font_container = QWidget()
        font_layout = QVBoxLayout(font_container)
        font_layout.setSpacing(8)
        
        font_header = QHBoxLayout()
        font_label = QLabel("Font Size:")
        font_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        font_header.addWidget(font_label)
        
        self.font_value = QLabel("14px")
        self.font_value.setStyleSheet("color: #8A2BE2; font-size: 12px; font-weight: bold;")
        font_header.addWidget(self.font_value)
        font_layout.addLayout(font_header)
        
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setRange(10, 20)
        self.font_slider.setValue(14)
        self.font_slider.setStyleSheet(self._get_slider_style())
        self.font_slider.valueChanged.connect(self.update_font_label)
        self.font_slider.valueChanged.connect(self.emit_style_change)
        font_layout.addWidget(self.font_slider)
        layout.addWidget(font_container)
        
        # Initialize labels
        self.update_transparency_label()
        self.update_font_label()
    
    def _get_combo_style(self):
        """Get combobox stylesheet."""
        return """
            QComboBox {
                background: rgba(255, 255, 255, 0.15);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 12px;
                padding: 12px 16px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            QComboBox:hover {
                border: 2px solid #8A2BE2;
                background: rgba(255, 255, 255, 0.2);
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 8px solid white;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background: rgba(40, 40, 45, 250);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 12px;
                color: white;
                selection-background-color: #8A2BE2;
                padding: 5px;
            }
        """
    
    def _get_slider_style(self):
        """Get slider stylesheet."""
        return """
            QSlider::groove:horizontal {
                border: 1px solid rgba(255, 255, 255, 0.3);
                height: 8px;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 255, 255, 0.1),
                    stop:1 rgba(138, 43, 226, 0.3)
                );
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8A2BE2,
                    stop:1 #6A1B9A
                );
                border: 3px solid #4A148C;
                width: 22px;
                margin: -8px 0;
                border-radius: 11px;
            }
            QSlider::handle:horizontal:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #9A32CD,
                    stop:1 #7A2BAA
                );
            }
        """
    
    def update_transparency_label(self):
        """Update transparency percentage label."""
        value = self.transparency_slider.value()
        percentage = int((value / 255) * 100)
        self.transparency_value.setText(f"{percentage}%")
    
    def update_font_label(self):
        """Update font size label."""
        value = self.font_slider.value()
        self.font_value.setText(f"{value}px")
    
    def update_color_button(self):
        """Update color button appearance based on selected color."""
        color = self.accent_color
        self.color_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba({color.red()}, {color.green()}, {color.blue()}, 0.8),
                    stop:1 rgba({max(0, color.red()-30)}, {max(0, color.green()-30)}, {max(0, color.blue()-30)}, 0.9)
                );
                border: 2px solid rgba({color.red()}, {color.green()}, {color.blue()}, 0.6);
                border-radius: 12px;
                padding: 12px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba({color.red()}, {color.green()}, {color.blue()}, 1.0),
                    stop:1 rgba({max(0, color.red()-20)}, {max(0, color.green()-20)}, {max(0, color.blue()-20)}, 1.0)
                );
            }}
        """)
    
    def choose_color(self):
        """Open color picker dialog."""
        color = QColorDialog.getColor(self.accent_color, self)
        if color.isValid():
            self.accent_color = color
            self.update_color_button()
            self.emit_style_change()
    
    def emit_style_change(self):
        """Emit style change signal with current values."""
        style_data = {
            'theme': self.theme_combo.currentText(),
            'transparency': self.transparency_slider.value(),
            'accent_color': self.accent_color,
            'font_size': self.font_slider.value()
        }
        self.style_changed.emit(style_data)
