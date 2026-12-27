"""Lens film ring (P-036): carries the lens's polarising film and turns in `lens_film_cap`. Geometry and checks live there (T-0472)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lens_film_cap  # noqa: E402


def build():
    lens_film_cap.checks()
    return lens_film_cap.print_pose("lens_film_ring")
