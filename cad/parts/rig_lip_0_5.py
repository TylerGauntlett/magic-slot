"""Lip insert (P-006) for B-002's test pockets: the machine's own 0.5 mm separator lip (T-0579). Two are printed, one per pocket. Geometry and checks live in `_rig_lip.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rig_lip  # noqa: E402


def build():
    return _rig_lip.piece("rig_lip_0_5")
