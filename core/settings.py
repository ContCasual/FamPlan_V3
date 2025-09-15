"""Settings management for the Family Planner application - Fixed imports."""

import json
from pathlib import Path
from PyQt6.QtGui import QColor

# Fixed: Use absolute import instead of relative
from famplan.constants import DEFAULT_SETTINGS, SETTINGS_FILE


class SettingsManager:
    """Handles loading, saving, and managing application settings."""
    
    def __init__(self):
        self._settings = DEFAULT_SETTINGS.copy()
        self.load_settings()
    
    def load_settings(self):
        """Load settings from file, with fallback to defaults."""
        try:
            if Path(SETTINGS_FILE).exists():
                with open(SETTINGS_FILE, 'r') as f:
                    saved_settings = json.load(f)
                
                # Convert stored color strings back to QColor if present
                for key, value in saved_settings.items():
                    if isinstance(value, str) and value.startswith('#') and len(value) in (7, 9):
                        try:
                            saved_settings[key] = QColor(value)
                        except Exception:
                            # Keep original value if conversion fails
                            pass
                
                # Update settings, keeping defaults for any missing keys
                self._settings.update(saved_settings)
                
        except Exception as e:
            print(f"Error loading settings: {e}")
            # Use defaults if loading fails
            self._settings = DEFAULT_SETTINGS.copy()
    
    def save_settings(self):
        """Save current settings to file."""
        try:
            # Convert QColor objects to hex strings for JSON serialization
            serializable_settings = {}
            for key, value in self._settings.items():
                if isinstance(value, QColor):
                    serializable_settings[key] = value.name()  # hex string
                else:
                    serializable_settings[key] = value
            
            with open(SETTINGS_FILE, 'w') as f:
                json.dump(serializable_settings, f, indent=2)
                
        except Exception as e:
            print(f"Error saving settings: {e}")
    
    def get(self, key, default=None):
        """Get a setting value."""
        return self._settings.get(key, default)
    
    def set(self, key, value):
        """Set a setting value."""
        self._settings[key] = value
    
    def update(self, new_settings):
        """Update multiple settings at once."""
        self._settings.update(new_settings)
    
    def get_all(self):
        """Get all current settings."""
        return self._settings.copy()
    
    def reset_to_defaults(self):
        """Reset all settings to default values."""
        self._settings = DEFAULT_SETTINGS.copy()
    
    def validate_setting(self, key, value):
        """Validate a setting value before storing it."""
        # Add validation logic for specific settings
        if key == 'save_interval':
            return max(5, int(value)) if isinstance(value, (int, str)) else DEFAULT_SETTINGS['save_interval']
        elif key == 'grid_size':
            return max(10, int(value)) if isinstance(value, (int, str)) else DEFAULT_SETTINGS['grid_size']
        elif key == 'animation_speed':
            return max(50, int(value)) if isinstance(value, (int, str)) else DEFAULT_SETTINGS['animation_speed']
        elif key in ['auto_save', 'fullscreen_on_start', 'show_seconds', '24_hour_format']:
            return bool(value)
        elif key in ['weather_location', 'temperature_unit', 'theme_on_start']:
            return str(value) if value else DEFAULT_SETTINGS.get(key, '')
        
        return value
    
    def set_validated(self, key, value):
        """Set a setting value with validation."""
        validated_value = self.validate_setting(key, value)
        self.set(key, validated_value)
        return validated_value
