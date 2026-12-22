"""Base 2, under column 1: the deck's wall and screw posts (the deck is `bin_deck_board`), the board tray's screws, pump feet seats. Geometry and checks live in `bin_shell.py` (T-0183)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_base_board"]()
