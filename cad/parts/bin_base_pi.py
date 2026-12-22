"""Base 1, under column 0: the deck's wall and screw posts (the deck is `bin_deck_pi`), regulator seat, lever-connector comb. Geometry and checks live in `bin_shell.py` (T-0183)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_base_pi"]()
