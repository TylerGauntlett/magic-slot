"""Top cap segment: the boss for its lid's magnets; no top-rail socket since T-0252 (ADR-0027 section 3: the cap carries no rail). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_cap_top"]()
