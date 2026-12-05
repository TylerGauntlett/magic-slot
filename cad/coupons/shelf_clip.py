"""B-005 coupon SJ-03: the wedge clip, identical to the machine's `bin_clip` (print three; the joint uses one)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _shelf as S  # noqa: E402


def build():
    return S.B.PIECES["bin_clip"]()
