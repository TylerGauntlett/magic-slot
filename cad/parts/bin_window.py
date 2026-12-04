"""Clear window pane for a storage bin (print in clear PETG, or cut from 1.5 mm sheet). Geometry and checks live in `bin_shell.py` (T-0065)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_window"]()
