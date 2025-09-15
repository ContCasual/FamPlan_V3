"""Common styling utilities for the Family Planner application."""

from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor


def apply_shadow(
    widget,
    blur_radius=30,
    x_offset=0,
    y_offset=5,
    color=QColor(0, 0, 0, 200),
    border_radius=12,
):
    """Apply shadow effect to a widget.
    
    Args:
        widget: The widget to apply shadow to
        blur_radius: Blur radius for the shadow
        x_offset: Horizontal offset of the shadow
        y_offset: Vertical offset of the shadow
        color: Color of the shadow
        border_radius: Border radius for the widget
    """
    if border_radius > 0:
        widget.setStyleSheet(f"border-radius: {border_radius}px;")
    
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(blur_radius)
    shadow.setXOffset(x_offset)
    shadow.setYOffset(y_offset)
    shadow.setColor(color)
    widget.setGraphicsEffect(shadow)


def get_category_color(category):
    """Get color for event category.
    
    Args:
        category: The event category name
        
    Returns:
        str: Hex color code for the category
    """
    color_map = {
        "General": "#74b9ff",
        "Appointment": "#fd79a8", 
        "Birthday": "#a29bfe",
        "Work": "#fdcb6e",
        "Health": "#00cec9",
        "Family": "#55a3ff"
    }
    return color_map.get(category, "#74b9ff")


def apply_sidebar_button_styling(button, theme_data):
    """Apply consistent styling to a sidebar button.
    
    Args:
        button: QPushButton to style
        theme_data: Dictionary containing theme colors
    """
    if not button or not hasattr(button, "setStyleSheet"):
        return
    
    # Get colors from theme
    text_secondary = theme_data.get('text_secondary', '#A0A0A0')
    text_color = theme_data.get('text_color', '#E0E0E0')
    hover_color = theme_data.get('hover_color', '#3A3A3A')
    bg_color = theme_data.get('bg_color', '#1C1C1C')
    
    # Full width styling without blue accent
    button.setStyleSheet(
        f"""
        QPushButton {{
            background-color: transparent !important;
            border: none !important;
            border-radius: 6px !important;
            color: {text_secondary} !important;
            font-size: 24px !important;
            padding: 0px !important;
            margin: 2px 6px !important;
            text-align: center !important;
            min-width: 68px !important;
            max-width: 68px !important;
        }}
        QPushButton:hover {{
            background-color: {hover_color} !important;
            color: {text_color} !important;
            border-radius: 6px !important;
        }}
        QPushButton:checked {{
            background-color: {bg_color} !important;
            color: {text_color} !important;
            font-weight: bold !important;
            border-radius: 0px !important;
            margin: 2px 0px !important;
            min-width: 80px !important;
            max-width: 80px !important;
        }}
        QPushButton:pressed {{
            background-color: {hover_color} !important;
            border-radius: 6px !important;
        }}
    """
    )
    
    # Force update the widget
    button.update()
