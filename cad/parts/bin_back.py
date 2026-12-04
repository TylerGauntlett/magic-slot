"""Back panel: one bin's length of the corridor's rear wall. Geometry and checks live in `bin_shell.py` (T-0065)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_back"]()
