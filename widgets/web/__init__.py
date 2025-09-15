"""
Web widgets package for embedded browser functionality with persistent sessions.
Provides frame-aware browser widgets with intelligent fallback handling and cookie persistence.
"""

# Initialize availability flags
SESSION_MANAGER_AVAILABLE = False
EMBEDDED_BROWSER_AVAILABLE = False
FRAME_AWARE_AVAILABLE = False
PERSISTENT_WIDGETS_AVAILABLE = False
BASIC_STORE_WIDGETS_AVAILABLE = False

# Import session management
try:
    from .webengine_session_manager import (
        WebEngineSessionManager,
        get_session_manager,
        create_persistent_webview,
        save_browser_session,
        load_browser_session,
        clear_store_data,
        get_store_profile_info
    )
    SESSION_MANAGER_AVAILABLE = True
    print("Session management imported successfully")
except ImportError as e:
    print(f"Session management not available: {e}")

# Import basic browser widgets
try:
    from .embedded_browser_widget import EmbeddedBrowserWidget
    EMBEDDED_BROWSER_AVAILABLE = True
    print("Embedded browser widget imported successfully")
except ImportError as e:
    print(f"Embedded browser widget not available: {e}")
    EmbeddedBrowserWidget = None

try:
    from .frame_aware_browser_widget import FrameAwareBrowserWidget
    FRAME_AWARE_AVAILABLE = True
    print("Frame aware browser widget imported successfully")
except ImportError as e:
    print(f"Frame aware browser widget not available: {e}")
    FrameAwareBrowserWidget = None

# Import persistent browser widgets (preferred)
try:
    from .persistent_browser_widgets import (
        PersistentBrowserWidget,
        PersistentSainsburysBrowserWidget,
        PersistentTescoBrowserWidget,
        PersistentAsdaBrowserWidget,
        PersistentAmazonBrowserWidget,
        PersistentWaitroseBrowserWidget,
        PersistentIcelandBrowserWidget,
        PersistentMorrisonsBrowserWidget,
        PERSISTENT_STORE_CONFIGS,
        get_persistent_store_widget,
        get_persistent_available_stores,
        get_persistent_store_info
    )
    PERSISTENT_WIDGETS_AVAILABLE = True
    print("Persistent browser widgets loaded successfully")
except ImportError as e:
    print(f"Persistent browser widgets not available: {e}")
    PERSISTENT_WIDGETS_AVAILABLE = False
    
    # Fallback to basic store widgets if available
    try:
        from .store_browser_widgets import (
            SainsburysBrowserWidget,
            TescoBrowserWidget,
            AsdaBrowserWidget,
            AmazonBrowserWidget,
            IcelandBrowserWidget,
            MorrisonsBrowserWidget,
            WaitroseBrowserWidget,
            STORE_CONFIGS as BASIC_STORE_CONFIGS
        )
        BASIC_STORE_WIDGETS_AVAILABLE = True
        print("Basic store widgets loaded as fallback")
    except ImportError as e:
        print(f"Basic store widgets also not available: {e}")
        
        # Final fallback implementations using PyQt6 directly
        from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton
        from PyQt6.QtCore import pyqtSignal
        import webbrowser
        
        class BaseFallbackWidget(QFrame):
            page_loaded = pyqtSignal(bool)
            frame_blocked = pyqtSignal(str)
            login_state_changed = pyqtSignal(bool)
            
            def __init__(self, store_name, store_url, store_color="#2196F3", parent=None):
                super().__init__(parent)
                self.store_name = store_name
                self.store_url = store_url
                self.store_color = store_color
                
                layout = QVBoxLayout(self)
                layout.setContentsMargins(20, 20, 20, 20)
                layout.setSpacing(15)
                
                # Header
                header = QLabel(f"{store_name}")
                header.setStyleSheet(f"""
                    QLabel {{
                        font-size: 18px;
                        font-weight: bold;
                        color: {store_color};
                        padding: 10px;
                        border: 2px solid {store_color};
                        border-radius: 8px;
                        background-color: rgba(33, 150, 243, 0.1);
                    }}
                """)
                header.setAlignment(0x0004)  # Qt.AlignmentFlag.AlignCenter
                layout.addWidget(header)
                
                # Message
                message = QLabel(f"Browser widgets not properly configured\n\n"
                               f"You can still access {store_name} using the external browser.")
                message.setAlignment(0x0004)  # Qt.AlignmentFlag.AlignCenter
                message.setWordWrap(True)
                message.setStyleSheet("color: #666; font-size: 14px; padding: 10px;")
                layout.addWidget(message)
                
                # Button
                btn = QPushButton(f"Open {store_name}")
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {store_color};
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 12px 24px;
                        font-size: 14px;
                        font-weight: bold;
                    }}
                    QPushButton:hover {{
                        background-color: rgba(33, 150, 243, 0.8);
                    }}
                """)
                btn.clicked.connect(lambda: self.open_external(store_url))
                layout.addWidget(btn)
                
                layout.addStretch()
            
            def open_external(self, url):
                webbrowser.open(url)
            
            def apply_theme(self, theme_data):
                pass
            
            def get_frame_status(self):
                return {'available': False, 'fallback': True}
            
            def refresh_page(self):
                pass
            
            def get_current_url(self):
                return self.store_url
            
            def load_url(self, url):
                return False
        
        class PersistentSainsburysBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("Sainsbury's", "https://www.sainsburys.co.uk/gol-ui/groceries", "#ff6600", parent)
        
        class PersistentTescoBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("Tesco", "https://www.tesco.com/groceries", "#00539f", parent)
        
        class PersistentAsdaBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("ASDA", "https://groceries.asda.com", "#159f3a", parent)
        
        class PersistentAmazonBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("Amazon UK", "https://www.amazon.co.uk", "#ff9900", parent)
        
        class PersistentWaitroseBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("Waitrose", "https://www.waitrose.com", "#7bb449", parent)
        
        class PersistentIcelandBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("Iceland", "https://www.iceland.co.uk", "#e31e24", parent)
        
        class PersistentMorrisonsBrowserWidget(BaseFallbackWidget):
            def __init__(self, parent=None):
                super().__init__("Morrisons", "https://groceries.morrisons.com", "#494a47", parent)
        
        # Create fallback store configs
        PERSISTENT_STORE_CONFIGS = {
            'sainsburys': {'name': "Sainsbury's", 'color': '#ff6600', 'widget_class': PersistentSainsburysBrowserWidget},
            'tesco': {'name': 'Tesco', 'color': '#00539f', 'widget_class': PersistentTescoBrowserWidget},
            'asda': {'name': 'ASDA', 'color': '#159f3a', 'widget_class': PersistentAsdaBrowserWidget},
            'amazon': {'name': 'Amazon UK', 'color': '#ff9900', 'widget_class': PersistentAmazonBrowserWidget},
            'waitrose': {'name': 'Waitrose', 'color': '#7bb449', 'widget_class': PersistentWaitroseBrowserWidget},
            'iceland': {'name': 'Iceland', 'color': '#e31e24', 'widget_class': PersistentIcelandBrowserWidget},
            'morrisons': {'name': 'Morrisons', 'color': '#494a47', 'widget_class': PersistentMorrisonsBrowserWidget}
        }


# Provide unified interface - prefer persistent widgets
def get_store_widget(store_id: str, parent=None):
    """Get a store browser widget (persistent if available, fallback otherwise)."""
    if PERSISTENT_WIDGETS_AVAILABLE:
        return get_persistent_store_widget(store_id, parent)
    elif BASIC_STORE_WIDGETS_AVAILABLE:
        config = BASIC_STORE_CONFIGS.get(store_id, BASIC_STORE_CONFIGS['sainsburys'])
        return config['widget_class'](parent)
    else:
        # Use fallback
        config = PERSISTENT_STORE_CONFIGS.get(store_id, PERSISTENT_STORE_CONFIGS['sainsburys'])
        return config['widget_class'](parent)


def get_available_stores():
    """Get list of available stores."""
    if PERSISTENT_WIDGETS_AVAILABLE:
        return get_persistent_available_stores()
    elif BASIC_STORE_WIDGETS_AVAILABLE:
        return list(BASIC_STORE_CONFIGS.keys())
    else:
        return list(PERSISTENT_STORE_CONFIGS.keys())


def get_store_info(store_id: str):
    """Get information about a store."""
    if PERSISTENT_WIDGETS_AVAILABLE:
        return get_persistent_store_info(store_id)
    elif BASIC_STORE_WIDGETS_AVAILABLE:
        return BASIC_STORE_CONFIGS.get(store_id, BASIC_STORE_CONFIGS['sainsburys'])
    else:
        return PERSISTENT_STORE_CONFIGS.get(store_id, PERSISTENT_STORE_CONFIGS['sainsburys'])


# Export specific widget classes for direct use
if PERSISTENT_WIDGETS_AVAILABLE:
    SainsburysBrowserWidget = PersistentSainsburysBrowserWidget
    TescoBrowserWidget = PersistentTescoBrowserWidget
    AsdaBrowserWidget = PersistentAsdaBrowserWidget
    AmazonBrowserWidget = PersistentAmazonBrowserWidget
    WaitroseBrowserWidget = PersistentWaitroseBrowserWidget
    IcelandBrowserWidget = PersistentIcelandBrowserWidget
    MorrisonsBrowserWidget = PersistentMorrisonsBrowserWidget
    STORE_CONFIGS = PERSISTENT_STORE_CONFIGS
elif BASIC_STORE_WIDGETS_AVAILABLE:
    # Use basic widgets if persistent not available
    STORE_CONFIGS = BASIC_STORE_CONFIGS
else:
    # Use fallback widgets
    SainsburysBrowserWidget = PersistentSainsburysBrowserWidget
    TescoBrowserWidget = PersistentTescoBrowserWidget  
    AsdaBrowserWidget = PersistentAsdaBrowserWidget
    AmazonBrowserWidget = PersistentAmazonBrowserWidget
    WaitroseBrowserWidget = PersistentWaitroseBrowserWidget
    IcelandBrowserWidget = PersistentIcelandBrowserWidget
    MorrisonsBrowserWidget = PersistentMorrisonsBrowserWidget
    STORE_CONFIGS = PERSISTENT_STORE_CONFIGS


# Export everything that should be available
__all__ = [
    # Widget classes
    'EmbeddedBrowserWidget',
    'FrameAwareBrowserWidget',
    'PersistentBrowserWidget',
    'SainsburysBrowserWidget',
    'TescoBrowserWidget',
    'AsdaBrowserWidget',
    'AmazonBrowserWidget',
    'WaitroseBrowserWidget',
    'IcelandBrowserWidget',
    'MorrisonsBrowserWidget',
    'PersistentSainsburysBrowserWidget',
    'PersistentTescoBrowserWidget',
    'PersistentAsdaBrowserWidget',
    'PersistentAmazonBrowserWidget',
    'PersistentWaitroseBrowserWidget',
    'PersistentIcelandBrowserWidget',
    'PersistentMorrisonsBrowserWidget',
    
    # Factory functions
    'get_store_widget',
    'get_available_stores',
    'get_store_info',
    'get_persistent_store_widget',
    'get_persistent_available_stores',
    'get_persistent_store_info',
    
    # Configuration
    'STORE_CONFIGS',
    'PERSISTENT_STORE_CONFIGS',
]

# Add session management to exports if available
if SESSION_MANAGER_AVAILABLE:
    __all__.extend([
        'WebEngineSessionManager',
        'get_session_manager',
        'create_persistent_webview',
        'save_browser_session',
        'load_browser_session',
        'clear_store_data',
        'get_store_profile_info'
    ])

# Version info
__version__ = '2.1.0'
__author__ = 'Family Planner Team'

# Print status for debugging
print(f"Web widgets package loaded:")
print(f"  Session management: {SESSION_MANAGER_AVAILABLE}")
print(f"  Persistent widgets: {PERSISTENT_WIDGETS_AVAILABLE}")
print(f"  Basic store widgets: {BASIC_STORE_WIDGETS_AVAILABLE}")
print(f"  Embedded browser: {EMBEDDED_BROWSER_AVAILABLE}")
print(f"  Frame aware: {FRAME_AWARE_AVAILABLE}")
print(f"  Available stores: {get_available_stores()}")
