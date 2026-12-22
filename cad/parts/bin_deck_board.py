"""Base 2's deck: the plate over the cable loop that carries the valve, the tee and three lever connectors. Prints flat. Geometry and checks live in `bin_shell.py` (T-0311)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_deck_board"]()
