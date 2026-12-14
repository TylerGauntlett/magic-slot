"""The lift's stop under the tower lid: tab, arm and slotted leg (ADR-0016 Amendment 4 D4, T-0198, T-0228; drawn by T-0253).
Geometry and checks live in `bin_shell.py`; `_zhome_line.py` walks the Z home lever under it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_tower_stop"]()
