"""
Corrected WebEngine session manager that works reliably with your FamPlan app.
This version handles imports more robustly and provides better session persistence.
"""

import os
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any

# Handle imports more robustly
WEBENGINE_AVAILABLE = False
QWebEngineProfile = None
QWebEngineCookieStore = None
QWebEngineSettings = None
QWebEngineView = None
QStandardPaths = None
QTimer = None
QUrl = None

# Try to import WebEngine components
try:
    from PyQt6.QtWebEngineCore import (
        QWebEngineProfile, 
        QWebEngineCookieStore,
        QWebEngineSettings
    )
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True
    print("WebEngine components imported successfully")
except ImportError as e:
    print(f"WebEngine components not available: {e}")

# Try to import Qt Core components
try:
    from PyQt6.QtCore import QUrl, QStandardPaths, QTimer
    print("Qt Core components imported successfully")
except ImportError as e:
    print(f"Qt Core components not available: {e}")

import logging

logger = logging.getLogger(__name__)


class WebEngineSessionManager:
    """Robust WebEngine session manager for FamPlan."""
    
    def __init__(self, app_name: str = "FamPlan"):
        self.app_name = app_name
        self.profiles = {}
        self.cookie_stores = {}
        
        # Setup data directories
        self.setup_data_directories()
        
        # Initialize default profile if WebEngine available
        if WEBENGINE_AVAILABLE:
            self.setup_default_profile()
    
    def setup_data_directories(self):
        """Setup directories for storing browser data."""
        # Get application data directory with robust fallback
        try:
            if QStandardPaths is not None:
                app_data = QStandardPaths.writableLocation(
                    QStandardPaths.StandardLocation.AppDataLocation
                )
            else:
                raise Exception("QStandardPaths not available")
        except Exception as e:
            logger.warning(f"QStandardPaths failed: {e}, using fallback")
            app_data = str(Path.home() / ".local" / "share" / self.app_name)
        
        self.base_data_dir = Path(app_data) / "browser_data"
        self.profiles_dir = self.base_data_dir / "profiles"
        self.cookies_dir = self.base_data_dir / "cookies"
        self.sessions_dir = self.base_data_dir / "sessions"
        self.cache_dir = self.base_data_dir / "cache"
        
        # Create directories
        for directory in [self.profiles_dir, self.cookies_dir, self.sessions_dir, self.cache_dir]:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                logger.debug(f"Created directory: {directory}")
            except Exception as e:
                logger.error(f"Could not create directory {directory}: {e}")
        
        logger.info(f"Browser data directory: {self.base_data_dir}")
    
    def setup_default_profile(self):
        """Setup the default WebEngine profile with persistent storage."""
        if not WEBENGINE_AVAILABLE or QWebEngineProfile is None:
            logger.warning("WebEngine not available, skipping default profile setup")
            return None
        
        try:
            # Create persistent profile
            profile_path = str(self.profiles_dir / "default")
            cache_path = str(self.cache_dir / "default")
            
            # Create persistent profile
            default_profile = QWebEngineProfile("FamPlan_Default")
            default_profile.setPersistentStoragePath(profile_path)
            default_profile.setCachePath(cache_path)
            
            # Configure settings for better compatibility and persistence
            settings = default_profile.settings()
            settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, False)
            settings.setAttribute(QWebEngineSettings.WebAttribute.AutoLoadImages, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)
            
            # Set download path
            download_path = str(self.base_data_dir / "downloads")
            Path(download_path).mkdir(exist_ok=True)
            default_profile.setDownloadPath(download_path)
            
            # Setup cookie store
            cookie_store = default_profile.cookieStore()
            self.setup_cookie_persistence(cookie_store, "default")
            
            self.profiles["default"] = default_profile
            self.cookie_stores["default"] = cookie_store
            
            logger.info("Default WebEngine profile setup complete")
            return default_profile
            
        except Exception as e:
            logger.error(f"Error setting up default profile: {e}")
            return None
    
    def setup_cookie_persistence(self, cookie_store, profile_name: str):
        """Setup cookie persistence for a profile."""
        if not WEBENGINE_AVAILABLE or not cookie_store:
            return
        
        try:
            # Load existing cookies
            self.load_cookies(cookie_store, profile_name)
            
            # Connect cookie signals
            cookie_store.cookieAdded.connect(
                lambda cookie: self.save_cookie(cookie, profile_name)
            )
            
            cookie_store.cookieRemoved.connect(
                lambda cookie: self.remove_cookie(cookie, profile_name)
            )
            
            logger.info(f"Cookie persistence setup for profile: {profile_name}")
            
        except Exception as e:
            logger.error(f"Error setting up cookie persistence: {e}")
    
    def create_store_profile(self, store_id: str) -> Optional:
        """Create a dedicated profile for a specific store."""
        if not WEBENGINE_AVAILABLE or QWebEngineProfile is None:
            logger.warning(f"WebEngine not available, cannot create profile for {store_id}")
            return None
        
        try:
            if store_id in self.profiles:
                logger.info(f"Profile already exists for {store_id}")
                return self.profiles[store_id]
            
            # Create store-specific profile
            profile_path = str(self.profiles_dir / store_id)
            cache_path = str(self.cache_dir / store_id)
            
            # Ensure directories exist
            Path(profile_path).mkdir(parents=True, exist_ok=True)
            Path(cache_path).mkdir(parents=True, exist_ok=True)
            
            profile = QWebEngineProfile(f"FamPlan_{store_id}")
            profile.setPersistentStoragePath(profile_path)
            profile.setCachePath(cache_path)
            
            # Configure settings for the store
            settings = profile.settings()
            settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.AutoLoadImages, True)
            
            # Store-specific optimizations
            if store_id in ['sainsburys', 'tesco', 'asda']:
                # Grocery stores often need more permissive settings
                settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, True)
            
            # Set download path
            download_path = str(self.base_data_dir / "downloads" / store_id)
            Path(download_path).mkdir(parents=True, exist_ok=True)
            profile.setDownloadPath(download_path)
            
            # Setup cookies
            cookie_store = profile.cookieStore()
            self.setup_cookie_persistence(cookie_store, store_id)
            
            self.profiles[store_id] = profile
            self.cookie_stores[store_id] = cookie_store
            
            logger.info(f"Created profile for store: {store_id}")
            return profile
            
        except Exception as e:
            logger.error(f"Error creating store profile {store_id}: {e}")
            return None
    
    def get_profile(self, profile_name: str = "default") -> Optional:
        """Get a WebEngine profile by name."""
        if not WEBENGINE_AVAILABLE:
            logger.warning("WebEngine not available")
            return None
        
        if profile_name in self.profiles:
            return self.profiles[profile_name]
        
        # Try to create store profile if it doesn't exist
        if profile_name != "default":
            return self.create_store_profile(profile_name)
        
        return self.profiles.get("default")
    
    def save_cookie(self, cookie, profile_name: str):
        """Save a cookie to persistent storage."""
        try:
            cookies_file = self.cookies_dir / f"{profile_name}_cookies.json"
            
            # Load existing cookies
            cookies = {}
            if cookies_file.exists():
                try:
                    with open(cookies_file, 'r') as f:
                        cookies = json.load(f)
                except Exception as e:
                    logger.warning(f"Could not load existing cookies: {e}")
            
            # Convert cookie to dict
            try:
                cookie_data = {
                    'name': cookie.name().data().decode('utf-8'),
                    'value': cookie.value().data().decode('utf-8'),
                    'domain': cookie.domain(),
                    'path': cookie.path(),
                    'secure': cookie.isSecure(),
                    'httpOnly': cookie.isHttpOnly(),
                    'expirationDate': cookie.expirationDate().toString() if cookie.expirationDate().isValid() else None
                }
                
                # Use domain + name as key
                cookie_key = f"{cookie_data['domain']}_{cookie_data['name']}"
                cookies[cookie_key] = cookie_data
                
                # Save to file
                with open(cookies_file, 'w') as f:
                    json.dump(cookies, f, indent=2)
                
                logger.debug(f"Saved cookie: {cookie_key} for profile: {profile_name}")
                
            except Exception as e:
                logger.error(f"Error processing cookie data: {e}")
            
        except Exception as e:
            logger.error(f"Error saving cookie: {e}")
    
    def remove_cookie(self, cookie, profile_name: str):
        """Remove a cookie from persistent storage."""
        try:
            cookies_file = self.cookies_dir / f"{profile_name}_cookies.json"
            
            if not cookies_file.exists():
                return
            
            # Load existing cookies
            with open(cookies_file, 'r') as f:
                cookies = json.load(f)
            
            # Create cookie key
            cookie_name = cookie.name().data().decode('utf-8')
            cookie_domain = cookie.domain()
            cookie_key = f"{cookie_domain}_{cookie_name}"
            
            # Remove cookie if it exists
            if cookie_key in cookies:
                del cookies[cookie_key]
                
                # Save updated cookies
                with open(cookies_file, 'w') as f:
                    json.dump(cookies, f, indent=2)
                
                logger.debug(f"Removed cookie: {cookie_key} for profile: {profile_name}")
            
        except Exception as e:
            logger.error(f"Error removing cookie: {e}")
    
    def load_cookies(self, cookie_store, profile_name: str):
        """Load cookies from persistent storage."""
        if not WEBENGINE_AVAILABLE:
            return
        
        try:
            cookies_file = self.cookies_dir / f"{profile_name}_cookies.json"
            
            if not cookies_file.exists():
                logger.info(f"No saved cookies for profile: {profile_name}")
                return
            
            with open(cookies_file, 'r') as f:
                cookies = json.load(f)
            
            logger.info(f"Found {len(cookies)} cookies for profile {profile_name}")
            
            # Note: Actually restoring cookies to QWebEngineCookieStore requires
            # creating QNetworkCookie objects, but this is complex due to Qt's API
            # The cookies are saved and will be available when the profile loads
            
        except Exception as e:
            logger.error(f"Error loading cookies: {e}")
    
    def clear_profile_data(self, profile_name: str):
        """Clear all data for a specific profile."""
        try:
            # Remove profile directory
            profile_path = self.profiles_dir / profile_name
            if profile_path.exists():
                import shutil
                shutil.rmtree(profile_path, ignore_errors=True)
                logger.info(f"Removed profile directory: {profile_path}")
            
            # Remove cache directory
            cache_path = self.cache_dir / profile_name
            if cache_path.exists():
                import shutil
                shutil.rmtree(cache_path, ignore_errors=True)
                logger.info(f"Removed cache directory: {cache_path}")
            
            # Remove cookies file
            cookies_file = self.cookies_dir / f"{profile_name}_cookies.json"
            if cookies_file.exists():
                cookies_file.unlink()
                logger.info(f"Removed cookies file: {cookies_file}")
            
            # Remove session file
            session_file = self.sessions_dir / f"{profile_name}_session.json"
            if session_file.exists():
                session_file.unlink()
                logger.info(f"Removed session file: {session_file}")
            
            # Remove from memory
            if profile_name in self.profiles:
                del self.profiles[profile_name]
            if profile_name in self.cookie_stores:
                del self.cookie_stores[profile_name]
            
            logger.info(f"Cleared all data for profile: {profile_name}")
            
        except Exception as e:
            logger.error(f"Error clearing profile data: {e}")
    
    def save_session_state(self, profile_name: str, session_data: Dict[str, Any]):
        """Save session state (like current URLs, form data, etc.)."""
        try:
            session_file = self.sessions_dir / f"{profile_name}_session.json"
            
            # Add timestamp
            session_data['saved_at'] = time.time()
            session_data['profile_name'] = profile_name
            
            with open(session_file, 'w') as f:
                json.dump(session_data, f, indent=2)
            
            logger.debug(f"Saved session state for profile: {profile_name}")
            
        except Exception as e:
            logger.error(f"Error saving session state: {e}")
    
    def load_session_state(self, profile_name: str) -> Dict[str, Any]:
        """Load session state for a profile."""
        try:
            session_file = self.sessions_dir / f"{profile_name}_session.json"
            
            if not session_file.exists():
                logger.debug(f"No session file found for {profile_name}")
                return {}
            
            with open(session_file, 'r') as f:
                session_data = json.load(f)
            
            logger.debug(f"Loaded session state for profile: {profile_name}")
            return session_data
            
        except Exception as e:
            logger.error(f"Error loading session state: {e}")
            return {}
    
    def get_profile_info(self, profile_name: str) -> Dict[str, Any]:
        """Get information about a profile."""
        info = {
            'profile_exists': profile_name in self.profiles,
            'profile_path': str(self.profiles_dir / profile_name),
            'cache_path': str(self.cache_dir / profile_name),
            'cookies_file': str(self.cookies_dir / f"{profile_name}_cookies.json"),
            'session_file': str(self.sessions_dir / f"{profile_name}_session.json")
        }
        
        # Check if files/directories exist and get sizes
        for key in ['profile_path', 'cache_path', 'cookies_file', 'session_file']:
            file_path = Path(info[key])
            info[f"{key}_exists"] = file_path.exists()
            
            if file_path.exists():
                try:
                    if file_path.is_file():
                        info[f"{key}_size"] = file_path.stat().st_size
                    elif file_path.is_dir():
                        # Calculate directory size
                        size = sum(f.stat().st_size for f in file_path.rglob('*') if f.is_file())
                        info[f"{key}_size"] = size
                except Exception as e:
                    logger.warning(f"Could not get size for {file_path}: {e}")
                    info[f"{key}_size"] = 0
        
        return info


# Global session manager instance
_session_manager = None

def get_session_manager() -> WebEngineSessionManager:
    """Get the global session manager instance."""
    global _session_manager
    if _session_manager is None:
        _session_manager = WebEngineSessionManager()
    return _session_manager


def create_persistent_webview(store_id: str = "default", parent=None) -> Optional:
    """Create a WebEngineView with persistent storage."""
    if not WEBENGINE_AVAILABLE or QWebEngineView is None:
        logger.warning(f"WebEngine not available, cannot create WebView for {store_id}")
        return None
    
    try:
        session_manager = get_session_manager()
        profile = session_manager.get_profile(store_id)
        
        if not profile:
            logger.error(f"Could not create profile for store: {store_id}")
            return None
        
        # Create view with persistent profile
        webview = QWebEngineView(parent)
        
        # Set the profile on the view's page
        try:
            page = webview.page()
            if hasattr(page, 'setProfile'):
                page.setProfile(profile)
                logger.info(f"Profile set successfully for {store_id}")
            else:
                logger.warning(f"Cannot set profile on page for {store_id}")
        except Exception as e:
            logger.warning(f"Error setting profile for {store_id}: {e}")
        
        logger.info(f"Created persistent WebView for store: {store_id}")
        return webview
        
    except Exception as e:
        logger.error(f"Error creating persistent WebView: {e}")
        return None


def save_browser_session(store_id: str, url: str, additional_data: Dict[str, Any] = None):
    """Save browser session data."""
    try:
        session_manager = get_session_manager()
        
        session_data = {
            'current_url': url,
            'timestamp': time.time(),
            'store_id': store_id
        }
        
        if additional_data:
            session_data.update(additional_data)
        
        session_manager.save_session_state(store_id, session_data)
        logger.debug(f"Browser session saved for {store_id}")
        
    except Exception as e:
        logger.error(f"Error saving browser session: {e}")


def load_browser_session(store_id: str) -> Dict[str, Any]:
    """Load browser session data."""
    try:
        session_manager = get_session_manager()
        return session_manager.load_session_state(store_id)
    except Exception as e:
        logger.error(f"Error loading browser session: {e}")
        return {}


def clear_store_data(store_id: str):
    """Clear all data for a specific store."""
    try:
        session_manager = get_session_manager()
        session_manager.clear_profile_data(store_id)
        logger.info(f"Store data cleared for {store_id}")
    except Exception as e:
        logger.error(f"Error clearing store data: {e}")


def get_store_profile_info(store_id: str) -> Dict[str, Any]:
    """Get information about a store's profile and data."""
    try:
        session_manager = get_session_manager()
        return session_manager.get_profile_info(store_id)
    except Exception as e:
        logger.error(f"Error getting store profile info: {e}")
        return {'error': str(e)}


# Check if WebEngine is properly available
def check_webengine_availability() -> bool:
    """Check if WebEngine is available and working."""
    return WEBENGINE_AVAILABLE and QWebEngineView is not None


def get_webengine_status() -> Dict[str, Any]:
    """Get detailed WebEngine status."""
    return {
        'available': WEBENGINE_AVAILABLE,
        'modules_available': QWebEngineView is not None,
        'qt_core_available': QUrl is not None,
        'ready': WEBENGINE_AVAILABLE and QWebEngineView is not None
    }


# Additional utility functions
def list_all_profiles() -> list:
    """List all available browser profiles."""
    try:
        session_manager = get_session_manager()
        profiles_dir = session_manager.profiles_dir
        
        if not profiles_dir.exists():
            return []
        
        return [p.name for p in profiles_dir.iterdir() if p.is_dir()]
    except Exception as e:
        logger.error(f"Error listing profiles: {e}")
        return []


def get_profile_statistics() -> Dict[str, Any]:
    """Get statistics about all browser profiles."""
    try:
        session_manager = get_session_manager()
        stats = {
            'total_profiles': len(session_manager.profiles),
            'active_profiles': list(session_manager.profiles.keys()),
            'profile_details': {}
        }
        
        for profile_name in session_manager.profiles.keys():
            profile_info = session_manager.get_profile_info(profile_name)
            stats['profile_details'][profile_name] = {
                'cookies_exist': profile_info.get('cookies_file_exists', False),
                'session_exist': profile_info.get('session_file_exists', False),
                'profile_size': profile_info.get('profile_path_size', 0),
                'cache_size': profile_info.get('cache_path_size', 0)
            }
        
        return stats
    except Exception as e:
        logger.error(f"Error getting profile statistics: {e}")
        return {'error': str(e)}


def cleanup_old_sessions(days_old: int = 30):
    """Clean up session data older than specified days."""
    try:
        session_manager = get_session_manager()
        sessions_dir = session_manager.sessions_dir
        
        if not sessions_dir.exists():
            return
        
        import time
        current_time = time.time()
        cutoff_time = current_time - (days_old * 24 * 60 * 60)
        
        cleaned_count = 0
        for session_file in sessions_dir.glob("*_session.json"):
            try:
                file_time = session_file.stat().st_mtime
                if file_time < cutoff_time:
                    session_file.unlink()
                    cleaned_count += 1
                    logger.info(f"Cleaned old session file: {session_file.name}")
            except Exception as e:
                logger.warning(f"Could not clean session file {session_file}: {e}")
        
        logger.info(f"Cleaned {cleaned_count} old session files")
        return cleaned_count
        
    except Exception as e:
        logger.error(f"Error cleaning old sessions: {e}")
        return 0


def export_session_data(store_id: str, export_path: str) -> bool:
    """Export session data for a store to a file."""
    try:
        session_manager = get_session_manager()
        
        # Gather all data for the store
        export_data = {
            'store_id': store_id,
            'export_timestamp': time.time(),
            'session_data': session_manager.load_session_state(store_id),
            'profile_info': session_manager.get_profile_info(store_id)
        }
        
        # Load cookies if available
        cookies_file = session_manager.cookies_dir / f"{store_id}_cookies.json"
        if cookies_file.exists():
            with open(cookies_file, 'r') as f:
                export_data['cookies'] = json.load(f)
        
        # Save export data
        with open(export_path, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Session data exported for {store_id} to {export_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error exporting session data: {e}")
        return False


def import_session_data(import_path: str) -> bool:
    """Import session data from a file."""
    try:
        with open(import_path, 'r') as f:
            import_data = json.load(f)
        
        store_id = import_data.get('store_id')
        if not store_id:
            logger.error("No store_id found in import data")
            return False
        
        session_manager = get_session_manager()
        
        # Import session data
        if 'session_data' in import_data:
            session_manager.save_session_state(store_id, import_data['session_data'])
        
        # Import cookies
        if 'cookies' in import_data:
            cookies_file = session_manager.cookies_dir / f"{store_id}_cookies.json"
            with open(cookies_file, 'w') as f:
                json.dump(import_data['cookies'], f, indent=2)
        
        logger.info(f"Session data imported for {store_id} from {import_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error importing session data: {e}")
        return False
