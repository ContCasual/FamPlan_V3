"""Edit mode toolbar with controls for layout editing."""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor

from ...constants import EDIT_TOOLBAR_SIZE


class EditModeToolbar(QWidget):
    """Enhanced toolbar for edit mode with better controls."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(*EDIT_TOOLBAR_SIZE)
        self.setStyleSheet("""
            EditModeToolbar {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 0, 0, 180),
                    stop:1 rgba(40, 40, 40, 200)
                );
                border-radius: 20px;
                border: 2px solid rgba(255, 165, 0, 0.6);
            }
        """)
        self.setup_ui()
        self.hide()
        
        # Add glow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(255, 165, 0, 120))
        shadow.setOffset(0, 0)
        self.setGraphicsEffect(shadow)
    
    def setup_ui(self):
        """Setup the toolbar UI components."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(15)
        
        # Edit mode indicator
        indicator = QLabel("✎ EDIT MODE")
        indicator.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        indicator.setStyleSheet("""
            color: #FFA500; 
            background: rgba(255, 165, 0, 0.2);
            padding: 8px 12px;
            border-radius: 8px;
            border: 1px solid rgba(255, 165, 0, 0.4);
        """)
        layout.addWidget(indicator)
        
        layout.addStretch()
        
        # Instructions
        instructions = QLabel("Drag to move • Drag corners to resize • Ctrl+G for grid • Ctrl+S for styles")
        instructions.setFont(QFont("Segoe UI", 11))
        instructions.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        layout.addWidget(instructions)
        
        layout.addStretch()
        
        # Snap to grid toggle
        self.snap_button = QPushButton("⊞ Snap: ON")
        self.snap_button.setStyleSheet("""
            QPushButton {
                background: rgba(0, 255, 0, 0.3);
                border: 1px solid rgba(0, 255, 0, 0.6);
                border-radius: 12px;
                padding: 8px 16px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(0, 255, 0, 0.5);
            }
        """)
        layout.addWidget(self.snap_button)
