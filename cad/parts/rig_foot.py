"""P-010, the foot of B-002's lift rig: it holds the column and the lift motor and carries the mast loop's foot (T-0580). One is printed. Geometry and checks live in `_rig_column.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rig_column  # noqa: E402


def build():
    return _rig_column.piece("rig_foot")
