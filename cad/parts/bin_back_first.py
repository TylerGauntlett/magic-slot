"""Back cover of the starter's first bin column: from the tower to the first joint frame's post (T-0251). Every other
column's (`bin_back`) stands between two posts. Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_back_first"]()
