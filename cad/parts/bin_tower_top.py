"""Top tower segment, with the top guide rail's socket and its gusset (T-0147, ADR-0016 Amendment 2). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_tower_top"]()
