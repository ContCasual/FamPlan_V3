"""
Simplified WebEngine initialization module - no threading complications.
Must be imported FIRST and BEFORE QApplication creation.
"""

import sys
import os
import importlib.util

# Set environment variables FIRST - before any Qt imports
os.environ.setdefault('QTWEBENGINE_CHROMIUM_FLAGS', '--disable-web-security --allow-running-insecure-content --disable-gpu-sandbox --no-sandbox')
os.environ.setdefault('QTWEBENGINE_DISABLE_SANDBOX', '1')
os.environ.setdefault('QTWEBENGINE_DISABLE_GPU_SANDBOX', '1')
os.environ.setdefault('QT_LOGGING_RULES', 'qt.webenginecontext.debug=false')

# Global state variables (no threading - simpler)
_WEBENGINE_AVAILABLE = None
_WEBENGINE_ATTRS_SET = False
_WEBENGINE_READY = False


def check_webengine_availability():
    """Check if WebEngine modules are available without importing them."""
    global _WEBENGINE_AVAILABLE
    
    if _WEBENGINE_AVAILABLE is not None:
        return _WEBENGINE_AVAILABLE
    
    try:
        # Check if PyQt6.QtWebEngineWidgets is available
        spec = importlib.util.find_spec('PyQt6.QtWebEngineWidgets')
        widgets_available = spec is not None
        
        # Check if PyQt6.QtWebEngineCore is available
        spec = importlib.util.find_spec('PyQt6.QtWebEngineCore')
        core_available = spec is not None
        
        _WEBENGINE_AVAILABLE = widgets_available and core_available
        
        if _WEBENGINE_AVAILABLE:
            print("WebEngine modules are available for import")
        else:
            print("WebEngine modules are NOT available")
            print("  To enable WebEngine: pip install PyQt6-WebEngine")
            
        return _WEBENGINE_AVAILABLE
        
    except Exception as e:
        print(f"Error checking WebEngine availability: {e}")
        _WEBENGINE_AVAILABLE = False
        return False


def check_qapp_exists():
    """Check if a QApplication instance already exists."""
    try:
        from PyQt6.QtWidgets import QApplication
        return QApplication.instance() is not None
    except ImportError:
        return False


def set_webengine_attributes():
    """Set QCoreApplication attributes required for WebEngine."""
    global _WEBENGINE_ATTRS_SET
    
    if _WEBENGINE_ATTRS_SET:
        print("WebEngine attributes already set")
        return True
    
    # Don't set attributes if QApplication already exists
    if check_qapp_exists():
        print("QApplication already exists - cannot set WebEngine attributes")
        return False
    
    if not check_webengine_availability():
        print("WebEngine not available - skipping attribute setup")
        return False
    
    try:
        # Import Qt core modules
        from PyQt6.QtCore import QCoreApplication, Qt
        
        # Set required attributes for WebEngine
        QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
        QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_UseDesktopOpenGL, True)
        
        # Qt6 compatibility - these attributes don't exist in Qt6
        try:
            QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
            QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
        except AttributeError:
            pass  # Expected in Qt6
        
        _WEBENGINE_ATTRS_SET = True
        print("WebEngine attributes set successfully")
        return True
        
    except Exception as e:
        print(f"Failed to set WebEngine attributes: {e}")
        return False


def initialize_webengine():
    """Initialize WebEngine after QApplication creation."""
    global _WEBENGINE_READY
    
    if _WEBENGINE_READY:
        return True
    
    if not check_webengine_availability():
        print("WebEngine modules not available")
        return False
    
    if not check_qapp_exists():
        print("QApplication not created yet - cannot initialize WebEngine")
        return False
    
    try:
        # Import WebEngine modules
        from PyQt6.QtWebEngineWidgets import QWebEngineView
        from PyQt6.QtWebEngineCore import QWebEngineSettings, QWebEngineProfile
        
        print("WebEngine modules imported successfully")
        _WEBENGINE_READY = True
        return True
        
    except ImportError as e:
        print(f"WebEngine import failed: {e}")
        return False
    except Exception as e:
        print(f"WebEngine initialization error: {e}")
        return False


def configure_webengine_settings():
    """Configure WebEngine settings for better compatibility."""
    if not _WEBENGINE_READY:
        if not initialize_webengine():
            return False
    
    try:
        from PyQt6.QtWebEngineCore import QWebEngineSettings, QWebEngineProfile
        
        # Get default profile and settings
        profile = QWebEngineProfile.defaultProfile()
        settings = profile.settings()
        
        # Configure security and compatibility settings
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, True)
        
        # Enable additional features
        settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.DnsPrefetchEnabled, True)
        
        # Set user agent
        profile.setHttpUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        print("WebEngine settings configured successfully")
        return True
        
    except Exception as e:
        print(f"Failed to configure WebEngine settings: {e}")
        return False


def get_webengine_view():
    """Safely get QWebEngineView class if available."""
    if not _WEBENGINE_READY:
        if not initialize_webengine():
            return None
    
    try:
        from PyQt6.QtWebEngineWidgets import QWebEngineView
        return QWebEngineView
    except ImportError:
        return None


def create_webengine_view():
    """Create a QWebEngineView instance if available."""
    webengine_view_class = get_webengine_view()
    if webengine_view_class is None:
        return None
    
    try:
        view = webengine_view_class()
        print("WebEngine view created successfully")
        return view
    except Exception as e:
        print(f"Failed to create WebEngine view: {e}")
        return None


def is_webengine_available():
    """Check if WebEngine is fully available and ready."""
    return _WEBENGINE_READY


def get_webengine_status():
    """Get detailed WebEngine status information."""
    return {
        'modules_available': _WEBENGINE_AVAILABLE if _WEBENGINE_AVAILABLE is not None else False,
        'attributes_set': _WEBENGINE_ATTRS_SET,
        'ready': _WEBENGINE_READY,
        'qapp_exists': check_qapp_exists()
    }


# Simple attribute access without raising exceptions
def __getattr__(name):
    """Dynamic attribute access for backward compatibility."""
    if name == 'WEBENGINE_READY':
        return _WEBENGINE_READY
    elif name == 'WEBENGINE_ATTRS_SET':
        return _WEBENGINE_ATTRS_SET
    elif name == 'WEBENGINE_AVAILABLE':
        return _WEBENGINE_AVAILABLE if _WEBENGINE_AVAILABLE is not None else False
    else:
        return False


# Only do basic availability check on import - no automatic attribute setting
if __name__ != '__main__':
    # Just check availability, don't set attributes automatically
    check_webengine_availability()
    
    if _WEBENGINE_AVAILABLE:
        print("WebEngine available - ready for attribute setting")
    else:
        print("WebEngine not available - application will run in fallback mode")


# Test function
def main():
    """Test WebEngine initialization."""
    print("Testing WebEngine initialization...")
    
    available = check_webengine_availability()
    print(f"Available: {available}")
    
    if available:
        attrs_set = set_webengine_attributes()
        print(f"Attributes set: {attrs_set}")
    
    status = get_webengine_status()
    print(f"Status: {status}")


if __name__ == "__main__":
    main()
