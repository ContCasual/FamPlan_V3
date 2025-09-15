"""Application constants and configuration."""

from PyQt6.QtGui import QFont, QColor

# Application Info
APP_NAME = "Famplan - Family Planner"
VERSION = "1.0.0"

# Default Settings
DEFAULT_SETTINGS = {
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

# File Paths
SETTINGS_FILE = 'settings.json'
LAYOUT_FILE = 'layout.json'
TASKS_FILE = 'tasks.json'
PLANNER_DATA_FILE = 'planner_data.json'

# UI Constants
HEADER_MARGIN = 40
CARD_MARGIN = 60
CARD_SPACING = 40
HEADER_START_Y = 280
CONTROL_PANEL_SIZE = (200, 220)
EDIT_TOOLBAR_SIZE = (600, 80)
SETTINGS_PANEL_SIZE = (350, 550)
STYLE_PANEL_SIZE = (320, 450)

# Fonts
HEADER_FONT = QFont("Segoe UI", 64, QFont.Weight.Bold)
DATE_FONT = QFont("Segoe UI", 20)
CARD_TITLE_FONT = QFont("Segoe UI", 18, QFont.Weight.Bold)
EMOJI_FONT = QFont("Segoe UI Emoji", 24)

# Colors
ACCENT_COLOR = QColor(0, 212, 170)
ERROR_COLOR = QColor(255, 107, 107)
WARNING_COLOR = QColor(255, 165, 0)
SUCCESS_COLOR = QColor(0, 212, 170)

# Timers (milliseconds)
CLOCK_UPDATE_INTERVAL = 1000
AUTO_SAVE_INTERVAL = 30000

# Grid
DEFAULT_GRID_SIZE = 40
MAJOR_GRID_MULTIPLIER = 5

# Card dimensions
MIN_CARD_SIZE = (280, 200)
DEFAULT_CARD_SIZE = (380, 280)

# Animation
DEFAULT_ANIMATION_DURATION = 250

# Theme Names
AVAILABLE_THEMES = ["Dark Glass", "Light Glass", "Neon", "Minimal", "Colorful"]
