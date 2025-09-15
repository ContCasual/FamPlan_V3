"""Dashboard page with unified layout, proper theming, and Today's Events widget."""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSizePolicy,
    QGraphicsDropShadowEffect,
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt

from famplan.widgets.unified_lists import UnifiedListWidget, get_global_data_manager
from famplan.widgets.unified_media import UnifiedMediaWidget
# Import the TodaysEventsWidget we created
from famplan.widgets.todays_events import TodaysEventsWidget


class DashboardPage(QWidget):
    """Dashboard page with unified layout, consistent theming, and Today's Events widget."""

    def __init__(self):
        super().__init__()
        self.todays_events_widget = None
        self.shopping_widget = None
        self.todo_widget = None
        self.media_widget = None
        self.content_widget = None
        self.is_horizontal_layout = True
        self.current_theme_data = None

        # Create widgets first
        self.create_widgets()
        self.setup_ui()
        self.connect_signals()
        
        # Apply default dark theme
        self.apply_default_theme()

    def setup_ui(self):
        """Setup dashboard UI with original layout structure."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # Content layout - preserve original structure
        self.setup_content_layout()

        # Media widget at bottom
        main_layout.addWidget(self.media_widget)

        # Set stretch factors like original
        main_layout.setStretchFactor(self.content_widget, 1)
        main_layout.setStretchFactor(self.media_widget, 0)

    def create_widgets(self):
        """Create dashboard widgets."""
        self.todays_events_widget = TodaysEventsWidget()
        self.shopping_widget = UnifiedListWidget(
            "Shopping", "🛒", data_manager=get_global_data_manager()
        )
        self.todo_widget = UnifiedListWidget(
            "To-Do", "✅", data_manager=get_global_data_manager()
        )
        self.media_widget = UnifiedMediaWidget()

        # Set size policies
        expand_policy = QSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.todays_events_widget.setSizePolicy(expand_policy)
        self.shopping_widget.setSizePolicy(expand_policy)
        self.todo_widget.setSizePolicy(expand_policy)

        media_policy = QSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.media_widget.setSizePolicy(media_policy)

        # Add shadows - keep shadow for today's events widget on dashboard
        self.add_shadow(self.todays_events_widget, radius=15)
        self.add_shadow(self.shopping_widget, radius=15)
        self.add_shadow(self.todo_widget, radius=15)
        self.add_shadow(self.media_widget, blur_radius=35, y_offset=6, radius=18)

    def connect_signals(self):
        """Connect signals for instant updates between widgets."""
        # Connect today's events widget signals
        if self.todays_events_widget:
            self.todays_events_widget.events_changed.connect(self.on_events_updated)
    
    def on_events_updated(self):
        """Handle when events are updated."""
        # The today's events widget will automatically update itself via the global event manager
        # This method can be used for additional dashboard-specific updates if needed
        pass

    def add_shadow(
        self,
        widget,
        blur_radius=30,
        x_offset=0,
        y_offset=5,
        color=QColor(0, 0, 0, 200),
        radius=12,
    ):
        """Apply shadow to widget using the styling utility."""
        try:
            from famplan.styling import apply_shadow
            apply_shadow(widget, blur_radius, x_offset, y_offset, color, radius)
        except ImportError:
            # Fallback to inline implementation if styling module not found
            widget.setStyleSheet(f"border-radius: {radius}px;")
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(blur_radius)
            shadow.setXOffset(x_offset)
            shadow.setYOffset(y_offset)
            shadow.setColor(color)
            widget.setGraphicsEffect(shadow)

    def setup_content_layout(self):
        """Setup content layout exactly like original app."""
        # If content_widget exists, remove it properly
        if hasattr(self, "content_widget") and self.content_widget is not None:
            # Remove from layout first
            if self.layout().indexOf(self.content_widget) != -1:
                self.layout().removeWidget(self.content_widget)
            # Delete the widget
            self.content_widget.deleteLater()

        # Create new content widget
        self.content_widget = QWidget()
        expand_policy = QSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.content_widget.setSizePolicy(expand_policy)

        if self.is_horizontal_layout:
            layout = QHBoxLayout(self.content_widget)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(15)
            layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            
            # Add Today's Events widget
            layout.addWidget(self.todays_events_widget, 3)

            # Create lists container
            lists_container = QWidget()
            lists_container.setSizePolicy(expand_policy)
            lists_layout = QVBoxLayout(lists_container)
            lists_layout.setContentsMargins(0, 0, 0, 0)
            lists_layout.setSpacing(15)
            lists_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            
            lists_layout.addWidget(self.shopping_widget, 1)
            lists_layout.addWidget(self.todo_widget, 1)
            layout.addWidget(lists_container, 2)
        else:
            layout = QVBoxLayout(self.content_widget)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(15)
            layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            
            layout.addWidget(self.todays_events_widget, 3)

            # Create lists container  
            lists_container = QWidget()
            lists_container.setSizePolicy(expand_policy)
            lists_layout = QHBoxLayout(lists_container)
            lists_layout.setContentsMargins(0, 0, 0, 0)
            lists_layout.setSpacing(15)
            lists_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            
            lists_layout.addWidget(self.shopping_widget, 1)
            lists_layout.addWidget(self.todo_widget, 1)
            layout.addWidget(lists_container, 2)

        # Add content widget to main layout
        self.layout().addWidget(self.content_widget)
        
        # Reconnect signals after recreating widgets
        self.connect_signals()
        
        # Apply theme to new layout if we have theme data
        if self.current_theme_data:
            self.apply_theme(self.current_theme_data)

    def toggle_orientation(self):
        """Toggle layout orientation."""
        self.is_horizontal_layout = not self.is_horizontal_layout
        self.setup_content_layout()

    def get_dark_theme_data(self):
        """Return dark theme data that matches the app's styling."""
        return {
            'bg_color': '#1a1a1a',         # Main background
            'card_bg': '#2d2d2d',          # Card/widget backgrounds
            'border_color': '#404040',      # Border color
            'text_color': '#ffffff',        # Primary text
            'text_secondary': '#b0b0b0',    # Secondary text
            'button_bg': '#3d3d3d',         # Button background
            'accent_color': '#4A9EFF',      # Blue accent color
            'button_hover': '#4d4d4d',      # Button hover color
            'hover_color': '#3A3A3A'        # General hover color
        }

    def apply_default_theme(self):
        """Apply default dark theme."""
        self.apply_theme(self.get_dark_theme_data())

    def apply_theme(self, theme_data=None):
        """Apply theme to dashboard page."""
        if theme_data is None:
            theme_data = self.get_dark_theme_data()
        
        # Merge with default theme to ensure all required keys exist
        default_theme = self.get_dark_theme_data()
        complete_theme = {**default_theme, **theme_data}
        
        # Store complete theme data for later use
        self.current_theme_data = complete_theme
        
        # Apply main dashboard styling including specific widget styling
        self.setStyleSheet(
            f"""
            DashboardPage {{
                background-color: {complete_theme['bg_color']};
            }}
            DashboardPage > QWidget {{
                background-color: {complete_theme['bg_color']};
            }}
            TodaysEventsWidget, UnifiedListWidget, AdvancedUnifiedListWidget {{
                background-color: {complete_theme['card_bg']};
                border: 2px solid {complete_theme['border_color']};
                border-radius: 15px;
            }}
            TodaysEventsWidget QLabel, UnifiedListWidget QLabel, AdvancedUnifiedListWidget QLabel {{
                color: {complete_theme['text_color']};
                background: transparent;
                border: none;
            }}
            TodaysEventsWidget QPushButton, UnifiedListWidget QPushButton, AdvancedUnifiedListWidget QPushButton {{
                background-color: {complete_theme['button_bg']};
                border: 2px solid {complete_theme['border_color']};
                border-radius: 8px;
                color: {complete_theme['text_color']};
                font-weight: 600;
                padding: 8px 16px;
            }}
            TodaysEventsWidget QPushButton:hover, UnifiedListWidget QPushButton:hover, AdvancedUnifiedListWidget QPushButton:hover {{
                background-color: {complete_theme['button_hover']};
                border-color: {complete_theme['accent_color']};
            }}
            """
        )

        # Apply theme to all widgets
        widgets_to_theme = [
            self.todays_events_widget,
            self.shopping_widget,
            self.todo_widget,
            self.media_widget,
        ]
        
        for widget in widgets_to_theme:
            if widget and hasattr(widget, "apply_theme"):
                try:
                    widget.apply_theme(complete_theme)
                except (RuntimeError, AttributeError) as e:
                    print(f"Could not apply theme to {widget}: {e}")
                    
    def resizeEvent(self, event):
        """Handle resize events."""
        super().resizeEvent(event)
        # Reapply theme after resize to ensure proper styling
        if self.current_theme_data:
            try:
                self.apply_theme(self.current_theme_data)
            except Exception as e:
                print(f"Error applying theme during resize: {e}")
                # Fallback to default theme
                self.apply_theme(self.get_dark_theme_data())
