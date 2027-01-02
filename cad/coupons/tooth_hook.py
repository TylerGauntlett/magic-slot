"""B-003 coupon TC-11: the hook that hangs a weight from the tip of TC-10's top tooth. See `_rack_teeth.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _rack_teeth as T  # noqa: E402


def build():
    return T.on_plate(T.hook())
