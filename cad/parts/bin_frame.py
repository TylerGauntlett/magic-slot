"""Joint frame (P-031): one at every bin column's right edge, a strut at lid height hooked into the top bins' lintels
and a post on the bases' rear walls, printed flat as one L (ADR-0027, T-0251). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_frame"]()
