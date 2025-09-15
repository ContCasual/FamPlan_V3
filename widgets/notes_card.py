"""Quick notes widget card."""

from PyQt6.QtWidgets import QTextEdit

from .base_card import DraggableResizableCard


class NotesCard(DraggableResizableCard):
    """Quick notes widget."""
    
    def __init__(self, parent=None):
        super().__init__("Quick Notes", "📝", parent)
        self.setup_content()
    
    def setup_content(self):
        """Setup the notes card content."""
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Tap to add notes...")
        self.notes_edit.setStyleSheet("""
            QTextEdit {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                color: white;
                padding: 12px;
                font-size: 14px;
                line-height: 1.4;
            }
            QTextEdit:focus {
                border: 2px solid #00D4AA;
            }
        """)
        
        self.content_layout.addWidget(self.notes_edit)
    
    def get_notes_text(self):
        """Get the current notes text."""
        return self.notes_edit.toPlainText()
    
    def set_notes_text(self, text):
        """Set the notes text."""
        self.notes_edit.setPlainText(text)
