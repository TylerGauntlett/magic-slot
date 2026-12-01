"""Test fixture: deliberately too long for the printer. The size check must reject it."""
from build123d import Align, Box


def build():
    return Box(251, 20, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
