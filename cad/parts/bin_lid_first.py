"""The first column's lid, from the tower to its joint frame (206 mm), printed top face down. Geometry and checks live in `bin_shell.py` (T-0188)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_lid_first"]()
