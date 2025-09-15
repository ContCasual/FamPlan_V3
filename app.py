"""Main application for the Unified Family Planner with complete WebEngine support, kiosk mode, and touch/virtual keyboard support."""

# Import WebEngine initialization FIRST - before any other PyQt imports
try:
    from webengine_init import is_webengine_available
    print(f"WebEngine initialization status: {is_webengine_available()}")
except ImportError:
    print("WebEngine initialization module not found - using fallback")
    def is_webengine_available():
        return False

import sys
import traceback
import os
from pathlib import Path
import platform
import logging

from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QApplication,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
    QStackedWidget,
    QFrame,
    QButtonGroup,
    QLabel,
    QLineEdit,
    QTextEdit,
    QPlainTextEdit,
)
from PyQt6.QtGui import QPixmap, QFont, QIcon, QKeySequence, QShortcut, QCursor
from PyQt6.QtCore import Qt, QSize, QTimer, QRect, QCoreApplication, QEvent, QObject

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Touch and Virtual Keyboard imports
try:
    from famplan.widgets.touch_manager import (
        setup_global_touch_support, 
        get_touch_manager, 
        toggle_keyboard,
        is_touch_mode,
        show_keyboard,
        hide_keyboard
    )
    TOUCH_MANAGER_AVAILABLE = True
    logger.info("Touch manager imported successfully")
except ImportError as e:
    logger.warning(f"Touch manager not available: {e}")
    TOUCH_MANAGER_AVAILABLE = False
    def setup_global_touch_support(app, window): return None
    def get_touch_manager(): return None
    def toggle_keyboard(): pass
    def is_touch_mode(): return False
    def show_keyboard(widget=None): pass
    def hide_keyboard(): pass

try:
    from famplan.widgets.virtual_keyboard import VirtualKeyboard
    VIRTUAL_KEYBOARD_AVAILABLE = True
    logger.info("Virtual keyboard imported successfully")
except ImportError as e:
    logger.warning(f"Virtual keyboard not available: {e}")
    VIRTUAL_KEYBOARD_AVAILABLE = False
    VirtualKeyboard = None

# Core component imports with fallbacks
try:
    from famplan.core.settings import SettingsManager
except ImportError:
    print("Using fallback SettingsManager")
    class SettingsManager:
        def save_settings(self): 
            pass

try:
    from famplan.core.themes import ThemeManager
except ImportError:
    print("Using fallback ThemeManager")
    class ThemeManager:
        def __init__(self, is_dark_mode=True):
            self.is_dark_mode = is_dark_mode
            
        def to_dict(self): 
            return {
                'is_dark': self.is_dark_mode,
                'bg_color': '#1C1C1C' if self.is_dark_mode else '#F5F5F5',
                'text_color': '#E0E0E0' if self.is_dark_mode else '#2C2C2C',
                'card_bg': '#2A2A2A' if self.is_dark_mode else '#FFFFFF',
                'border_color': '#444444' if self.is_dark_mode else '#DDDDDD',
                'sidebar_bg': '#2A2A2A' if self.is_dark_mode else '#FFFFFF',
                'hover_color': '#444444' if self.is_dark_mode else '#F0F0F0'
            }
            
        def get_main_stylesheet(self): 
            if self.is_dark_mode:
                return """
                QMainWindow { 
                    background-color: #1C1C1C; 
                    color: #E0E0E0; 
                } 
                QWidget { 
                    background-color: #1C1C1C; 
                    color: #E0E0E0; 
                }
                """
            else:
                return """
                QMainWindow { 
                    background-color: #F5F5F5; 
                    color: #2C2C2C; 
                } 
                QWidget { 
                    background-color: #F5F5F5; 
                    color: #2C2C2C; 
                }
                """
                
        def get_sidebar_style(self): 
            return ""

# Widget imports
try:
    from famplan.widgets.navigation_sidebar import NavigationSidebar
    NAVIGATION_SIDEBAR_AVAILABLE = True
except ImportError as e:
    print(f"NavigationSidebar not available: {e}")
    NavigationSidebar = None
    NAVIGATION_SIDEBAR_AVAILABLE = False

try:
    from famplan.widgets.settings_page import SettingsPage
    SETTINGS_PAGE_AVAILABLE = True
except ImportError as e:
    print(f"SettingsPage not available: {e}")
    SettingsPage = None
    SETTINGS_PAGE_AVAILABLE = False

# Header bar with fallback and touch support
try:
    from famplan.widgets.header_bar import HeaderBar
    HEADER_BAR_AVAILABLE = True
except ImportError:
    print("Using fallback HeaderBar")
    HEADER_BAR_AVAILABLE = False
    
    class HeaderBar(QWidget):
        from PyQt6.QtCore import pyqtSignal
        theme_toggle_requested = pyqtSignal()
        orientation_toggle_requested = pyqtSignal()
        exit_confirmed = pyqtSignal()
        
        def __init__(self, theme_manager=None):
            super().__init__()
            self.theme_manager = theme_manager
            self.setFixedHeight(60)
            self.setup_ui()
            
        def setup_ui(self):
            layout = QHBoxLayout(self)
            layout.setContentsMargins(20, 0, 20, 0)
            
            title = QLabel("Family Planner")
            title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            layout.addWidget(title)
            layout.addStretch()
            
            # Theme toggle
            self.theme_btn = QPushButton("Dark/Light")
            self.theme_btn.setFixedSize(80, 40)
            self.theme_btn.setToolTip("Toggle theme")
            self.theme_btn.clicked.connect(self.theme_toggle_requested.emit)
            layout.addWidget(self.theme_btn)
            
            # Orientation toggle
            self.orientation_btn = QPushButton("Rotate")
            self.orientation_btn.setFixedSize(60, 40)
            self.orientation_btn.setToolTip("Toggle orientation")
            self.orientation_btn.clicked.connect(self.orientation_toggle_requested.emit)
            layout.addWidget(self.orientation_btn)
            
            # Exit button
            exit_btn = QPushButton("Exit")
            exit_btn.setFixedSize(50, 40)
            exit_btn.setToolTip("Exit application")
            exit_btn.clicked.connect(self.exit_confirmed.emit)
            layout.addWidget(exit_btn)
            
        def apply_theme(self, theme_data): 
            pass
            
        def set_orientation_button_visible(self, visible): 
            self.orientation_btn.setVisible(visible)
            
        def update_orientation_button(self, is_horizontal): 
            self.orientation_btn.setText("Rotate")
            
        def update_theme_button(self, is_dark): 
            self.theme_btn.setText("Dark" if is_dark else "Light")

# Page imports
try:
    from famplan.pages.dashboard_page import DashboardPage
    DASHBOARD_PAGE_AVAILABLE = True
except ImportError:
    print("Using fallback DashboardPage")
    DASHBOARD_PAGE_AVAILABLE = False
    
    class DashboardPage(QWidget):
        def __init__(self):
            super().__init__()
            self.is_horizontal_layout = True
            self.setup_ui()
            
        def setup_ui(self):
            layout = QVBoxLayout(self)
            header = QLabel("Dashboard\n(Fallback Mode)")
            header.setAlignment(Qt.AlignmentFlag.AlignCenter)
            header.setFont(QFont("Arial", 24))
            layout.addWidget(header)
            
        def toggle_orientation(self):
            self.is_horizontal_layout = not self.is_horizontal_layout
            
        def set_orientation(self, is_horizontal):
            self.is_horizontal_layout = is_horizontal
            
        def apply_theme(self, theme_data): 
            pass

try:
    from famplan.pages.calendar_page import CalendarPage
    CALENDAR_PAGE_AVAILABLE = True
except ImportError:
    print("Using fallback CalendarPage")
    CALENDAR_PAGE_AVAILABLE = False
    
    class CalendarPage(QWidget):
        def __init__(self):
            super().__init__()
            layout = QVBoxLayout(self)
            label = QLabel("Calendar\n(Fallback Mode)")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFont(QFont("Arial", 24))
            layout.addWidget(label)
            
        def apply_theme(self, theme_data): 
            pass

try:
    from famplan.pages.tasks_page import TasksPage
    TASKS_PAGE_AVAILABLE = True
    print("TasksPage imported successfully")
except ImportError as e:
    print(f"TasksPage not available: {e}")
    TasksPage = None
    TASKS_PAGE_AVAILABLE = False

# Shopping page - delayed import
SHOPPING_PAGE_AVAILABLE = False
ShoppingPage = None

# Placeholder page fallback
class PlaceholderPage(QWidget):
    def __init__(self, title, icon):
        super().__init__()
        self.title = title
        self.icon = icon
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_label = QLabel(self.icon)
        icon_label.setFont(QFont("Arial", 48))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Arial", 24))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        desc_label = QLabel("Coming Soon")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setStyleSheet("color: #666;")
        layout.addWidget(desc_label)
        
    def apply_theme(self, theme_data): 
        bg_color = theme_data.get("bg_color", "#ffffff")
        text_color = theme_data.get("text_color", "#000000")
        
        self.setStyleSheet(f"""
            PlaceholderPage {{
                background-color: {bg_color};
            }}
            QLabel {{
                color: {text_color};
            }}
        """)

# Utility imports
try:
    from famplan.utils.styling import apply_sidebar_button_styling
except ImportError:
    print("Using fallback styling")
    def apply_sidebar_button_styling(button, theme_data):
        pass

class KioskManager(QObject):
    """Enhanced kiosk mode manager with gentler behavior and better stability."""
    
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.is_kiosk_mode = False  # Start disabled for testing
        self.exit_sequence_count = 0
        self.exit_timer = QTimer()
        self.exit_timer.timeout.connect(self.reset_exit_sequence)
        self.blocked_keys = set()
        
        # Gentler cursor management - FIXED
        self.cursor_hide_timeout = 60000  # 60 seconds instead of 10
        self.cursor_timer = QTimer()
        self.cursor_timer.timeout.connect(self.gentle_hide_cursor)
        self.cursor_timer.setSingleShot(True)
        self.cursor_hidden = False
        
        # Less aggressive window management - FIXED
        self.window_restore_timer = QTimer()
        self.window_restore_timer.timeout.connect(self.gentle_window_restore)
        self.window_restore_timer.setSingleShot(True)
        self.last_window_state = None
        
        self.setup_blocked_keys()
        
    def setup_blocked_keys(self):
        """Define keys that should be blocked in kiosk mode."""
        self.blocked_keys = {
            Qt.Key.Key_Alt,
            Qt.Key.Key_Tab,
            Qt.Key.Key_F1, Qt.Key.Key_F2, Qt.Key.Key_F3, Qt.Key.Key_F4,
            Qt.Key.Key_F5, Qt.Key.Key_F6, Qt.Key.Key_F7, Qt.Key.Key_F8,
            Qt.Key.Key_F9, Qt.Key.Key_F10, Qt.Key.Key_F11, Qt.Key.Key_F12,
            Qt.Key.Key_Escape,
            Qt.Key.Key_Home,
            Qt.Key.Key_Meta,
            Qt.Key.Key_Super_L, Qt.Key.Key_Super_R,
        }
    
    def is_key_blocked(self, key, modifiers):
        """Check if a key combination should be blocked."""
        if not self.is_kiosk_mode:
            return False
            
        if key in self.blocked_keys:
            return True
            
        if modifiers & Qt.KeyboardModifier.AltModifier:
            if key in [Qt.Key.Key_Tab, Qt.Key.Key_F4]:
                return True
                
        if modifiers & Qt.KeyboardModifier.MetaModifier:
            return True
            
        if (modifiers & Qt.KeyboardModifier.ControlModifier and 
            modifiers & Qt.KeyboardModifier.AltModifier and
            key == Qt.Key.Key_Delete):
            return True
            
        return False
    
    def handle_exit_sequence(self, key, modifiers):
        """Handle special exit sequence (Ctrl+Alt+Shift+Q)."""
        if (key == Qt.Key.Key_Q and 
            modifiers & Qt.KeyboardModifier.ControlModifier and
            modifiers & Qt.KeyboardModifier.AltModifier and
            modifiers & Qt.KeyboardModifier.ShiftModifier):
            
            self.exit_sequence_count += 1
            print(f"Exit sequence attempt {self.exit_sequence_count}/3")
            
            if self.exit_sequence_count >= 3:
                return True
            else:
                self.exit_timer.start(5000)
                return False
        
        return False
    
    def reset_exit_sequence(self):
        """Reset the exit sequence counter."""
        self.exit_sequence_count = 0
        self.exit_timer.stop()
    
    def enable_kiosk_mode(self):
        """Enable kiosk mode with much gentler behavior."""
        print("Enabling gentle kiosk mode...")
        self.is_kiosk_mode = True
        
        # Much gentler cursor management
        self.setup_gentle_cursor_management()
        
        # Basic security without aggressive window management
        self.main_window.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        
        try:
            self.main_window.installEventFilter(self)
            print("Event filter installed successfully")
        except Exception as e:
            print(f"Warning: Could not install event filter: {e}")
    
    def setup_gentle_cursor_management(self):
        """Setup very gentle cursor hiding that doesn't interfere."""
        print("Cursor management: gentle mode enabled (60s timeout)")
        
    def start_cursor_timer(self):
        """Start cursor hiding timer only if enabled."""
        if self.is_kiosk_mode and hasattr(self, 'cursor_timer'):
            self.cursor_timer.start(self.cursor_hide_timeout)
        
    def gentle_hide_cursor(self):
        """Gently hide cursor only if window is inactive and no movement."""
        if (self.is_kiosk_mode and 
            not self.main_window.underMouse() and
            not self.main_window.hasFocus()):
            try:
                self.main_window.setCursor(QCursor(Qt.CursorShape.BlankCursor))
                self.cursor_hidden = True
                print("Cursor hidden (gentle)")
            except Exception as e:
                print(f"Error hiding cursor: {e}")
        
    def show_cursor(self):
        """Show cursor and restart timer."""
        if self.cursor_hidden:
            try:
                self.main_window.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
                self.cursor_hidden = False
            except Exception as e:
                print(f"Error showing cursor: {e}")
        
        # Restart timer for next hide
        if self.is_kiosk_mode:
            self.start_cursor_timer()
    
    def eventFilter(self, obj, event):
        """Filter events with minimal interference - FIXED."""
        if not self.is_kiosk_mode:
            return False
            
        # Only handle mouse movement to show cursor
        if event.type() == QEvent.Type.MouseMove:
            self.show_cursor()
            
        # Much less aggressive window state management
        if event.type() == QEvent.Type.WindowStateChange:
            # Only intervene if window was actually minimized
            if (hasattr(event, 'oldState') and 
                event.oldState() & Qt.WindowState.WindowMinimized):
                # Gentle restore after delay
                self.window_restore_timer.start(1000)
            
        return False  # Always let events through
    
    def gentle_window_restore(self):
        """Very gentle window restoration that doesn't fight the system."""
        if not self.is_kiosk_mode or not self.main_window:
            return
            
        try:
            current_state = self.main_window.windowState()
            
            # Only restore if actually minimized or hidden
            if current_state & Qt.WindowState.WindowMinimized:
                print("Gently restoring window from minimized state")
                self.main_window.setWindowState(Qt.WindowState.WindowFullScreen)
                self.main_window.raise_()
                self.main_window.activateWindow()
            
        except Exception as e:
            print(f"Gentle window restore error: {e}")
    
    def disable_kiosk_mode(self):
        """Disable kiosk mode completely."""
        print("Disabling kiosk mode")
        self.is_kiosk_mode = False
        
        # Stop all timers
        if hasattr(self, 'cursor_timer'):
            self.cursor_timer.stop()
        if hasattr(self, 'window_restore_timer'):
            self.window_restore_timer.stop()
        
        # Restore normal cursor
        try:
            self.main_window.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
            self.cursor_hidden = False
        except Exception as e:
            print(f"Error restoring cursor: {e}")
        
        # Remove event filter
        try:
            self.main_window.removeEventFilter(self)
        except Exception as e:
            print(f"Error removing event filter: {e}")
    
    def toggle_kiosk_mode(self):
        """Toggle kiosk mode on/off for testing."""
        if self.is_kiosk_mode:
            self.disable_kiosk_mode()
        else:
            self.enable_kiosk_mode()

class OrientationManager:
    """Manages application window orientation with enhanced kiosk support."""
    
    def __init__(self, main_window):
        self.main_window = main_window
        self.is_landscape = True
        
    def toggle_orientation(self):
        self.is_landscape = not self.is_landscape
        self.apply_orientation()
        
    def apply_orientation(self):
        """Apply orientation while maintaining kiosk mode."""
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        
        self.main_window.setGeometry(screen_geometry)
        self.main_window.showFullScreen()
        self.main_window.raise_()
        self.main_window.activateWindow()

class UnifiedDashboard(QMainWindow):
    """Main application window with enhanced kiosk mode and touch support."""

    def __init__(self):
        super().__init__()
        
        # Initialize core managers with error handling
        try:
            self.settings_manager = SettingsManager()
            print("Settings manager initialized")
        except Exception as e:
            print(f"Warning: Settings manager failed: {e}")
            self.settings_manager = SettingsManager()
            
        try:
            self.theme_manager = ThemeManager(is_dark_mode=True)
            print("Theme manager initialized")
        except Exception as e:
            print(f"Warning: Theme manager failed: {e}")
            self.theme_manager = ThemeManager(is_dark_mode=True)
            
        try:
            self.orientation_manager = OrientationManager(self)
            print("Orientation manager initialized")
        except Exception as e:
            print(f"Warning: Orientation manager failed: {e}")
            self.orientation_manager = None
            
        try:
            self.kiosk_manager = KioskManager(self)
            print("Kiosk manager initialized")
        except Exception as e:
            print(f"Warning: Kiosk manager failed: {e}")
            self.kiosk_manager = None

        # Touch management system
        self.touch_manager = None
        self.keyboard_toggle_btn = None

        # Application state
        self.pages = {}
        self.current_page_id = "dashboard"
        self._force_exit = False

        # UI components
        self.sidebar = None
        self.header_bar = None
        self.stacked_widget = None
        self.sidebar_button_group = None

        try:
            print("Starting window setup...")
            self.setup_window()
            print("Window setup complete")
            
            print("Starting UI setup...")
            self.setup_ui()
            print("UI setup complete")
            
            print("Setting up touch support...")
            self.setup_touch_support()
            print("Touch support setup complete")
            
            print("Applying theme...")
            self.apply_theme()
            print("Theme applied")
            
            print("Setting up kiosk mode...")
            self.enable_kiosk_mode()
            print("Kiosk mode setup complete")
            
        except Exception as e:
            print(f"Error during initialization: {e}")
            traceback.print_exc()
            self.create_minimal_fallback(str(e))

    def setup_touch_support(self):
        """Setup app-wide touch and virtual keyboard support."""
        if not TOUCH_MANAGER_AVAILABLE:
            logger.info("Touch manager not available - skipping touch setup")
            return
        
        try:
            # Initialize touch manager
            self.touch_manager = setup_global_touch_support(QApplication.instance(), self)
            
            if self.touch_manager:
                # Add keyboard toggle button to header
                self.create_keyboard_toggle_button()
                
                # Connect touch manager signals
                self.touch_manager.touch_mode_changed.connect(self.on_touch_mode_changed)
                self.touch_manager.keyboard_requested.connect(self.on_keyboard_requested)
                
                # Log status
                status = self.touch_manager.get_touch_status()
                logger.info(f"Touch support initialized: Touch mode: {status['touch_mode_enabled']}, Keyboard available: {status['keyboard_available']}")
            else:
                logger.warning("Touch manager creation failed")
                
        except Exception as e:
            logger.error(f"Error setting up touch support: {e}")
            self.touch_manager = None
    
    def create_keyboard_toggle_button(self):
        """Add virtual keyboard toggle button to the header."""
        if not self.header_bar:
            logger.warning("Header bar not available for keyboard button")
            return
        
        try:
            # Create keyboard toggle button
            self.keyboard_toggle_btn = QPushButton("⌨")  # Keyboard emoji
            self.keyboard_toggle_btn.setFixedSize(40, 40)
            self.keyboard_toggle_btn.setToolTip("Toggle Virtual Keyboard")
            self.keyboard_toggle_btn.clicked.connect(self.toggle_virtual_keyboard)
            
            # Style the button
            self.keyboard_toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f0f0f0;
                    border: 2px solid #d0d0d0;
                    border-radius: 8px;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                    border: 2px solid #007acc;
                }
                QPushButton:pressed {
                    background-color: #007acc;
                    color: white;
                }
            """)
            
            # Add to header layout (assuming header has a layout we can access)
            if hasattr(self.header_bar, 'layout') and self.header_bar.layout():
                # Insert before the last item (usually the exit button)
                layout = self.header_bar.layout()
                layout.insertWidget(layout.count() - 1, self.keyboard_toggle_btn)
            else:
                logger.warning("Could not add keyboard button to header - layout not accessible")
            
            # Initially hide button if not in touch mode
            if self.touch_manager and not self.touch_manager.touch_mode_enabled:
                self.keyboard_toggle_btn.setVisible(False)
                
        except Exception as e:
            logger.error(f"Error creating keyboard toggle button: {e}")
    
    def toggle_virtual_keyboard(self):
        """Toggle virtual keyboard visibility."""
        try:
            if self.touch_manager:
                self.touch_manager.toggle_virtual_keyboard()
            else:
                # Fallback toggle
                toggle_keyboard()
        except Exception as e:
            logger.error(f"Error toggling virtual keyboard: {e}")
    
    def on_touch_mode_changed(self, enabled: bool):
        """Handle touch mode being enabled/disabled."""
        logger.info(f"Touch mode {'enabled' if enabled else 'disabled'}")
        
        # Show/hide keyboard button based on touch mode
        if hasattr(self, 'keyboard_toggle_btn') and self.keyboard_toggle_btn:
            self.keyboard_toggle_btn.setVisible(enabled)
        
        # Adapt UI for touch vs mouse interaction
        if enabled:
            self.adapt_ui_for_touch()
        else:
            self.adapt_ui_for_mouse()
    
    def on_keyboard_requested(self, show: bool, requesting_widget):
        """Handle virtual keyboard show/hide requests."""
        if show:
            logger.debug(f"Virtual keyboard shown for {type(requesting_widget).__name__ if requesting_widget else 'unknown'}")
            self.adjust_for_keyboard(True)
        else:
            logger.debug("Virtual keyboard hidden")
            self.adjust_for_keyboard(False)
    
    def adapt_ui_for_touch(self):
        """Adapt UI for touch interaction."""
        try:
            # Increase spacing in main layouts
            if hasattr(self, 'central_widget') and self.central_widget.layout():
                layout = self.central_widget.layout()
                layout.setSpacing(max(layout.spacing(), 12))
            
            # Make buttons larger throughout the app
            self.enlarge_buttons_for_touch()
            
            # Increase font sizes for better readability
            self.increase_font_sizes_for_touch()
            
            logger.debug("UI adapted for touch")
            
        except Exception as e:
            logger.error(f"Error adapting UI for touch: {e}")
    
    def adapt_ui_for_mouse(self):
        """Adapt UI for mouse/keyboard interaction."""
        try:
            # Restore normal spacing
            if hasattr(self, 'central_widget') and self.central_widget.layout():
                layout = self.central_widget.layout()
                layout.setSpacing(6)  # Normal spacing
            
            # Restore normal button sizes
            self.restore_button_sizes()
            
            logger.debug("UI adapted for mouse")
            
        except Exception as e:
            logger.error(f"Error adapting UI for mouse: {e}")
    
    def adjust_for_keyboard(self, keyboard_visible: bool):
        """Adjust UI layout when virtual keyboard is shown/hidden."""
        try:
            if keyboard_visible:
                # Keyboard is visible - might need to adjust content area
                if hasattr(self, 'stacked_widget'):
                    # Get current page and see if it has input fields
                    current_widget = self.stacked_widget.currentWidget()
                    if current_widget:
                        # Scroll to ensure focused input is visible
                        focused_widget = QApplication.instance().focusWidget()
                        if focused_widget and self.is_input_widget(focused_widget):
                            # Ensure the focused widget is visible above the keyboard
                            self.ensure_widget_visible_above_keyboard(focused_widget)
            else:
                # Keyboard hidden - restore normal view
                pass
                
        except Exception as e:
            logger.error(f"Error adjusting for keyboard: {e}")
    
    def is_input_widget(self, widget):
        """Check if widget is an input widget."""
        return isinstance(widget, (QLineEdit, QTextEdit, QPlainTextEdit))
    
    def ensure_widget_visible_above_keyboard(self, widget):
        """Ensure widget is visible above the virtual keyboard."""
        try:
            # Get widget position relative to window
            widget_pos = widget.mapTo(self, widget.rect().bottomLeft())
            window_height = self.height()
            keyboard_height = 320  # Approximate keyboard height
            
            # If widget would be hidden by keyboard, scroll the view
            if widget_pos.y() > (window_height - keyboard_height - 50):
                # Widget needs to be scrolled up
                if hasattr(self, 'stacked_widget'):
                    current_page = self.stacked_widget.currentWidget()
                    if hasattr(current_page, 'ensureWidgetVisible'):
                        current_page.ensureWidgetVisible(widget)
                        
        except Exception as e:
            logger.error(f"Error ensuring widget visibility: {e}")
    
    def enlarge_buttons_for_touch(self):
        """Make buttons larger for touch interaction."""
        try:
            buttons = self.findChildren(QPushButton)
            for button in buttons:
                current_size = button.minimumSize()
                touch_size = QSize(
                    max(current_size.width(), 44),   # Minimum 44px for accessibility
                    max(current_size.height(), 44)
                )
                button.setMinimumSize(touch_size)
                
        except Exception as e:
            logger.error(f"Error enlarging buttons: {e}")
    
    def restore_button_sizes(self):
        """Restore normal button sizes."""
        try:
            buttons = self.findChildren(QPushButton)
            for button in buttons:
                # Restore to default minimum size
                button.setMinimumSize(QSize(0, 0))
                
        except Exception as e:
            logger.error(f"Error restoring button sizes: {e}")
    
    def increase_font_sizes_for_touch(self):
        """Increase font sizes for touch readability."""
        try:
            widgets = self.findChildren(QWidget)
            for widget in widgets:
                font = widget.font()
                if font.pointSize() > 0 and font.pointSize() < 12:
                    font.setPointSize(12)
                    widget.setFont(font)
                    
        except Exception as e:
            logger.error(f"Error increasing font sizes: {e}")

    def create_minimal_fallback(self, error_details=None):
        """Create minimal interface if main setup fails."""
        print("Creating minimal fallback interface...")
        
        self.setWindowTitle("Family Planner - Safe Mode")
        self.setWindowFlags(Qt.WindowType.Window)
        self.resize(800, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        title_label = QLabel("Family Planner - Safe Mode")
        title_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("color: #E0E0E0; margin-bottom: 20px;")
        layout.addWidget(title_label)
        
        error_label = QLabel("Some components failed to load.\nBasic functionality available.")
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_label.setFont(QFont("Arial", 14))
        error_label.setStyleSheet("color: #B0B0B0; line-height: 1.5;")
        layout.addWidget(error_label)
        
        if error_details:
            details_label = QLabel(f"Error: {error_details}")
            details_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            details_label.setFont(QFont("Arial", 10))
            details_label.setStyleSheet("color: #808080; margin: 20px; padding: 10px; border: 1px solid #444; border-radius: 5px;")
            details_label.setWordWrap(True)
            layout.addWidget(details_label)
        
        layout.addStretch()
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        
        retry_btn = QPushButton("Retry Initialization")
        retry_btn.clicked.connect(self.retry_initialization)
        retry_btn.setFixedHeight(40)
        retry_btn.setFont(QFont("Arial", 12))
        button_layout.addWidget(retry_btn)
        
        exit_btn = QPushButton("Exit Application")
        exit_btn.clicked.connect(self.force_exit)
        exit_btn.setFixedHeight(40)
        exit_btn.setFont(QFont("Arial", 12))
        button_layout.addWidget(exit_btn)
        
        layout.addLayout(button_layout)
        
        self.setStyleSheet("""
            QWidget {
                background-color: #1C1C1C;
                color: #E0E0E0;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        print("Safe mode interface created")

    def retry_initialization(self):
        """Attempt to reinitialize the application."""
        print("Retrying initialization...")
        
        try:
            if self.centralWidget():
                self.centralWidget().setParent(None)
            
            self.pages = {}
            self.current_page_id = "dashboard"
            
            self.setup_window()
            self.setup_ui()
            self.setup_touch_support()
            self.apply_theme()
            self.enable_kiosk_mode()
            
            print("Retry successful!")
            
        except Exception as e:
            print(f"Retry failed: {e}")
            traceback.print_exc()
            self.create_minimal_fallback(f"Retry failed: {str(e)}")

    def setup_window(self):
        """Configure main window properties for kiosk mode - FIXED VERSION."""
        self.setWindowTitle("Family Planner")
        
        # Set icon
        icon_paths = [
            Path(__file__).resolve().parent.parent / "resources" / "icons" / "app_icon.ico",
            Path(__file__).resolve().parent.parent / "resources" / "icons" / "app_icon.png",
        ]
        
        for icon_path in icon_paths:
            if icon_path.exists():
                self.setWindowIcon(QIcon(str(icon_path)))
                break

        # FIXED: Less aggressive window flags
        kiosk_flags = (
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        
        self.setWindowFlags(kiosk_flags)
        
        # FIXED: Set window state more gently
        self.setWindowState(Qt.WindowState.WindowFullScreen)
        
        # Get screen geometry and set size
        screen = QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.geometry()
            self.setGeometry(screen_geometry)
        
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def enable_kiosk_mode(self):
        """Enable enhanced kiosk mode - MODIFIED for testing."""
        if not hasattr(self, 'kiosk_manager') or self.kiosk_manager is None:
            print("Warning: Kiosk manager not available, skipping kiosk mode")
            return
        
        # TEMPORARILY DISABLE KIOSK MODE FOR TESTING
        print("Kiosk mode available but disabled for testing")
        print("Press Ctrl+Shift+K to toggle kiosk mode on/off")
        
        try:
            self.setup_maintenance_shortcuts()
            print("Maintenance shortcuts setup (including Ctrl+Shift+K for kiosk toggle)")
        except Exception as e:
            print(f"Warning: Error setting up shortcuts: {e}")
        
        QTimer.singleShot(500, self.ensure_window_focus)

    def ensure_window_focus(self):
        """Ensure window has proper focus and fullscreen mode."""
        try:
            # Remove any minimum size constraints that might interfere
            self.setMinimumSize(0, 0)
            self.setMaximumSize(16777215, 16777215)  # Reset max size to default
            
            # Force geometry to full screen
            screen = QApplication.primaryScreen()
            screen_geometry = screen.geometry()
            self.setGeometry(screen_geometry)
            
            # Apply window state
            self.setWindowState(
                Qt.WindowState.WindowFullScreen | 
                Qt.WindowState.WindowActive |
                Qt.WindowState.WindowMaximized
            )
            
            # Show with new settings
            self.show()
            self.setFocus()
            self.activateWindow()
            self.raise_()
            
            print("Window focus and fullscreen established")
        except Exception as e:
            print(f"Warning: Error setting window focus: {e}")

    def setup_maintenance_shortcuts(self):
        """Setup maintenance shortcuts that work even in kiosk mode."""
        self.theme_shortcut = QShortcut(QKeySequence("Ctrl+Shift+T"), self)
        self.theme_shortcut.activated.connect(self.toggle_theme)
        
        self.orientation_shortcut = QShortcut(QKeySequence("Ctrl+Shift+R"), self)
        self.orientation_shortcut.activated.connect(self.toggle_orientation)
        
        # Kiosk mode toggle for testing
        self.kiosk_shortcut = QShortcut(QKeySequence("Ctrl+Shift+K"), self)
        self.kiosk_shortcut.activated.connect(self.toggle_kiosk_mode)
        
        # Virtual keyboard toggle shortcut
        if TOUCH_MANAGER_AVAILABLE:
            self.keyboard_shortcut = QShortcut(QKeySequence("Ctrl+Shift+V"), self)
            self.keyboard_shortcut.activated.connect(self.toggle_virtual_keyboard)

    def toggle_kiosk_mode(self):
        """Toggle kiosk mode on/off for testing."""
        if hasattr(self, 'kiosk_manager') and self.kiosk_manager:
            self.kiosk_manager.toggle_kiosk_mode()
            status = "enabled" if self.kiosk_manager.is_kiosk_mode else "disabled"
            print(f"Kiosk mode {status}")

    def setup_ui(self):
        """Setup the main user interface."""
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        main_layout = QHBoxLayout(self.central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.setup_sidebar()
        main_layout.addWidget(self.sidebar)

        self.content_area = QWidget()
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.header_bar = HeaderBar(self.theme_manager)
        self.header_bar.theme_toggle_requested.connect(self.toggle_theme)
        self.header_bar.orientation_toggle_requested.connect(self.toggle_orientation)
        self.header_bar.exit_confirmed.connect(self.request_exit)
        content_layout.addWidget(self.header_bar)

        self.stacked_widget = QStackedWidget()
        self.setup_pages()
        content_layout.addWidget(self.stacked_widget)

        main_layout.addWidget(self.content_area, 1)

    def setup_sidebar(self):
        """Setup navigation sidebar."""
        if NAVIGATION_SIDEBAR_AVAILABLE:
            try:
                self.sidebar = NavigationSidebar()
                if hasattr(self.sidebar, "page_changed"):
                    self.sidebar.page_changed.connect(self.switch_page)
                return
            except Exception as e:
                print(f"Error creating NavigationSidebar: {e}")
        
        self.sidebar = self.create_fallback_sidebar()

    def create_fallback_sidebar(self):
        """Create simple sidebar if NavigationSidebar fails."""
        sidebar = QFrame()
        sidebar.setFixedWidth(80)
        sidebar.setFrameStyle(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(8)

        logo_label = self.create_logo_widget()
        layout.addWidget(logo_label)
        layout.addSpacing(8)

        self.sidebar_button_group = QButtonGroup(self)

        nav_items = [
            ("dashboard", "Home", "Dashboard"),
            ("calendar", "Cal", "Calendar"),
            ("tasks", "Tasks", "Tasks"),
            ("shopping", "Shop", "Shopping"),
            ("notes", "Notes", "Notes"),
            ("weather", "Weather", "Weather"),
            ("media", "Media", "Media"),
            ("settings", "Settings", "Settings"),
        ]

        for page_id, icon, tooltip in nav_items:
            btn = QPushButton(icon)
            btn.setCheckable(True)
            btn.setToolTip(tooltip)
            btn.setFixedSize(64, 64)
            btn.setFont(QFont("Arial", 8))
            btn.clicked.connect(lambda checked, pid=page_id: self.switch_page(pid))
            
            self.sidebar_button_group.addButton(btn)
            layout.addWidget(btn)
            
            if page_id == "dashboard":
                btn.setChecked(True)

        layout.addStretch()
        return sidebar

    def create_logo_widget(self):
        """Create logo widget for sidebar."""
        logo_label = QLabel()
        logo_label.setFixedHeight(64)
        
        possible_paths = [
            Path(__file__).resolve().parent.parent / "resources" / "icons" / "Logo_Icon.png",
            Path("resources/icons/Logo_Icon.png"),
            Path("famplan/resources/icons/Logo_Icon.png"),
        ]
        
        logo_loaded = False
        for logo_path in possible_paths:
            if logo_path.exists():
                pixmap = QPixmap(str(logo_path))
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatio)
                    logo_label.setPixmap(scaled_pixmap)
                    logo_loaded = True
                    break
        
        if not logo_loaded:
            logo_label.setText("FAMILY")
            logo_label.setFont(QFont("Arial", 8, QFont.Weight.Bold))
            
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return logo_label

    def import_shopping_page(self):
        """Dynamically import ShoppingPage after WebEngine is properly initialized."""
        global SHOPPING_PAGE_AVAILABLE, ShoppingPage
        
        try:
            from famplan.pages.shopping_page import ShoppingPage
            SHOPPING_PAGE_AVAILABLE = True
            print("ShoppingPage imported successfully")
            return True
        except ImportError as e:
            print(f"ShoppingPage not available: {e}")
            SHOPPING_PAGE_AVAILABLE = False
            ShoppingPage = None
            return False

    def setup_pages(self):
        """Setup all application pages."""
        # Dashboard
        if DASHBOARD_PAGE_AVAILABLE:
            dashboard_page = DashboardPage()
        else:
            dashboard_page = DashboardPage()  # Fallback is built-in
        self.pages["dashboard"] = dashboard_page
        self.stacked_widget.addWidget(dashboard_page)

        # Calendar
        if CALENDAR_PAGE_AVAILABLE:
            calendar_page = CalendarPage()
        else:
            calendar_page = CalendarPage()  # Fallback is built-in
        self.pages["calendar"] = calendar_page
        self.stacked_widget.addWidget(calendar_page)

        # Tasks
        if TASKS_PAGE_AVAILABLE:
            try:
                tasks_page = TasksPage()
                self.pages["tasks"] = tasks_page
                self.stacked_widget.addWidget(tasks_page)
                print("TasksPage added successfully")
            except Exception as e:
                print(f"Error creating TasksPage: {e}")
                tasks_page = PlaceholderPage("Tasks", "TASKS")
                self.pages["tasks"] = tasks_page
                self.stacked_widget.addWidget(tasks_page)
        else:
            tasks_page = PlaceholderPage("Tasks", "TASKS")
            self.pages["tasks"] = tasks_page
            self.stacked_widget.addWidget(tasks_page)

        # Shopping - Import dynamically
        if self.import_shopping_page():
            try:
                shopping_page = ShoppingPage()
                self.pages["shopping"] = shopping_page
                self.stacked_widget.addWidget(shopping_page)
                print("ShoppingPage added successfully")
            except Exception as e:
                print(f"Error creating ShoppingPage: {e}")
                shopping_page = PlaceholderPage("Shopping", "SHOP")
                self.pages["shopping"] = shopping_page
                self.stacked_widget.addWidget(shopping_page)
        else:
            shopping_page = PlaceholderPage("Shopping", "SHOP")
            self.pages["shopping"] = shopping_page
            self.stacked_widget.addWidget(shopping_page)

        # Settings
        if SETTINGS_PAGE_AVAILABLE:
            try:
                settings_page = SettingsPage()
                if hasattr(settings_page, 'theme_changed'):
                    settings_page.theme_changed.connect(self.on_theme_changed)
                self.pages["settings"] = settings_page
                self.stacked_widget.addWidget(settings_page)
            except Exception as e:
                print(f"Error creating SettingsPage: {e}")
                settings_page = PlaceholderPage("Settings", "CONFIG")
                self.pages["settings"] = settings_page
                self.stacked_widget.addWidget(settings_page)
        else:
            settings_page = PlaceholderPage("Settings", "CONFIG")
            self.pages["settings"] = settings_page
            self.stacked_widget.addWidget(settings_page)

        # Placeholder pages
        placeholder_configs = [
            ("notes", "Notes", "NOTES"),
            ("weather", "Weather", "WEATHER"),
            ("media", "Media", "MEDIA"),
        ]

        for page_id, page_name, icon in placeholder_configs:
            if page_id not in self.pages:
                placeholder_page = PlaceholderPage(page_name, icon)
                self.pages[page_id] = placeholder_page
                self.stacked_widget.addWidget(placeholder_page)

        # Set initial page
        self.switch_page("dashboard")

    def switch_page(self, page_id):
        """Switch to specified page."""
        if page_id in self.pages:
            self.current_page_id = page_id
            page_widget = self.pages[page_id]
            self.stacked_widget.setCurrentWidget(page_widget)

            if hasattr(self.header_bar, 'set_orientation_button_visible'):
                self.header_bar.set_orientation_button_visible(True)
                
            if hasattr(self.header_bar, 'update_orientation_button'):
                if hasattr(self, 'orientation_manager') and self.orientation_manager:
                    self.header_bar.update_orientation_button(self.orientation_manager.is_landscape)

            self.update_sidebar_selection(page_id)

    def update_sidebar_selection(self, selected_page_id):
        """Update sidebar button selection states."""
        theme_data = self.theme_manager.to_dict()
        
        if hasattr(self, "sidebar_button_group") and self.sidebar_button_group:
            for button in self.sidebar_button_group.buttons():
                if button:
                    nav_items = [
                        ("dashboard", "Home"), ("calendar", "Cal"), ("tasks", "Tasks"), ("shopping", "Shop"),
                        ("notes", "Notes"), ("weather", "Weather"), ("media", "Media"), ("settings", "Settings"),
                    ]
                    
                    button_page_id = None
                    for page_id, icon in nav_items:
                        if button.text() == icon:
                            button_page_id = page_id
                            break

                    button.setChecked(button_page_id == selected_page_id)
                    apply_sidebar_button_styling(button, theme_data)

    def toggle_orientation(self):
        """Toggle screen orientation."""
        if not hasattr(self, 'orientation_manager') or self.orientation_manager is None:
            print("Warning: Orientation manager not available")
            return
            
        try:
            self.orientation_manager.toggle_orientation()
            
            if hasattr(self.header_bar, 'update_orientation_button'):
                self.header_bar.update_orientation_button(self.orientation_manager.is_landscape)
                
            if self.current_page_id == "dashboard" and "dashboard" in self.pages:
                dashboard_page = self.pages["dashboard"]
                if hasattr(dashboard_page, 'set_orientation'):
                    dashboard_page.set_orientation(self.orientation_manager.is_landscape)
                elif hasattr(dashboard_page, 'toggle_orientation'):
                    dashboard_page.toggle_orientation()
        except Exception as e:
            print(f"Error toggling orientation: {e}")

    def toggle_theme(self):
        """Toggle between dark and light theme."""
        self.theme_manager.is_dark_mode = not self.theme_manager.is_dark_mode
        if hasattr(self.header_bar, 'update_theme_button'):
            self.header_bar.update_theme_button(self.theme_manager.is_dark_mode)
        self.apply_theme()

    def on_theme_changed(self, is_dark):
        """Handle theme change from settings."""
        self.theme_manager.is_dark_mode = is_dark
        if hasattr(self.header_bar, 'update_theme_button'):
            self.header_bar.update_theme_button(is_dark)
        self.apply_theme()

    def apply_theme(self):
        """Apply current theme to all components."""
        theme_data = self.theme_manager.to_dict()
        
        self.setStyleSheet(self.theme_manager.get_main_stylesheet())

        if hasattr(self.header_bar, 'apply_theme'):
            self.header_bar.apply_theme(theme_data)

        if self.sidebar and hasattr(self.sidebar, 'apply_theme'):
            self.sidebar.apply_theme(theme_data)

        self.update_sidebar_selection(self.current_page_id)

        for page_id, page in self.pages.items():
            if page and hasattr(page, "apply_theme"):
                try:
                    page.apply_theme(theme_data)
                except Exception as e:
                    print(f"Error applying theme to {page_id}: {e}")

    def request_exit(self):
        """Request application exit with confirmation."""
        if hasattr(self, 'kiosk_manager') and self.kiosk_manager and self.kiosk_manager.is_kiosk_mode:
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Exit Confirmation")
            msg_box.setText("Are you sure you want to exit the Family Planner?")
            msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)
            msg_box.setIcon(QMessageBox.Icon.Question)
            
            msg_box.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
            
            result = msg_box.exec()
            if result == QMessageBox.StandardButton.Yes:
                self.force_exit()
        else:
            self.force_exit()

    def force_exit(self):
        """Exit application immediately."""
        self._force_exit = True
        
        if hasattr(self, 'kiosk_manager') and self.kiosk_manager:
            self.kiosk_manager.is_kiosk_mode = False
        
        try:
            self.settings_manager.save_settings()
        except Exception as e:
            print(f"Error saving settings: {e}")
        
        QApplication.quit()

    def keyPressEvent(self, event):
        """Handle keyboard events with enhanced kiosk mode support."""
        modifiers = event.modifiers()
        key = event.key()

        if hasattr(self, 'kiosk_manager') and self.kiosk_manager and self.kiosk_manager.handle_exit_sequence(key, modifiers):
            self.force_exit()
            return

        if (hasattr(self, 'kiosk_manager') and self.kiosk_manager and
            self.kiosk_manager.is_kiosk_mode and
            self.kiosk_manager.is_key_blocked(key, modifiers)):
            event.ignore()
            return

        if key == Qt.Key.Key_T and modifiers & Qt.KeyboardModifier.ControlModifier and modifiers & Qt.KeyboardModifier.ShiftModifier:
            self.toggle_theme()
            return
        elif key == Qt.Key.Key_R and modifiers & Qt.KeyboardModifier.ControlModifier and modifiers & Qt.KeyboardModifier.ShiftModifier:
            self.toggle_orientation()
            return
        elif key == Qt.Key.Key_K and modifiers & Qt.KeyboardModifier.ControlModifier and modifiers & Qt.KeyboardModifier.ShiftModifier:
            self.toggle_kiosk_mode()
            return
        elif key == Qt.Key.Key_V and modifiers & Qt.KeyboardModifier.ControlModifier and modifiers & Qt.KeyboardModifier.ShiftModifier:
            self.toggle_virtual_keyboard()
            return

        if (not hasattr(self, 'kiosk_manager') or not self.kiosk_manager or
            not self.kiosk_manager.is_kiosk_mode) and key == Qt.Key.Key_Q and modifiers & Qt.KeyboardModifier.ControlModifier:
            self.request_exit()
            return

        super().keyPressEvent(event)

    def closeEvent(self, event):
        """Handle window close event."""
        if (hasattr(self, 'kiosk_manager') and self.kiosk_manager and
            self.kiosk_manager.is_kiosk_mode and not self._force_exit):
            event.ignore()
            return
            
        # Clean up touch manager
        if hasattr(self, 'touch_manager') and self.touch_manager:
            if hasattr(self.touch_manager, 'virtual_keyboard') and self.touch_manager.virtual_keyboard:
                self.touch_manager.virtual_keyboard.close()
            
        try:
            self.settings_manager.save_settings()
        except Exception as e:
            print(f"Error saving settings during close: {e}")
            
        event.accept()

    def showEvent(self, event):
        """Handle window show event."""
        super().showEvent(event)
        
        if hasattr(self, 'kiosk_manager') and self.kiosk_manager and self.kiosk_manager.is_kiosk_mode:
            QTimer.singleShot(100, self.maintain_kiosk_mode)

    def maintain_kiosk_mode(self):
        """Maintain kiosk mode properties."""
        if hasattr(self, 'kiosk_manager') and self.kiosk_manager and self.kiosk_manager.is_kiosk_mode:
            try:
                self.showFullScreen()
                self.raise_()
                self.activateWindow()
            except Exception as e:
                print(f"Warning: Error maintaining kiosk mode: {e}")

    def changeEvent(self, event):
        """Handle window state changes."""
        super().changeEvent(event)
        
        if (hasattr(self, 'kiosk_manager') and self.kiosk_manager and
            self.kiosk_manager.is_kiosk_mode and 
            event.type() == QEvent.Type.WindowStateChange):
            QTimer.singleShot(50, self.maintain_kiosk_mode)

    def mousePressEvent(self, event):
        """Handle mouse press events."""
        if (hasattr(self, 'kiosk_manager') and self.kiosk_manager and
            hasattr(self.kiosk_manager, 'show_cursor')):
            self.kiosk_manager.show_cursor()
        super().mousePressEvent(event)

    def wheelEvent(self, event):
        """Handle wheel events."""
        if (hasattr(self, 'kiosk_manager') and self.kiosk_manager and
            hasattr(self.kiosk_manager, 'show_cursor')):
            self.kiosk_manager.show_cursor()
        super().wheelEvent(event)


def main():
    """Main application entry point with touch support."""
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    
    app.setApplicationName("Family Planner")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Family Planner")
    
    app.setQuitOnLastWindowClosed(True)
    
    try:
        window = UnifiedDashboard()
        window.show()
        
        window.raise_()
        window.activateWindow()
        
        # Log final status
        if hasattr(window, 'touch_manager') and window.touch_manager:
            status = window.touch_manager.get_touch_status()
            logger.info(f"Application started with touch support: {status}")
        else:
            logger.info("Application started without touch support")
        
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"Critical error starting application: {e}")
        traceback.print_exc()
        
        error_msg = QMessageBox()
        error_msg.setIcon(QMessageBox.Icon.Critical)
        error_msg.setWindowTitle("Startup Error")
        error_msg.setText(f"Failed to start Family Planner:\n\n{str(e)}")
        error_msg.exec()
        
        sys.exit(1)


if __name__ == "__main__":
    main()
