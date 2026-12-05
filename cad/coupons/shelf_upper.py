"""B-005 coupon SJ-02: the upper bin's first pocket column, floor to pocket-wall top, with two measuring pads.

Cut from the real storage bin (`bin_shell.build_shell()`); its underside carries the real grooves and clip slot.
Prints as the bin prints: on its underside, no supports. The two pads are part of the first layers.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _shelf as S  # noqa: E402


def build():
    return S._on_plate(S.upper_in_place())
