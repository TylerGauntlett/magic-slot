"""Assembly prop P-011: holds an upper bin level while it is clipped (T-0121). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_prop"]()
