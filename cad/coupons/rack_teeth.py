"""B-003 coupon TC-10: three teeth of the track rack on the base's floor, with an arm to hang it by. See `_rack_teeth.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rack_teeth as T  # noqa: E402


def build():
    return T.on_plate(T.coupon())
