"""The bung that closes the Pi cord's slot in the lift tower's base once the plug is through (T-0412). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_cord_bung"]()
