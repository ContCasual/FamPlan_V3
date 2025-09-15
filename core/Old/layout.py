"""Layout persistence and management."""

import json
from pathlib import Path
from ..constants import LAYOUT_FILE


class LayoutManager:
    """Handles saving and loading widget layouts."""
    
    @staticmethod
    def save_layout(cards):
        """Save the current layout of cards to file."""
        try:
            layout_data = []
            for card in cards:
                layout_data.append({
                    'card_type': type(card).__name__,
                    'x': card.x(),
                    'y': card.y(),
                    'width': card.width(),
                    'height': card.height()
                })
            
            with open(LAYOUT_FILE, 'w') as f:
                json.dump(layout_data, f, indent=2)
                
        except Exception as e:
            print(f"Error saving layout: {e}")
    
    @staticmethod
    def load_layout(cards):
        """Load and apply saved layout to cards."""
        try:
            if not Path(LAYOUT_FILE).exists():
                return False
            
            with open(LAYOUT_FILE, 'r') as f:
                layout_data = json.load(f)
            
            # Apply layout data to cards
            for i, card_data in enumerate(layout_data):
                if i < len(cards):
                    card = cards[i]
                    card.move(card_data['x'], card_data['y'])
                    card.resize(card_data['width'], card_data['height'])
            
            return True
            
        except Exception as e:
            print(f"Error loading layout: {e}")
            return False
    
    @staticmethod
    def calculate_default_positions(window_width, window_height, cards):
        """Calculate default positions for cards in a flexible layout."""
        from ..constants import CARD_MARGIN, CARD_SPACING
        
        margin = CARD_MARGIN
        card_spacing = CARD_SPACING
        available_width = window_width - 2 * margin
        available_height = window_height - 200  # Leave space for control panel and margins
        
        num_cards = len(cards)
        
        if num_cards <= 4:
            # 2x2 grid for 4 or fewer cards
            card_width = (available_width - card_spacing) // 2
            card_height = (available_height - card_spacing) // 2
            start_y = 150
            
            positions = [
                (margin, start_y),  # Top-left
                (margin + card_width + card_spacing, start_y),  # Top-right
                (margin, start_y + card_height + card_spacing),  # Bottom-left
                (margin + card_width + card_spacing, start_y + card_height + card_spacing)  # Bottom-right
            ]
            
        else:
            # Flexible layout for 5+ cards: 3 on top, rest below
            cards_per_row_top = 3
            cards_per_row_bottom = num_cards - cards_per_row_top
            
            card_width = (available_width - (cards_per_row_top - 1) * card_spacing) // cards_per_row_top
            card_height = (available_height - card_spacing) // 2
            start_y = 120
            
            positions = []
            
            # Top row (3 cards)
            for i in range(cards_per_row_top):
                x = margin + i * (card_width + card_spacing)
                positions.append((x, start_y))
            
            # Bottom row (remaining cards)
            bottom_card_width = (available_width - (cards_per_row_bottom - 1) * card_spacing) // cards_per_row_bottom
            bottom_start_x = margin + (available_width - (cards_per_row_bottom * bottom_card_width + (cards_per_row_bottom - 1) * card_spacing)) // 2
            
            for i in range(cards_per_row_bottom):
                x = bottom_start_x + i * (bottom_card_width + card_spacing)
                positions.append((x, start_y + card_height + card_spacing))
            
            # Use smaller card width for bottom row
            card_width = min(card_width, bottom_card_width)
        
        return positions, (card_width, card_height)
    
    @staticmethod
    def apply_default_layout(cards, window_width, window_height):
        """Apply default 2x2 grid layout to cards."""
        positions, (card_width, card_height) = LayoutManager.calculate_default_positions(
            window_width, window_height, cards
        )
        
        for card, (x, y) in zip(cards, positions):
            card.move(x, y)
            card.resize(card_width, card_height)
