"""Settings panel for configuring application preferences."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, 
    QCheckBox, QLineEdit, QComboBox, QPushButton
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor

from ...constants import SETTINGS_PANEL_SIZE, AVAILABLE_THEMES


class SettingsPanel(QWidget):
    """Comprehensive settings panel for the planner."""
    
    settings_changed = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(*SETTINGS_PANEL_SIZE)
        self.setStyleSheet("""
            SettingsPanel {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(25, 25, 35, 250),
                    stop:1 rgba(15, 15, 25, 240)
                );
                border-radius: 20px;
                border: 2px solid rgba(70, 130, 180, 0.6);
            }
        """)
        self.settings = {
            'auto_save': True,
            'save_interval': 30,
            'grid_size': 40,
            'animation_speed': 250,
            'fullscreen_on_start': True,
            'show_seconds': False,
            'weather_location': 'London',
            'temperature_unit': 'Celsius',
            '24_hour_format': True,
            'theme_on_start': 'Dark Glass'
        }
        self.setup_ui()
        self.hide()
        
        # Add blue glow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(70, 130, 180, 150))
        shadow.setOffset(0, 0)
        self.setGraphicsEffect(shadow)
    
    def setup_ui(self):
        """Setup the settings panel UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Title with icon
        title_layout = QHBoxLayout()
        title_icon = QLabel("⚙️")
        title_icon.setFont(QFont("Segoe UI Emoji", 20))
        title_layout.addWidget(title_icon)
        
        title = QLabel("Settings")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        # Create scrollable area for settings
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(self._get_scrollbar_style())
        
        settings_widget = QWidget()
        settings_layout = QVBoxLayout(settings_widget)
        settings_layout.setSpacing(15)
        
        # Add setting sections
        self._add_general_settings(settings_layout)
        self._add_clock_settings(settings_layout)
        self._add_weather_settings(settings_layout)
        
        settings_layout.addStretch()
        
        scroll_area.setWidget(settings_widget)
        layout.addWidget(scroll_area)
        
        # Add control buttons
        self._add_control_buttons(layout)
    
    def _add_general_settings(self, layout):
        """Add general settings section."""
        general_title = QLabel("General")
        general_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        general_title.setStyleSheet("color: #4682B4; margin-bottom: 5px;")
        layout.addWidget(general_title)
        
        # Auto-save checkbox
        self.auto_save_cb = QCheckBox("Enable auto-save")
        self.auto_save_cb.setChecked(self.settings['auto_save'])
        self.auto_save_cb.setStyleSheet(self._get_checkbox_style())
        self.auto_save_cb.toggled.connect(self.on_setting_changed)
        layout.addWidget(self.auto_save_cb)
        
        # Save interval
        save_interval_layout = QHBoxLayout()
        save_interval_label = QLabel("Save interval (seconds):")
        save_interval_label.setStyleSheet("color: white; font-size: 12px;")
        save_interval_layout.addWidget(save_interval_label)
        
        self.save_interval_spin = QLineEdit(str(self.settings['save_interval']))
        self.save_interval_spin.setFixedWidth(60)
        self.save_interval_spin.setStyleSheet(self._get_input_style())
        self.save_interval_spin.textChanged.connect(self.on_setting_changed)
        save_interval_layout.addWidget(self.save_interval_spin)
        save_interval_layout.addStretch()
        layout.addLayout(save_interval_layout)
        
        # Grid size
        grid_layout = QHBoxLayout()
        grid_label = QLabel("Grid size:")
        grid_label.setStyleSheet("color: white; font-size: 12px;")
        grid_layout.addWidget(grid_label)
        
        self.grid_size_spin = QLineEdit(str(self.settings['grid_size']))
        self.grid_size_spin.setFixedWidth(60)
        self.grid_size_spin.setStyleSheet(self._get_input_style())
        self.grid_size_spin.textChanged.connect(self.on_setting_changed)
        grid_layout.addWidget(self.grid_size_spin)
        grid_layout.addStretch()
        layout.addLayout(grid_layout)
        
        # Fullscreen on start
        self.fullscreen_cb = QCheckBox("Start in fullscreen")
        self.fullscreen_cb.setChecked(self.settings['fullscreen_on_start'])
        self.fullscreen_cb.setStyleSheet(self._get_checkbox_style())
        self.fullscreen_cb.toggled.connect(self.on_setting_changed)
        layout.addWidget(self.fullscreen_cb)
        
        # Default theme
        theme_layout = QHBoxLayout()
        theme_label = QLabel("Default theme:")
        theme_label.setStyleSheet("color: white; font-size: 12px;")
        theme_layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(AVAILABLE_THEMES)
        self.theme_combo.setCurrentText(self.settings['theme_on_start'])
        self.theme_combo.setStyleSheet(self._get_combo_style())
        self.theme_combo.currentTextChanged.connect(self.on_setting_changed)
        theme_layout.addWidget(self.theme_combo)
        layout.addLayout(theme_layout)
        
        # Animation speed
        anim_layout = QHBoxLayout()
        anim_label = QLabel("Animation speed (ms):")
        anim_label.setStyleSheet("color: white; font-size: 12px;")
        anim_layout.addWidget(anim_label)
        
        self.animation_spin = QLineEdit(str(self.settings['animation_speed']))
        self.animation_spin.setFixedWidth(60)
        self.animation_spin.setStyleSheet(self._get_input_style())
        self.animation_spin.textChanged.connect(self.on_setting_changed)
        anim_layout.addWidget(self.animation_spin)
        anim_layout.addStretch()
        layout.addLayout(anim_layout)
    
    def _add_clock_settings(self, layout):
        """Add clock and date settings section."""
        clock_title = QLabel("Clock & Date")
        clock_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        clock_title.setStyleSheet("color: #4682B4; margin: 15px 0 5px 0;")
        layout.addWidget(clock_title)
        
        # Show seconds
        self.show_seconds_cb = QCheckBox("Show seconds")
        self.show_seconds_cb.setChecked(self.settings['show_seconds'])
        self.show_seconds_cb.setStyleSheet(self._get_checkbox_style())
        self.show_seconds_cb.toggled.connect(self.on_setting_changed)
        layout.addWidget(self.show_seconds_cb)
        
        # 24-hour format
        self.hour_format_cb = QCheckBox("24-hour format")
        self.hour_format_cb.setChecked(self.settings['24_hour_format'])
        self.hour_format_cb.setStyleSheet(self._get_checkbox_style())
        self.hour_format_cb.toggled.connect(self.on_setting_changed)
        layout.addWidget(self.hour_format_cb)
    
    def _add_weather_settings(self, layout):
        """Add weather settings section."""
        weather_title = QLabel("Weather")
        weather_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        weather_title.setStyleSheet("color: #4682B4; margin: 15px 0 5px 0;")
        layout.addWidget(weather_title)
        
        # Location
        location_layout = QHBoxLayout()
        location_label = QLabel("Location:")
        location_label.setStyleSheet("color: white; font-size: 12px;")
        location_layout.addWidget(location_label)
        
        self.location_input = QLineEdit(self.settings['weather_location'])
        self.location_input.setStyleSheet(self._get_input_style())
        self.location_input.textChanged.connect(self.on_setting_changed)
        location_layout.addWidget(self.location_input)
        layout.addLayout(location_layout)
        
        # Temperature unit
        temp_layout = QHBoxLayout()
        temp_label = QLabel("Temperature:")
        temp_label.setStyleSheet("color: white; font-size: 12px;")
        temp_layout.addWidget(temp_label)
        
        self.temp_combo = QComboBox()
        self.temp_combo.addItems(["Celsius", "Fahrenheit"])
        self.temp_combo.setCurrentText(self.settings['temperature_unit'])
        self.temp_combo.setStyleSheet(self._get_combo_style())
        self.temp_combo.currentTextChanged.connect(self.on_setting_changed)
        temp_layout.addWidget(self.temp_combo)
        layout.addLayout(temp_layout)
    
    def _add_control_buttons(self, layout):
        """Add control buttons to the panel."""
        button_layout = QHBoxLayout()
        
        # Reset to defaults
        reset_button = QPushButton("Reset Defaults")
        reset_button.setStyleSheet("""
            QPushButton {
                background: rgba(255, 69, 0, 0.8);
                border: 2px solid rgba(255, 69, 0, 0.6);
                border-radius: 12px;
                padding: 10px 15px;
                color: white;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(255, 69, 0, 1.0);
            }
        """)
        reset_button.clicked.connect(self.reset_defaults)
        button_layout.addWidget(reset_button)
        
        button_layout.addStretch()
        
        # Close button
        close_button = QPushButton("✕ Close")
        close_button.setStyleSheet("""
            QPushButton {
                background: rgba(70, 130, 180, 0.8);
                border: 2px solid rgba(70, 130, 180, 0.6);
                border-radius: 12px;
                padding: 10px 20px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(70, 130, 180, 1.0);
            }
        """)
        close_button.clicked.connect(self.hide)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
    
    def _get_scrollbar_style(self):
        """Get scrollbar stylesheet."""
        return """
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 0.1);
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: rgba(70, 130, 180, 0.8);
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(70, 130, 180, 1.0);
            }
        """
    
    def _get_checkbox_style(self):
        """Get checkbox stylesheet."""
        return """
            QCheckBox {
                color: white;
                font-size: 13px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }
            QCheckBox::indicator:unchecked {
                background: rgba(255, 255, 255, 0.1);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
            }
            QCheckBox::indicator:checked {
                background: #4682B4;
                border: 2px solid #4682B4;
                border-radius: 8px;
            }
            QCheckBox::indicator:hover {
                border: 2px solid #4682B4;
            }
        """
    
    def _get_input_style(self):
        """Get input field stylesheet."""
        return """
            QLineEdit {
                background: rgba(255, 255, 255, 0.1);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 6px 10px;
                color: white;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid #4682B4;
            }
        """
    
    def _get_combo_style(self):
        """Get combobox stylesheet."""
        return """
            QComboBox {
                background: rgba(255, 255, 255, 0.1);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 6px 10px;
                color: white;
                font-size: 12px;
            }
            QComboBox:hover {
                border: 2px solid #4682B4;
            }
            QComboBox::drop-down {
                border: none;
                width: 25px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid white;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                background: rgba(30, 30, 40, 250);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                color: white;
                selection-background-color: #4682B4;
            }
        """
    
    def on_setting_changed(self):
        """Handle setting changes and validate values."""
        # Update settings dictionary
        self.settings['auto_save'] = self.auto_save_cb.isChecked()
        
        try:
            self.settings['save_interval'] = max(5, int(self.save_interval_spin.text()))
        except ValueError:
            self.settings['save_interval'] = 30
        
        try:
            self.settings['grid_size'] = max(10, int(self.grid_size_spin.text()))
        except ValueError:
            self.settings['grid_size'] = 40
        
        try:
            self.settings['animation_speed'] = max(50, int(self.animation_spin.text()))
        except ValueError:
            self.settings['animation_speed'] = 250
        
        self.settings['fullscreen_on_start'] = self.fullscreen_cb.isChecked()
        self.settings['theme_on_start'] = self.theme_combo.currentText()
        self.settings['show_seconds'] = self.show_seconds_cb.isChecked()
        self.settings['24_hour_format'] = self.hour_format_cb.isChecked()
        self.settings['weather_location'] = self.location_input.text()
        self.settings['temperature_unit'] = self.temp_combo.currentText()
        
        # Emit signal
        self.settings_changed.emit(self.settings)
    
    def reset_defaults(self):
        """Reset all settings to default values."""
        from ...constants import DEFAULT_SETTINGS
        
        # Update UI elements
        self.auto_save_cb.setChecked(DEFAULT_SETTINGS['auto_save'])
        self.save_interval_spin.setText(str(DEFAULT_SETTINGS['save_interval']))
        self.grid_size_spin.setText(str(DEFAULT_SETTINGS['grid_size']))
        self.fullscreen_cb.setChecked(DEFAULT_SETTINGS['fullscreen_on_start'])
        self.theme_combo.setCurrentText(DEFAULT_SETTINGS['theme_on_start'])
        self.show_seconds_cb.setChecked(DEFAULT_SETTINGS['show_seconds'])
        self.hour_format_cb.setChecked(DEFAULT_SETTINGS['24_hour_format'])
        self.location_input.setText(DEFAULT_SETTINGS['weather_location'])
        self.temp_combo.setCurrentText(DEFAULT_SETTINGS['temperature_unit'])
        self.animation_spin.setText(str(DEFAULT_SETTINGS['animation_speed']))
        
        # Update settings and emit signal
        self.settings = DEFAULT_SETTINGS.copy()
        self.settings_changed.emit(self.settings)
    
    def get_settings(self):
        """Get current settings."""
        return self.settings.copy()
    
    def load_settings(self, settings_dict):
        """Load settings from external source and update UI."""
        self.settings.update(settings_dict)
        # Update UI to reflect loaded settings
        self.auto_save_cb.setChecked(self.settings['auto_save'])
        self.save_interval_spin.setText(str(self.settings['save_interval']))
        self.grid_size_spin.setText(str(self.settings['grid_size']))
        self.fullscreen_cb.setChecked(self.settings['fullscreen_on_start'])
        self.theme_combo.setCurrentText(self.settings['theme_on_start'])
        self.show_seconds_cb.setChecked(self.settings['show_seconds'])
        self.hour_format_cb.setChecked(self.settings['24_hour_format'])
        self.location_input.setText(self.settings['weather_location'])
        self.temp_combo.setCurrentText(self.settings['temperature_unit'])
        self.animation_spin.setText(str(self.settings['animation_speed']))
