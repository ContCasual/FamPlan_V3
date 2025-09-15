#!/usr/bin/env python3
"""
Startup script for Family Planner - Avoids module import warnings.
Run this file directly instead of using -m famplan.main
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(current_dir))

# Import and run the application
if __name__ == "__main__":
    try:
        from famplan.main import main
        main()
    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure you're running this script from the project root directory.")
        sys.exit(1)
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)
