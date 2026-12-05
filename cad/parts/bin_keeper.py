"""Keeper: holds a cover's partner magnet inside a slot of the top guide rail (ADR-0018, T-0124). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_keeper"]()
