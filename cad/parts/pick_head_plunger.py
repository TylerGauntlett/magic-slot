"""Pick head plunger (P-003): the sprung part that carries the cup, the tube's fitting, the switch ramp, the spring's tube and the post legs (T-0060). Geometry and checks live in `pick_head.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_head  # noqa: E402


def build():
    return pick_head.piece("pick_head_plunger")
