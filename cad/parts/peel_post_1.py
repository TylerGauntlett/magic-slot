"""Peel-post insert (P-004), tip 1 mm behind the relaxed cup lip; two per head, pushed into the plunger's legs by hand (T-0060). Geometry and checks live in `pick_head.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_head  # noqa: E402


def build():
    return pick_head.piece("peel_post_1")
