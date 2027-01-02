"""P-009, B-002's shuttle: what leads the shuttle in the deck's slot and stops it at both ends (T-0619). For the bench only. Geometry and checks live in `_rig_shuttle.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rig_shuttle  # noqa: E402


def build():
    return _rig_shuttle.piece("rig_key")
