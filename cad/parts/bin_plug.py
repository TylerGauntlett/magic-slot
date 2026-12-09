"""Seated switch window plug: closes the window in the input/output bin's face a tray's switch goes in by; the lever rests on it, the nose's boss passes its hole (T-0182). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_plug"]()
