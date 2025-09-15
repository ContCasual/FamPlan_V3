"""Fixed unified media player widget with Qt-compatible styling."""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy
from PyQt6.QtGui import QFont, QPixmap, QPainter, QLinearGradient, QColor
from PyQt6.QtCore import Qt


class UnifiedMediaWidget(QFrame):
    """Fixed media player widget with Qt-compatible properties."""
    
    def __init__(self):
        super().__init__()
        self.is_playing = False
        
        # Fixed height with expanding width
        self.setFixedHeight(90)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        self.setup_ui()
    
    def setup_ui(self):        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Album art and info
        info_layout = QHBoxLayout()
        info_layout.setSpacing(10)
        
        # Album art
        self.album_art = QLabel()
        self.album_art.setFixedSize(48, 48)
        self.create_album_art()
        info_layout.addWidget(self.album_art)
        
        # Track info
        track_layout = QVBoxLayout()
        track_layout.setSpacing(0)
        
        self.track_title = QLabel("Song title")
        self.track_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        track_layout.addWidget(self.track_title)
        
        self.artist_name = QLabel("Artist name")
        self.artist_name.setFont(QFont("Segoe UI", 11))
        track_layout.addWidget(self.artist_name)
        
        track_layout.addStretch()
        info_layout.addLayout(track_layout)
        layout.addLayout(info_layout)
        
        layout.addStretch()
        
        # Controls
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(6)
        
        # Previous
        prev_button = QPushButton("⮘")
        prev_button.setFixedSize(36, 36)
        prev_button.setFont(QFont("Segoe UI", 12))
        prev_button.setStyleSheet(self.get_control_button_style())
        controls_layout.addWidget(prev_button)
        
        # Play/Pause
        self.play_button = QPushButton("▶")
        self.play_button.setFixedSize(42, 42)
        self.play_button.setFont(QFont("Segoe UI", 16))
        self.play_button.setStyleSheet(self.get_control_button_style())
        self.play_button.clicked.connect(self.toggle_play)
        controls_layout.addWidget(self.play_button)
        
        # Next
        next_button = QPushButton("⮚")
        next_button.setFixedSize(36, 36)
        next_button.setFont(QFont("Segoe UI", 12))
        next_button.setStyleSheet(self.get_control_button_style())
        controls_layout.addWidget(next_button)
        
        layout.addLayout(controls_layout)
    
    def get_control_button_style(self):
        """Get Qt-compatible button styling."""
        return """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.1);
                border: none;
                border-radius: 18px;
                color: white;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.2);
            }
            QPushButton:pressed {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """
    
    def create_album_art(self):
        """Create album art with gradient."""
        pixmap = QPixmap(48, 48)
        painter = QPainter(pixmap)
        
        gradient = QLinearGradient(0, 0, 48, 48)
        gradient.setColorAt(0, QColor("#EC4899"))
        gradient.setColorAt(1, QColor("#8B5CF6"))
        
        painter.fillRect(0, 0, 48, 48, gradient)
        
        # Heart icon
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Segoe UI", 18))
        painter.drawText(0, 0, 48, 48, Qt.AlignmentFlag.AlignCenter, "♥")
        
        painter.end()
        self.album_art.setPixmap(pixmap)
        
        self.album_art.setStyleSheet("""
            QLabel {
                border-radius: 10px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
    
    def toggle_play(self):
        """Toggle play/pause."""
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.play_button.setText("⏸")
        else:
            self.play_button.setText("▶")
    
    def apply_theme(self, theme_data):
        """Apply theme styling with Qt-compatible properties."""
        bg_color = theme_data.get('card_bg', '#2A2D3E')
        border_color = theme_data.get('border_color', '#3A3F5A')
        text_color = theme_data.get('text_color', '#E8E8F0')
        text_secondary = theme_data.get('text_secondary', '#B8BCC8')
        
        self.setStyleSheet(f"""
            UnifiedMediaWidget {{
                background-color: {bg_color};
                border: 2px solid {border_color};
                border-radius: 18px;
            }}
            QLabel {{
                color: {text_color};
            }}
        """)
        
        # Update control button styles for theme
        button_style = f"""
            QPushButton {{
                background-color: {border_color};
                border: none;
                border-radius: 18px;
                color: {text_color};
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {text_secondary};
            }}
            QPushButton:pressed {{
                background-color: {text_color};
                color: {bg_color};
            }}
        """
        
        # Apply to all control buttons
        for button in self.findChildren(QPushButton):
            button.setStyleSheet(button_style)
        
        # Secondary color for artist
        self.artist_name.setStyleSheet(f"color: {text_secondary};")
