"""
App-level touch and virtual keyboard management system - OPTIMIZED VERSION
Fast loading with lazy initialization and minimal startup overhead.
"""

import sys
import logging
from typing import Optional, Dict, Any, List
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QFrame, 
    QPushButton, QLabel, QMainWindow, QStackedWidget, QLineEdit,
    QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox
)
from PyQt6.QtGui import QFont, QScreen, QPixmap, QPainter, QColor, QKeyEvent
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject, QEvent, QPoint, QSize

logger = logging.getLogger(__name__)


class TouchManager(QObject):
    """
    OPTIMIZED: Fast-loading touch management system with lazy initialization.
    """
    
    # Signals
    touch_mode_changed = pyqtSignal(bool)
    keyboard_requested = pyqtSignal(bool, QWidget)
    orientation_changed = pyqtSignal(str)
    
    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.main_window = None
        
        # OPTIMIZED: Lazy initialization flags
        self._virtual_keyboard = None
        self._keyboard_created = False
        self._event_filter_installed = False
        
        # Fast initialization - only essentials
        self.touch_mode_enabled = False
        self.keyboard_visible = False
        self.active_input_widget = None
        
        # Settings
        self.touch_threshold = 44
        self.touch_margin = 8
        self.auto_keyboard = True
        
        # Focus stability
        self.keyboard_stable = True
        self.last_focus_widget = None
        self.focus_change_cooldown = 300
        
        # OPTIMIZED: Quick screen detection
        self.screen_info = self._quick_screen_detect()
        self.is_touch_device = self._quick_touch_detect()
        
        # OPTIMIZED: Lazy timer creation
        self._keyboard_hide_timer = None
        self._focus_stabilizer = None
        
        # OPTIMIZED: Minimal setup - defer heavy operations
        self._setup_basic_touch()
        
        logger.debug(f"TouchManager fast init - Touch device: {self.is_touch_device}")
    
    def _quick_screen_detect(self) -> Dict[str, Any]:
        """Quick screen detection without expensive operations."""
        try:
            screen = self.app.primaryScreen()
            if screen:
                geometry = screen.geometry()
                # Don't query DPI immediately - it can be slow
                return {
                    'width': geometry.width(),
                    'height': geometry.height(),
                    'dpi': 96,  # Assume standard, detect later if needed
                    'is_high_dpi': False,  # Detect later if needed
                    'orientation': 'landscape' if geometry.width() > geometry.height() else 'portrait'
                }
        except Exception:
            pass
        
        return {
            'width': 1920, 'height': 1080, 'dpi': 96, 
            'is_high_dpi': False, 'orientation': 'landscape'
        }
    
    def _quick_touch_detect(self) -> bool:
        """Quick touch device detection."""
        # Check environment variable first (fastest)
        try:
            import os
            touch_env = os.environ.get('FAMPLAN_TOUCH_MODE', '').lower()
            if touch_env in ['1', 'true', 'yes', 'on']:
                return True
            elif touch_env in ['0', 'false', 'no', 'off']:
                return False
        except:
            pass
        
        # Simple heuristic - defer complex detection
        screen_info = self.screen_info
        return screen_info['orientation'] == 'portrait' or screen_info['width'] <= 1366
    
    def _setup_basic_touch(self):
        """Minimal touch setup - defer everything else."""
        if self.is_touch_device:
            self.touch_mode_enabled = True
            self.touch_mode_changed.emit(True)
            
            # OPTIMIZED: Install event filter after app is fully loaded
            QTimer.singleShot(2000, self._deferred_setup)
        
        logger.debug("Basic touch setup complete")
    
    def _deferred_setup(self):
        """Deferred initialization of heavy components."""
        try:
            if self.touch_mode_enabled and not self._event_filter_installed:
                self.app.installEventFilter(self)
                self._event_filter_installed = True
                logger.debug("Event filter installed (deferred)")
            
            # Initialize timers when needed
            if self._keyboard_hide_timer is None:
                self._keyboard_hide_timer = QTimer()
                self._keyboard_hide_timer.setSingleShot(True)
                self._keyboard_hide_timer.timeout.connect(self.delayed_keyboard_hide)
            
            if self._focus_stabilizer is None:
                self._focus_stabilizer = QTimer()
                self._focus_stabilizer.setSingleShot(True)
                self._focus_stabilizer.timeout.connect(self.stabilize_focus)
            
            logger.debug("Deferred touch setup complete")
            
        except Exception as e:
            logger.warning(f"Error in deferred setup: {e}")
    
    @property
    def virtual_keyboard(self):
        """Lazy property for virtual keyboard."""
        if self._virtual_keyboard is None and not self._keyboard_created:
            self._create_virtual_keyboard()
        return self._virtual_keyboard
    
    def _create_virtual_keyboard(self):
        """Create virtual keyboard only when needed."""
        if self._keyboard_created:
            return
        
        self._keyboard_created = True
        
        try:
            from .virtual_keyboard import VirtualKeyboard
            
            parent = self.main_window if self.main_window else None
            self._virtual_keyboard = VirtualKeyboard(parent)
            
            # Connect signals
            if self._virtual_keyboard:
                self._virtual_keyboard.text_entered.connect(self.handle_keyboard_input)
                self._virtual_keyboard.keyboard_hidden.connect(self.on_keyboard_hidden)
            
            logger.debug("Virtual keyboard created (lazy)")
            
        except ImportError as e:
            logger.warning(f"Could not import virtual keyboard: {e}")
            self._virtual_keyboard = None
        except Exception as e:
            logger.error(f"Error creating virtual keyboard: {e}")
            self._virtual_keyboard = None
    
    def set_main_window(self, window: QMainWindow):
        """Set the main application window."""
        self.main_window = window
        
        # OPTIMIZED: Only apply basic touch optimization initially
        if self.touch_mode_enabled:
            self._apply_basic_touch_optimization(window)
    
    def _apply_basic_touch_optimization(self, widget: QWidget):
        """Apply only essential touch optimizations for fast startup."""
        try:
            widget.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, True)
            
            # OPTIMIZED: Don't recursively apply to all children at startup
            # This will be done later in deferred setup
            
        except Exception as e:
            logger.warning(f"Error in basic touch optimization: {e}")
    
    def apply_full_touch_optimization(self, widget: QWidget):
        """Apply full touch optimizations (called later)."""
        if not self.touch_mode_enabled:
            return
        
        try:
            widget.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, True)
            self.apply_touch_styling(widget)
            
            # Apply to children
            for child in widget.findChildren(QWidget):
                self.apply_full_touch_optimization(child)
                
        except Exception as e:
            logger.warning(f"Error in full touch optimization: {e}")
    
    def apply_touch_styling(self, widget: QWidget):
        """Apply touch-friendly styling."""
        try:
            if isinstance(widget, QPushButton):
                current_size = widget.minimumSize()
                touch_size = QSize(
                    max(current_size.width(), self.touch_threshold),
                    max(current_size.height(), self.touch_threshold)
                )
                widget.setMinimumSize(touch_size)
                
                font = widget.font()
                if font.pointSize() < 12:
                    font.setPointSize(12)
                    widget.setFont(font)
            
            if hasattr(widget, 'layout') and widget.layout():
                layout = widget.layout()
                layout.setSpacing(max(layout.spacing(), self.touch_margin))
                
        except Exception as e:
            logger.warning(f"Error applying touch styling: {e}")
    
    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        """Optimized event filter."""
        if not self.touch_mode_enabled:
            return False
        
        try:
            # OPTIMIZED: Handle only essential events
            event_type = event.type()
            
            if event_type == QEvent.Type.FocusIn:
                self.handle_focus_in_stable(obj)
            elif event_type == QEvent.Type.FocusOut:
                self.handle_focus_out_stable(obj)
            
        except Exception as e:
            logger.warning(f"Error in event filter: {e}")
        
        return False
    
    def handle_focus_in_stable(self, widget: QObject):
        """Handle focus in with stability checks."""
        if not self.auto_keyboard or not self.keyboard_stable:
            return
        
        # Stop hide timer
        if self._keyboard_hide_timer:
            self._keyboard_hide_timer.stop()
        
        if widget == self.last_focus_widget:
            return
        
        self.last_focus_widget = widget
        
        if self.is_input_widget(widget) and widget != self.active_input_widget:
            logger.debug(f"Focus: {type(widget).__name__}")
            self.active_input_widget = widget
            self.show_virtual_keyboard(widget)
            
            self.keyboard_stable = False
            if self._focus_stabilizer:
                self._focus_stabilizer.start(self.focus_change_cooldown)
    
    def handle_focus_out_stable(self, widget: QObject):
        """Handle focus out with delay."""
        if widget == self.active_input_widget and self._keyboard_hide_timer:
            self._keyboard_hide_timer.start(800)
    
    def stabilize_focus(self):
        """Reset focus stability."""
        self.keyboard_stable = True
    
    def delayed_keyboard_hide(self):
        """Hide keyboard after delay if appropriate."""
        if not self.touch_mode_enabled:
            return
        
        focused = self.app.focusWidget()
        if not focused or not self.is_input_widget(focused):
            self.hide_virtual_keyboard()
            self.active_input_widget = None
            self.last_focus_widget = None
    
    def is_input_widget(self, widget: QObject) -> bool:
        """Check if widget needs virtual keyboard."""
        input_types = (QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox)
        return isinstance(widget, input_types)
    
    def show_virtual_keyboard(self, requesting_widget: QWidget = None):
        """Show virtual keyboard with lazy creation."""
        if not self.touch_mode_enabled or self.keyboard_visible:
            return
        
        try:
            # OPTIMIZED: Create keyboard only when actually needed
            keyboard = self.virtual_keyboard
            if keyboard:
                keyboard.show()
                self.keyboard_visible = True
                self.keyboard_requested.emit(True, requesting_widget)
                self.position_virtual_keyboard()
                
        except Exception as e:
            logger.error(f"Error showing keyboard: {e}")
    
    def hide_virtual_keyboard(self, force: bool = False):
        """Hide virtual keyboard."""
        try:
            if self._virtual_keyboard and (self.keyboard_visible or force):
                self._virtual_keyboard.hide()
                self.keyboard_visible = False
                self.keyboard_requested.emit(False, None)
                
        except Exception as e:
            logger.error(f"Error hiding keyboard: {e}")
    
    def toggle_virtual_keyboard(self, requesting_widget: QWidget = None):
        """Toggle keyboard visibility."""
        if self.keyboard_visible:
            self.hide_virtual_keyboard()
        else:
            self.show_virtual_keyboard(requesting_widget)
    
    def handle_keyboard_input(self, text: str):
        """Handle keyboard input efficiently."""
        try:
            focused_widget = self.app.focusWidget()
            if not focused_widget:
                return
            
            if text == '\b':
                key_event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Backspace, Qt.KeyboardModifier.NoModifier)
                self.app.sendEvent(focused_widget, key_event)
            elif text == '\n':
                key_event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier)
                self.app.sendEvent(focused_widget, key_event)
            else:
                if isinstance(focused_widget, QLineEdit):
                    focused_widget.insert(text)
                elif isinstance(focused_widget, (QTextEdit, QPlainTextEdit)):
                    focused_widget.insertPlainText(text)
                    
        except Exception as e:
            logger.error(f"Error handling keyboard input: {e}")
    
    def on_keyboard_hidden(self):
        """Handle keyboard hidden."""
        self.keyboard_visible = False
        self.active_input_widget = None
        self.last_focus_widget = None
    
    def position_virtual_keyboard(self):
        """Position keyboard efficiently."""
        if not self._virtual_keyboard or not self.main_window:
            return
        
        try:
            main_rect = self.main_window.geometry()
            keyboard_size = self._virtual_keyboard.size()
            
            x = main_rect.x() + (main_rect.width() - keyboard_size.width()) // 2
            y = main_rect.y() + main_rect.height() - keyboard_size.height() - 20
            
            self._virtual_keyboard.move(x, y)
            
        except Exception as e:
            logger.warning(f"Error positioning keyboard: {e}")
    
    def enable_touch_mode(self):
        """Enable touch mode."""
        if self.touch_mode_enabled:
            return
        
        self.touch_mode_enabled = True
        self.touch_mode_changed.emit(True)
        
        if self.main_window:
            self._apply_basic_touch_optimization(self.main_window)
        
        # Schedule full optimization for later
        QTimer.singleShot(1000, self._apply_full_optimization)
    
    def _apply_full_optimization(self):
        """Apply full touch optimization after startup."""
        if self.main_window and self.touch_mode_enabled:
            self.apply_full_touch_optimization(self.main_window)
            logger.debug("Full touch optimization applied")
    
    def disable_touch_mode(self):
        """Disable touch mode."""
        if not self.touch_mode_enabled:
            return
        
        self.touch_mode_enabled = False
        self.touch_mode_changed.emit(False)
        self.hide_virtual_keyboard(force=True)
    
    def get_touch_status(self) -> Dict[str, Any]:
        """Get touch status efficiently."""
        return {
            'touch_mode_enabled': self.touch_mode_enabled,
            'is_touch_device': self.is_touch_device,
            'keyboard_visible': self.keyboard_visible,
            'keyboard_available': self._virtual_keyboard is not None,
            'keyboard_created': self._keyboard_created,
            'active_input_widget': type(self.active_input_widget).__name__ if self.active_input_widget else None,
            'screen_info': self.screen_info,
            'auto_keyboard': self.auto_keyboard,
            'keyboard_stable': self.keyboard_stable
        }
    
    def set_auto_keyboard(self, enabled: bool):
        """Set auto keyboard mode."""
        self.auto_keyboard = enabled
        if not enabled and self.keyboard_visible:
            self.hide_virtual_keyboard(force=True)


# OPTIMIZED integration functions
def setup_global_touch_support(app: QApplication, main_window: QMainWindow) -> TouchManager:
    """
    OPTIMIZED: Fast setup of global touch support.
    """
    logger.debug("Setting up optimized touch support...")
    
    # Create touch manager with minimal initialization
    touch_manager = TouchManager(app)
    touch_manager.set_main_window(main_window)
    
    # Store reference
    app.touch_manager = touch_manager
    
    # Connect signals
    def on_touch_mode_changed(enabled: bool):
        logger.debug(f"Touch mode {'enabled' if enabled else 'disabled'}")
    
    touch_manager.touch_mode_changed.connect(on_touch_mode_changed)
    
    # Log basic status without expensive operations
    logger.debug(f"Touch support initialized (fast mode)")
    
    return touch_manager


# Fast utility functions
def get_touch_manager(app: QApplication = None) -> Optional[TouchManager]:
    """Get touch manager instance."""
    if app is None:
        app = QApplication.instance()
    return getattr(app, 'touch_manager', None)


def is_touch_mode() -> bool:
    """Check if touch mode is enabled."""
    touch_manager = get_touch_manager()
    return touch_manager.touch_mode_enabled if touch_manager else False


def show_keyboard(widget: QWidget = None):
    """Show virtual keyboard."""
    touch_manager = get_touch_manager()
    if touch_manager:
        touch_manager.show_virtual_keyboard(widget)


def hide_keyboard():
    """Hide virtual keyboard."""
    touch_manager = get_touch_manager()
    if touch_manager:
        touch_manager.hide_virtual_keyboard()


def toggle_keyboard(widget: QWidget = None):
    """Toggle virtual keyboard."""
    touch_manager = get_touch_manager()
    if touch_manager:
        touch_manager.toggle_virtual_keyboard(widget)
