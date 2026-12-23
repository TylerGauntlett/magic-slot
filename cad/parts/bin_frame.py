"""Joint frame (P-031): one at every bin column's right edge, a post on the bases' rear walls and
a plate at lid height that holds the top rail; `bin_strut` hooks into its front end (ADR-0027, T-0251, Amendment 4, T-0332). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_frame"]()
