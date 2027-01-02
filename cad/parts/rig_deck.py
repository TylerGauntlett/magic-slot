"""P-010, the deck of B-002's lift rig: the table the pocket shuttle (P-009) stands on (T-0580). One is printed. Geometry and checks live in `_rig_column.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rig_column  # noqa: E402


def build():
    return _rig_column.piece("rig_deck")
