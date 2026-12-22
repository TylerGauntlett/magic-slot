"""Reed holder: clips a back cover's reed sensor into the rear slot of the top guide rail (ICD-02 section 6, T-0308). Geometry and checks live in `bin_shell.py`."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bin_shell  # noqa: E402


def build():
    return bin_shell.PIECES["bin_reed_holder"]()
