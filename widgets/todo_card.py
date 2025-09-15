"""Smart todo card with checkboxes and progress tracking."""

import json
from pathlib import Path
from PyQt6.QtWidgets import (
    QProgressBar, QLineEdit, QListWidget, QListWidgetItem, QCheckBox
)
from PyQt6.QtCore import Qt

from .base_card import DraggableResizableCard
from ..constants import TASKS_FILE


class SmartTodoCard(DraggableResizableCard):
    """Advanced todo list with checkboxes and progress tracking."""
    
    def __init__(self, parent=None):
        super().__init__("Tasks", "✓", parent)
        self.tasks = []
        self.setup_content()
        self.load_tasks()
    
    def setup_content(self):
        """Setup the todo card content components."""
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                height: 6px;
            }
            QProgressBar::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00D4AA, stop:1 #007A8A
                );
                border-radius: 8px;
            }
        """)
        self.content_layout.addWidget(self.progress)
        
        # Task input
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Add a new task...")
        self.task_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 12px;
                padding: 8px 12px;
                color: white;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #00D4AA;
            }
        """)
        self.task_input.returnPressed.connect(self.add_task)
        self.content_layout.addWidget(self.task_input)
        
        # Task list
        self.task_list = QListWidget()
        self.task_list.setStyleSheet("""
            QListWidget {
                background: transparent;
                border: none;
                outline: none;
            }
            QListWidget::item {
                background: transparent;
                border: none;
                padding: 4px;
            }
        """)
        self.content_layout.addWidget(self.task_list)
    
    def add_task(self):
        """Add a new task to the list."""
        text = self.task_input.text().strip()
        if text:
            task_widget = QCheckBox(text)
            task_widget.setStyleSheet("""
                QCheckBox {
                    color: white;
                    font-size: 14px;
                    spacing: 8px;
                }
                QCheckBox::indicator {
                    width: 18px;
                    height: 18px;
                }
                QCheckBox::indicator:unchecked {
                    background: rgba(255, 255, 255, 0.1);
                    border: 2px solid rgba(255, 255, 255, 0.3);
                    border-radius: 9px;
                }
                QCheckBox::indicator:checked {
                    background: #00D4AA;
                    border: 2px solid #00D4AA;
                    border-radius: 9px;
                }
            """)
            task_widget.toggled.connect(self.update_progress)
            
            item = QListWidgetItem()
            item.setSizeHint(task_widget.sizeHint())
            self.task_list.addItem(item)
            self.task_list.setItemWidget(item, task_widget)
            
            self.tasks.append({"text": text, "completed": False})
            self.task_input.clear()
            self.update_progress()
            self.save_tasks()
    
    def update_progress(self):
        """Update the progress bar and status indicator."""
        if self.task_list.count() == 0:
            self.progress.setValue(0)
            self.status_dot.setStyleSheet("color: #FF6B6B;")
            return
        
        completed = sum(1 for i in range(self.task_list.count())
                       if self.task_list.itemWidget(self.task_list.item(i)).isChecked())
        progress = int((completed / self.task_list.count()) * 100) if self.task_list.count() > 0 else 0
        self.progress.setValue(progress)
        
        # Update status dot color based on progress
        if progress == 100:
            self.status_dot.setStyleSheet("color: #00D4AA;")
        elif progress > 50:
            self.status_dot.setStyleSheet("color: #FFA500;")
        else:
            self.status_dot.setStyleSheet("color: #FF6B6B;")
    
    def save_tasks(self):
        """Save tasks to file."""
        try:
            data = []
            for i in range(self.task_list.count()):
                widget = self.task_list.itemWidget(self.task_list.item(i))
                data.append({
                    "text": widget.text(),
                    "completed": widget.isChecked()
                })
            with open(TASKS_FILE, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def load_tasks(self):
        """Load tasks from file."""
        try:
            if Path(TASKS_FILE).exists():
                with open(TASKS_FILE, 'r') as f:
                    data = json.load(f)
                for task in data:
                    self.task_input.setText(task['text'])
                    self.add_task()
                    if task.get('completed'):
                        widget = self.task_list.itemWidget(self.task_list.item(self.task_list.count()-1))
                        widget.setChecked(True)
                self.update_progress()
        except Exception as e:
            print(f"Error loading tasks: {e}")
