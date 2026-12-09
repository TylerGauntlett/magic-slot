"""Photo station card rest for the fallback lighting (part of B-001's P-001): a window across the box so ADR-0006's
strips, 60 mm out and 40 mm under the card, light it; the card on two end ledges at Z 142.8 (T-0061, ADR-0013
Amendment 1, "Fallback"). Geometry and checks live in `photo_station.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photo_station  # noqa: E402


def build():
    photo_station.checks()
    return photo_station.frame_wide()
