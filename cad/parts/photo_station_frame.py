"""Photo station card rest (part of B-001's P-001, the card stand): the grey frame a card lies in, face down, 110 mm above the lens (T-0061).
Geometry and checks live in `photo_station.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photo_station  # noqa: E402


def build():
    photo_station.checks()
    return photo_station.frame()
