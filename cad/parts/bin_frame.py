"""Joint frame at a column's right edge (ADR-0027): strut, hook, rib and post in one L, printed on its side. Geometry and checks live in `bin_shell.py` (T-0188)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_frame"]()
