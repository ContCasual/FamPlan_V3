"""
Enhanced embedded browser widget that intelligently handles frame-blocking and web security restrictions.
"""

import sys
import webbrowser
import json
from typing import Optional, Dict, Any, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QPushButton, QProgressBar, QMessageBox, QApplication,
    QComboBox, QLineEdit, QToolButton, QMenu
)
from PyQt6.QtGui import QFont, QIcon, QAction
from PyQt6.QtCore import Qt, QUrl, QTimer, pyqtSignal

# Import WebEngine utilities
try:
    from webengine_init import (
        create_webengine_view, is_webengine_available, 
        get_webengine_status, check_webengine_availability
    )
    WEBENGINE_AVAILABLE = True
except ImportError:
    WEBENGINE_AVAILABLE = False
    def create_webengine_view(): return None
    def is_webengine_available(): return False
    def get_webengine_status(): return {'available': False}
    def check_webengine_availability(): return False


class FrameAwareBrowserWidget(QFrame):
    """
    Enhanced embedded browser widget that intelligently handles:
    - Frame-blocking (X-Frame-Options)
    - Content Security Policy restrictions
    - JavaScript errors
    - Network issues
    - Alternative embedding strategies
    """
    
    # Signals
    page_loaded = pyqtSignal(bool)
    navigation_requested = pyqtSignal(str)
    frame_blocked = pyqtSignal(str)  # Emitted when a page blocks embedding
    
    # Predefined sites with known embedding compatibility
    COMPATIBLE_SITES = {
        'Google': {
            'url': 'https://www.google.com',
            'embeddable': True,
            'alternatives': []
        },
        'DuckDuckGo': {
            'url': 'https://duckduckgo.com',
            'embeddable': True,
            'alternatives': []
        },
        'Wikipedia': {
            'url': 'https://en.wikipedia.org',
            'embeddable': True,
            'alternatives': []
        },
        'Sainsburys': {
            'url': 'https://www.sainsburys.co.uk/gol-ui/groceries',
            'embeddable': False,  # Known to block frames
            'alternatives': [
                'https://www.sainsburys.co.uk',  # Sometimes main page works
                'https://m.sainsburys.co.uk'     # Mobile version might work
            ]
        },
        'Tesco': {
            'url': 'https://www.tesco.com/groceries',
            'embeddable': False,
            'alternatives': ['https://www.tesco.com']
        },
        'ASDA': {
            'url': 'https://groceries.asda.com',
            'embeddable': False,
            'alternatives': ['https://www.asda.com']
        },
        'Amazon': {
            'url': 'https://www.amazon.co.uk',
            'embeddable': False,
            'alternatives': []
        }
    }
    
    def __init__(self, 
                 initial_url: str = "https://www.google.com",
                 site_name: str = "Website",
                 site_color: str = "#2196F3",
                 show_controls: bool = True,
                 show_alternatives: bool = True,
                 parent=None):
        """
        Initialize frame-aware browser widget.
        
        Args:
            initial_url: URL to load initially
            site_name: Display name for the site
            site_color: Theme color for the header
            show_controls: Whether to show navigation controls
            show_alternatives: Whether to show alternative URLs for blocked sites
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.initial_url = initial_url
        self.site_name = site_name
        self.site_color = site_color
        self.show_controls = show_controls
        self.show_alternatives = show_alternatives
        
        self.web_view = None
        self.loading_progress = None
        self.is_embedded_mode = False
        self.frame_blocked_detected = False
        self.load_attempts = 0
        self.max_load_attempts = 3
        
        # Timer for detecting frame blocking
        self.frame_check_timer = QTimer()
        self.frame_check_timer.timeout.connect(self.check_for_frame_blocking)
        self.frame_check_timer.setSingleShot(True)
        
        self.setup_ui()
        self.load_initial_page()
    
    def setup_ui(self):
        """Setup the widget UI."""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        if self.show_controls:
            self.create_enhanced_header(layout)
        
        self.create_content_area(layout)
    
    def create_enhanced_header(self, layout):
        """Create enhanced header with site selection and alternatives."""
        header_frame = QFrame()
        header_frame.setFixedHeight(60)
        header_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {self.site_color};
                border: none;
            }}
        """)
        
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 5, 15, 5)
        header_layout.setSpacing(5)
        
        # Top row - Title and main controls
        top_row = QHBoxLayout()
        
        # Site title
        title = QLabel(f"ðŸŒ {self.site_name}")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        top_row.addWidget(title)
        
        top_row.addStretch()
        
        # Main control buttons
        self.create_main_controls(top_row)
        
        header_layout.addLayout(top_row)
        
        # Bottom row - Site selector and alternatives (if enabled)
        if self.show_alternatives:
            bottom_row = QHBoxLayout()
            self.create_site_selector(bottom_row)
            header_layout.addLayout(bottom_row)
        
        layout.addWidget(header_frame)
        
        # Progress bar
        self.loading_progress = QProgressBar()
        self.loading_progress.setFixedHeight(3)
        self.loading_progress.setTextVisible(False)
        self.loading_progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: #e0e0e0;
            }
            QProgressBar::chunk {
                background-color: #4caf50;
            }
        """)
        self.loading_progress.setVisible(False)
        layout.addWidget(self.loading_progress)
        
        # Warning banner (hidden by default)
        self.warning_banner = QFrame()
        self.warning_banner.setFixedHeight(40)
        self.warning_banner.setStyleSheet("""
            QFrame {
                background-color: #ff9800;
                border: none;
            }
        """)
        self.warning_banner.setVisible(False)
        
        warning_layout = QHBoxLayout(self.warning_banner)
        warning_layout.setContentsMargins(15, 8, 15, 8)
        
        self.warning_label = QLabel()
        self.warning_label.setStyleSheet("color: white; font-weight: bold;")
        warning_layout.addWidget(self.warning_label)
        
        warning_layout.addStretch()
        
        try_alt_btn = QPushButton("Try Alternative")
        try_alt_btn.setStyleSheet(self.get_button_style("#ff9800"))
        try_alt_btn.clicked.connect(self.try_alternative_url)
        warning_layout.addWidget(try_alt_btn)
        
        layout.addWidget(self.warning_banner)
    
    def create_main_controls(self, layout):
        """Create main navigation control buttons."""
        button_style = self.get_button_style(self.site_color)
        
        # Refresh button
        self.refresh_btn = QPushButton("ðŸ”„")
        self.refresh_btn.setToolTip("Refresh page")
        self.refresh_btn.setStyleSheet(button_style)
        self.refresh_btn.clicked.connect(self.refresh_page)
        layout.addWidget(self.refresh_btn)
        
        # Home button
        self.home_btn = QPushButton("ðŸ ")
        self.home_btn.setToolTip("Go to homepage")
        self.home_btn.setStyleSheet(button_style)
        self.home_btn.clicked.connect(self.go_home)
        layout.addWidget(self.home_btn)
        
        # External browser button
        external_btn = QPushButton("â†—ï¸")
        external_btn.setToolTip("Open in external browser")
        external_btn.setStyleSheet(button_style)
        external_btn.clicked.connect(self.open_external)
        layout.addWidget(external_btn)
        
        # Update button states
        webengine_available = WEBENGINE_AVAILABLE and is_webengine_available()
        self.refresh_btn.setEnabled(webengine_available)
        self.home_btn.setEnabled(webengine_available)
    
    def create_site_selector(self, layout):
        """Create site selector dropdown."""
        # Site selector
        site_label = QLabel("Site:")
        site_label.setStyleSheet("color: white; font-size: 11px;")
        layout.addWidget(site_label)
        
        self.site_combo = QComboBox()
        self.site_combo.setFixedWidth(120)
        self.site_combo.setStyleSheet("""
            QComboBox {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 11px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border: none;
            }
        """)
        
        # Populate with compatible sites
        for site_name in self.COMPATIBLE_SITES.keys():
            self.site_combo.addItem(site_name)
        
        self.site_combo.currentTextChanged.connect(self.on_site_selected)
        layout.addWidget(self.site_combo)
        
        layout.addStretch()
        
        # URL input for custom sites
        url_label = QLabel("Custom URL:")
        url_label.setStyleSheet("color: white; font-size: 11px;")
        layout.addWidget(url_label)
        
        self.url_input = QLineEdit()
        self.url_input.setFixedWidth(200)
        self.url_input.setPlaceholderText("Enter URL...")
        self.url_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 11px;
            }
        """)
        self.url_input.returnPressed.connect(self.load_custom_url)
        layout.addWidget(self.url_input)
        
        go_btn = QPushButton("Go")
        go_btn.setFixedWidth(30)
        go_btn.setStyleSheet(self.get_button_style(self.site_color, small=True))
        go_btn.clicked.connect(self.load_custom_url)
        layout.addWidget(go_btn)
    
    def get_button_style(self, color: str, small: bool = False) -> str:
        """Get button styling."""
        padding = "3px 8px" if small else "5px 12px"
        font_size = "10px" if small else "11px"
        
        return f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                padding: {padding};
                font-weight: bold;
                font-size: {font_size};
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.3);
            }}
            QPushButton:disabled {{
                background-color: rgba(255, 255, 255, 0.1);
                color: rgba(255, 255, 255, 0.5);
            }}
        """
    
    def create_content_area(self, layout):
        """Create the main content area."""
        status = get_webengine_status() if WEBENGINE_AVAILABLE else {'available': False}
        
        if (WEBENGINE_AVAILABLE and 
            status.get('modules_available', False) and 
            status.get('ready', False)):
            self.create_webengine_browser(layout)
        else:
            self.create_fallback_content(layout, status)
    
    def create_webengine_browser(self, layout):
        """Create WebEngine browser with enhanced error detection."""
        try:
            print(f"Creating enhanced WebEngine view for {self.site_name}...")
            
            self.web_view = create_webengine_view()
            if self.web_view is None:
                raise Exception("WebEngine view creation failed")
            
            # Connect signals
            self.connect_webengine_signals()
            
            # Enable JavaScript console message capture
            if hasattr(self.web_view.page(), 'javaScriptConsoleMessage'):
                self.web_view.page().javaScriptConsoleMessage = self.handle_js_console_message
            
            layout.addWidget(self.web_view)
            self.is_embedded_mode = True
            
            print(f"âœ“ Enhanced WebEngine browser created for {self.site_name}")
            
        except Exception as e:
            print(f"âœ— Enhanced WebEngine browser creation failed: {e}")
            self.create_fallback_content(layout, {'error': str(e)})
    
    def handle_js_console_message(self, level, message, line_number, source_id):
        """Handle JavaScript console messages to detect frame blocking."""
        print(f"JS Console: {message}")
        
        # Check for frame blocking indicators
        frame_block_indicators = [
            "refused to display",
            "x-frame-options",
            "sameorigin",
            "frame window timed out",
            "content security policy"
        ]
        
        message_lower = message.lower()
        for indicator in frame_block_indicators:
            if indicator in message_lower:
                print(f"Frame blocking detected: {message}")
                self.handle_frame_blocking(message)
                break
    
    def handle_frame_blocking(self, error_message: str):
        """Handle detected frame blocking."""
        if self.frame_blocked_detected:
            return  # Already handled
        
        self.frame_blocked_detected = True
        self.frame_blocked.emit(error_message)
        
        # Show warning banner
        self.warning_label.setText("âš ï¸ This site blocks embedding - trying alternatives...")
        self.warning_banner.setVisible(True)
        
        # Try alternative URL after a short delay
        QTimer.singleShot(2000, self.try_alternative_url)
    
    def try_alternative_url(self):
        """Try loading an alternative URL for frame-blocked sites."""
        if self.load_attempts >= self.max_load_attempts:
            self.show_external_option()
            return
        
        # Find alternatives for current site
        current_site = self.get_current_site_config()
        if current_site and current_site.get('alternatives'):
            alternatives = current_site['alternatives']
            if self.load_attempts < len(alternatives):
                alt_url = alternatives[self.load_attempts]
                print(f"Trying alternative URL: {alt_url}")
                self.load_attempts += 1
                self.load_url(alt_url)
                return
        
        self.show_external_option()
    
    def show_external_option(self):
        """Show external browser option when all alternatives fail."""
        self.warning_label.setText("ðŸŒ Site requires external browser - click to open")
        self.warning_banner.setVisible(True)
        
        # Update try alternative button to open external
        if hasattr(self, 'warning_banner'):
            for child in self.warning_banner.findChildren(QPushButton):
                if "Try Alternative" in child.text():
                    child.setText("Open External")
                    child.clicked.disconnect()
                    child.clicked.connect(self.open_external)
                    break
    
    def get_current_site_config(self) -> Optional[Dict]:
        """Get configuration for current site."""
        for site_name, config in self.COMPATIBLE_SITES.items():
            if config['url'] in self.initial_url:
                return config
        return None
    
    def on_site_selected(self, site_name: str):
        """Handle site selection from dropdown."""
        if site_name in self.COMPATIBLE_SITES:
            config = self.COMPATIBLE_SITES[site_name]
            self.load_url(config['url'])
            self.site_name = site_name
    
    def load_custom_url(self):
        """Load URL from custom input."""
        url = self.url_input.text().strip()
        if url:
            self.load_url(url)
    
    def connect_webengine_signals(self):
        """Connect WebEngine signals."""
        if not self.web_view:
            return
        
        try:
            if hasattr(self.web_view, 'loadStarted'):
                self.web_view.loadStarted.connect(self.on_load_started)
            
            if hasattr(self.web_view, 'loadProgress') and self.loading_progress:
                self.web_view.loadProgress.connect(self.on_load_progress)
            
            if hasattr(self.web_view, 'loadFinished'):
                self.web_view.loadFinished.connect(self.on_load_finished)
                
            if hasattr(self.web_view, 'urlChanged'):
                self.web_view.urlChanged.connect(self.on_url_changed)
                
        except Exception as e:
            print(f"Warning: Could not connect WebEngine signals: {e}")
    
    def load_initial_page(self):
        """Load the initial page."""
        if self.is_embedded_mode and self.web_view:
            self.load_url(self.initial_url)
    
    def load_url(self, url: str):
        """Load a URL with frame-blocking detection."""
        if not self.is_embedded_mode or not self.web_view:
            print(f"Cannot load URL - embedded browser not available")
            return False
        
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Reset frame blocking detection
            self.frame_blocked_detected = False
            self.warning_banner.setVisible(False)
            
            # Start frame check timer
            self.frame_check_timer.start(5000)  # Check after 5 seconds
            
            self.web_view.setUrl(QUrl(url))
            self.navigation_requested.emit(url)
            return True
        except Exception as e:
            print(f"Error loading URL {url}: {e}")
            return False
    
    def check_for_frame_blocking(self):
        """Check if frame blocking occurred (timeout method)."""
        if (not self.frame_blocked_detected and 
            self.is_embedded_mode and 
            self.web_view):
            
            try:
                # Check if page seems empty or blocked
                current_url = self.web_view.url().toString()
                if not current_url or current_url == "about:blank":
                    print("Possible frame blocking detected (empty page)")
                    self.handle_frame_blocking("Page appears to be blocked")
            except Exception as e:
                print(f"Error checking for frame blocking: {e}")
    
    def create_fallback_content(self, layout, status: Dict[str, Any]):
        """Create fallback content when WebEngine is unavailable."""
        fallback_widget = QWidget()
        fallback_layout = QVBoxLayout(fallback_widget)
        fallback_layout.setSpacing(20)
        fallback_layout.setContentsMargins(30, 30, 30, 30)
        
        # Error message
        error_title = self.determine_error_message(status)
        error_label = QLabel(error_title)
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        error_label.setStyleSheet("color: #d32f2f; padding: 15px;")
        fallback_layout.addWidget(error_label)
        
        # Instructions
        instructions = self.create_fallback_instructions(status)
        instructions_label = QLabel(instructions)
        instructions_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instructions_label.setWordWrap(True)
        instructions_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #555;
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                padding: 20px;
                line-height: 1.5;
            }
        """)
        fallback_layout.addWidget(instructions_label)
        
        # External browser button
        browser_btn = QPushButton(f"ðŸŒ Open {self.site_name} in Browser")
        browser_btn.setFixedHeight(45)
        browser_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        browser_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.site_color};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
            }}
            QPushButton:hover {{
                background-color: {self.adjust_color_brightness(self.site_color, 0.9)};
            }}
        """)
        browser_btn.clicked.connect(self.open_external)
        fallback_layout.addWidget(browser_btn)
        
        fallback_layout.addStretch()
        layout.addWidget(fallback_widget)
    
    def determine_error_message(self, status: Dict[str, Any]) -> str:
        """Determine appropriate error message based on status."""
        if not WEBENGINE_AVAILABLE:
            return "Browser Module Missing"
        elif not status.get('modules_available', False):
            return "PyQt6-WebEngine Not Installed"
        elif not status.get('attributes_set', False):
            return "Browser Not Properly Initialized"
        elif not status.get('ready', False):
            return "Browser Not Ready"
        else:
            return "Browser Error"
    
    def create_fallback_instructions(self, status: Dict[str, Any]) -> str:
        """Create instructions based on the specific issue."""
        if not WEBENGINE_AVAILABLE or not status.get('modules_available', False):
            return (
                "To enable embedded browsing:\n\n"
                "1. Close the application\n"
                "2. Install PyQt6-WebEngine:\n"
                "   pip install PyQt6-WebEngine\n"
                "3. Restart the application\n\n"
                "The embedded browser will then work automatically."
            )
        else:
            return (
                "The embedded browser could not be initialized.\n"
                "This may be due to system compatibility issues.\n\n"
                "Try restarting the application. If the problem persists,\n"
                "you can still use the external browser option below."
            )
    
    def adjust_color_brightness(self, hex_color: str, factor: float) -> str:
        """Adjust hex color brightness."""
        try:
            hex_color = hex_color.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            rgb = tuple(int(c * factor) for c in rgb)
            rgb = tuple(min(255, max(0, c)) for c in rgb)
            return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            return hex_color
    
    def refresh_page(self):
        """Refresh the current page."""
        if self.is_embedded_mode and self.web_view:
            try:
                self.load_attempts = 0  # Reset attempts on manual refresh
                if hasattr(self.web_view, 'reload'):
                    self.web_view.reload()
                else:
                    current_url = self.web_view.url().toString()
                    self.load_url(current_url)
            except Exception as e:
                print(f"Error refreshing page: {e}")
    
    def go_home(self):
        """Navigate to the home URL."""
        self.load_attempts = 0  # Reset attempts
        self.load_url(self.initial_url)
    
    def open_external(self):
        """Open current or initial URL in external browser."""
        try:
            if self.is_embedded_mode and self.web_view:
                url = self.web_view.url().toString()
            else:
                url = self.initial_url
            
            if not url or url == "about:blank":
                url = self.initial_url
            
            webbrowser.open(url)
            print(f"Opened {url} in external browser")
        except Exception as e:
            print(f"Error opening external browser: {e}")
            QMessageBox.warning(
                self, "Browser Error",
                f"Could not open browser: {str(e)}\n\nURL: {self.initial_url}"
            )
    
    def get_current_url(self) -> str:
        """Get the current URL."""
        if self.is_embedded_mode and self.web_view:
            return self.web_view.url().toString()
        return self.initial_url
    
    def is_loading(self) -> bool:
        """Check if page is currently loading."""
        return self.loading_progress and self.loading_progress.isVisible()
    
    def get_frame_status(self) -> Dict[str, Any]:
        """Get detailed status about frame blocking and compatibility."""
        return {
            'is_embedded_mode': self.is_embedded_mode,
            'frame_blocked_detected': self.frame_blocked_detected,
            'load_attempts': self.load_attempts,
            'max_load_attempts': self.max_load_attempts,
            'current_url': self.get_current_url(),
            'is_loading': self.is_loading(),
            'webengine_available': WEBENGINE_AVAILABLE and is_webengine_available()
        }
    
    # Signal handlers
    def on_load_started(self):
        """Handle load start."""
        if self.loading_progress:
            self.loading_progress.setVisible(True)
            self.loading_progress.setValue(0)
        print(f"Started loading {self.site_name}...")
    
    def on_load_progress(self, progress: int):
        """Handle load progress."""
        if self.loading_progress:
            self.loading_progress.setValue(progress)
    
    def on_load_finished(self, success: bool):
        """Handle load completion."""
        if self.loading_progress:
            self.loading_progress.setVisible(False)
        
        # Stop frame check timer since load finished
        self.frame_check_timer.stop()
        
        self.page_loaded.emit(success)
        
        if success:
            print(f"âœ“ {self.site_name} loaded successfully")
            # Hide warning banner on successful load
            if hasattr(self, 'warning_banner'):
                self.warning_banner.setVisible(False)
        else:
            print(f"âœ— Failed to load {self.site_name}")
            # Start frame blocking check on failed load
            QTimer.singleShot(1000, self.check_for_frame_blocking)
    
    def on_url_changed(self, url):
        """Handle URL changes."""
        print(f"URL changed to: {url.toString()}")
        # Reset frame blocking detection on URL change
        self.frame_blocked_detected = False
    
    def apply_theme(self, theme_data: Dict[str, str]):
        """Apply theme to the widget."""
        bg_color = theme_data.get("card_bg", "#ffffff")
        text_color = theme_data.get("text_color", "#000000")
        border_color = theme_data.get("border_color", "#e0e0e0")
        
        self.setStyleSheet(f"""
            FrameAwareBrowserWidget {{
                background-color: {bg_color};
                border: 1px solid {border_color};
            }}
            QLabel {{
                color: {text_color};
            }}
        """)


# Specialized widgets for different sites
class SmartSainsburysBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Sainsbury's with smart fallbacks."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.sainsburys.co.uk/gol-ui/groceries",
            site_name="Sainsbury's Groceries",
            site_color="#ff6600",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )


class SmartAmazonBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Amazon with smart fallbacks."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.amazon.co.uk",
            site_name="Amazon UK",
            site_color="#ff9900",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )


class SmartTescoBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Tesco with smart fallbacks."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.tesco.com/groceries",
            site_name="Tesco Groceries",
            site_color="#00539f",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )


# Test function
def main():
    """Test the frame-aware browser widget."""
    print("Testing FrameAwareBrowserWidget...")
    
    app = QApplication(sys.argv)
    
    # Create test window
    from PyQt6.QtWidgets import QMainWindow, QTabWidget
    
    window = QMainWindow()
    window.setWindowTitle("Frame-Aware Browser Test")
    window.resize(1400, 900)
    
    # Create tab widget with different browser instances
    tab_widget = QTabWidget()
    
    # Google (should work fine)
    google_browser = FrameAwareBrowserWidget(
        "https://www.google.com",
        "Google Search",
        "#4285f4"
    )
    tab_widget.addTab(google_browser, "Google")
    
    # Sainsbury's (will detect frame blocking)
    sainsburys_browser = SmartSainsburysBrowserWidget()
    tab_widget.addTab(sainsburys_browser, "Sainsbury's")
    
    # Amazon (will detect frame blocking)
    amazon_browser = SmartAmazonBrowserWidget()
    tab_widget.addTab(amazon_browser, "Amazon")
    
    # Tesco (will detect frame blocking)
    tesco_browser = SmartTescoBrowserWidget()
    tab_widget.addTab(tesco_browser, "Tesco")
    
    # Connect signals for testing
    for i in range(tab_widget.count()):
        widget = tab_widget.widget(i)
        if hasattr(widget, 'frame_blocked'):
            widget.frame_blocked.connect(lambda msg, name=tab_widget.tabText(i): 
                print(f"Frame blocked detected in {name}: {msg}"))
        if hasattr(widget, 'page_loaded'):
            widget.page_loaded.connect(lambda success, name=tab_widget.tabText(i): 
                print(f"{name} page loaded: {success}"))
    
    window.setCentralWidget(tab_widget)
    window.show()
    
    print("Test window created. Try different tabs to see frame blocking detection in action.")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
