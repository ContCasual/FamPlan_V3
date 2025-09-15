"""Collision detection and automatic repositioning for cards."""

from PyQt6.QtCore import QRect, QPoint
from typing import List, Tuple, Optional


class CollisionManager:
    """Manages collision detection and automatic repositioning of cards."""
    
    def __init__(self, container_rect, grid_size=40):
        self.container_rect = container_rect
        self.grid_size = grid_size
        self.margin = 20
    
    def get_card_rect(self, card):
        """Get the rectangle for a card."""
        return QRect(card.x(), card.y(), card.width(), card.height())
    
    def rects_overlap(self, rect1, rect2):
        """Check if two rectangles overlap."""
        return rect1.intersects(rect2)
    
    def find_collisions(self, moving_card, all_cards):
        """Find all cards that collide with the moving card."""
        moving_rect = self.get_card_rect(moving_card)
        collisions = []
        
        for card in all_cards:
            if card != moving_card:
                card_rect = self.get_card_rect(card)
                if self.rects_overlap(moving_rect, card_rect):
                    collisions.append(card)
        
        return collisions
    
    def find_best_position(self, card, occupied_rects, preferred_position=None):
        """Find the best available position for a card avoiding occupied areas."""
        card_width, card_height = card.width(), card.height()
        
        # Start from preferred position or current position
        start_pos = preferred_position or QPoint(card.x(), card.y())
        
        # Define search patterns - spiral outward from start position
        search_positions = self.generate_search_positions(start_pos, card_width, card_height)
        
        for pos in search_positions:
            test_rect = QRect(pos.x(), pos.y(), card_width, card_height)
            
            # Check if position is within container bounds
            if not self.is_position_valid(test_rect):
                continue
            
            # Check if position collides with any occupied rect
            collision_found = False
            for occupied_rect in occupied_rects:
                if self.rects_overlap(test_rect, occupied_rect):
                    collision_found = True
                    break
            
            if not collision_found:
                return pos
        
        # Fallback: find any available position
        return self.find_any_available_position(card_width, card_height, occupied_rects)
    
    def generate_search_positions(self, start_pos, width, height):
        """Generate positions in a spiral pattern from the start position."""
        positions = [start_pos]
        
        # Grid-based spiral search
        grid_start_x = (start_pos.x() // self.grid_size) * self.grid_size
        grid_start_y = (start_pos.y() // self.grid_size) * self.grid_size
        
        max_distance = 10  # Maximum search radius in grid units
        
        for distance in range(1, max_distance + 1):
            # Create a square spiral at this distance
            for dx in range(-distance, distance + 1):
                for dy in range(-distance, distance + 1):
                    # Only consider positions on the perimeter of the square
                    if abs(dx) == distance or abs(dy) == distance:
                        x = grid_start_x + dx * self.grid_size
                        y = grid_start_y + dy * self.grid_size
                        positions.append(QPoint(x, y))
        
        return positions
    
    def find_any_available_position(self, width, height, occupied_rects):
        """Find any available position by scanning the entire container."""
        for y in range(self.margin, self.container_rect.height() - height - self.margin, self.grid_size):
            for x in range(self.margin, self.container_rect.width() - width - self.margin, self.grid_size):
                test_rect = QRect(x, y, width, height)
                
                collision_found = False
                for occupied_rect in occupied_rects:
                    if self.rects_overlap(test_rect, occupied_rect):
                        collision_found = True
                        break
                
                if not collision_found:
                    return QPoint(x, y)
        
        # Last resort: return a position even if it might overlap
        return QPoint(self.margin, self.margin)
    
    def is_position_valid(self, rect):
        """Check if a position is within container bounds with margin."""
        return (rect.x() >= self.margin and 
                rect.y() >= self.margin and
                rect.right() <= self.container_rect.width() - self.margin and
                rect.bottom() <= self.container_rect.height() - self.margin)
    
    def resolve_all_collisions(self, moving_card, all_cards):
        """Resolve collisions by moving other cards out of the way."""
        moved_cards = []
        cards_to_process = [moving_card]
        processed_cards = set()
        
        while cards_to_process:
            current_card = cards_to_process.pop(0)
            if current_card in processed_cards:
                continue
            
            processed_cards.add(current_card)
            collisions = self.find_collisions(current_card, all_cards)
            
            if collisions:
                # Get rects of all cards except the ones we're about to move
                occupied_rects = []
                for card in all_cards:
                    if card not in collisions and card != current_card:
                        occupied_rects.append(self.get_card_rect(card))
                
                # Move colliding cards to new positions
                for colliding_card in collisions:
                    if colliding_card not in processed_cards:
                        new_position = self.find_best_position(
                            colliding_card, 
                            occupied_rects,
                            self.get_push_direction_position(current_card, colliding_card)
                        )
                        
                        if new_position:
                            colliding_card.move(new_position)
                            moved_cards.append(colliding_card)
                            occupied_rects.append(QRect(
                                new_position.x(), new_position.y(),
                                colliding_card.width(), colliding_card.height()
                            ))
                            
                            # Check if this move created new collisions
                            cards_to_process.append(colliding_card)
        
        return moved_cards
    
    def get_push_direction_position(self, pusher_card, pushed_card):
        """Calculate where to push the card based on the direction of the collision."""
        pusher_center = QPoint(
            pusher_card.x() + pusher_card.width() // 2,
            pusher_card.y() + pusher_card.height() // 2
        )
        pushed_center = QPoint(
            pushed_card.x() + pushed_card.width() // 2,
            pushed_card.y() + pushed_card.height() // 2
        )
        
        # Calculate push direction
        dx = pushed_center.x() - pusher_center.x()
        dy = pushed_center.y() - pusher_center.y()
        
        # Normalize and scale the push distance
        push_distance = max(pusher_card.width(), pusher_card.height()) + 20
        
        if abs(dx) > abs(dy):
            # Horizontal push
            push_x = push_distance if dx > 0 else -push_distance
            new_x = pushed_card.x() + push_x
            new_y = pushed_card.y()
        else:
            # Vertical push
            push_y = push_distance if dy > 0 else -push_distance
            new_x = pushed_card.x()
            new_y = pushed_card.y() + push_y
        
        # Snap to grid
        new_x = (new_x // self.grid_size) * self.grid_size
        new_y = (new_y // self.grid_size) * self.grid_size
        
        return QPoint(new_x, new_y)
    
    def update_container_size(self, new_rect):
        """Update the container rectangle when window is resized."""
        self.container_rect = new_rect
