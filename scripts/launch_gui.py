"""Direct Launcher Script for PySide6 GUI."""

import sys
from pathlib import Path

# Add project root to Python module resolution path
base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from app.gui.main_window import run_gui


if __name__ == "__main__":
    run_gui()
