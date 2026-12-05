"""B-005 coupon SJ-01: the lower bin's first pocket column with its front lintel, land web and two measuring pads.

Cut from the real storage bin (`bin_shell.build_shell()`); see `_shelf.py` for why one column is the test.
Prints as the bin prints: standing on its underside, lintel up, no supports.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _shelf as S  # noqa: E402


def build():
    return S._on_plate(S.lower_in_place())
