"""
Fixed persistent browser widget with proper imports.
"""

import sys
import webbrowser
import logging
import json
import sqlite3
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
    QPushButton, QProgressBar, QMessageBox, QApplication,
    QComboBox, QLineEdit, QMenu
)
from PyQt6.QtGui import QFont, QIcon, QAction, QColor
from PyQt6.QtCore import Qt, QUrl, QTimer, pyqtSignal
from PyQt6.QtWidgets import QGraphicsDropShadowEffect

# Import session management
try:
    from .webengine_session_manager import (
        create_persistent_webview,
        save_browser_session,
        load_browser_session,
        clear_store_data,
        get_store_profile_info,
        get_session_manager,
        WEBENGINE_AVAILABLE
    )
    SESSION_MANAGER_AVAILABLE = True
    print("Session manager imported successfully")
except ImportError as e:
    print(f"Session manager import failed: {e}")
    SESSION_MANAGER_AVAILABLE = False
    WEBENGINE_AVAILABLE = False
    def create_persistent_webview(store_id, parent=None): return None
    def save_browser_session(store_id, url, additional_data=None): pass
    def load_browser_session(store_id): return {}
    def clear_store_data(store_id): pass
    def get_store_profile_info(store_id): return {}

logger = logging.getLogger(__name__)


class SessionManager:
    """Simplified session manager for your app."""
    
    def __init__(self):
        self.sessions = {}
        self.setup_storage()
    
    def setup_storage(self):
        """Setup storage directory."""
        try:
            from PyQt6.QtCore import QStandardPaths
            app_data = QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppDataLocation
            )
        except:
            app_data = str(Path.home() / ".local" / "share")
        
        self.storage_dir = Path(app_data) / "FamPlan" / "browser_sessions"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup SQLite database
        self.db_path = self.storage_dir / "sessions.db"
        self.init_database()
    
    def init_database(self):
        """Initialize session database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS sessions (
                        store_id TEXT PRIMARY KEY,
                        current_url TEXT,
                        login_state BOOLEAN DEFAULT FALSE,
                        last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_data TEXT
                    )
                """)
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS navigation_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        store_id TEXT,
                        url TEXT,
                        title TEXT,
                        visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
        except Exception as e:
            logger.error(f"Database init failed: {e}")
    
    def save_session(self, store_id: str, url: str, login_state: bool = False, 
                    additional_data: Dict = None):
        """Save session data."""
        try:
            session_data = additional_data or {}
            session_data.update({
                'url': url,
                'login_state': login_state,
                'timestamp': datetime.now().isoformat()
            })
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO sessions
                    (store_id, current_url, login_state, last_active, session_data)
                    VALUES (?, ?, ?, ?, ?)
                """, (store_id, url, login_state, datetime.now(), json.dumps(session_data)))
                
                # Add to history
                cursor.execute("""
                    INSERT INTO navigation_history (store_id, url, visited_at)
                    VALUES (?, ?, ?)
                """, (store_id, url, datetime.now()))
                
                conn.commit()
            
            self.sessions[store_id] = {
                'current_url': url,
                'login_state': login_state,
                'last_active': datetime.now()
            }
            
            logger.info(f"Session saved for {store_id}: {url}")
            
        except Exception as e:
            logger.error(f"Error saving session: {e}")
    
    def load_session(self, store_id: str) -> Dict[str, Any]:
        """Load session data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT current_url, login_state, last_active, session_data
                    FROM sessions WHERE store_id = ?
                """, (store_id,))
                
                result = cursor.fetchone()
                if not result:
                    return {}
                
                url, login_state, last_active, session_data_str = result
                
                try:
                    session_data = json.loads(session_data_str) if session_data_str else {}
                except:
                    session_data = {}
                
                return {
                    'current_url': url,
                    'login_state': bool(login_state),
                    'last_active': last_active,
                    'session_data': session_data
                }
                
        except Exception as e:
            logger.error(f"Error loading session: {e}")
            return {}
    
    def clear_session(self, store_id: str):
        """Clear session data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM sessions WHERE store_id = ?", (store_id,))
                cursor.execute("DELETE FROM navigation_history WHERE store_id = ?", (store_id,))
                conn.commit()
            
            if store_id in self.sessions:
                del self.sessions[store_id]
            
            logger.info(f"Session cleared for {store_id}")
            
        except Exception as e:
            logger.error(f"Error clearing session: {e}")


# Global session manager instance
_session_manager = None

def get_app_session_manager():
    """Get session manager instance."""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager


class PersistentBrowserWidget(QFrame):
    """
    Persistent browser widget with fixed imports and proper button layout.
    """
    
    # Signals
    page_loaded = pyqtSignal(bool)
    navigation_requested = pyqtSignal(str)
    frame_blocked = pyqtSignal(str)
    login_state_changed = pyqtSignal(bool)
    
    def __init__(self, 
                 store_id: str,
                 store_name: str,
                 initial_url: str,
                 site_color: str = "#2196F3",
                 show_controls: bool = True,
                 show_refresh: bool = True,
                 show_home: bool = True,
                 show_external: bool = True,
                 show_settings: bool = True,
                 parent=None):
        """Initialize persistent browser widget with configurable buttons."""
        super().__init__(parent)
        
        self.store_id = store_id
        self.store_name = store_name
        self.initial_url = initial_url
        self.site_color = site_color
        self.show_controls = show_controls
        self.show_refresh = show_refresh
        self.show_home = show_home
        self.show_external = show_external
        self.show_settings = show_settings
        
        self.web_view = None
        self.loading_progress = None
        self.is_embedded_mode = False
        self.current_url = initial_url
        self.is_logged_in = False
        
        # Session management
        self.session_manager = get_app_session_manager()
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.auto_save_session)
        self.auto_save_timer.start(30000)
        
        self.setup_ui()
        self.load_stored_session()
        self.create_browser_widget()
    
    def setup_ui(self):
        """Setup the widget UI with fixed button layout."""
        self.setFrameStyle(QFrame.Shape.Box)
        self.setLineWidth(1)
        self.setStyleSheet("""
            PersistentBrowserWidget {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        if self.show_controls:
            self.create_header(layout)
        
        # Content area
        self.content_layout = QVBoxLayout()
        layout.addLayout(self.content_layout)
    
    def create_header(self, layout):
        """Create header with fixed button sizing and proper layout."""
        header_frame = QFrame()
        # Fixed height calculation based on content
        header_height = 85 if self.show_controls else 60
        header_frame.setFixedHeight(header_height)
        header_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                          stop: 0 {self.site_color},
                                          stop: 1 {self.darken_color(self.site_color, 0.1)});
                border: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 8, 16, 8)
        header_layout.setSpacing(8)
        
        # Top row - Title and status
        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        
        # Store icon and title
        title_container = QHBoxLayout()
        title_container.setSpacing(8)
        
        # Store icon
        store_icon = QLabel("🛒")
        store_icon.setFont(QFont("Arial", 16))
        store_icon.setFixedSize(20, 20)
        title_container.addWidget(store_icon)
        
        self.title_label = QLabel(self.store_name)
        self.title_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: white; text-shadow: 0 1px 2px rgba(0,0,0,0.3);")
        title_container.addWidget(self.title_label)
        
        top_row.addLayout(title_container)
        
        # Login status indicator
        self.login_status_container = QFrame()
        self.login_status_container.setFixedSize(85, 26)
        self.login_status_container.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.2);
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 13px;
            }
        """)
        
        status_layout = QHBoxLayout(self.login_status_container)
        status_layout.setContentsMargins(8, 3, 8, 3)
        status_layout.setSpacing(4)
        
        self.login_status = QLabel("●")
        self.login_status.setFont(QFont("Arial", 10))
        self.login_status.setFixedSize(12, 12)
        status_layout.addWidget(self.login_status)
        
        self.login_text = QLabel("Offline")
        self.login_text.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.login_text.setStyleSheet("color: white;")
        status_layout.addWidget(self.login_text)
        
        self.update_login_indicator()
        top_row.addWidget(self.login_status_container)
        
        top_row.addStretch()
        
        # Control buttons with proper spacing
        self.create_controls(top_row)
        
        header_layout.addLayout(top_row)
        
        # Bottom row - Session info and URL
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)
        
        # Session info
        self.session_info = QLabel("Loading session...")
        self.session_info.setFont(QFont("Segoe UI", 9))
        self.session_info.setStyleSheet("""
            color: rgba(255, 255, 255, 0.9);
            background-color: rgba(255, 255, 255, 0.1);
            padding: 4px 8px;
            border-radius: 4px;
        """)
        self.session_info.setMaximumWidth(150)
        bottom_row.addWidget(self.session_info)
        
        bottom_row.addStretch()
        
        # URL display (truncated)
        self.url_display = QLabel("")
        self.url_display.setFont(QFont("Segoe UI", 8))
        self.url_display.setStyleSheet("color: rgba(255, 255, 255, 0.7);")
        self.url_display.setMaximumWidth(200)
        bottom_row.addWidget(self.url_display)
        
        # Settings button (if enabled)
        if self.show_settings:
            settings_btn = QPushButton("⚙")
            settings_btn.setFixedSize(24, 24)
            settings_btn.setToolTip("Settings")
            settings_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.2);
                    color: white;
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    border-radius: 12px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.3);
                }
                QPushButton:pressed {
                    background-color: rgba(255, 255, 255, 0.4);
                }
            """)
            settings_btn.clicked.connect(self.show_data_menu)
            bottom_row.addWidget(settings_btn)
        
        header_layout.addLayout(bottom_row)
        
        layout.addWidget(header_frame)
        
        # Progress bar
        self.loading_progress = QProgressBar()
        self.loading_progress.setFixedHeight(4)
        self.loading_progress.setTextVisible(False)
        self.loading_progress.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                background-color: rgba(0, 0, 0, 0.1);
                border-radius: 2px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                          stop: 0 #4caf50,
                                          stop: 1 #8bc34a);
                border-radius: 2px;
            }}
        """)
        self.loading_progress.setVisible(False)
        layout.addWidget(self.loading_progress)
    
    def create_controls(self, layout):
        """Create control buttons with proper sizing and spacing."""
        # Calculate which buttons to show
        buttons_to_show = []
        if self.show_refresh:
            buttons_to_show.append(("🔄", "Refresh", self.refresh_page))
        if self.show_home:
            buttons_to_show.append(("🏠", "Home", self.go_home))
        if self.show_external:
            buttons_to_show.append(("↗", "External", self.open_external))
        
        # Create buttons with consistent sizing
        button_container = QHBoxLayout()
        button_container.setSpacing(6)
        
        for icon, tooltip, callback in buttons_to_show:
            btn = QPushButton(icon)
            btn.setFixedSize(34, 30)  # Fixed size to prevent clipping
            btn.setToolTip(tooltip)
            btn.setStyleSheet(self.get_button_style())
            btn.clicked.connect(callback)
            button_container.addWidget(btn)
        
        layout.addLayout(button_container)
    
    def get_button_style(self) -> str:
        """Get consistent button styling with proper sizing."""
        return """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.25);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.4);
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                text-shadow: 0 1px 2px rgba(0,0,0,0.3);
                min-width: 32px;
                max-width: 32px;
                min-height: 28px;
                max-height: 28px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.35);
                border: 1px solid rgba(255, 255, 255, 0.6);
            }
            QPushButton:pressed {
                background-color: rgba(255, 255, 255, 0.45);
            }
            QPushButton:disabled {
                background-color: rgba(255, 255, 255, 0.1);
                color: rgba(255, 255, 255, 0.5);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        """
    
    def darken_color(self, hex_color: str, factor: float) -> str:
        """Darken a hex color by a factor."""
        try:
            hex_color = hex_color.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            rgb = tuple(max(0, int(c * (1 - factor))) for c in rgb)
            return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            return hex_color
    
    def update_login_indicator(self):
        """Update login status indicator with improved styling."""
        if self.is_logged_in:
            self.login_status.setText("●")
            self.login_status.setStyleSheet("color: #4caf50;")
            self.login_text.setText("Online")
            self.login_status_container.setToolTip("Logged in to your account")
        else:
            self.login_status.setText("●")
            self.login_status.setStyleSheet("color: #f44336;")
            self.login_text.setText("Offline")
            self.login_status_container.setToolTip("Not logged in")
    
    def update_button_visibility(self, show_refresh=None, show_home=None, 
                                show_external=None, show_settings=None):
        """Update button visibility based on settings."""
        if show_refresh is not None:
            self.show_refresh = show_refresh
        if show_home is not None:
            self.show_home = show_home
        if show_external is not None:
            self.show_external = show_external
        if show_settings is not None:
            self.show_settings = show_settings
        
        # Recreate the header to reflect changes
        self.setup_ui()
    
    def create_browser_widget(self):
        """Create the browser widget."""
        if not WEBENGINE_AVAILABLE:
            self.create_fallback_content()
            return
        
        try:
            logger.info(f"Creating persistent browser for {self.store_id}")
            
            # Try to use your existing session manager first
            if SESSION_MANAGER_AVAILABLE:
                self.web_view = create_persistent_webview(self.store_id, self)
            else:
                # Fallback: create regular WebView
                from PyQt6.QtWebEngineWidgets import QWebEngineView
                self.web_view = QWebEngineView(self)
            
            if self.web_view is None:
                raise Exception("Failed to create WebView")
            
            # Style the web view container
            self.web_view.setStyleSheet("""
                QWebEngineView {
                    border: none;
                    background-color: #ffffff;
                }
            """)
            
            # Connect signals
            self.connect_signals()
            
            # Add to layout
            self.content_layout.addWidget(self.web_view)
            self.is_embedded_mode = True
            
            # Load page
            self.restore_or_load_initial()
            
            logger.info(f"Persistent browser created: {self.store_id}")
            
        except Exception as e:
            logger.error(f"Error creating browser: {e}")
            self.create_fallback_content()
    
    def create_fallback_content(self):
        """Create improved fallback when WebEngine unavailable."""
        fallback_widget = QWidget()
        fallback_layout = QVBoxLayout(fallback_widget)
        fallback_layout.setSpacing(24)
        fallback_layout.setContentsMargins(40, 40, 40, 40)
        
        # Error icon and message
        error_container = QVBoxLayout()
        error_container.setSpacing(16)
        
        error_icon = QLabel("🌐")
        error_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_icon.setFont(QFont("Arial", 48))
        error_container.addWidget(error_icon)
        
        error_label = QLabel("Browser Not Available")
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        error_label.setStyleSheet("color: #666; margin-bottom: 8px;")
        error_container.addWidget(error_label)
        
        fallback_layout.addLayout(error_container)
        
        # Instructions with improved styling
        instructions = QLabel(
            f"The embedded browser is not available on this system.\n\n"
            f"You can still access {self.store_name} using your default web browser."
        )
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instructions.setWordWrap(True)
        instructions.setFont(QFont("Segoe UI", 12))
        instructions.setStyleSheet("""
            QLabel {
                color: #555;
                background-color: #f8f9fa;
                border: 2px solid #e9ecef;
                border-radius: 12px;
                padding: 24px;
                line-height: 1.6;
            }
        """)
        fallback_layout.addWidget(instructions)
        
        # External browser button with improved styling
        browser_btn = QPushButton(f"Open {self.store_name}")
        browser_btn.setFixedHeight(50)
        browser_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        browser_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                          stop: 0 {self.site_color},
                                          stop: 1 {self.darken_color(self.site_color, 0.1)});
                color: white;
                border: none;
                border-radius: 12px;
                padding: 12px 32px;
                text-shadow: 0 1px 2px rgba(0,0,0,0.3);
            }}
            QPushButton:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                          stop: 0 {self.lighten_color(self.site_color, 0.1)},
                                          stop: 1 {self.site_color});
                transform: translateY(-2px);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                          stop: 0 {self.darken_color(self.site_color, 0.1)},
                                          stop: 1 {self.darken_color(self.site_color, 0.2)});
                transform: translateY(0px);
            }}
        """)
        browser_btn.clicked.connect(self.open_external)
        fallback_layout.addWidget(browser_btn)
        
        fallback_layout.addStretch()
        self.content_layout.addWidget(fallback_widget)
    
    def lighten_color(self, hex_color: str, factor: float) -> str:
        """Lighten a hex color by a factor."""
        try:
            hex_color = hex_color.lstrip('#')
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            rgb = tuple(min(255, int(c + (255 - c) * factor)) for c in rgb)
            return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            return hex_color
    
    # Additional methods for functionality
    def connect_signals(self):
        """Connect WebEngine signals."""
        if not self.web_view:
            return
        
        try:
            if hasattr(self.web_view, 'loadStarted'):
                self.web_view.loadStarted.connect(self.on_load_started)
            
            if hasattr(self.web_view, 'loadProgress'):
                self.web_view.loadProgress.connect(self.on_load_progress)
            
            if hasattr(self.web_view, 'loadFinished'):
                self.web_view.loadFinished.connect(self.on_load_finished)
                
            if hasattr(self.web_view, 'urlChanged'):
                self.web_view.urlChanged.connect(self.on_url_changed)
                
        except Exception as e:
            logger.error(f"Error connecting signals: {e}")
    
    def load_stored_session(self):
        """Load stored session data."""
        try:
            session_data = self.session_manager.load_session(self.store_id)
            
            if session_data:
                self.current_url = session_data.get('current_url', self.initial_url)
                self.is_logged_in = session_data.get('login_state', False)
                self.update_login_indicator()
                self.update_session_info(session_data)
                logger.info(f"Loaded session for {self.store_id}: {self.current_url}")
            else:
                logger.info(f"No stored session for {self.store_id}")
                self.session_info.setText("New session")
                
        except Exception as e:
            logger.error(f"Error loading session: {e}")
            self.session_info.setText("Session error")
    
    def update_session_info(self, session_data: Dict = None):
        """Update session info display with better formatting."""
        try:
            if session_data:
                last_active = session_data.get('last_active', 'Unknown')
                if isinstance(last_active, str) and len(last_active) > 16:
                    last_active = last_active[:16]
                self.session_info.setText(f"Last: {last_active}")
            else:
                self.session_info.setText("Active session")
            
            # Update URL display
            if hasattr(self, 'url_display'):
                url = self.current_url
                if len(url) > 35:
                    url = url[:32] + "..."
                # Remove protocol for cleaner display
                display_url = url.replace("https://", "").replace("http://", "")
                self.url_display.setText(display_url)
                
        except Exception as e:
            self.session_info.setText("Session info error")
    
    def auto_save_session(self):
        """Auto-save session periodically."""
        if self.is_embedded_mode:
            self.save_current_session()
    
    def save_current_session(self):
        """Save current session."""
        if not self.web_view:
            return
        
        try:
            current_url = self.get_current_url()
            self.session_manager.save_session(
                self.store_id, 
                current_url, 
                self.is_logged_in,
                {'user_agent': 'FamPlan Browser'}
            )
            logger.debug(f"Session saved for {self.store_id}")
        except Exception as e:
            logger.error(f"Error saving session: {e}")
    
    def restore_or_load_initial(self):
        """Restore session or load initial URL."""
        if not self.web_view:
            return
        
        try:
            if self.current_url and self.current_url != self.initial_url:
                logger.info(f"Restoring session: {self.current_url}")
                self.web_view.setUrl(QUrl(self.current_url))
            else:
                logger.info(f"Loading initial URL: {self.initial_url}")
                self.web_view.setUrl(QUrl(self.initial_url))
        except Exception as e:
            logger.error(f"Error loading URL: {e}")
    
    def show_data_menu(self):
        """Show improved data management menu."""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 8px 16px;
                border-radius: 4px;
                margin: 2px;
            }
            QMenu::item:selected {
                background-color: #f0f0f0;
            }
        """)
        
        # Session info
        info_action = QAction("View Session Info", self)
        info_action.triggered.connect(self.show_session_info)
        menu.addAction(info_action)
        
        menu.addSeparator()
        
        # Clear session
        clear_action = QAction("Clear Session Data", self)
        clear_action.triggered.connect(self.clear_session_data)
        menu.addAction(clear_action)
        
        menu.exec(self.sender().mapToGlobal(self.sender().rect().bottomLeft()))
    
    def show_session_info(self):
        """Show session information with improved formatting."""
        try:
            session_data = self.session_manager.load_session(self.store_id)
            
            info_text = f"""Session Information for {self.store_name}:

Store ID: {self.store_id}
Current URL: {self.current_url[:50]}{'...' if len(self.current_url) > 50 else ''}
Login Status: {'Logged In' if self.is_logged_in else 'Not Logged In'}
Last Active: {session_data.get('last_active', 'Unknown')}

Session Manager: {'Available' if SESSION_MANAGER_AVAILABLE else 'Basic'}
WebEngine: {'Available' if WEBENGINE_AVAILABLE else 'Not Available'}"""
            
            msg = QMessageBox(self)
            msg.setWindowTitle(f"{self.store_name} Session Info")
            msg.setText(info_text)
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: white;
                }
                QMessageBox QLabel {
                    color: #333;
                    font-family: 'Segoe UI';
                    font-size: 11px;
                }
            """)
            msg.exec()
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not load session info: {e}")
    
    def clear_session_data(self):
        """Clear session data with improved dialog."""
        msg = QMessageBox(self)
        msg.setWindowTitle("Clear Session Data")
        msg.setText(f"Clear all session data for {self.store_name}?")
        msg.setInformativeText("This will reset your login state and browsing history.")
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                color: #333;
                font-family: 'Segoe UI';
            }
        """)
        
        if msg.exec() == QMessageBox.StandardButton.Yes:
            try:
                self.session_manager.clear_session(self.store_id)
                
                # Clear store data if session manager available
                if SESSION_MANAGER_AVAILABLE:
                    clear_store_data(self.store_id)
                
                self.is_logged_in = False
                self.update_login_indicator()
                
                # Reload initial URL
                if self.web_view:
                    self.web_view.setUrl(QUrl(self.initial_url))
                
                success_msg = QMessageBox(self)
                success_msg.setWindowTitle("Success")
                success_msg.setText("Session data cleared successfully")
                success_msg.setIcon(QMessageBox.Icon.Information)
                success_msg.exec()
                
                logger.info(f"Session data cleared for {self.store_id}")
                
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not clear session data: {e}")
    
    def load_url(self, url: str):
        """Load a URL."""
        if not self.is_embedded_mode or not self.web_view:
            return False
        
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            self.web_view.setUrl(QUrl(url))
            self.navigation_requested.emit(url)
            return True
        except Exception as e:
            logger.error(f"Error loading URL: {e}")
            return False
    
    def refresh_page(self):
        """Refresh current page."""
        if self.is_embedded_mode and self.web_view:
            try:
                if hasattr(self.web_view, 'reload'):
                    self.web_view.reload()
                else:
                    current_url = self.web_view.url().toString()
                    self.load_url(current_url)
            except Exception as e:
                logger.error(f"Error refreshing: {e}")
    
    def go_home(self):
        """Go to home URL."""
        self.load_url(self.initial_url)
    
    def open_external(self):
        """Open in external browser."""
        try:
            url = self.get_current_url()
            if not url or url == "about:blank":
                url = self.initial_url
            
            webbrowser.open(url)
            logger.info(f"Opened {url} in external browser")
        except Exception as e:
            logger.error(f"Error opening external browser: {e}")
            QMessageBox.warning(
                self, "Browser Error",
                f"Could not open browser: {str(e)}\n\nURL: {self.initial_url}"
            )
    
    def get_current_url(self) -> str:
        """Get current URL."""
        if self.is_embedded_mode and self.web_view:
            return self.web_view.url().toString()
        return self.current_url
    
    def is_loading(self) -> bool:
        """Check if loading."""
        return self.loading_progress and self.loading_progress.isVisible()
    
    def get_frame_status(self) -> Dict[str, Any]:
        """Get frame status."""
        return {
            'is_embedded_mode': self.is_embedded_mode,
            'current_url': self.current_url,
            'is_loading': self.is_loading(),
            'is_logged_in': self.is_logged_in,
            'session_manager_available': SESSION_MANAGER_AVAILABLE,
            'webengine_available': WEBENGINE_AVAILABLE,
            'store_id': self.store_id
        }
    
    def detect_login_state(self, url: str):
        """Detect login state from URL."""
        url_lower = url.lower()
        
        login_indicators = [
            'account', 'profile', 'dashboard', 'myaccount', 'user',
            'logged', 'signin-success', 'welcome', 'checkout', 'basket'
        ]
        
        logout_indicators = [
            'login', 'signin', 'sign-in', 'authenticate', 'auth',
            'logout', 'signout', 'sign-out'
        ]
        
        was_logged_in = self.is_logged_in
        
        if any(indicator in url_lower for indicator in logout_indicators):
            self.is_logged_in = False
        elif any(indicator in url_lower for indicator in login_indicators):
            self.is_logged_in = True
        
        if was_logged_in != self.is_logged_in:
            self.login_state_changed.emit(self.is_logged_in)
            self.update_login_indicator()
            logger.info(f"Login state changed for {self.store_id}: {self.is_logged_in}")
    
    # Signal handlers
    def on_load_started(self):
        """Handle load start."""
        if self.loading_progress:
            self.loading_progress.setVisible(True)
            self.loading_progress.setValue(0)
    
    def on_load_progress(self, progress: int):
        """Handle load progress."""
        if self.loading_progress:
            self.loading_progress.setValue(progress)
    
    def on_load_finished(self, success: bool):
        """Handle load finished."""
        if self.loading_progress:
            self.loading_progress.setVisible(False)
        
        self.page_loaded.emit(success)
        
        if success:
            # Auto-save session on successful load
            QTimer.singleShot(2000, self.save_current_session)
    
    def on_url_changed(self, url):
        """Handle URL change."""
        url_str = url.toString()
        self.current_url = url_str
        
        # Detect login state
        self.detect_login_state(url_str)
        
        # Update session info
        self.update_session_info()
    
    def apply_theme(self, theme_data: Dict[str, str]):
        """Apply theme with improved color handling."""
        bg_color = theme_data.get("card_bg", "#ffffff")
        text_color = theme_data.get("text_color", "#000000")
        border_color = theme_data.get("border_color", "#e0e0e0")
        accent_color = theme_data.get("accent_color", self.site_color)
        
        self.setStyleSheet(f"""
            PersistentBrowserWidget {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 8px;
            }}
            QLabel {{
                color: {text_color};
            }}
        """)
        
        # Update site color if provided in theme
        if accent_color != self.site_color:
            self.site_color = accent_color
            # Refresh header styling
            if hasattr(self, 'title_label'):
                self.setup_ui()
    
    def closeEvent(self, event):
        """Handle widget close."""
        self.save_current_session()
        self.auto_save_timer.stop()
        super().closeEvent(event)


# Store-specific implementations with fixed imports
class PersistentSainsburysBrowserWidget(PersistentBrowserWidget):
    """Sainsbury's browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="sainsburys",
            store_name="Sainsbury's Groceries",
            initial_url="https://www.sainsburys.co.uk/gol-ui/groceries",
            site_color="#ff6600",
            parent=parent
        )


class PersistentTescoBrowserWidget(PersistentBrowserWidget):
    """Tesco browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="tesco",
            store_name="Tesco Groceries",
            initial_url="https://www.tesco.com/groceries",
            site_color="#00539f",
            parent=parent
        )


class PersistentAsdaBrowserWidget(PersistentBrowserWidget):
    """ASDA browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="asda",
            store_name="ASDA Groceries",
            initial_url="https://groceries.asda.com",
            site_color="#159f3a",
            parent=parent
        )


class PersistentAmazonBrowserWidget(PersistentBrowserWidget):
    """Amazon browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="amazon",
            store_name="Amazon UK",
            initial_url="https://www.amazon.co.uk",
            site_color="#ff9900",
            parent=parent
        )


class PersistentWaitroseBrowserWidget(PersistentBrowserWidget):
    """Waitrose browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="waitrose",
            store_name="Waitrose",
            initial_url="https://www.waitrose.com",
            site_color="#7bb449",
            parent=parent
        )


class PersistentIcelandBrowserWidget(PersistentBrowserWidget):
    """Iceland browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="iceland",
            store_name="Iceland",
            initial_url="https://www.iceland.co.uk",
            site_color="#e31e24",
            parent=parent
        )


class PersistentMorrisonsBrowserWidget(PersistentBrowserWidget):
    """Morrisons browser with persistence and improved styling."""
    
    def __init__(self, parent=None):
        super().__init__(
            store_id="morrisons",
            store_name="Morrisons",
            initial_url="https://groceries.morrisons.com",
            site_color="#494a47",
            parent=parent
        )


# Store configurations
PERSISTENT_STORE_CONFIGS = {
    'sainsburys': {
        'name': "Sainsbury's",
        'widget_class': PersistentSainsburysBrowserWidget,
        'color': '#ff6600',
        'category': 'supermarket'
    },
    'tesco': {
        'name': 'Tesco',
        'widget_class': PersistentTescoBrowserWidget,
        'color': '#00539f',
        'category': 'supermarket'
    },
    'asda': {
        'name': 'ASDA',
        'widget_class': PersistentAsdaBrowserWidget,
        'color': '#159f3a',
        'category': 'supermarket'
    },
    'amazon': {
        'name': 'Amazon UK',
        'widget_class': PersistentAmazonBrowserWidget,
        'color': '#ff9900',
        'category': 'marketplace'
    },
    'waitrose': {
        'name': 'Waitrose',
        'widget_class': PersistentWaitroseBrowserWidget,
        'color': '#7bb449',
        'category': 'supermarket'
    },
    'iceland': {
        'name': 'Iceland',
        'widget_class': PersistentIcelandBrowserWidget,
        'color': '#e31e24',
        'category': 'supermarket'
    },
    'morrisons': {
        'name': 'Morrisons',
        'widget_class': PersistentMorrisonsBrowserWidget,
        'color': '#494a47',
        'category': 'supermarket'
    }
}


# Factory functions
def get_persistent_store_widget(store_id: str, parent=None):
    """Factory function to create persistent store widgets."""
    if store_id in PERSISTENT_STORE_CONFIGS:
        widget_class = PERSISTENT_STORE_CONFIGS[store_id]['widget_class']
        return widget_class(parent)
    else:
        # Fallback to Sainsbury's
        return PersistentSainsburysBrowserWidget(parent)


def get_persistent_available_stores():
    """Get list of available persistent stores."""
    return list(PERSISTENT_STORE_CONFIGS.keys())


def get_persistent_store_info(store_id: str):
    """Get information about a persistent store."""
    return PERSISTENT_STORE_CONFIGS.get(store_id, {})
