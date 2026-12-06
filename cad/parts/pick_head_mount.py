"""Pick head mount plate (P-003): bolts to the reach carriage, holds the cage on three M3 screws, seats the spring and clamps the reach belt (T-0060). Geometry and checks live in `pick_head.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_head  # noqa: E402


def build():
    return pick_head.piece("pick_head_mount")
