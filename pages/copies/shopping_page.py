"""Split-screen shopping page with shopping list and embedded web browser."""

# Import WebEngine utilities from our initialization module
try:
    from webengine_init import (
        get_webengine_view, 
        is_webengine_available, 
        check_webengine_availability,
        initialize_webengine,
        configure_webengine_settings,
        create_webengine_view,
        get_webengine_status
    )
    print("WebEngine utilities imported successfully")
    WEBENGINE_INIT_AVAILABLE = True
except ImportError as e:
    print(f"WebEngine initialization module not available: {e}")
    WEBENGINE_INIT_AVAILABLE = False
    def get_webengine_view():
        return None
    def is_webengine_available():
        return False
    def check_webengine_availability():
        return False
    def initialize_webengine():
        return False
    def configure_webengine_settings():
        return False
    def create_webengine_view():
        return None
    def get_webengine_status():
        return {'modules_available': False, 'attributes_set': False, 'ready': False, 'qapp_exists': True}

import sys
import webbrowser
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QFrame,
    QSplitter,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QProgressBar,
    QApplication
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt, QUrl, QTimer

# Import existing shopping list components
try:
    from famplan.widgets.unified_lists import (
        AdvancedUnifiedListWidget,
        get_global_data_manager
    )
    UNIFIED_LISTS_AVAILABLE = True
except ImportError:
    print("Warning: Could not import unified_lists components")
    UNIFIED_LISTS_AVAILABLE = False
    
    # Simple fallback shopping list
    class AdvancedUnifiedListWidget(QFrame):
        def __init__(self, title, icon, data_manager, assets_path=None):
            super().__init__()
            self.setFrameStyle(QFrame.Shape.StyledPanel)
            layout = QVBoxLayout(self)
            
            header = QLabel(f"{icon} {title}")
            header.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            layout.addWidget(header)
            
            # Create a simple text area for shopping items
            self.shopping_text = QTextEdit()
            self.shopping_text.setPlaceholderText("Add your shopping items here...\n\n• Milk\n• Bread\n• Eggs")
            self.shopping_text.setMaximumHeight(300)
            layout.addWidget(self.shopping_text)
            
            placeholder = QLabel("Enhanced shopping list functionality\nrequires unified_lists module")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("color: #666; padding: 10px; font-size: 12px;")
            layout.addWidget(placeholder)
            
        def apply_theme(self, theme_data): 
            bg_color = theme_data.get("card_bg", "#ffffff")
            text_color = theme_data.get("text_color", "#000000")
            self.setStyleSheet(f"background-color: {bg_color}; color: {text_color};")
    
    def get_global_data_manager():
        return None


class ShoppingListPanel(QFrame):
    """Left panel containing the shopping list from dashboard."""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the shopping list panel."""
        self.setFixedWidth(400)
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Header
        header_layout = QVBoxLayout()
        
        title = QLabel("Shopping List")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header_layout.addWidget(title)
        
        subtitle = QLabel("Check off items as you add them to your online basket")
        subtitle.setFont(QFont("Arial", 11))
        subtitle.setStyleSheet("color: #666; margin-bottom: 10px;")
        header_layout.addWidget(subtitle)
        
        layout.addLayout(header_layout)
        
        # Shopping list widget
        if UNIFIED_LISTS_AVAILABLE:
            data_manager = get_global_data_manager()
            self.shopping_list = AdvancedUnifiedListWidget(
                "Shopping", 
                "🛒", 
                data_manager,
                "famplan/resources/icons"
            )
        else:
            self.shopping_list = AdvancedUnifiedListWidget(
                "Shopping", 
                "🛒", 
                None
            )
        
        layout.addWidget(self.shopping_list)
        
        # Instructions
        instructions = QLabel(
            "✨ Tip: The Sainsbury's website is embedded on the right. "
            "Check off items here as you add them to your basket!"
        )
        instructions.setWordWrap(True)
        instructions.setStyleSheet("""
            background-color: #e3f2fd;
            border: 1px solid #90caf9;
            border-radius: 8px;
            padding: 12px;
            color: #1565c0;
            font-size: 11px;
        """)
        layout.addWidget(instructions)
    
    def apply_theme(self, theme_data):
        """Apply theme to shopping list panel."""
        bg_color = theme_data.get("card_bg", "#ffffff")
        text_color = theme_data.get("text_color", "#000000")
        border_color = theme_data.get("border_color", "#e0e0e0")
        
        self.setStyleSheet(f"""
            ShoppingListPanel {{
                background-color: {bg_color};
                border-right: 2px solid {border_color};
            }}
            QLabel {{
                color: {text_color};
            }}
        """)
        
        # Apply theme to shopping list
        if hasattr(self.shopping_list, 'apply_theme'):
            self.shopping_list.apply_theme(theme_data)


class EmbeddedWebPanel(QFrame):
    """Right panel with embedded Sainsbury's website."""
    
    def __init__(self):
        super().__init__()
        self.web_view = None
        self.loading_progress = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the embedded web panel."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create header with controls
        self.create_header(layout)
        
        # Create the embedded browser or fallback
        self.create_browser_widget(layout)
    
    def create_header(self, layout):
        """Create header with browser controls."""
        header_frame = QFrame()
        header_frame.setFixedHeight(60)
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #ff6600;
                border: none;
            }
        """)
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        # Title
        title = QLabel("🛒 Sainsbury's Online Groceries")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Controls
        if WEBENGINE_INIT_AVAILABLE and is_webengine_available():
            # Refresh button
            refresh_btn = QPushButton("🔄 Refresh")
            refresh_btn.setStyleSheet(self.get_button_style())
            refresh_btn.clicked.connect(self.refresh_browser)
            header_layout.addWidget(refresh_btn)
            
            # Home button (go back to groceries)
            home_btn = QPushButton("🏠 Groceries")
            home_btn.setStyleSheet(self.get_button_style())
            home_btn.clicked.connect(self.go_to_groceries)
            header_layout.addWidget(home_btn)
        
        # External browser button (always available as backup)
        external_btn = QPushButton("🌐 Open in Browser")
        external_btn.setStyleSheet(self.get_button_style())
        external_btn.clicked.connect(self.open_in_external_browser)
        header_layout.addWidget(external_btn)
        
        layout.addWidget(header_frame)
        
        # Progress bar (only for embedded browser)
        if WEBENGINE_INIT_AVAILABLE and is_webengine_available():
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
    
    def get_button_style(self):
        """Get consistent button styling."""
        return """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                padding: 5px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """
    
    def create_browser_widget(self, layout):
        """Create the embedded browser widget or fallback."""
        # Check WebEngine status
        status = get_webengine_status()
        print(f"WebEngine status for shopping page: {status}")
        
        if (WEBENGINE_INIT_AVAILABLE and 
            status.get('modules_available', False) and 
            status.get('ready', False)):
            self.create_embedded_browser(layout)
        else:
            self.create_fallback_display(layout, status)
    
    def create_embedded_browser(self, layout):
        """Create the embedded browser using WebEngine."""
        try:
            print("Creating embedded WebEngine browser...")
            
            # Try to create WebEngine view
            self.web_view = create_webengine_view()
            
            if self.web_view is None:
                raise Exception("WebEngine view creation returned None")
            
            # Connect loading signals if available
            try:
                if hasattr(self.web_view, 'loadStarted'):
                    self.web_view.loadStarted.connect(self.on_load_started)
                if hasattr(self.web_view, 'loadProgress') and self.loading_progress:
                    self.web_view.loadProgress.connect(self.loading_progress.setValue)
                if hasattr(self.web_view, 'loadFinished'):
                    self.web_view.loadFinished.connect(self.on_load_finished)
            except Exception as e:
                print(f"Warning: Could not connect WebEngine signals: {e}")
            
            # Load Sainsbury's website
            try:
                self.web_view.setUrl(QUrl("https://www.sainsburys.co.uk/gol-ui/groceries"))
                print("Loading Sainsbury's website...")
            except Exception as e:
                print(f"Error loading URL: {e}")
                self.web_view.setHtml("""
                    <html><body style='font-family: Arial; text-align: center; padding: 50px;'>
                    <h2>Loading Error</h2>
                    <p>Could not load Sainsbury's website.</p>
                    <p>Please check your internet connection.</p>
                    </body></html>
                """)
            
            layout.addWidget(self.web_view)
            print("✓ Embedded browser created successfully")
            
        except Exception as e:
            print(f"✗ Error creating embedded browser: {e}")
            self.create_fallback_display(layout, {'error': str(e)})
    
    def create_fallback_display(self, layout, status=None):
        """Create fallback display when WebEngine is not available."""
        print("Creating fallback display for WebEngine...")
        
        fallback_widget = QWidget()
        fallback_layout = QVBoxLayout(fallback_widget)
        fallback_layout.setSpacing(20)
        fallback_layout.setContentsMargins(30, 30, 30, 30)
        
        # Determine error message based on status
        if not WEBENGINE_INIT_AVAILABLE:
            error_msg = "WebEngine Module Missing"
            error_detail = "The webengine_init module is not available"
        elif not status.get('modules_available', False):
            error_msg = "PyQt6-WebEngine Not Installed"
            error_detail = "WebEngine modules are not available on this system"
        elif not status.get('attributes_set', False):
            error_msg = "WebEngine Not Properly Initialized"  
            error_detail = "WebEngine attributes were not set before QApplication creation"
        elif not status.get('ready', False):
            error_msg = "WebEngine Not Ready"
            error_detail = "WebEngine failed to initialize properly"
        else:
            error_msg = "WebEngine Error"
            error_detail = status.get('error', 'Unknown error occurred')
        
        # Error header
        error_label = QLabel(error_msg)
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        error_label.setStyleSheet("color: #d32f2f; padding: 20px;")
        fallback_layout.addWidget(error_label)
        
        # Detailed instructions based on the specific issue
        if not status or not status.get('modules_available', False):
            instructions_text = (
                "To enable the embedded Sainsbury's website:\n\n"
                "1. Close Family Planner completely\n"
                "2. Install PyQt6-WebEngine:\n"
                "   pip install PyQt6-WebEngine\n"
                "3. Restart Family Planner\n\n"
                "The embedded browser will then load automatically."
            )
        else:
            instructions_text = (
                f"WebEngine Status:\n"
                f"• Modules Available: {status.get('modules_available', 'Unknown')}\n"
                f"• Attributes Set: {status.get('attributes_set', 'Unknown')}\n"
                f"• Ready: {status.get('ready', 'Unknown')}\n"
                f"• QApp Exists: {status.get('qapp_exists', 'Unknown')}\n\n"
                f"Try restarting the application. If the problem persists,\n"
                f"reinstall PyQt6-WebEngine."
            )
        
        instructions = QLabel(instructions_text)
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instructions.setWordWrap(True)
        instructions.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #555;
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 12px;
                padding: 20px;
                line-height: 1.6;
            }
        """)
        fallback_layout.addWidget(instructions)
        
        # External browser button (prominent)
        browser_btn = QPushButton("🌐 Open Sainsbury's in External Browser")
        browser_btn.setFixedHeight(50)
        browser_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        browser_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6600;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 16px;
                font-weight: bold;
                padding: 15px 30px;
            }
            QPushButton:hover {
                background-color: #e55a00;
            }
            QPushButton:pressed {
                background-color: #cc4d00;
            }
        """)
        browser_btn.clicked.connect(self.open_in_external_browser)
        fallback_layout.addWidget(browser_btn)
        
        # Additional help
        help_text = QLabel(
            "You can still use your shopping list on the left while shopping online in your browser."
        )
        help_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        help_text.setStyleSheet("color: #666; font-style: italic; padding: 10px;")
        help_text.setWordWrap(True)
        fallback_layout.addWidget(help_text)
        
        fallback_layout.addStretch()
        layout.addWidget(fallback_widget)
    
    def on_load_started(self):
        """Handle load start."""
        if self.loading_progress:
            self.loading_progress.setVisible(True)
            self.loading_progress.setValue(0)
        print("Started loading Sainsbury's website...")
    
    def on_load_finished(self, success):
        """Handle load completion."""
        if self.loading_progress:
            self.loading_progress.setVisible(False)
        
        if success:
            print("✓ Sainsbury's website loaded successfully")
        else:
            print("✗ Failed to load Sainsbury's website")
            QMessageBox.warning(
                self,
                "Loading Error",
                "Failed to load Sainsbury's website. Check your internet connection."
            )
    
    def refresh_browser(self):
        """Refresh the embedded browser."""
        if self.web_view and hasattr(self.web_view, 'reload'):
            try:
                self.web_view.reload()
                print("Refreshing embedded browser...")
            except Exception as e:
                print(f"Error refreshing browser: {e}")
        else:
            print("Cannot refresh - no embedded browser available")
    
    def go_to_groceries(self):
        """Navigate to groceries section."""
        if self.web_view and hasattr(self.web_view, 'setUrl'):
            try:
                self.web_view.setUrl(QUrl("https://www.sainsburys.co.uk/gol-ui/groceries"))
                print("Navigating to groceries section...")
            except Exception as e:
                print(f"Error navigating to groceries: {e}")
        else:
            print("Cannot navigate - no embedded browser available")
    
    def open_in_external_browser(self):
        """Open Sainsbury's website in external browser."""
        try:
            webbrowser.open("https://www.sainsburys.co.uk/gol-ui/groceries")
            print("Opened Sainsbury's website in external browser")
        except Exception as e:
            print(f"Error opening external browser: {e}")
            QMessageBox.warning(
                self,
                "Browser Error",
                f"Could not open browser: {str(e)}\n\n"
                "You can manually visit: https://www.sainsburys.co.uk/gol-ui/groceries"
            )
    
    def apply_theme(self, theme_data):
        """Apply theme to web panel."""
        bg_color = theme_data.get("bg_color", "#ffffff")
        text_color = theme_data.get("text_color", "#000000")
        
        self.setStyleSheet(f"""
            EmbeddedWebPanel {{
                background-color: {bg_color};
            }}
            QLabel {{
                color: {text_color};
            }}
        """)


class ShoppingPage(QWidget):
    """Main shopping page with split layout featuring embedded Sainsbury's website."""
    
    def __init__(self):
        super().__init__()
        print("Initializing ShoppingPage with embedded browser support...")
        self.setup_ui()
        print("ShoppingPage initialized successfully")
    
    def setup_ui(self):
        """Setup the main split-screen layout."""
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel - Shopping List
        print("Creating shopping list panel...")
        self.shopping_panel = ShoppingListPanel()
        splitter.addWidget(self.shopping_panel)
        
        # Right panel - Embedded Web Browser
        print("Creating embedded web panel...")
        self.web_panel = EmbeddedWebPanel()
        splitter.addWidget(self.web_panel)
        
        # Set initial sizes (left panel fixed-ish, right panel gets remaining space)
        splitter.setSizes([400, 1200])  # Give more space to web panel
        splitter.setStretchFactor(0, 0)  # Left panel doesn't stretch much
        splitter.setStretchFactor(1, 1)  # Right panel stretches
        
        # Allow panels to be resized but prevent complete collapse
        splitter.setChildrenCollapsible(False)
        
        # Set handle width for better visibility
        splitter.setHandleWidth(3)
        
        main_layout.addWidget(splitter)
        
        # REMOVED: Don't set minimum window size that could interfere with kiosk mode
        # The parent window (UnifiedDashboard) will handle all sizing
        
        print("Shopping page layout complete")
    
    def apply_theme(self, theme_data):
        """Apply theme to shopping page and all child components."""
        bg_color = theme_data.get("bg_color", "#f5f5f5")
        
        self.setStyleSheet(f"""
            ShoppingPage {{
                background-color: {bg_color};
            }}
        """)
        
        # Apply theme to panels
        if hasattr(self.shopping_panel, 'apply_theme'):
            self.shopping_panel.apply_theme(theme_data)
        if hasattr(self.web_panel, 'apply_theme'):
            self.web_panel.apply_theme(theme_data)
    
    def get_webengine_status_info(self):
        """Get human-readable WebEngine status for debugging."""
        if not WEBENGINE_INIT_AVAILABLE:
            return "WebEngine initialization module not available"
        
        status = get_webengine_status()
        status_lines = []
        for key, value in status.items():
            if isinstance(value, dict):
                status_lines.append(f"{key}:")
                for subkey, subvalue in value.items():
                    status_lines.append(f"  {subkey}: {subvalue}")
            else:
                status_lines.append(f"{key}: {value}")
        
        return "\n".join(status_lines)


# Standalone test function
def main():
    """Test function for standalone execution."""
    print("Testing ShoppingPage standalone...")
    
    # Import webengine_init FIRST, before QApplication
    try:
        import webengine_init
        print("WebEngine initialization module imported")
        
        # Check and set attributes before QApplication
        if webengine_init.check_webengine_availability():
            webengine_init.set_webengine_attributes()
        
    except ImportError:
        print("WebEngine initialization module not available")
    
    # Now create QApplication
    app = QApplication(sys.argv)
    
    # Initialize WebEngine after QApplication creation
    if WEBENGINE_INIT_AVAILABLE:
        try:
            initialize_webengine()
            configure_webengine_settings()
            print("WebEngine post-initialization complete")
        except Exception as e:
            print(f"WebEngine post-initialization failed: {e}")
    
    # Create and show shopping page
    window = ShoppingPage()
    window.setWindowTitle("Family Planner - Shopping")
    window.resize(1400, 900)
    
    # Print status information
    print("\nWebEngine Status:")
    print(window.get_webengine_status_info())
    
    window.show()
    
    print("Starting application event loop...")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
