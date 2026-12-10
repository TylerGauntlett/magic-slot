"""Bin 1 of level 0: a storage bin with the camera cable's slot through bay 1's floor. Geometry and checks live in `bin_shell.py` (T-0183)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_shell_cam"]()
