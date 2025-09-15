"""
Fixed main.py for Family Planner with proper WebEngine initialization sequence.

This main.py ensures WebEngine attributes are set BEFORE QApplication creation.
"""

# CRITICAL: Set up WebEngine BEFORE any QApplication creation
import sys
import os
from pathlib import Path

# Fix for absolute imports - do this before any other imports
if __name__ == "__main__":
    current_dir = Path(__file__).resolve().parent
    parent_dir = current_dir.parent
    if str(parent_dir) not in sys.path:
        sys.path.insert(0, str(parent_dir))

# Set environment variables first
os.environ.setdefault('QTWEBENGINE_CHROMIUM_FLAGS', '--disable-web-security --allow-running-insecure-content --disable-gpu-sandbox --no-sandbox')
os.environ.setdefault('QTWEBENGINE_DISABLE_SANDBOX', '1')

# Now import WebEngine initialization module
WEBENGINE_SUPPORT = False
try:
    from webengine_init import (
        check_webengine_availability,
        set_webengine_attributes,
        initialize_webengine,
        configure_webengine_settings,
        get_webengine_status,
        is_webengine_available
    )
    print("✓ WebEngine initialization module imported successfully")
    WEBENGINE_SUPPORT = True
except ImportError as e:
    print(f"✗ WebEngine initialization module not found: {e}")
    WEBENGINE_SUPPORT = False
    # Define fallback functions
    def check_webengine_availability(): return False
    def set_webengine_attributes(): return False
    def initialize_webengine(): return False
    def configure_webengine_settings(): return False
    def get_webengine_status(): return {'available': False}
    def is_webengine_available(): return False

# CRITICAL: Set WebEngine attributes BEFORE importing QApplication
if WEBENGINE_SUPPORT:
    print("Checking WebEngine availability...")
    if check_webengine_availability():
        print("Setting WebEngine attributes before QApplication creation...")
        if set_webengine_attributes():
            print("✓ WebEngine attributes set successfully")
        else:
            print("✗ Failed to set WebEngine attributes")
    else:
        print("WebEngine modules not available")
        WEBENGINE_SUPPORT = False

# Now safe to import PyQt6 with attributes already set
from PyQt6.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QFont
from PyQt6.QtCore import Qt, QTimer
import traceback
import logging

# Application configuration
APP_NAME = "FamPlan"
ORGANIZATION_NAME = "Family Planner Team"
APP_VERSION = "1.0.0"
ICON_FILENAME = "Logo_Icon.png"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('famplan.log') if Path('.').exists() else logging.NullHandler()
    ]
)
logger = logging.getLogger(__name__)


def resolve_icon_path(filename: str) -> Path:
    """Resolve icon path from multiple possible locations."""
    possible_paths = [
        Path(__file__).resolve().parent / filename,
        Path(__file__).resolve().parent / "resources" / "icons" / filename,
        Path(__file__).resolve().parent.parent / "resources" / "icons" / filename,
        Path(__file__).resolve().parent / "famplan" / "resources" / "icons" / filename,
    ]
    
    for path in possible_paths:
        if path.exists():
            logger.info(f"Found icon at: {path}")
            return path
    
    logger.warning(f"Could not find icon '{filename}' in any of the expected locations")
    return None


def create_default_splash_pixmap() -> QPixmap:
    """Create a default splash screen pixmap with text."""
    pixmap = QPixmap(400, 300)
    pixmap.fill(Qt.GlobalColor.darkBlue)
    
    painter = QPainter(pixmap)
    painter.setPen(Qt.GlobalColor.white)
    painter.setFont(QFont("Arial", 24, QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "Family Planner")
    painter.end()
    
    return pixmap


def create_splash_screen() -> QSplashScreen:
    """Create and show splash screen during initialization."""
    try:
        # Try to create splash with app icon
        icon_path = resolve_icon_path(ICON_FILENAME)
        if icon_path:
            pixmap = QPixmap(str(icon_path))
            if not pixmap.isNull():
                # Scale pixmap for splash screen
                pixmap = pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio, 
                                     Qt.TransformationMode.SmoothTransformation)
            else:
                pixmap = create_default_splash_pixmap()
        else:
            pixmap = create_default_splash_pixmap()
        
        splash = QSplashScreen(pixmap, Qt.WindowType.WindowStaysOnTopHint)
        splash.show()
        splash.showMessage("Loading Family Planner...", 
                          Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter, 
                          Qt.GlobalColor.white)
        QApplication.processEvents()
        
        return splash
    except Exception as e:
        logger.error(f"Failed to create splash screen: {e}")
        return None


def update_splash_message(splash: QSplashScreen, message: str):
    """Update splash screen message if splash exists."""
    if splash:
        splash.showMessage(message, 
                          Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter, 
                          Qt.GlobalColor.white)
        QApplication.processEvents()


def setup_application_properties(app: QApplication) -> None:
    """Setup application properties and icon."""
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORGANIZATION_NAME)
    app.setApplicationVersion(APP_VERSION)
    
    # Set application icon
    icon_path = resolve_icon_path(ICON_FILENAME)
    if icon_path:
        pixmap = QPixmap(str(icon_path))
        if not pixmap.isNull():
            app.setWindowIcon(QIcon(pixmap))
            logger.info("✓ Application icon set successfully")
        else:
            logger.error("✗ Failed to load pixmap from icon file")
    else:
        logger.warning(f"⚠ Could not set application icon - '{ICON_FILENAME}' not found")


def initialize_webengine_sequence(splash: QSplashScreen = None) -> bool:
    """Initialize WebEngine modules after QApplication creation."""
    if not WEBENGINE_SUPPORT:
        logger.info("WebEngine support not available")
        return False
    
    try:
        update_splash_message(splash, "Initializing WebEngine modules...")
        
        # Initialize WebEngine modules (attributes should already be set)
        if not initialize_webengine():
            logger.warning("WebEngine module initialization failed")
            return False
        
        update_splash_message(splash, "Configuring WebEngine settings...")
        
        # Configure WebEngine settings
        if not configure_webengine_settings():
            logger.warning("WebEngine configuration failed")
            return False
        
        logger.info("✓ WebEngine initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"WebEngine initialization error: {e}")
        return False


def import_dashboard():
    """Import the main dashboard with error handling."""
    try:
        from famplan.app import UnifiedDashboard
        logger.info("Successfully imported UnifiedDashboard from famplan.app")
        return UnifiedDashboard
    except ImportError as e:
        logger.error(f"Failed to import from famplan.app: {e}")
        
        # Try alternative import paths
        try:
            from app import UnifiedDashboard
            logger.info("Successfully imported UnifiedDashboard from app module")
            return UnifiedDashboard
        except ImportError as e2:
            logger.error(f"Alternative import also failed: {e2}")
            raise ImportError(f"Could not import UnifiedDashboard. Tried: famplan.app ({e}), app ({e2})")


def create_error_dialog(title: str, message: str, detailed_error: str = None) -> None:
    """Create and show error dialog."""
    try:
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)
        
        if detailed_error:
            msg.setDetailedText(detailed_error)
        
        msg.exec()
    except Exception as e:
        print(f"Failed to show error dialog: {e}")
        print(f"Original error - {title}: {message}")
        if detailed_error:
            print(f"Details: {detailed_error}")


def main():
    """Main application entry point with proper WebEngine initialization."""
    global WEBENGINE_SUPPORT  # Declare global variable access
    
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    logger.info(f"WebEngine support: {WEBENGINE_SUPPORT}")
    
    try:
        # Step 1: Enable high DPI before QApplication creation
        try:
            QApplication.setHighDpiScaleFactorRoundingPolicy(
                Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
            )
        except AttributeError:
            logger.info("High DPI scaling policy not available in this Qt version")
        
        # Step 2: Create QApplication (WebEngine attributes should already be set)
        app = QApplication(sys.argv)
        logger.info("✓ QApplication created successfully")
        
        # Step 3: Setup application properties
        setup_application_properties(app)
        
        # Step 4: Create splash screen
        splash = create_splash_screen()
        
        # Step 5: Initialize WebEngine modules after QApplication creation
        if WEBENGINE_SUPPORT:
            webengine_success = initialize_webengine_sequence(splash)
            if webengine_success:
                logger.info("✓ WebEngine ready for use")
            else:
                logger.info("Application will run without WebEngine support")
                WEBENGINE_SUPPORT = False
        else:
            logger.info("Skipping WebEngine initialization - not available")
        
        # Step 6: Import and create main window
        update_splash_message(splash, "Loading main window...")
        
        try:
            UnifiedDashboard = import_dashboard()
        except ImportError as e:
            error_msg = f"Failed to import main dashboard: {str(e)}"
            logger.error(error_msg)
            
            if splash:
                splash.close()
            
            create_error_dialog("Import Error", f"Failed to start {APP_NAME}:\n\n{error_msg}")
            return 1
        
        # Step 7: Create main window
        update_splash_message(splash, "Initializing application...")
        
        try:
            window = UnifiedDashboard()
            window.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        except Exception as e:
            error_msg = f"Failed to create main window: {str(e)}"
            logger.error(error_msg)
            logger.error(traceback.format_exc())
            
            if splash:
                splash.close()
            
            create_error_dialog("Initialization Error", f"Failed to start {APP_NAME}:\n\n{error_msg}", 
                               traceback.format_exc())
            return 1
        
        # Step 8: Show main window and hide splash
        update_splash_message(splash, "Ready!")
        
        # Small delay to show "Ready!" message
        QTimer.singleShot(500, lambda: (
            window.show(),
            splash.finish(window) if splash else None
        ))
        
        logger.info("Application window created and displayed successfully")
        
        # Step 9: Log final WebEngine status
        if WEBENGINE_SUPPORT:
            status = get_webengine_status()
            logger.info(f"Final WebEngine status: {status}")
        
        # Step 10: Start event loop
        logger.info("Starting application event loop")
        return app.exec()
        
    except ImportError as e:
        error_msg = f"Critical import error: {str(e)}"
        logger.error(error_msg)
        
        try:
            create_error_dialog("Import Error", f"Failed to start {APP_NAME}:\n\n{error_msg}", str(e))
        except:
            print(error_msg)
        
        return 1
        
    except Exception as e:
        error_msg = f"Unexpected error during startup: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        
        try:
            create_error_dialog("Startup Error", f"Failed to start {APP_NAME}:\n\n{error_msg}", 
                               traceback.format_exc())
        except:
            print(error_msg)
            traceback.print_exc()
        
        return 1


def debug_main():
    """Debug version of main with extra logging."""
    logging.getLogger().setLevel(logging.DEBUG)
    
    print("="*60)
    print("DEBUG MODE - Family Planner")
    print("="*60)
    
    print("System Information:")
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    print(f"Current working directory: {Path.cwd()}")
    print(f"Script location: {Path(__file__).resolve()}")
    
    print(f"\nWebEngine Support: {WEBENGINE_SUPPORT}")
    if WEBENGINE_SUPPORT:
        try:
            status = get_webengine_status()
            print("WebEngine Status:")
            for key, value in status.items():
                print(f"  {key}: {value}")
        except:
            print("Could not get WebEngine status")
    
    print("\nStarting application...")
    print("="*60)
    
    return main()


def safe_main():
    """Safe mode main with minimal features."""
    print("Starting Family Planner in Safe Mode...")
    
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("Family Planner - Safe Mode")
        
        # Try to import and create a minimal window
        try:
            from app import UnifiedDashboard
            window = UnifiedDashboard()
        except ImportError:
            # Create absolute minimal window
            from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
            
            window = QWidget()
            window.setWindowTitle("Family Planner - Safe Mode")
            window.resize(800, 600)
            
            layout = QVBoxLayout(window)
            label = QLabel("Family Planner - Safe Mode\n\nMinimal functionality active.")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(label)
        
        window.show()
        return app.exec()
        
    except Exception as e:
        print(f"Even safe mode failed: {e}")
        return 1


if __name__ == "__main__":
    # Parse command line arguments
    if "--debug" in sys.argv:
        sys.exit(debug_main())
    elif "--safe" in sys.argv:
        sys.exit(safe_main())
    else:
        sys.exit(main())
