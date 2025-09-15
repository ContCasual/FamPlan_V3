#!/usr/bin/env python3
"""Main entry point for the Family Planner application with touch and virtual keyboard support."""

import sys
import logging
import os
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from .app import UnifiedDashboard

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_environment():
    """Setup environment variables and application paths."""
    try:
        # Set application paths
        app_dir = Path(__file__).parent.parent
        
        # Add resources to path if they exist
        resources_dir = app_dir / "resources"
        if resources_dir.exists():
            os.environ["FAMPLAN_RESOURCES_DIR"] = str(resources_dir)
        
        # Check for touch mode environment variable
        touch_mode = os.environ.get('FAMPLAN_TOUCH_MODE', '').lower()
        if touch_mode in ['1', 'true', 'yes', 'on']:
            logger.info("Touch mode forced ON via environment variable")
        elif touch_mode in ['0', 'false', 'no', 'off']:
            logger.info("Touch mode forced OFF via environment variable")
        else:
            logger.info("Touch mode will be auto-detected")
        
        return True
        
    except Exception as e:
        logger.error(f"Error setting up environment: {e}")
        return False


def configure_application(app):
    """Configure application settings for optimal performance."""
    try:
        # High DPI support
        app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
        app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
        
        # Touch and tablet support
        app.setAttribute(Qt.ApplicationAttribute.AA_SynthesizeTouchForUnhandledMouseEvents, True)
        app.setAttribute(Qt.ApplicationAttribute.AA_SynthesizeMouseForUnhandledTouchEvents, True)
        
        # Application metadata
        app.setApplicationName("Family Planner")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("Family Planner")
        app.setOrganizationDomain("famplan.local")
        
        # Application behavior
        app.setQuitOnLastWindowClosed(True)
        
        logger.info("Application configured successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error configuring application: {e}")
        return False


def check_dependencies():
    """Check for critical dependencies and warn about missing optional ones."""
    missing_critical = []
    missing_optional = []
    
    # Check PyQt6 components
    try:
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QFont
    except ImportError as e:
        missing_critical.append(f"PyQt6 core components: {e}")
    
    # Check WebEngine (optional but recommended)
    try:
        from PyQt6.QtWebEngineWidgets import QWebEngineView
        logger.info("WebEngine support: Available")
    except ImportError:
        missing_optional.append("PyQt6-WebEngine (browser widgets will use fallback)")
    
    # Check touch manager
    try:
        from famplan.widgets.touch_manager import TouchManager
        logger.info("Touch manager: Available")
    except ImportError:
        missing_optional.append("Touch manager (touch optimization disabled)")
    
    # Check virtual keyboard
    try:
        from famplan.widgets.virtual_keyboard import VirtualKeyboard
        logger.info("Virtual keyboard: Available")
    except ImportError:
        missing_optional.append("Virtual keyboard (on-screen keyboard disabled)")
    
    # Report findings
    if missing_critical:
        logger.error("Critical dependencies missing:")
        for dep in missing_critical:
            logger.error(f"  - {dep}")
        return False
    
    if missing_optional:
        logger.warning("Optional features disabled due to missing dependencies:")
        for dep in missing_optional:
            logger.warning(f"  - {dep}")
    
    return True


def create_error_dialog(title, message, details=None):
    """Create an error dialog for startup issues."""
    try:
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)
        
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        
        if details:
            msg_box.setDetailedText(details)
        
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.exec()
        
    except Exception as e:
        # Fallback to console if GUI fails
        print(f"ERROR: {title}")
        print(f"MESSAGE: {message}")
        if details:
            print(f"DETAILS: {details}")
        print(f"GUI Error Dialog failed: {e}")


def main():
    """Main entry point for the Family Planner application."""
    logger.info("Starting Family Planner...")
    
    # Setup environment
    if not setup_environment():
        create_error_dialog(
            "Environment Setup Failed",
            "Failed to setup application environment.\nCheck file permissions and paths."
        )
        sys.exit(1)
    
    # Check dependencies before creating QApplication
    if not check_dependencies():
        create_error_dialog(
            "Missing Dependencies",
            "Critical dependencies are missing.\nPlease install required packages:\n\npip install PyQt6"
        )
        sys.exit(1)
    
    try:
        # Create QApplication
        app = QApplication(sys.argv)
        logger.info("QApplication created successfully")
        
        # Configure application
        if not configure_application(app):
            raise Exception("Application configuration failed")
        
        # Create main window
        try:
            dashboard = UnifiedDashboard()
            logger.info("Main window created successfully")
        except Exception as e:
            logger.error(f"Failed to create main window: {e}")
            create_error_dialog(
                "Window Creation Failed",
                "Failed to create the main application window.",
                str(e)
            )
            sys.exit(1)
        
        # Show window
        try:
            dashboard.show()
            dashboard.raise_()
            dashboard.activateWindow()
            logger.info("Main window displayed successfully")
        except Exception as e:
            logger.error(f"Failed to display window: {e}")
            create_error_dialog(
                "Display Failed",
                "Failed to display the application window.",
                str(e)
            )
            sys.exit(1)
        
        # Log final status
        if hasattr(dashboard, 'touch_manager') and dashboard.touch_manager:
            try:
                status = dashboard.touch_manager.get_touch_status()
                logger.info(f"Touch support status: {status}")
            except Exception as e:
                logger.warning(f"Could not get touch status: {e}")
        
        # Start event loop
        logger.info("Starting application event loop...")
        exit_code = app.exec()
        
        logger.info(f"Application exited with code: {exit_code}")
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Critical error during application startup: {e}")
        import traceback
        traceback.print_exc()
        
        create_error_dialog(
            "Application Startup Failed",
            "A critical error occurred during startup.",
            f"Error: {str(e)}\n\nPlease check the console for more details."
        )
        sys.exit(1)


def run_with_touch():
    """Force enable touch mode and run the application."""
    os.environ['FAMPLAN_TOUCH_MODE'] = '1'
    logger.info("Touch mode enabled via run_with_touch()")
    main()


def run_without_touch():
    """Force disable touch mode and run the application."""
    os.environ['FAMPLAN_TOUCH_MODE'] = '0'
    logger.info("Touch mode disabled via run_without_touch()")
    main()


def run_debug():
    """Run application in debug mode with verbose logging."""
    logging.getLogger().setLevel(logging.DEBUG)
    logger.info("Debug mode enabled")
    
    # Enable debug environment
    os.environ['FAMPLAN_DEBUG'] = '1'
    
    main()


if __name__ == "__main__":
    # Check for special command line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ['--touch', '-t']:
            run_with_touch()
        elif arg in ['--no-touch', '-nt']:
            run_without_touch()
        elif arg in ['--debug', '-d']:
            run_debug()
        elif arg in ['--help', '-h']:
            print("""
Family Planner - A unified family planning application

Usage:
    python -m famplan          # Run normally (auto-detect touch)
    python -m famplan --touch  # Force enable touch mode
    python -m famplan --no-touch # Force disable touch mode
    python -m famplan --debug  # Run in debug mode
    python -m famplan --help   # Show this help

Environment Variables:
    FAMPLAN_TOUCH_MODE=1|0     # Force touch mode on/off
    FAMPLAN_DEBUG=1            # Enable debug logging

Touch Mode:
    Touch mode is automatically detected based on:
    - Screen DPI and resolution
    - Display orientation
    - Environment variables
    
    In touch mode:
    - All buttons become at least 44px (accessibility standard)
    - Virtual keyboard appears for text input
    - UI spacing increases for better touch interaction
    - Font sizes increase for better readability

Keyboard Shortcuts:
    Ctrl+Shift+T  # Toggle theme
    Ctrl+Shift+R  # Toggle orientation
    Ctrl+Shift+K  # Toggle kiosk mode
    Ctrl+Shift+V  # Toggle virtual keyboard (touch mode)
    Ctrl+Q        # Quit application (non-kiosk mode)
            """)
            sys.exit(0)
        else:
            print(f"Unknown argument: {arg}")
            print("Use --help for usage information")
            sys.exit(1)
    else:
        main()
