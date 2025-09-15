"""
Standalone embedded web browser widget for PyQt6 applications.
Handles WebEngine initialization, fallbacks, and common web embedding issues.
"""

import sys
import webbrowser
from typing import Optional, Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QPushButton, QProgressBar, QMessageBox, QApplication
)
from PyQt6.QtGui import QFont, QIcon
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


class EmbeddedBrowserWidget(QFrame):
    """
    Standalone embedded web browser widget with automatic fallback.
    
    Features:
    - Automatic WebEngine detection and fallback
    - Loading progress indication
    - Navigation controls
    - Error handling for frame-blocking sites
    - Theme support
    """
    
    # Signals
    page_loaded = pyqtSignal(bool)  # Emitted when page loading completes
    navigation_requested = pyqtSignal(str)  # Emitted when navigation is requested
    
    def __init__(self, 
                 initial_url: str = "https://www.google.com",
                 site_name: str = "Website",
                 site_color: str = "#2196F3",
                 show_controls: bool = True,
                 parent=None):
        """
        Initialize embedded browser widget.
        
        Args:
            initial_url: URL to load initially
            site_name: Display name for the site
            site_color: Theme color for the header
            show_controls: Whether to show navigation controls
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.initial_url = initial_url
        self.site_name = site_name
        self.site_color = site_color
        self.show_controls = show_controls
        
        self.web_view = None
        self.loading_progress = None
        self.is_embedded_mode = False
        
        self.setup_ui()
        self.load_initial_page()
    
    def setup_ui(self):
        """Setup the widget UI."""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        if self.show_controls:
            self.create_header(layout)
        
        self.create_content_area(layout)
    
    def create_header(self, layout):
        """Create header with site branding and controls."""
        header_frame = QFrame()
        header_frame.setFixedHeight(50)
        header_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {self.site_color};
                border: none;
            }}
        """)
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 8, 15, 8)
        header_layout.setSpacing(10)
        
        # Site title
        title = QLabel(f"ðŸŒ {self.site_name}")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Control buttons
        self.create_control_buttons(header_layout)
        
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
    
    def create_control_buttons(self, layout):
        """Create navigation control buttons."""
        button_style = f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                padding: 5px 12px;
                font-weight: bold;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 0.3);
            }}
            QPushButton:disabled {{
                background-color: rgba(255, 255, 255, 0.1);
                color: rgba(255, 255, 255, 0.5);
            }}
        """
        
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
        
        # Update button states based on WebEngine availability
        webengine_available = WEBENGINE_AVAILABLE and is_webengine_available()
        self.refresh_btn.setEnabled(webengine_available)
        self.home_btn.setEnabled(webengine_available)
    
    def create_content_area(self, layout):
        """Create the main content area with browser or fallback."""
        status = get_webengine_status() if WEBENGINE_AVAILABLE else {'available': False}
        
        if (WEBENGINE_AVAILABLE and 
            status.get('modules_available', False) and 
            status.get('ready', False)):
            self.create_webengine_browser(layout)
        else:
            self.create_fallback_content(layout, status)
    
    def create_webengine_browser(self, layout):
        """Create WebEngine browser view."""
        try:
            print(f"Creating WebEngine view for {self.site_name}...")
            
            self.web_view = create_webengine_view()
            if self.web_view is None:
                raise Exception("WebEngine view creation failed")
            
            # Connect signals
            self.connect_webengine_signals()
            
            layout.addWidget(self.web_view)
            self.is_embedded_mode = True
            
            print(f"âœ“ WebEngine browser created for {self.site_name}")
            
        except Exception as e:
            print(f"âœ— WebEngine browser creation failed: {e}")
            self.create_fallback_content(layout, {'error': str(e)})
    
    def connect_webengine_signals(self):
        """Connect WebEngine signals for loading feedback."""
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
        
        # Help text
        help_text = QLabel(
            f"You can still access {self.site_name} through your default web browser."
        )
        help_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        help_text.setStyleSheet("color: #666; font-style: italic; padding: 10px;")
        fallback_layout.addWidget(help_text)
        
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
    
    def load_initial_page(self):
        """Load the initial page."""
        if self.is_embedded_mode and self.web_view:
            self.load_url(self.initial_url)
    
    def load_url(self, url: str):
        """Load a URL in the embedded browser."""
        if not self.is_embedded_mode or not self.web_view:
            print(f"Cannot load URL - embedded browser not available")
            return False
        
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            self.web_view.setUrl(QUrl(url))
            self.navigation_requested.emit(url)
            return True
        except Exception as e:
            print(f"Error loading URL {url}: {e}")
            return False
    
    def refresh_page(self):
        """Refresh the current page."""
        if self.is_embedded_mode and self.web_view:
            try:
                if hasattr(self.web_view, 'reload'):
                    self.web_view.reload()
                else:
                    # Fallback: reload current URL
                    current_url = self.web_view.url().toString()
                    self.load_url(current_url)
            except Exception as e:
                print(f"Error refreshing page: {e}")
    
    def go_home(self):
        """Navigate to the home URL."""
        self.load_url(self.initial_url)
    
    def open_external(self):
        """Open current or initial URL in external browser."""
        try:
            if self.is_embedded_mode and self.web_view:
                url = self.web_view.url().toString()
            else:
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
        
        self.page_loaded.emit(success)
        
        if success:
            print(f"âœ“ {self.site_name} loaded successfully")
        else:
            print(f"âœ— Failed to load {self.site_name}")
            self.handle_load_error()
    
    def on_url_changed(self, url):
        """Handle URL changes."""
        print(f"URL changed to: {url.toString()}")
    
    def handle_load_error(self):
        """Handle loading errors."""
        if not self.is_embedded_mode:
            return
        
        # Check if it's a frame-blocking error
        QTimer.singleShot(2000, self.check_for_frame_errors)
    
    def check_for_frame_errors(self):
        """Check for common frame-blocking errors."""
        if not self.is_embedded_mode or not self.web_view:
            return
        
        # This would require JavaScript execution to check for frame errors
        # For now, we'll just show a general warning
        print(f"Warning: {self.site_name} may be blocking embedded access")
    
    def apply_theme(self, theme_data: Dict[str, str]):
        """Apply theme to the widget."""
        bg_color = theme_data.get("card_bg", "#ffffff")
        text_color = theme_data.get("text_color", "#000000")
        border_color = theme_data.get("border_color", "#e0e0e0")
        
        self.setStyleSheet(f"""
            EmbeddedBrowserWidget {{
                background-color: {bg_color};
                border: 1px solid {border_color};
            }}
            QLabel {{
                color: {text_color};
            }}
        """)


# Usage example for different sites
class SainsburysBrowserWidget(EmbeddedBrowserWidget):
    """Specialized widget for Sainsbury's website."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.sainsburys.co.uk/gol-ui/groceries",
            site_name="Sainsbury's Groceries",
            site_color="#ff6600",
            show_controls=True,
            parent=parent
        )


class AmazonBrowserWidget(EmbeddedBrowserWidget):
    """Specialized widget for Amazon website."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.amazon.co.uk",
            site_name="Amazon UK",
            site_color="#ff9900",
            show_controls=True,
            parent=parent
        )


# Test function
def main():
    """Test the embedded browser widget."""
    print("Testing EmbeddedBrowserWidget...")
    
    app = QApplication(sys.argv)
    
    # Create test window
    from PyQt6.QtWidgets import QMainWindow, QTabWidget
    
    window = QMainWindow()
    window.setWindowTitle("Embedded Browser Test")
    window.resize(1200, 800)
    
    # Create tab widget with different browser instances
    tab_widget = QTabWidget()
    
    # Google (should work)
    google_browser = EmbeddedBrowserWidget(
        "https://www.google.com",
        "Google Search",
        "#4285f4"
    )
    tab_widget.addTab(google_browser, "Google")
    
    # Sainsbury's (may have frame restrictions)
    sainsburys_browser = SainsburysBrowserWidget()
    tab_widget.addTab(sainsburys_browser, "Sainsbury's")
    
    # Amazon (may have frame restrictions)
    amazon_browser = AmazonBrowserWidget()
    tab_widget.addTab(amazon_browser, "Amazon")
    
    window.setCentralWidget(tab_widget)
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
