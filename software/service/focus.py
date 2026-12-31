"""Where the photo station's lens is sharpest over a card the head holds (ICD-06 section 1, row "Focus"; T-0547).

"Calibrate the camera" holds each of its five cards at several lens positions. `Sweep` says which position to photograph next and, when
no more is needed, `peak()`: where the whole face was sharpest. `station.Station` sets the lens to the mean of the five.

Sharpness is the energy of the picture's second derivative, as `lanes/vision/bowed_focus.py` assumes when it says where a sweep stops:
2.5 to 2.9 mm beyond a flat card, for five held cards. `test_focus.py` holds the two together on drawn cards.
"""
from __future__ import annotations

import cv2
import numpy as np

STEP = 0.13                            # dioptres between two pictures: 1.7 mm of height. The peak between them is worked out
EACH_SIDE = 3                          # of the position expected: 0.39 dioptres, where B-001 row A4 asks the lens for 0.5
WIDEST = 8                             # steps to either side a sweep goes on for while it is still getting sharper: 1.04 dioptres [assumed]
INSET_MM = 3.0                         # of the card left out at each edge: a card 1.45 mm off its place and turned 2 degrees still fills the rest
LEAST_RISE = 1.05                      # [assumed] sharpest over least sharp: under it the picture has nothing to focus on


def sharpness(picture, px_per_mm: float, card_mm) -> float:
    """Of the whole face of a card held at the middle of the picture, its long side along the picture's. More is sharper."""
    H, W = picture.shape[:2]
    short, long = (int((v / 2 - INSET_MM) * px_per_mm) for v in card_mm)
    y, x = (long, short) if H > W else (short, long)
    face = picture[max(0, H // 2 - y):H // 2 + y, max(0, W // 2 - x):W // 2 + x]
    second = cv2.Laplacian(cv2.cvtColor(face, cv2.COLOR_BGR2GRAY), cv2.CV_32F)
    return float(np.square(second).mean())


class Sweep:
    """One card's. `first` is the position expected, whose picture the caller has already."""

    def __init__(self, first: float, at_first: float):
        self.first, self.seen = first, {0: at_first}             # {steps from `first`: sharpness}

    def next(self) -> float | None:
        """The lens position to photograph now; None when there are enough."""
        for k in range(-EACH_SIDE, EACH_SIDE + 1):
            if k not in self.seen:
                return self.first + k * STEP
        k, low, high = max(self.seen, key=self.seen.get), min(self.seen), max(self.seen)
        if k in (low, high) and abs(k) < WIDEST:                 # sharpest at an end: it may be sharper further on
            return self.first + (k + (1 if k == high else -1)) * STEP
        return None

    def add(self, position: float, value: float) -> None:
        self.seen[round((position - self.first) / STEP)] = value

    def peak(self) -> float | None:
        """The sharpest lens position; None when none was found: the sharpness only rises to an end, or hardly changes."""
        k = max(self.seen, key=self.seen.get)
        if k - 1 not in self.seen or k + 1 not in self.seen or self.seen[k] < LEAST_RISE * min(self.seen.values()):
            return None
        a, b, c = (np.log(max(self.seen[i], 1e-9)) for i in (k - 1, k, k + 1))
        bend = a - 2 * b + c
        return float(self.first + (k + (0.5 * (a - c) / bend if bend < 0 else 0.0)) * STEP)
