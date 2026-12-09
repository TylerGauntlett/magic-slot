"""Photo station card rest (part of B-001's P-001): position 19's mouth as a grey sleeve, the card face down on four
corner tabs at the machine's travel height, Z 142.8, 112.8 mm above the lens (T-0061, ADR-0013 Amendment 1).
Geometry and checks live in `photo_station.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photo_station  # noqa: E402


def build():
    photo_station.checks()
    return photo_station.frame()
