# README.md content below the setup.py
"""
# Family Planner (Famplan)

A modern, customizable family planning application built with PyQt6, featuring draggable widgets, multiple themes, and persistent storage.

## Features

### ✨ Interactive Dashboard
- **Draggable & Resizable Cards**: Freely position and resize widgets in edit mode
- **Smart Grid Snapping**: Optional grid alignment for perfect layouts
- **Real-time Clock**: Customizable time and date display
- **Multiple Themes**: Dark Glass, Light Glass, Neon, Minimal, and Colorful themes

### 📋 Smart Todo Management
- **Progress Tracking**: Visual progress bars and completion status
- **Persistent Storage**: Tasks automatically saved between sessions
- **Smart Status Indicators**: Color-coded status dots based on completion

### 📅 Enhanced Calendar
- **Modern Styling**: Theme-aware calendar with custom navigation
- **Today Highlighting**: Current date prominently displayed
- **Weekend Styling**: Special formatting for weekends

### 🌤️ Weather Display
- **Current Conditions**: Temperature and weather status
- **Forecast Preview**: Multi-day weather outlook
- **Configurable Location**: Set your preferred weather location

### 📝 Quick Notes
- **Rich Text Support**: Format your notes with style
- **Auto-save**: Never lose your thoughts
- **Focus Mode**: Distraction-free note taking

### ⚙️ Comprehensive Settings
- **Auto-save Configuration**: Customize save intervals
- **Grid Customization**: Adjust grid size and snapping
- **Clock Preferences**: 12/24 hour format, seconds display
- **Weather Settings**: Location and temperature units
- **Theme Selection**: Choose your default theme

### 🎨 Style Customization
- **Live Theme Switching**: Change themes on the fly
- **Transparency Control**: Adjust widget opacity
- **Accent Colors**: Pick your favorite color scheme
- **Font Size**: Customize text size for readability

## Installation

### From Source

1. Clone the repository:
```bash
git clone https://github.com/yourorg/famplan.git
cd famplan
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python -m famplan.main
```

### Using pip (when published)

```bash
pip install famplan
famplan
```

## Requirements

- Python 3.8+
- PyQt6 6.4.0+
- Operating System: Windows, macOS, or Linux

## Project Structure

```
famplan/
├── __init__.py
├── main.py                    # Entry point
├── app.py                     # Main application class
├── constants.py               # Application constants
├── utils.py                   # Utility functions
├── widgets/
│   ├── __init__.py
│   ├── base_card.py          # Base draggable card
│   ├── todo_card.py          # Todo list widget
│   ├── weather_card.py       # Weather display
│   ├── calendar_card.py      # Calendar widget
│   ├── notes_card.py         # Notes widget
│   └── controls/
│       ├── __init__.py
│       ├── edit_toolbar.py   # Edit mode toolbar
│       ├── settings_panel.py # Settings panel
│       └── style_panel.py    # Style customization
├── core/
│   ├── __init__.py
│   ├── settings.py           # Settings management
│   ├── layout.py             # Layout persistence
│   └── themes.py             # Theme system
└── resources/
    ├── icons/                # Application icons
    └── backgrounds/          # Background images
```

## Usage

### Basic Operation
1. **Launch**: Run the application to see your personalized dashboard
2. **Interact**: Use cards for todos, notes, calendar, and weather
3. **Customize**: Access settings and styles from the control panel

### Edit Mode
1. **Enter Edit Mode**: Click the "Edit Layout" button or press Ctrl+E
2. **Move Cards**: Drag cards to reposition them
3. **Resize Cards**: Drag corners/edges to resize
4. **Grid Snapping**: Toggle with the snap button or press Space
5. **Exit**: Click "Done" or press Ctrl+E again

### Keyboard Shortcuts
- **Ctrl+E**: Toggle edit mode
- **Ctrl+G**: Toggle grid overlay
- **Ctrl+S**: Open style panel
- **Ctrl+Shift+S**: Open settings panel
- **Space** (in edit mode): Toggle grid snapping
- **F11**: Toggle fullscreen
- **Escape**: Exit edit mode or close application

## Configuration Files

The application creates several files in the working directory:
- `settings.json`: User preferences and configuration
- `layout.json`: Widget positions and sizes
- `tasks.json`: Todo list data
- `planner_data.json`: Notes and other data

## Themes

### Available Themes
- **Dark Glass**: Elegant dark theme with transparency
- **Light Glass**: Clean light theme with subtle effects
- **Neon**: Vibrant theme with glowing accents
- **Minimal**: Simple, distraction-free design
- **Colorful**: Dynamic theme with gradient effects

### Customization Options
- **Transparency**: Adjust widget opacity (40-100%)
- **Accent Color**: Choose from color picker
- **Font Size**: Scale text size (10-20px)

## Development

### Setting up Development Environment

1. Clone the repository
2. Install development dependencies:
```bash
pip install -e .[dev]
```

3. Run tests:
```bash
pytest
```

4. Format code:
```bash
black famplan/
```

5. Lint code:
```bash
flake8 famplan/
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Ensure code passes linting and tests
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- PyQt6 for the excellent GUI framework
- Contributors and testers
- Icon resources (if using external icons)

## Support

For questions, bug reports, or feature requests:
- Open an issue on GitHub
- Contact: contact@familyplanner.app
- Documentation: https://famplan.readthedocs.io
"""
