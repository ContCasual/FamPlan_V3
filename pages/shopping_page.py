"""
Main shopping page with integrated browser functionality.
Simplified version without store selection capability.
Uses unified Shopping List widget for dashboard/list synchronization.
"""

import sys
import logging
from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame,
    QSplitter, QPushButton, QMessageBox
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, pyqtSignal, QTimer

# Configure logging
logger = logging.getLogger(__name__)

# Import web browser widgets with fallback
try:
    from famplan.widgets.web import (
        get_store_widget,
        get_available_stores,
        get_store_info
    )
    WEB_WIDGETS_AVAILABLE = True
    logger.info("Web browser widgets loaded successfully")
except ImportError as e:
    logger.warning(f"Web browser widgets not available: {e}")
    WEB_WIDGETS_AVAILABLE = False

    def get_store_widget(store_id: str, parent=None):
        widget = QLabel(f"Browser widget for {store_id}\nWeb widgets not available")
        widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        widget.setObjectName("fallback_widget")
        return widget

    def get_available_stores():
        return ['sainsburys', 'tesco', 'asda', 'amazon']

    def get_store_info(store_id: str):
        store_configs = {
            'sainsburys': {'name': "Sainsbury's", 'color': '#ff6600'},
            'tesco': {'name': 'Tesco', 'color': '#00539f'},
            'asda': {'name': 'ASDA', 'color': '#159f3a'},
            'amazon': {'name': 'Amazon UK', 'color': '#ff9900'}
        }
        return store_configs.get(store_id, {'name': store_id.title(), 'color': '#666666'})

# Import unified shopping list widget
try:
    from famplan.widgets.unified_lists import UnifiedListWidget, get_global_data_manager
    UNIFIED_LISTS_AVAILABLE = True
    logger.info("Unified lists widgets loaded successfully")
except ImportError as e:
    logger.warning(f"Unified lists not available: {e}")
    UNIFIED_LISTS_AVAILABLE = False
    UnifiedListWidget = None
    def get_global_data_manager(): return None

# Fallback status indicator if needed
class StatusIndicator(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(20, 20)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("●")
        self.setObjectName("status_indicator")

    def set_status(self, status: str):
        colors = {
            "connected": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336",
            "unknown": "#9e9e9e"
        }
        color = colors.get(status, "#9e9e9e")
        self.setStyleSheet(f"color: {color}; font-size: 16px; font-weight: bold;")


class ShoppingPage(QWidget):
    """
    Simplified shopping page using unified Shopping List widget for list synchronization.
    """
    website_selection_changed = pyqtSignal(dict)

    def __init__(self, enabled_websites=None):
        super().__init__()
        logger.info("Initializing ShoppingPage with unified list widget")

        self.enabled_websites = enabled_websites or self.get_default_enabled_websites()
        self.current_store_id = self.get_primary_store()
        self.browser_widget = None
        self.initialization_timer = QTimer()
        self.current_theme_data = {}

        self.setup_ui()
        self.perform_initial_setup()

        logger.info("ShoppingPage initialization complete")

    def get_default_enabled_websites(self):
        """Get default enabled websites if none provided."""
        return {
            'sainsburys': True,
            'tesco': True,
            'asda': False,
            'amazon': True,
            'waitrose': False,
            'iceland': False,
            'morrisons': False
        }

    def get_primary_store(self):
        """Get the primary store to use (first enabled or sainsburys)."""
        enabled_stores = [store_id for store_id, enabled in self.enabled_websites.items() if enabled]
        return enabled_stores[0] if enabled_stores else 'sainsburys'

    def setup_ui(self):
        """Setup the main user interface."""
        self.setObjectName("shopping_page")
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(6)
        self.splitter.setObjectName("main_splitter")

        # Left panel: Unified Shopping List
        logger.info("Creating unified shopping list panel")
        if UNIFIED_LISTS_AVAILABLE and UnifiedListWidget is not None:
            self.shopping_list = UnifiedListWidget(
                "Shopping", "🛒", data_manager=get_global_data_manager()
            )
        else:
            # Fallback: basic label
            self.shopping_list = QLabel("Shopping list unavailable")
            self.shopping_list.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.shopping_list.setObjectName("shopping_list_fallback")

        self.splitter.addWidget(self.shopping_list)

        # Right panel: Browser widget
        self.browser_container = QFrame()
        self.browser_container.setFrameStyle(QFrame.Shape.StyledPanel)
        self.browser_container.setObjectName("browser_container")
        self.browser_layout = QVBoxLayout(self.browser_container)
        self.browser_layout.setContentsMargins(0, 0, 0, 0)
        self.splitter.addWidget(self.browser_container)

        # Configure splitter proportions
        self.configure_splitter_layout()

        main_layout.addWidget(self.splitter)
        logger.info("Main UI setup complete")

    def configure_splitter_layout(self):
        """Configure splitter layout - simplified without store selector considerations."""
        self.splitter.setSizes([350, 1050])
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)

    def perform_initial_setup(self):
        """Perform initial setup after UI is ready."""
        self.initialization_timer.timeout.connect(self.create_initial_browser_widget)
        self.initialization_timer.setSingleShot(True)
        self.initialization_timer.start(100)

    def create_initial_browser_widget(self):
        """Create the initial browser widget."""
        logger.info("Creating initial browser widget")
        if self.current_store_id:
            self.switch_to_store(self.current_store_id)
        else:
            self.create_no_stores_widget()

    def create_no_stores_widget(self):
        """Create a widget showing no stores are enabled."""
        no_stores_widget = QFrame()
        no_stores_widget.setObjectName("no_stores_widget")
        no_stores_layout = QVBoxLayout(no_stores_widget)
        no_stores_layout.setContentsMargins(40, 40, 40, 40)
        no_stores_layout.setSpacing(20)

        title = QLabel("No Stores Enabled")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("no_stores_title")
        no_stores_layout.addWidget(title)

        message = QLabel("Please enable at least one shopping website in Settings to begin shopping.")
        message.setFont(QFont("Segoe UI", 14))
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message.setWordWrap(True)
        message.setObjectName("no_stores_message")
        no_stores_layout.addWidget(message)

        settings_btn = QPushButton("Open Settings")
        settings_btn.setFixedHeight(45)
        settings_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        settings_btn.setObjectName("settings_btn")
        settings_btn.clicked.connect(self.open_settings_page)
        no_stores_layout.addWidget(settings_btn)

        no_stores_layout.addStretch()

        self.browser_layout.addWidget(no_stores_widget)
        self.browser_widget = no_stores_widget

        if self.current_theme_data:
            self.apply_no_stores_theme(no_stores_widget)

    def apply_no_stores_theme(self, widget):
        """Apply theme to no stores widget."""
        is_dark = self.current_theme_data.get("is_dark", False)

        if is_dark:
            bg_color = "#3a3a3a"
            text_color = "#ffffff"
            button_bg = "#404040"
            button_hover = "#4a4a4a"
            border_color = "#666666"
        else:
            bg_color = "#ffffff"
            text_color = "#333333"
            button_bg = "#f8f9fa"
            button_hover = "#e9ecef"
            border_color = "#ced4da"

        widget.setStyleSheet(f"""
            QFrame#no_stores_widget {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 12px;
            }}
            QLabel#no_stores_title, QLabel#no_stores_message {{
                color: {text_color};
                background-color: transparent;
                border: none;
            }}
            QPushButton#settings_btn {{
                background-color: {button_bg};
                border: 1px solid {border_color};
                border-radius: 8px;
                color: {text_color};
                font-weight: bold;
                padding: 12px 24px;
            }}
            QPushButton#settings_btn:hover {{
                background-color: {button_hover};
            }}
        """)

    def open_settings_page(self):
        logger.info("Settings page requested from shopping page")
        # This should be connected to your main app's settings navigation

    def switch_to_store(self, store_id: str):
        """Switch to a specific store browser widget."""
        logger.info(f"Loading store: {store_id}")

        try:
            # Clean up existing browser widget
            self.cleanup_current_browser()
            self.browser_widget = get_store_widget(store_id, self)

            # Apply theme to browser widget if it supports it
            if hasattr(self.browser_widget, 'apply_theme') and self.current_theme_data:
                self.browser_widget.apply_theme(self.current_theme_data)
            elif hasattr(self.browser_widget, 'setObjectName'):
                self.browser_widget.setObjectName("fallback_widget")
                self.apply_fallback_browser_theme()

            self.browser_layout.addWidget(self.browser_widget)
            self.current_store_id = store_id

            self.connect_browser_signals()

        except Exception as e:
            logger.error(f"Error loading {store_id}: {e}")

    def apply_fallback_browser_theme(self):
        """Apply theme to fallback browser widget."""
        if not self.browser_widget or not self.current_theme_data:
            return

        is_dark = self.current_theme_data.get("is_dark", False)

        if is_dark:
            bg_color = "#3a3a3a"
            text_color = "#ffffff"
            border_color = "#555555"
        else:
            bg_color = "#ffffff"
            text_color = "#333333"
            border_color = "#e0e0e0"

        self.browser_widget.setStyleSheet(f"""
            QLabel#fallback_widget {{
                background-color: {bg_color};
                color: {text_color};
                border: 1px solid {border_color};
                border-radius: 8px;
                padding: 40px;
                font-size: 14px;
            }}
        """)

    def cleanup_current_browser(self):
        """Clean up the current browser widget."""
        if self.browser_widget:
            try:
                self.disconnect_browser_signals()
                self.browser_layout.removeWidget(self.browser_widget)
                self.browser_widget.setParent(None)
                self.browser_widget.deleteLater()
                self.browser_widget = None
                logger.info("Browser widget cleaned up successfully")
            except Exception as e:
                logger.error(f"Error during browser cleanup: {e}")

    def connect_browser_signals(self):
        if not self.browser_widget:
            return

        # No-op for now (can connect signals if needed)

    def disconnect_browser_signals(self):
        if not self.browser_widget:
            return

        # No-op for now (can disconnect signals if needed)

    def update_enabled_websites(self, enabled_websites_dict):
        logger.info(f"Updating enabled websites: {enabled_websites_dict}")

        old_primary_store = self.current_store_id
        self.enabled_websites = enabled_websites_dict
        new_primary_store = self.get_primary_store()

        if not [store_id for store_id, enabled in enabled_websites_dict.items() if enabled]:
            self.cleanup_current_browser()
            self.create_no_stores_widget()
        elif old_primary_store != new_primary_store:
            self.switch_to_store(new_primary_store)
        else:
            self.refresh_current_browser()

        self.website_selection_changed.emit(enabled_websites_dict)
        logger.info("Enabled websites updated successfully")

    def refresh_current_browser(self):
        if self.browser_widget and hasattr(self.browser_widget, 'refresh_page'):
            logger.info(f"Refreshing browser for {self.current_store_id}")
            self.browser_widget.refresh_page()
        else:
            logger.warning("Cannot refresh - recreating browser widget")
            self.switch_to_store(self.current_store_id)

    def apply_theme(self, theme_data: Dict[str, str]):
        """Apply theme to all components with comprehensive dark mode support."""
        self.current_theme_data = theme_data
        is_dark = theme_data.get("is_dark", False)

        if is_dark:
            bg_color = "#2b2b2b"
            text_color = "#ffffff"
            border_color = "#555555"
            container_bg = "#3a3a3a"
            splitter_handle = "#666666"
            splitter_hover = "#777777"
        else:
            bg_color = "#f8f9fa"
            text_color = "#212529"
            border_color = "#dee2e6"
            container_bg = "#ffffff"
            splitter_handle = "#cccccc"
            splitter_hover = "#bbbbbb"

        self.setStyleSheet(f"""
            QWidget#shopping_page {{
                background-color: {bg_color};
                color: {text_color};
            }}
            QSplitter#main_splitter {{
                background-color: {bg_color};
            }}
            QSplitter#main_splitter::handle {{
                background-color: {splitter_handle};
                border: 1px solid {border_color};
                border-radius: 3px;
                margin: 2px;
            }}
            QSplitter#main_splitter::handle:hover {{
                background-color: {splitter_hover};
                border-color: {text_color};
            }}
            QSplitter#main_splitter::handle:pressed {{
                background-color: {text_color};
            }}
            QFrame#browser_container {{
                background-color: {container_bg};
                border: 1px solid {border_color};
                border-left: none;
            }}
        """)

        # Apply to shopping list
        if hasattr(self.shopping_list, 'apply_theme'):
            try:
                self.shopping_list.apply_theme(theme_data)
            except Exception as e:
                logger.error(f"Error applying theme to shopping list: {e}")

        # Apply to browser widget
        if self.browser_widget:
            if hasattr(self.browser_widget, 'apply_theme'):
                try:
                    self.browser_widget.apply_theme(theme_data)
                except Exception as e:
                    logger.error(f"Error applying theme to browser widget: {e}")
            elif hasattr(self.browser_widget, 'setObjectName'):
                self.apply_fallback_browser_theme()

        if (self.browser_widget and
            hasattr(self.browser_widget, 'objectName') and
            self.browser_widget.objectName() == 'no_stores_widget'):
            self.apply_no_stores_theme(self.browser_widget)

        logger.info(f"Theme applied to shopping page (dark mode: {is_dark})")

    def get_comprehensive_status(self) -> Dict[str, Any]:
        enabled_count = sum(1 for enabled in self.enabled_websites.values() if enabled)

        return {
            'web_widgets_available': WEB_WIDGETS_AVAILABLE,
            'unified_lists_available': UNIFIED_LISTS_AVAILABLE,
            'current_store': self.current_store_id,
            'enabled_websites': self.enabled_websites,
            'enabled_store_count': enabled_count,
            'browser_widget_type': type(self.browser_widget).__name__ if self.browser_widget else None,
            'splitter_sizes': self.splitter.sizes(),
            'theme_applied': bool(self.current_theme_data),
            'is_dark_mode': self.current_theme_data.get("is_dark", False),
            'primary_store': self.get_primary_store()
        }
