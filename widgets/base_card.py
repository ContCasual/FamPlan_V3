"""Base draggable and resizable card widget."""

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSizeGrip
)
from PyQt6.QtGui import QFont, QCursor
from PyQt6.QtCore import Qt, QPoint, QSize, pyqtSignal
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor

from ..core.themes import ThemeManager
from ..constants import MIN_CARD_SIZE, DEFAULT_CARD_SIZE


class DraggableResizableCard(QFrame):
    """Enhanced card with dragging, resizing, and theming capabilities."""
    
    position_changed = pyqtSignal()
    
    def __init__(self, title, icon="", parent=None):
        super().__init__(parent)
        self.title = title
        self.icon = icon
        self.dragging = False
        self.resizing = False
        self.drag_start_position = QPoint()
        self.resize_start_position = QPoint()
        self.resize_start_size = QSize()
        self.edit_mode = False
        self.grid_size = 40
        self.snap_enabled = True
        self.current_style = {}
        
        self.setMinimumSize(*MIN_CARD_SIZE)
        self.resize(*DEFAULT_CARD_SIZE)
        
        self.setup_ui()
        self.setup_style()
        
    def setup_ui(self):
        """Initialize the card UI components."""
        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 16, 20, 20)
        self.main_layout.setSpacing(12)
        
        # Header with enhanced styling
        self._setup_header()
        
        # Content area
        self.content_area = QFrame()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.addWidget(self.content_area)
        
        # Enhanced resize grip
        self._setup_resize_grip()
        
    def _setup_header(self):
        """Setup the card header with title and status indicators."""
        header_layout = QHBoxLayout()
        
        if self.icon:
            icon_label = QLabel(self.icon)
            icon_label.setFont(QFont("Segoe UI Emoji", 24))
            icon_label.setFixedSize(36, 36)
            header_layout.addWidget(icon_label)
        
        self.title_label = QLabel(self.title)
        self.title_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: white; margin-left: 8px;")
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        
        # Enhanced status indicators
        self.status_dot = QLabel("●")
        self.status_dot.setFont(QFont("Arial", 14))
        self.status_dot.setStyleSheet("color: #00D4AA;")
        header_layout.addWidget(self.status_dot)
        
        # Edit mode indicator with animation effect
        self.edit_indicator = QLabel("✎")
        self.edit_indicator.setFont(QFont("Arial", 18))
        self.edit_indicator.setStyleSheet("""
            color: #FFA500; 
            margin-left: 8px;
            background: rgba(255, 165, 0, 0.2);
            border-radius: 12px;
            padding: 4px 8px;
        """)
        self.edit_indicator.hide()
        header_layout.addWidget(self.edit_indicator)
        
        self.main_layout.addLayout(header_layout)
    
    def _setup_resize_grip(self):
        """Setup the resize grip for the card."""
        self.resize_grip = QSizeGrip(self)
        self.resize_grip.setStyleSheet("""
            QSizeGrip {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(255, 165, 0, 0.6),
                    stop:1 rgba(255, 140, 0, 0.8)
                );
                border-radius: 8px;
                border: 2px solid rgba(255, 165, 0, 0.4);
            }
            QSizeGrip:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(255, 165, 0, 0.8),
                    stop:1 rgba(255, 140, 0, 1.0)
                );
            }
        """)
        self.resize_grip.hide()
    
    def setup_style(self):
        """Apply default theme styling."""
        self.apply_theme("Dark Glass", 220, QColor(0, 212, 170), 14)
    
    def apply_theme(self, theme, transparency, accent_color, font_size):
        """Apply theme styling to the card."""
        self.current_style = {
            'theme': theme,
            'transparency': transparency,
            'accent_color': accent_color,
            'font_size': font_size
        }
        
        # Get theme stylesheet
        stylesheet = ThemeManager.get_card_theme(theme, transparency, accent_color)
        self.setStyleSheet(stylesheet)
        
        # Update text color based on theme
        text_color = ThemeManager.get_text_color(theme)
        self.title_label.setStyleSheet(f"color: {text_color}; margin-left: 8px; font-size: {font_size}px;")
        
        # Enhanced shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 0, 0, 140))
        shadow.setOffset(0, 10)
        self.setGraphicsEffect(shadow)
    
    def snap_to_grid(self, point):
        """Snap a point to the grid if snapping is enabled."""
        if not self.snap_enabled:
            return point
        x = round(point.x() / self.grid_size) * self.grid_size
        y = round(point.y() / self.grid_size) * self.grid_size
        return QPoint(x, y)
    
    def set_edit_mode(self, enabled):
        """Enable or disable edit mode for the card."""
        self.edit_mode = enabled
        if enabled:
            self.edit_indicator.show()
            self.resize_grip.show()
            current_style = self.styleSheet()
            # Enhanced edit mode visual feedback
            if "border: 2px solid" in current_style:
                self.setStyleSheet(current_style.replace(
                    "border: 2px solid",
                    "border: 3px dashed rgba(255, 165, 0, 0.8)"
                ))
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.edit_indicator.hide()
            self.resize_grip.hide()
            # Reapply stored theme to reset any temporary edit-mode CSS
            if self.current_style:
                self.apply_theme(**self.current_style)
            self.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mousePressEvent(self, event):
        """Handle mouse press events for dragging and resizing."""
        if not self.edit_mode:
            super().mousePressEvent(event)
            return
        
        if event.button() == Qt.MouseButton.LeftButton:
            # Enhanced resize detection with larger margin
            margin = 30
            rect = self.rect()
            posf = event.position()
            pos = posf.toPoint()
            
            near_right = pos.x() > rect.width() - margin
            near_bottom = pos.y() > rect.height() - margin
            near_left = pos.x() < margin
            near_top = pos.y() < margin
            
            # Check for resize in any corner or edge
            if (near_right and near_bottom) or (near_left and near_top) or (near_right and near_top) or (near_left and near_bottom):
                self.resizing = True
                self.resize_start_position = event.globalPosition().toPoint()
                self.resize_start_size = self.size()
                self.resize_start_pos = self.pos()
                
                # Set appropriate cursor based on corner
                if near_right and near_bottom:
                    self.setCursor(Qt.CursorShape.SizeFDiagCursor)
                    self.resize_corner = "bottom_right"
                elif near_left and near_top:
                    self.setCursor(Qt.CursorShape.SizeFDiagCursor)
                    self.resize_corner = "top_left"
                elif near_right and near_top:
                    self.setCursor(Qt.CursorShape.SizeBDiagCursor)
                    self.resize_corner = "top_right"
                elif near_left and near_bottom:
                    self.setCursor(Qt.CursorShape.SizeBDiagCursor)
                    self.resize_corner = "bottom_left"
                else:
                    self.setCursor(Qt.CursorShape.SizeAllCursor)
                    self.resize_corner = "bottom_right"  # default
            elif near_right or near_left:
                self.resizing = True
                self.resize_start_position = event.globalPosition().toPoint()
                self.resize_start_size = self.size()
                self.resize_start_pos = self.pos()
                self.setCursor(Qt.CursorShape.SizeHorCursor)
                self.resize_corner = "right" if near_right else "left"
            elif near_top or near_bottom:
                self.resizing = True
                self.resize_start_position = event.globalPosition().toPoint()
                self.resize_start_size = self.size()
                self.resize_start_pos = self.pos()
                self.setCursor(Qt.CursorShape.SizeVerCursor)
                self.resize_corner = "bottom" if near_bottom else "top"
            else:
                self.dragging = True
                self.drag_start_position = event.position().toPoint()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move events for dragging and resizing."""
        if not self.edit_mode:
            super().mouseMoveEvent(event)
            return
        
        if self.dragging:
            new_pos = self.mapToParent(event.position().toPoint() - self.drag_start_position)
            snapped_pos = self.snap_to_grid(new_pos)
            
            parent_rect = self.parent().rect()
            snapped_pos.setX(max(0, min(snapped_pos.x(), parent_rect.width() - self.width())))
            snapped_pos.setY(max(0, min(snapped_pos.y(), parent_rect.height() - self.height())))
            
            # Store old position for collision detection
            old_pos = self.pos()
            self.move(snapped_pos)
            
            # Trigger collision detection if parent has collision manager
            if hasattr(self.parent(), 'handle_card_collision'):
                self.parent().handle_card_collision(self)
            
            self.position_changed.emit()
            
        elif self.resizing:
            self._handle_resize(event)
        
        super().mouseMoveEvent(event)
    
    def _handle_resize(self, event):
        """Handle resize operations based on the resize corner/edge."""
        global_pos = event.globalPosition().toPoint()
        diff = global_pos - self.resize_start_position
        
        # Calculate new dimensions based on resize corner/edge
        new_width = self.resize_start_size.width()
        new_height = self.resize_start_size.height()
        new_x = self.resize_start_pos.x()
        new_y = self.resize_start_pos.y()
        
        if hasattr(self, 'resize_corner'):
            if self.resize_corner == "bottom_right":
                new_width = max(self.minimumWidth(), self.resize_start_size.width() + diff.x())
                new_height = max(self.minimumHeight(), self.resize_start_size.height() + diff.y())
            elif self.resize_corner == "top_left":
                new_width = max(self.minimumWidth(), self.resize_start_size.width() - diff.x())
                new_height = max(self.minimumHeight(), self.resize_start_size.height() - diff.y())
                new_x = self.resize_start_pos.x() + (self.resize_start_size.width() - new_width)
                new_y = self.resize_start_pos.y() + (self.resize_start_size.height() - new_height)
            elif self.resize_corner == "top_right":
                new_width = max(self.minimumWidth(), self.resize_start_size.width() + diff.x())
                new_height = max(self.minimumHeight(), self.resize_start_size.height() - diff.y())
                new_y = self.resize_start_pos.y() + (self.resize_start_size.height() - new_height)
            elif self.resize_corner == "bottom_left":
                new_width = max(self.minimumWidth(), self.resize_start_size.width() - diff.x())
                new_height = max(self.minimumHeight(), self.resize_start_size.height() + diff.y())
                new_x = self.resize_start_pos.x() + (self.resize_start_size.width() - new_width)
            elif self.resize_corner == "right":
                new_width = max(self.minimumWidth(), self.resize_start_size.width() + diff.x())
            elif self.resize_corner == "left":
                new_width = max(self.minimumWidth(), self.resize_start_size.width() - diff.x())
                new_x = self.resize_start_pos.x() + (self.resize_start_size.width() - new_width)
            elif self.resize_corner == "bottom":
                new_height = max(self.minimumHeight(), self.resize_start_size.height() + diff.y())
            elif self.resize_corner == "top":
                new_height = max(self.minimumHeight(), self.resize_start_size.height() - diff.y())
                new_y = self.resize_start_pos.y() + (self.resize_start_size.height() - new_height)
        
        # Apply grid snapping if enabled
        if self.snap_enabled and self.grid_size > 0:
            new_width = max(self.minimumWidth(), round(new_width / self.grid_size) * self.grid_size)
            new_height = max(self.minimumHeight(), round(new_height / self.grid_size) * self.grid_size)
            new_x = round(new_x / self.grid_size) * self.grid_size
            new_y = round(new_y / self.grid_size) * self.grid_size
        
        # Keep within parent bounds
        parent_rect = self.parent().rect()
        new_x = max(0, min(new_x, parent_rect.width() - new_width))
        new_y = max(0, min(new_y, parent_rect.height() - new_height))
        new_width = min(new_width, parent_rect.width() - new_x)
        new_height = min(new_height, parent_rect.height() - new_y)
        
        # Apply changes
        self.setGeometry(new_x, new_y, new_width, new_height)
        self.position_changed.emit()
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release events."""
        if self.edit_mode:
            self.dragging = False
            self.resizing = False
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        super().mouseReleaseEvent(event)
    
    def resizeEvent(self, event):
        """Handle resize events to reposition resize grip."""
        if hasattr(self, 'resize_grip'):
            grip_size = self.resize_grip.sizeHint()
            self.resize_grip.move(
                self.width() - grip_size.width() - 2,
                self.height() - grip_size.height() - 2
            )
        super().resizeEvent(event)
