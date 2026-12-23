"""Joint frame's strut (P-033): the front piece of the joint frame, hooked into the top bins' lintels in front and over the
post's lip behind; it lifts out while the next column's bins go in (ADR-0027 Amendment 4, T-0332). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_strut"]()
