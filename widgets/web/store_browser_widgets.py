"""
Specialized browser widgets for different online stores.
Each widget is pre-configured for optimal compatibility with specific retailers.
"""

from .frame_aware_browser_widget import FrameAwareBrowserWidget


class SainsburysBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Sainsbury's online groceries."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.sainsburys.co.uk/gol-ui/groceries",
            site_name="Sainsbury's Groceries",
            site_color="#ff6600",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )
        
        # Override site-specific alternatives
        self.COMPATIBLE_SITES['Sainsburys'] = {
            'url': 'https://www.sainsburys.co.uk/gol-ui/groceries',
            'embeddable': False,
            'alternatives': [
                'https://www.sainsburys.co.uk',
                'https://help.sainsburys.co.uk',
                'https://www.sainsburys.co.uk/shop'
            ]
        }


class TescoBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Tesco online groceries."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.tesco.com/groceries",
            site_name="Tesco Groceries",
            site_color="#00539f",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )
        
        # Override site-specific alternatives
        self.COMPATIBLE_SITES['Tesco'] = {
            'url': 'https://www.tesco.com/groceries',
            'embeddable': False,
            'alternatives': [
                'https://www.tesco.com',
                'https://www.tesco.com/zones',
                'https://secure.tesco.com'
            ]
        }


class AsdaBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for ASDA online groceries."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://groceries.asda.com",
            site_name="ASDA Groceries", 
            site_color="#159f3a",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )
        
        # Override site-specific alternatives
        self.COMPATIBLE_SITES['ASDA'] = {
            'url': 'https://groceries.asda.com',
            'embeddable': False,
            'alternatives': [
                'https://www.asda.com',
                'https://www.asda.com/groceries'
            ]
        }


class AmazonBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Amazon UK."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.amazon.co.uk",
            site_name="Amazon UK",
            site_color="#ff9900",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )
        
        # Override site-specific alternatives
        self.COMPATIBLE_SITES['Amazon'] = {
            'url': 'https://www.amazon.co.uk',
            'embeddable': False,
            'alternatives': [
                'https://www.amazon.co.uk/gp/browse.html?node=340834031',  # Grocery
                'https://smile.amazon.co.uk'
            ]
        }


class IcelandBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Iceland online groceries."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.iceland.co.uk",
            site_name="Iceland",
            site_color="#e31e24",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )


class MorrisonsBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Morrisons online groceries."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://groceries.morrisons.com",
            site_name="Morrisons",
            site_color="#494a47",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )


class WaitroseBrowserWidget(FrameAwareBrowserWidget):
    """Specialized widget for Waitrose online groceries."""
    
    def __init__(self, parent=None):
        super().__init__(
            initial_url="https://www.waitrose.com",
            site_name="Waitrose",
            site_color="#7bb449",
            show_controls=True,
            show_alternatives=True,
            parent=parent
        )


# Store configuration for easy access
STORE_CONFIGS = {
    'sainsburys': {
        'name': 'Sainsbury\'s',
        'widget_class': SainsburysBrowserWidget,
        'color': '#ff6600',
        'category': 'supermarket'
    },
    'tesco': {
        'name': 'Tesco',
        'widget_class': TescoBrowserWidget,
        'color': '#00539f',
        'category': 'supermarket'
    },
    'asda': {
        'name': 'ASDA',
        'widget_class': AsdaBrowserWidget,
        'color': '#159f3a',
        'category': 'supermarket'
    },
    'amazon': {
        'name': 'Amazon UK',
        'widget_class': AmazonBrowserWidget,
        'color': '#ff9900',
        'category': 'marketplace'
    },
    'iceland': {
        'name': 'Iceland',
        'widget_class': IcelandBrowserWidget,
        'color': '#e31e24',
        'category': 'supermarket'
    },
    'morrisons': {
        'name': 'Morrisons',
        'widget_class': MorrisonsBrowserWidget,
        'color': '#494a47',
        'category': 'supermarket'
    },
    'waitrose': {
        'name': 'Waitrose',
        'widget_class': WaitroseBrowserWidget,
        'color': '#7bb449',
        'category': 'supermarket'
    }
}


def get_store_widget(store_id: str, parent=None):
    """
    Factory function to create store browser widgets.
    
    Args:
        store_id: Store identifier (e.g., 'sainsburys', 'tesco')
        parent: Parent widget
        
    Returns:
        Store-specific browser widget instance
    """
    if store_id in STORE_CONFIGS:
        widget_class = STORE_CONFIGS[store_id]['widget_class']
        return widget_class(parent)
    else:
        # Fallback to Sainsbury's
        return SainsburysBrowserWidget(parent)


def get_available_stores():
    """Get list of available store configurations."""
    return list(STORE_CONFIGS.keys())


def get_store_info(store_id: str):
    """Get information about a specific store."""
    return STORE_CONFIGS.get(store_id, {})
