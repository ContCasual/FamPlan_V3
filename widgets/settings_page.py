"""Fixed settings page with live updates and proper dark mode support."""

import json
import os
import sys
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QScrollArea, QComboBox, QSlider, QCheckBox, QLineEdit, QSpinBox,
    QFileDialog, QMessageBox, QSizePolicy, QGridLayout
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt, pyqtSignal, QStandardPaths, QTimer

# Setup logging for better error tracking
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SettingsSection(QFrame):
    """A themed section container for settings groups."""
    
    def __init__(self, title):
        super().__init__()
        self.title = title
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the section UI."""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        # Section title
        self.title_label = QLabel(self.title)
        self.title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(self.title_label)
        
        # Content area
        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(12)
        layout.addLayout(self.content_layout)
        
    def add_setting_row(self, label_text, control_widget, description=None):
        """Add a setting row with label and control."""
        row_layout = QHBoxLayout()
        row_layout.setSpacing(15)
        
        # Label column
        label_column = QVBoxLayout()
        label = QLabel(label_text)
        label.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        label_column.addWidget(label)
        
        if description:
            desc_label = QLabel(description)
            desc_label.setFont(QFont("Segoe UI", 10))
            desc_label.setWordWrap(True)
            desc_label.setObjectName("description_label")
            label_column.addWidget(desc_label)
        
        label_column.addStretch()
        
        # Control column
        control_column = QVBoxLayout()
        control_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        control_column.addWidget(control_widget)
        control_column.addStretch()
        
        row_layout.addLayout(label_column, 2)
        row_layout.addLayout(control_column, 1)
        
        row_layout.setContentsMargins(5, 10, 5, 10)
        self.content_layout.addLayout(row_layout)
        
        # Add separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setObjectName("separator")
        self.content_layout.addWidget(separator)


class SettingsPage(QWidget):
    """Settings page with live updates and proper dark mode support."""
    
    # Signals
    theme_changed = pyqtSignal(bool)  # is_dark_mode
    kiosk_mode_changed = pyqtSignal(bool)
    auto_save_changed = pyqtSignal(bool)
    settings_saved = pyqtSignal(dict)
    website_selection_changed = pyqtSignal(dict)
    font_size_changed = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.settings_file = self.get_settings_file_path()
        self.current_settings = self.load_settings()
        self.website_checkboxes = {}
        self.is_dark_mode = self.current_settings.get("theme_mode", 0) == 0
        self.setup_ui()
        self.apply_current_theme()
        
        # Auto-save timer
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.auto_save_settings)
        self.auto_save_timer.setSingleShot(True)
        
    def get_settings_file_path(self) -> Path:
        """Get the settings file path with enhanced error handling."""
        try:
            # Try to get the standard app data location
            app_data = QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppDataLocation
            )
            if not app_data:
                raise RuntimeError("Could not determine app data location")
                
        except Exception as e:
            logger.warning(f"Could not get standard app data location: {e}")
            # Fallback to user home directory
            app_data = str(Path.home() / ".local" / "share")
        
        try:
            settings_dir = Path(app_data) / "FamPlan"
            settings_dir.mkdir(parents=True, exist_ok=True)
            settings_file = settings_dir / "settings.json"
            
            # Test if we can write to this location
            test_file = settings_dir / ".write_test"
            try:
                with open(test_file, 'w') as f:
                    f.write("test")
                test_file.unlink()
            except Exception:
                # If we can't write to the standard location, use current directory
                logger.warning(f"Cannot write to {settings_dir}, using current directory")
                settings_file = Path("./famplan_settings.json")
                
            logger.info(f"Settings file path: {settings_file}")
            return settings_file
            
        except Exception as e:
            logger.error(f"Error determining settings file path: {e}")
            # Final fallback
            return Path("./famplan_settings.json")
        
    def setup_ui(self):
        """Setup the settings page UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Page header
        self.create_header(layout)
        
        # Scrollable content
        self.create_content(layout)
        
    def create_header(self, layout):
        """Create page header with title and controls."""
        header_layout = QHBoxLayout()
        
        # Title
        self.title_label = QLabel("Settings")
        self.title_label.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        self.title_label.setObjectName("main_title")
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # Control buttons
        # Import button
        self.import_btn = QPushButton("Import")
        self.import_btn.setFixedSize(80, 35)
        self.import_btn.setObjectName("header_button")
        self.import_btn.clicked.connect(self.import_settings)
        header_layout.addWidget(self.import_btn)
        
        # Export button
        self.export_btn = QPushButton("Export")
        self.export_btn.setFixedSize(80, 35)
        self.export_btn.setObjectName("header_button")
        self.export_btn.clicked.connect(self.export_settings)
        header_layout.addWidget(self.export_btn)
        
        # Save button
        self.save_btn = QPushButton("Save")
        self.save_btn.setFixedSize(80, 35)
        self.save_btn.setObjectName("save_button")
        self.save_btn.clicked.connect(self.save_settings)
        header_layout.addWidget(self.save_btn)
        
        # Reset button
        self.reset_btn = QPushButton("Reset")
        self.reset_btn.setFixedSize(80, 35)
        self.reset_btn.setObjectName("reset_button")
        self.reset_btn.clicked.connect(self.reset_to_defaults)
        header_layout.addWidget(self.reset_btn)
        
        layout.addLayout(header_layout)
    
    def create_content(self, layout):
        """Create scrollable content area."""
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameStyle(QFrame.Shape.NoFrame)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setObjectName("settings_scroll")
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)
        
        # Add all sections
        self.create_appearance_section(scroll_layout)
        self.create_shopping_websites_section(scroll_layout)
        self.create_browser_controls_section(scroll_layout)
        self.create_application_section(scroll_layout)
        self.create_data_section(scroll_layout)
        self.create_about_section(scroll_layout)
        
        scroll_layout.addStretch()
        self.scroll.setWidget(scroll_content)
        layout.addWidget(self.scroll)
    
    def create_appearance_section(self, parent_layout):
        """Create appearance settings section."""
        section = SettingsSection("Appearance")
        
        # Theme selection
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark Mode", "Light Mode", "Auto (System)"])
        self.theme_combo.setCurrentIndex(self.current_settings.get("theme_mode", 0))
        self.theme_combo.currentIndexChanged.connect(self.on_theme_changed)
        self.theme_combo.setObjectName("control_widget")
        section.add_setting_row(
            "Theme", 
            self.theme_combo,
            "Choose between dark mode, light mode, or automatic"
        )
        
        # Font size
        font_layout = QHBoxLayout()
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setMinimum(8)
        self.font_slider.setMaximum(20)
        self.font_slider.setValue(self.current_settings.get("font_size", 12))
        self.font_slider.valueChanged.connect(self.on_font_size_changed)
        self.font_slider.setObjectName("slider_widget")
        
        self.font_size_label = QLabel(f"{self.font_slider.value()}pt")
        self.font_size_label.setMinimumWidth(40)
        self.font_size_label.setObjectName("value_label")
        
        font_layout.addWidget(self.font_slider)
        font_layout.addWidget(self.font_size_label)
        
        font_widget = QWidget()
        font_widget.setLayout(font_layout)
        
        section.add_setting_row(
            "Font Size",
            font_widget,
            "Adjust the base font size for the application"
        )
        
        parent_layout.addWidget(section)
    
    def create_shopping_websites_section(self, parent_layout):
        """Create shopping websites selection section."""
        section = SettingsSection("Shopping Websites")
        
        # Description
        desc_label = QLabel("Select which shopping websites to display:")
        desc_label.setObjectName("section_description")
        section.content_layout.addWidget(desc_label)
        
        # Website checkboxes
        websites_widget = QWidget()
        websites_layout = QVBoxLayout(websites_widget)
        
        self.website_configs = {
            'sainsburys': {"name": "Sainsbury's Groceries", "color": "#ff6600"},
            'tesco': {"name": "Tesco Groceries", "color": "#00539f"},
            'asda': {"name": "ASDA Groceries", "color": "#159f3a"},
            'amazon': {"name": "Amazon UK", "color": "#ff9900"},
            'waitrose': {"name": "Waitrose", "color": "#7bb449"},
            'iceland': {"name": "Iceland", "color": "#e31e24"},
            'morrisons': {"name": "Morrisons", "color": "#494a47"}
        }
        
        for website_id, info in self.website_configs.items():
            cb = QCheckBox(info["name"])
            cb.setChecked(self.current_settings.get('websites_enabled', {}).get(website_id, False))
            cb.toggled.connect(self.on_website_changed)
            cb.setObjectName("checkbox_widget")
            self.website_checkboxes[website_id] = cb
            websites_layout.addWidget(cb)
        
        # Quick select buttons
        buttons_layout = QHBoxLayout()
        
        buttons_data = [
            ("All", self.select_all_websites),
            ("None", self.select_no_websites),
            ("Popular", self.select_popular_websites)
        ]
        
        for text, callback in buttons_data:
            btn = QPushButton(text)
            btn.setFixedSize(60, 30)
            btn.setObjectName("quick_button")
            btn.clicked.connect(callback)
            buttons_layout.addWidget(btn)
        
        buttons_layout.addStretch()
        websites_layout.addLayout(buttons_layout)
        
        section.add_setting_row(
            "Available Websites",
            websites_widget,
            "Choose which shopping sites appear in your application"
        )
        
        parent_layout.addWidget(section)
    
    def create_browser_controls_section(self, parent_layout):
        """Create browser controls section."""
        section = SettingsSection("Browser Controls")
        
        controls_widget = QWidget()
        controls_layout = QVBoxLayout(controls_widget)
        
        browser_controls = [
            ('browser_show_refresh', "Show refresh button"),
            ('browser_show_home', "Show home button"),
            ('browser_show_external', "Show external browser button"),
            ('browser_show_settings', "Show settings button")
        ]
        
        for setting_key, label in browser_controls:
            cb = QCheckBox(label)
            cb.setChecked(self.current_settings.get(setting_key, True))
            cb.toggled.connect(self.on_browser_control_changed)
            cb.setObjectName("checkbox_widget")
            setattr(self, f"{setting_key}_cb", cb)
            controls_layout.addWidget(cb)
        
        section.add_setting_row(
            "Button Visibility",
            controls_widget,
            "Choose which control buttons appear on browser widgets"
        )
        
        parent_layout.addWidget(section)
    
    def create_application_section(self, parent_layout):
        """Create application settings section."""
        section = SettingsSection("Application")
        
        # Kiosk mode
        self.kiosk_check = QCheckBox()
        self.kiosk_check.setChecked(self.current_settings.get("kiosk_mode", True))
        self.kiosk_check.toggled.connect(self.on_kiosk_changed)
        self.kiosk_check.setObjectName("checkbox_widget")
        section.add_setting_row(
            "Kiosk Mode",
            self.kiosk_check,
            "Run in fullscreen kiosk mode"
        )
        
        # Auto-save interval
        self.autosave_spin = QSpinBox()
        self.autosave_spin.setMinimum(1)
        self.autosave_spin.setMaximum(60)
        self.autosave_spin.setSuffix(" minutes")
        self.autosave_spin.setValue(self.current_settings.get("autosave_interval", 5))
        self.autosave_spin.valueChanged.connect(self.on_autosave_changed)
        self.autosave_spin.setObjectName("control_widget")
        section.add_setting_row(
            "Auto-save Interval",
            self.autosave_spin,
            "How often to automatically save data changes"
        )
        
        # Start page
        self.start_page_combo = QComboBox()
        self.start_page_combo.addItems([
            "Dashboard", "Calendar", "Tasks", "Shopping", 
            "Notes", "Weather", "Media"
        ])
        self.start_page_combo.setCurrentText(self.current_settings.get("start_page", "Dashboard"))
        self.start_page_combo.currentTextChanged.connect(self.on_start_page_changed)
        self.start_page_combo.setObjectName("control_widget")
        section.add_setting_row(
            "Default Start Page",
            self.start_page_combo,
            "Which page to show when the application starts"
        )
        
        parent_layout.addWidget(section)
    
    def create_data_section(self, parent_layout):
        """Create data and storage settings section."""
        section = SettingsSection("Data & Storage")
        
        # Data location
        data_layout = QHBoxLayout()
        self.data_path_label = QLabel(str(self.current_settings.get("data_path", "./data")))
        self.data_path_label.setObjectName("path_label")
        self.data_path_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        browse_btn = QPushButton("Browse...")
        browse_btn.setFixedSize(90, 32)
        browse_btn.setObjectName("browse_button")
        browse_btn.clicked.connect(self.browse_data_location)
        
        data_layout.addWidget(self.data_path_label, 1)
        data_layout.addSpacing(10)
        data_layout.addWidget(browse_btn)
        
        data_widget = QWidget()
        data_widget.setLayout(data_layout)
        
        section.add_setting_row(
            "Data Storage Location",
            data_widget,
            "Where to store application data files"
        )
        
        # Weather settings
        self.weather_location_input = QLineEdit(self.current_settings.get("weather_location", "London"))
        self.weather_location_input.textChanged.connect(self.on_weather_changed)
        self.weather_location_input.setObjectName("control_widget")
        section.add_setting_row(
            "Weather Location",
            self.weather_location_input,
            "Default location for weather information"
        )
        
        parent_layout.addWidget(section)
    
    def create_about_section(self, parent_layout):
        """Create about section."""
        section = SettingsSection("About")
        
        info_layout = QVBoxLayout()
        
        app_label = QLabel("Family Planner Dashboard")
        app_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        app_label.setObjectName("about_title")
        info_layout.addWidget(app_label)
        
        version_label = QLabel("Version 1.0.0")
        version_label.setObjectName("about_text")
        info_layout.addWidget(version_label)
        
        desc_label = QLabel("A unified family planning application with calendar, tasks, shopping, and browser widgets.")
        desc_label.setWordWrap(True)
        desc_label.setObjectName("about_text")
        info_layout.addWidget(desc_label)
        
        info_widget = QWidget()
        info_widget.setLayout(info_layout)
        
        section.add_setting_row(
            "Application Info",
            info_widget
        )
        
        parent_layout.addWidget(section)
    
    # Event handlers with immediate application
    def on_theme_changed(self, index):
        """Handle theme change with immediate application."""
        self.current_settings["theme_mode"] = index
        self.is_dark_mode = (index == 0)  # 0 = Dark, 1 = Light, 2 = Auto
        
        # Apply theme immediately
        self.apply_current_theme()
        
        # Emit signal for app-wide theme change
        self.theme_changed.emit(self.is_dark_mode)
        
        # Mark as unsaved
        self.mark_unsaved()
        
        print(f"Theme changed to: {'Dark' if self.is_dark_mode else 'Light'}")
    
    def on_font_size_changed(self, value):
        """Handle font size change with immediate application."""
        self.current_settings["font_size"] = value
        self.font_size_label.setText(f"{value}pt")
        
        # Apply font size immediately (you can implement this in your main app)
        self.font_size_changed.emit(value)
        
        self.mark_unsaved()
    
    def on_website_changed(self):
        """Handle website selection change."""
        websites_enabled = {}
        for website_id, cb in self.website_checkboxes.items():
            websites_enabled[website_id] = cb.isChecked()
        
        self.current_settings["websites_enabled"] = websites_enabled
        
        # Emit signal for immediate update
        self.website_selection_changed.emit(websites_enabled)
        
        self.mark_unsaved()
        print(f"Enabled websites: {[k for k, v in websites_enabled.items() if v]}")
    
    def on_browser_control_changed(self):
        """Handle browser control change."""
        self.current_settings.update({
            "browser_show_refresh": self.browser_show_refresh_cb.isChecked(),
            "browser_show_home": self.browser_show_home_cb.isChecked(),
            "browser_show_external": self.browser_show_external_cb.isChecked(),
            "browser_show_settings": self.browser_show_settings_cb.isChecked(),
        })
        
        self.mark_unsaved()
    
    def on_kiosk_changed(self, enabled):
        """Handle kiosk mode change."""
        self.current_settings["kiosk_mode"] = enabled
        self.kiosk_mode_changed.emit(enabled)
        self.mark_unsaved()
    
    def on_autosave_changed(self, value):
        """Handle autosave interval change."""
        self.current_settings["autosave_interval"] = value
        self.auto_save_changed.emit(True)
        self.mark_unsaved()
    
    def on_start_page_changed(self, page):
        """Handle start page change."""
        self.current_settings["start_page"] = page
        self.mark_unsaved()
    
    def on_weather_changed(self):
        """Handle weather location change."""
        self.current_settings["weather_location"] = self.weather_location_input.text()
        self.mark_unsaved()
    
    def mark_unsaved(self):
        """Mark settings as having unsaved changes."""
        self.save_btn.setText("Save*")
        self.save_btn.setProperty("unsaved", True)
        self.save_btn.style().polish(self.save_btn)
        
        # Start auto-save timer
        self.auto_save_timer.start(5000)  # Auto-save after 5 seconds of no changes
    
    def auto_save_settings(self):
        """Auto-save settings after a delay with error handling."""
        try:
            success = self.save_settings(show_message=False)
            if success:
                logger.info("Auto-save completed successfully")
            else:
                logger.warning("Auto-save failed")
        except Exception as e:
            logger.error(f"Auto-save error: {e}")
    
    def validate_settings(self, settings: Dict[str, Any]) -> bool:
        """Validate settings structure and types."""
        try:
            required_keys = {
                "theme_mode": int,
                "font_size": int,
                "kiosk_mode": bool,
                "autosave_interval": int,
                "start_page": str,
                "data_path": str,
                "weather_location": str,
                "browser_show_refresh": bool,
                "browser_show_home": bool,
                "browser_show_external": bool,
                "browser_show_settings": bool,
                "websites_enabled": dict
            }
            
            for key, expected_type in required_keys.items():
                if key not in settings:
                    logger.warning(f"Missing required setting: {key}")
                    continue
                    
                if not isinstance(settings[key], expected_type):
                    logger.warning(f"Invalid type for {key}: expected {expected_type.__name__}, got {type(settings[key]).__name__}")
                    return False
            
            # Validate ranges
            if settings.get("font_size", 12) < 8 or settings.get("font_size", 12) > 24:
                logger.warning("Font size out of valid range (8-24)")
                return False
                
            if settings.get("theme_mode", 0) not in [0, 1, 2]:
                logger.warning("Invalid theme mode")
                return False
                
            return True
            
        except Exception as e:
            logger.error(f"Error validating settings: {e}")
            return False
    
    # Quick select methods
    def select_all_websites(self):
        """Select all websites."""
        for cb in self.website_checkboxes.values():
            cb.setChecked(True)
        self.on_website_changed()
    
    def select_no_websites(self):
        """Deselect all websites."""
        for cb in self.website_checkboxes.values():
            cb.setChecked(False)
        self.on_website_changed()
    
    def select_popular_websites(self):
        """Select only popular websites."""
        popular = ['sainsburys', 'tesco', 'amazon']
        for website_id, cb in self.website_checkboxes.items():
            cb.setChecked(website_id in popular)
        self.on_website_changed()
    
    def load_settings(self) -> Dict[str, Any]:
        """Load settings from file with comprehensive error handling."""
        default_settings = {
            "theme_mode": 0,
            "font_size": 12,
            "kiosk_mode": True,
            "autosave_interval": 5,
            "start_page": "Dashboard",
            "data_path": "./data",
            "weather_location": "London",
            "browser_show_refresh": True,
            "browser_show_home": True,
            "browser_show_external": True,
            "browser_show_settings": True,
            "websites_enabled": {
                'sainsburys': True,
                'tesco': True,
                'asda': False,
                'amazon': True,
                'waitrose': False,
                'iceland': False,
                'morrisons': False
            }
        }
        
        if not self.settings_file or not Path(self.settings_file).exists():
            logger.info("Settings file does not exist, using defaults")
            return default_settings
            
        try:
            # Ensure file is readable and not corrupted
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                file_content = f.read().strip()
                
            if not file_content:
                logger.warning("Settings file is empty, using defaults")
                return default_settings
                
            # Parse JSON with proper error handling
            try:
                loaded_settings = json.loads(file_content)
            except json.JSONDecodeError as je:
                logger.error(f"JSON decode error in settings file: {je}")
                # Try to backup corrupted file
                backup_path = Path(str(self.settings_file) + ".corrupted.backup")
                try:
                    with open(backup_path, 'w', encoding='utf-8') as backup_f:
                        backup_f.write(file_content)
                    logger.info(f"Corrupted settings backed up to: {backup_path}")
                except Exception as backup_error:
                    logger.error(f"Failed to backup corrupted settings: {backup_error}")
                return default_settings
                
            # Validate loaded settings structure
            if not isinstance(loaded_settings, dict):
                logger.error("Settings file does not contain a valid dictionary")
                return default_settings
                
            # Merge with defaults, ensuring type consistency
            for key, default_value in default_settings.items():
                if key in loaded_settings:
                    loaded_value = loaded_settings[key]
                    # Type validation
                    if type(loaded_value) == type(default_value):
                        default_settings[key] = loaded_value
                    else:
                        logger.warning(f"Type mismatch for setting '{key}': expected {type(default_value)}, got {type(loaded_value)}")
                        
            logger.info("Settings loaded successfully")
            return default_settings
            
        except FileNotFoundError:
            logger.info("Settings file not found, using defaults")
            return default_settings
        except PermissionError:
            logger.error("Permission denied reading settings file")
            return default_settings
        except Exception as e:
            logger.error(f"Unexpected error loading settings: {e}")
            return default_settings
    
    def save_settings(self, show_message: bool = True) -> bool:
        """Save current settings to file with comprehensive error handling."""
        if not self.current_settings:
            logger.error("No settings to save")
            if show_message:
                QMessageBox.warning(self, "Save Error", "No settings data to save.")
            return False
            
        try:
            # Ensure parent directory exists
            settings_path = Path(self.settings_file)
            settings_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create a backup of existing settings before overwriting
            if settings_path.exists():
                try:
                    backup_path = settings_path.with_suffix('.json.backup')
                    with open(settings_path, 'r', encoding='utf-8') as original:
                        with open(backup_path, 'w', encoding='utf-8') as backup:
                            backup.write(original.read())
                    logger.info(f"Settings backup created: {backup_path}")
                except Exception as backup_error:
                    logger.warning(f"Failed to create backup: {backup_error}")
            
            # Validate settings before saving
            try:
                json.dumps(self.current_settings)  # Test serialization
            except (TypeError, ValueError) as ve:
                logger.error(f"Settings data is not JSON serializable: {ve}")
                if show_message:
                    QMessageBox.warning(self, "Save Error", f"Settings contain invalid data: {ve}")
                return False
            
            # Save with atomic write operation
            temp_file = settings_path.with_suffix('.json.tmp')
            try:
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(self.current_settings, f, indent=2, ensure_ascii=False)
                    f.flush()  # Ensure data is written to disk
                    os.fsync(f.fileno())  # Force write to disk
                
                # Atomic rename (POSIX systems)
                if hasattr(os, 'replace'):
                    os.replace(temp_file, settings_path)
                else:
                    # Fallback for older systems
                    if settings_path.exists():
                        settings_path.unlink()
                    temp_file.rename(settings_path)
                    
            except Exception as write_error:
                # Clean up temp file on error
                if temp_file.exists():
                    try:
                        temp_file.unlink()
                    except:
                        pass
                raise write_error
            
            logger.info(f"Settings saved successfully to: {settings_path}")
            
            # Update UI state
            if hasattr(self, 'save_btn'):
                self.save_btn.setText("Save")
                self.save_btn.setProperty("unsaved", False)
                self.save_btn.style().polish(self.save_btn)
            
            # Stop auto-save timer
            if hasattr(self, 'auto_save_timer'):
                self.auto_save_timer.stop()
            
            # Emit signals
            self.settings_saved.emit(self.current_settings)
            
            if show_message:
                QMessageBox.information(self, "Settings Saved", "Settings have been saved successfully!")
            
            return True
            
        except PermissionError:
            error_msg = f"Permission denied writing to settings file: {self.settings_file}"
            logger.error(error_msg)
            if show_message:
                QMessageBox.warning(self, "Save Error", error_msg)
            return False
        except OSError as ose:
            error_msg = f"OS error saving settings: {ose}"
            logger.error(error_msg)
            if show_message:
                QMessageBox.warning(self, "Save Error", error_msg)
            return False
        except Exception as e:
            error_msg = f"Unexpected error saving settings: {e}"
            logger.error(error_msg)
            if show_message:
                QMessageBox.warning(self, "Save Error", error_msg)
            return False
    
    def apply_current_theme(self):
        """Apply the current theme to the settings page."""
        if self.is_dark_mode:
            self.apply_dark_theme()
        else:
            self.apply_light_theme()
    
    def apply_dark_theme(self):
        """Apply dark theme styling."""
        self.setStyleSheet("""
            SettingsPage {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            
            QLabel {
                color: #ffffff;
            }
            
            QLabel#main_title {
                color: #ffffff;
            }
            
            QLabel#description_label {
                color: #cccccc;
            }
            
            QLabel#section_description {
                color: #cccccc;
                font-style: italic;
            }
            
            QLabel#value_label {
                color: #ffffff;
            }
            
            QLabel#about_title {
                color: #ffffff;
            }
            
            QLabel#about_text {
                color: #cccccc;
            }
            
            QLabel#path_label {
                background-color: #404040;
                border: 1px solid #555555;
                color: #ffffff;
                padding: 8px;
                border-radius: 4px;
            }
            
            SettingsSection {
                background-color: #3a3a3a;
                border: 1px solid #555555;
                border-radius: 8px;
                margin: 2px;
            }
            
            QFrame#separator {
                background-color: #555555;
                max-height: 1px;
            }
            
            QPushButton#header_button {
                background-color: #404040;
                border: 1px solid #666666;
                color: #ffffff;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 500;
            }
            
            QPushButton#header_button:hover {
                background-color: #4a4a4a;
                border-color: #777777;
            }
            
            QPushButton#save_button {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                padding: 8px 16px;
            }
            
            QPushButton#save_button:hover {
                background-color: #218838;
            }
            
            QPushButton#save_button[unsaved="true"] {
                background-color: #ffc107;
                color: #000000;
            }
            
            QPushButton#reset_button {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: 500;
                padding: 8px 16px;
            }
            
            QPushButton#reset_button:hover {
                background-color: #c82333;
            }
            
            QPushButton#quick_button, QPushButton#browse_button {
                background-color: #404040;
                border: 1px solid #666666;
                color: #ffffff;
                border-radius: 4px;
                padding: 6px 12px;
                font-size: 10px;
                font-weight: 500;
            }
            
            QPushButton#quick_button:hover, QPushButton#browse_button:hover {
                background-color: #4a4a4a;
                border-color: #777777;
            }
            
            QComboBox#control_widget, QSpinBox#control_widget, QLineEdit#control_widget {
                background-color: #404040;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 8px;
                color: #ffffff;
                min-height: 16px;
            }
            
            QComboBox#control_widget:hover, QSpinBox#control_widget:hover, QLineEdit#control_widget:hover {
                border-color: #80bdff;
            }
            
            QComboBox#control_widget:focus, QSpinBox#control_widget:focus, QLineEdit#control_widget:focus {
                border-color: #80bdff;
                outline: none;
            }
            
            QComboBox#control_widget::drop-down {
                border: none;
                width: 25px;
            }
            
            QComboBox#control_widget::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid #ffffff;
                margin-right: 8px;
            }
            
            QComboBox#control_widget QAbstractItemView {
                background-color: #404040;
                border: 1px solid #666666;
                color: #ffffff;
                selection-background-color: #0078d4;
            }
            
            QCheckBox#checkbox_widget {
                color: #ffffff;
                font-size: 13px;
                spacing: 8px;
            }
            
            QCheckBox#checkbox_widget::indicator {
                width: 18px;
                height: 18px;
            }
            
            QCheckBox#checkbox_widget::indicator:unchecked {
                background: #404040;
                border: 2px solid #666666;
                border-radius: 3px;
            }
            
            QCheckBox#checkbox_widget::indicator:checked {
                background: #0078d4;
                border: 2px solid #0078d4;
                border-radius: 3px;
            }
            
            QCheckBox#checkbox_widget::indicator:hover {
                border: 2px solid #0078d4;
            }
            
            QSlider#slider_widget::groove:horizontal {
                border: 1px solid #666666;
                height: 6px;
                background: #404040;
                border-radius: 3px;
            }
            
            QSlider#slider_widget::handle:horizontal {
                background: #0078d4;
                border: 1px solid #0078d4;
                width: 16px;
                height: 16px;
                margin: -6px 0;
                border-radius: 8px;
            }
            
            QSlider#slider_widget::handle:horizontal:hover {
                background: #106ebe;
            }
            
            QScrollArea#settings_scroll {
                background: transparent;
                border: none;
            }
            
            QScrollBar:vertical {
                background-color: #404040;
                width: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #666666;
                border-radius: 6px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #777777;
            }
        """)
    
    def apply_light_theme(self):
        """Apply light theme styling."""
        self.setStyleSheet("""
            SettingsPage {
                background-color: #f8f9fa;
                color: #333333;
            }
            
            QLabel {
                color: #333333;
            }
            
            QLabel#main_title {
                color: #333333;
            }
            
            QLabel#description_label {
                color: #666666;
            }
            
            QLabel#section_description {
                color: #666666;
                font-style: italic;
            }
            
            QLabel#value_label {
                color: #333333;
            }
            
            QLabel#about_title {
                color: #333333;
            }
            
            QLabel#about_text {
                color: #666666;
            }
            
            QLabel#path_label {
                background-color: #ffffff;
                border: 1px solid #ced4da;
                color: #333333;
                padding: 8px;
                border-radius: 4px;
            }
            
            SettingsSection {
                background-color: #ffffff;
                border: 1px solid #dddddd;
                border-radius: 8px;
                margin: 2px;
            }
            
            QFrame#separator {
                background-color: #E0E0E0;
                max-height: 1px;
            }
            
            QPushButton#header_button {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                color: #495057;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 500;
            }
            
            QPushButton#header_button:hover {
                background-color: #e9ecef;
                border-color: #adb5bd;
            }
            
            QPushButton#save_button {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                padding: 8px 16px;
            }
            
            QPushButton#save_button:hover {
                background-color: #218838;
            }
            
            QPushButton#save_button[unsaved="true"] {
                background-color: #ffc107;
                color: #000000;
            }
            
            QPushButton#reset_button {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: 500;
                padding: 8px 16px;
            }
            
            QPushButton#reset_button:hover {
                background-color: #c82333;
            }
            
            QPushButton#quick_button, QPushButton#browse_button {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                color: #495057;
                border-radius: 4px;
                padding: 6px 12px;
                font-size: 10px;
                font-weight: 500;
            }
            
            QPushButton#quick_button:hover, QPushButton#browse_button:hover {
                background-color: #e9ecef;
                border-color: #adb5bd;
            }
            
            QComboBox#control_widget, QSpinBox#control_widget, QLineEdit#control_widget {
                background-color: #ffffff;
                border: 1px solid #ced4da;
                border-radius: 4px;
                padding: 8px;
                color: #495057;
                min-height: 16px;
            }
            
            QComboBox#control_widget:hover, QSpinBox#control_widget:hover, QLineEdit#control_widget:hover {
                border-color: #80bdff;
            }
            
            QComboBox#control_widget:focus, QSpinBox#control_widget:focus, QLineEdit#control_widget:focus {
                border-color: #80bdff;
                outline: none;
            }
            
            QComboBox#control_widget::drop-down {
                border: none;
                width: 25px;
            }
            
            QComboBox#control_widget::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid #495057;
                margin-right: 8px;
            }
            
            QComboBox#control_widget QAbstractItemView {
                background-color: #ffffff;
                border: 1px solid #ced4da;
                color: #495057;
                selection-background-color: #007bff;
                selection-color: #ffffff;
            }
            
            QCheckBox#checkbox_widget {
                color: #333333;
                font-size: 13px;
                spacing: 8px;
            }
            
            QCheckBox#checkbox_widget::indicator {
                width: 18px;
                height: 18px;
            }
            
            QCheckBox#checkbox_widget::indicator:unchecked {
                background: #ffffff;
                border: 2px solid #ced4da;
                border-radius: 3px;
            }
            
            QCheckBox#checkbox_widget::indicator:checked {
                background: #007bff;
                border: 2px solid #007bff;
                border-radius: 3px;
            }
            
            QCheckBox#checkbox_widget::indicator:hover {
                border: 2px solid #007bff;
            }
            
            QSlider#slider_widget::groove:horizontal {
                border: 1px solid #ced4da;
                height: 6px;
                background: #ffffff;
                border-radius: 3px;
            }
            
            QSlider#slider_widget::handle:horizontal {
                background: #007bff;
                border: 1px solid #007bff;
                width: 16px;
                height: 16px;
                margin: -6px 0;
                border-radius: 8px;
            }
            
            QSlider#slider_widget::handle:horizontal:hover {
                background: #0056b3;
            }
            
            QScrollArea#settings_scroll {
                background: transparent;
                border: none;
            }
            
            QScrollBar:vertical {
                background-color: #f8f9fa;
                width: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #6c757d;
                border-radius: 6px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #495057;
            }
        """)
    
    def apply_theme(self, theme_data):
        """Apply theme from external theme data (for compatibility)."""
        is_dark = theme_data.get("is_dark", False)
        self.is_dark_mode = is_dark
        self.apply_current_theme()
    
    def import_settings(self):
        """Import settings from a file with enhanced error handling."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Import Settings", "", "JSON Files (*.json);;All Files (*)"
        )
        
        if not file_path:
            return
            
        try:
            import_path = Path(file_path)
            if not import_path.exists():
                QMessageBox.warning(self, "Import Error", "Selected file does not exist.")
                return
                
            if import_path.stat().st_size == 0:
                QMessageBox.warning(self, "Import Error", "Selected file is empty.")
                return
                
            if import_path.stat().st_size > 10 * 1024 * 1024:  # 10MB limit
                QMessageBox.warning(self, "Import Error", "Selected file is too large.")
                return
                
            with open(import_path, 'r', encoding='utf-8') as f:
                file_content = f.read()
                
            if not file_content.strip():
                QMessageBox.warning(self, "Import Error", "Selected file is empty.")
                return
                
            try:
                imported_settings = json.loads(file_content)
            except json.JSONDecodeError as je:
                QMessageBox.warning(self, "Import Error", f"Invalid JSON format: {je}")
                return
                
            if not isinstance(imported_settings, dict):
                QMessageBox.warning(self, "Import Error", "Settings file must contain a JSON object.")
                return
            
            # Validate and merge settings
            valid_settings = {}
            for key, value in imported_settings.items():
                if key in self.current_settings:
                    # Type validation
                    expected_type = type(self.current_settings[key])
                    if type(value) == expected_type:
                        valid_settings[key] = value
                    else:
                        logger.warning(f"Skipping setting '{key}' due to type mismatch")
                else:
                    logger.info(f"Unknown setting '{key}' will be imported")
                    valid_settings[key] = value
            
            if not valid_settings:
                QMessageBox.warning(self, "Import Error", "No valid settings found in the file.")
                return
                
            self.current_settings.update(valid_settings)
            self.update_ui_from_settings()
            
            # Apply theme if changed
            self.is_dark_mode = self.current_settings.get("theme_mode", 0) == 0
            self.apply_current_theme()
            
            # Mark as unsaved
            self.mark_unsaved()
            
            QMessageBox.information(
                self, 
                "Success", 
                f"Settings imported successfully!\n{len(valid_settings)} settings were updated."
            )
            
        except PermissionError:
            QMessageBox.warning(self, "Import Error", "Permission denied reading the file.")
        except Exception as e:
            logger.error(f"Error importing settings: {e}")
            QMessageBox.warning(self, "Import Error", f"Could not import settings: {e}")
    
    def export_settings(self):
        """Export settings to a file with enhanced error handling."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Settings", "famplan_settings.json", "JSON Files (*.json);;All Files (*)"
        )
        
        if not file_path:
            return
            
        try:
            export_path = Path(file_path)
            
            # Ensure the directory exists
            export_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Check if we can write to the location
            if export_path.exists() and not os.access(export_path, os.W_OK):
                QMessageBox.warning(self, "Export Error", "Cannot write to the selected file.")
                return
                
            # Test JSON serialization before writing
            try:
                json_content = json.dumps(self.current_settings, indent=2, ensure_ascii=False)
            except (TypeError, ValueError) as ve:
                QMessageBox.warning(self, "Export Error", f"Settings contain invalid data: {ve}")
                return
            
            # Write to file with atomic operation
            temp_path = export_path.with_suffix('.tmp')
            try:
                with open(temp_path, 'w', encoding='utf-8') as f:
                    f.write(json_content)
                    f.flush()
                    os.fsync(f.fileno())
                
                # Atomic rename
                if hasattr(os, 'replace'):
                    os.replace(temp_path, export_path)
                else:
                    if export_path.exists():
                        export_path.unlink()
                    temp_path.rename(export_path)
                    
            except Exception as write_error:
                # Clean up temp file on error
                if temp_path.exists():
                    try:
                        temp_path.unlink()
                    except:
                        pass
                raise write_error
            
            QMessageBox.information(self, "Success", f"Settings exported successfully to:\n{export_path}")
            
        except PermissionError:
            QMessageBox.warning(self, "Export Error", "Permission denied writing to the selected location.")
        except OSError as ose:
            QMessageBox.warning(self, "Export Error", f"OS error: {ose}")
        except Exception as e:
            logger.error(f"Error exporting settings: {e}")
            QMessageBox.warning(self, "Export Error", f"Could not export settings: {e}")
    
    def browse_data_location(self):
        """Browse for data storage location."""
        folder = QFileDialog.getExistingDirectory(
            self, 
            "Select Data Storage Location",
            str(self.current_settings.get("data_path", "./data"))
        )
        if folder:
            self.current_settings["data_path"] = folder
            self.data_path_label.setText(folder)
            self.mark_unsaved()
    
    def reset_to_defaults(self):
        """Reset all settings to defaults."""
        reply = QMessageBox.question(
            self,
            "Reset Settings",
            "Reset all settings to their default values?\n\nThis will:\n• Reset all preferences\n• Reset website selections\n• Reset browser controls\n\nThis action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Reset to default settings
            self.current_settings = {
                "theme_mode": 0,
                "font_size": 12,
                "kiosk_mode": True,
                "autosave_interval": 5,
                "start_page": "Dashboard",
                "data_path": "./data",
                "weather_location": "London",
                "browser_show_refresh": True,
                "browser_show_home": True,
                "browser_show_external": True,
                "browser_show_settings": True,
                "websites_enabled": {
                    'sainsburys': True,
                    'tesco': True,
                    'asda': False,
                    'amazon': True,
                    'waitrose': False,
                    'iceland': False,
                    'morrisons': False
                }
            }
            
            # Update UI
            self.update_ui_from_settings()
            
            # Apply theme
            self.is_dark_mode = True
            self.apply_current_theme()
            
            # Emit signals for immediate application
            self.theme_changed.emit(True)
            self.website_selection_changed.emit(self.current_settings["websites_enabled"])
            
            QMessageBox.information(self, "Reset Complete", "Settings have been reset to defaults")
    
    def update_ui_from_settings(self):
        """Update UI elements to reflect current settings."""
        # Block signals to prevent triggering change events
        self.theme_combo.blockSignals(True)
        self.font_slider.blockSignals(True)
        
        # Appearance settings
        self.theme_combo.setCurrentIndex(self.current_settings.get("theme_mode", 0))
        self.font_slider.setValue(self.current_settings.get("font_size", 12))
        self.font_size_label.setText(f"{self.current_settings.get('font_size', 12)}pt")
        
        # Application settings
        self.kiosk_check.setChecked(self.current_settings.get("kiosk_mode", True))
        self.autosave_spin.setValue(self.current_settings.get("autosave_interval", 5))
        self.start_page_combo.setCurrentText(self.current_settings.get("start_page", "Dashboard"))
        
        # Data settings
        self.data_path_label.setText(str(self.current_settings.get("data_path", "./data")))
        self.weather_location_input.setText(self.current_settings.get("weather_location", "London"))
        
        # Browser settings
        self.browser_show_refresh_cb.setChecked(self.current_settings.get("browser_show_refresh", True))
        self.browser_show_home_cb.setChecked(self.current_settings.get("browser_show_home", True))
        self.browser_show_external_cb.setChecked(self.current_settings.get("browser_show_external", True))
        self.browser_show_settings_cb.setChecked(self.current_settings.get("browser_show_settings", True))
        
        # Website settings
        websites_enabled = self.current_settings.get("websites_enabled", {})
        for website_id, cb in self.website_checkboxes.items():
            cb.setChecked(websites_enabled.get(website_id, False))
        
        # Re-enable signals
        self.theme_combo.blockSignals(False)
        self.font_slider.blockSignals(False)
    
    def get_settings(self):
        """Get current settings dictionary."""
        return self.current_settings.copy()
    
    def get_enabled_websites(self):
        """Get list of enabled website IDs."""
        websites_enabled = self.current_settings.get("websites_enabled", {})
        return [website_id for website_id, enabled in websites_enabled.items() if enabled]
    
    def is_website_enabled(self, website_id):
        """Check if a specific website is enabled."""
        return self.current_settings.get("websites_enabled", {}).get(website_id, False)
    
    def get_website_configs(self):
        """Get website configuration data."""
        return self.website_configs


# Helper class for integration with your main application
class SettingsManager:
    """Helper class to integrate settings with your main application."""
    
    def __init__(self, settings_page):
        self.settings_page = settings_page
        self.browser_widgets = []
        
        # Connect signals for live updates
        self.settings_page.website_selection_changed.connect(self.on_websites_changed)
        self.settings_page.settings_saved.connect(self.on_settings_saved)
        self.settings_page.theme_changed.connect(self.on_theme_changed)
        self.settings_page.font_size_changed.connect(self.on_font_size_changed)
    
    def register_browser_widget(self, widget):
        """Register a browser widget to receive settings updates."""
        self.browser_widgets.append(widget)
    
    def on_websites_changed(self, websites_enabled):
        """Handle website selection changes with immediate effect."""
        print(f"Websites changed: {[k for k, v in websites_enabled.items() if v]}")
        # This signal can be connected to recreate shopping page widgets
    
    def on_settings_saved(self, settings):
        """Handle settings being saved."""
        print(f"Settings saved - updating {len(self.browser_widgets)} browser widgets")
        
        # Update all registered browser widgets immediately
        for widget in self.browser_widgets:
            if hasattr(widget, 'update_button_visibility'):
                widget.update_button_visibility(
                    show_refresh=settings.get('browser_show_refresh', True),
                    show_home=settings.get('browser_show_home', True),
                    show_external=settings.get('browser_show_external', True),
                    show_settings=settings.get('browser_show_settings', True)
                )
    
    def on_theme_changed(self, is_dark):
        """Handle theme changes with immediate effect."""
        print(f"Theme changed to: {'Dark' if is_dark else 'Light'}")
        # This can be connected to your main app's theme system
    
    def on_font_size_changed(self, size):
        """Handle font size changes with immediate effect."""
        print(f"Font size changed to: {size}pt")
        # This can be connected to your main app's font system
    
    def get_enabled_websites(self):
        """Get currently enabled websites."""
        return self.settings_page.get_enabled_websites()
    
    def get_website_configs(self):
        """Get website configuration data."""
        return self.settings_page.get_website_configs()
    
    def create_browser_widgets_for_enabled_sites(self, parent=None):
        """Create browser widgets only for enabled websites."""
        enabled_sites = self.get_enabled_websites()
        website_configs = self.get_website_configs()
        settings = self.settings_page.get_settings()
        
        widgets = []
        
        # Website URL mappings
        website_urls = {
            'sainsburys': 'https://www.sainsburys.co.uk/gol-ui/groceries',
            'tesco': 'https://www.tesco.com/groceries',
            'asda': 'https://groceries.asda.com',
            'amazon': 'https://www.amazon.co.uk',
            'waitrose': 'https://www.waitrose.com',
            'iceland': 'https://www.iceland.co.uk',
            'morrisons': 'https://groceries.morrisons.com'
        }
        
        for site_id in enabled_sites:
            if site_id in website_configs:
                config = website_configs[site_id]
                
                try:
                    from famplan.widgets.web import PersistentBrowserWidget
                    
                    widget = PersistentBrowserWidget(
                        store_id=site_id,
                        store_name=config['name'],
                        initial_url=website_urls.get(site_id, f"https://www.{site_id}.co.uk"),
                        site_color=config['color'],
                        show_controls=True,
                        show_refresh=settings.get('browser_show_refresh', True),
                        show_home=settings.get('browser_show_home', True),
                        show_external=settings.get('browser_show_external', True),
                        show_settings=settings.get('browser_show_settings', True),
                        parent=parent
                    )
                    
                    self.register_browser_widget(widget)
                    widgets.append(widget)
                    
                except ImportError as e:
                    print(f"Could not import browser widget for {site_id}: {e}")
        
        return widgets
