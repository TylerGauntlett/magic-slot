"""Lip insert (P-006) for B-002's test pockets: no lip: the seat filled flush, for B-002's picks past a plain wall (T-0579). Two are printed, one per pocket. Geometry and checks live in `_rig_lip.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rig_lip  # noqa: E402


def build():
    return _rig_lip.piece("rig_lip_0")
