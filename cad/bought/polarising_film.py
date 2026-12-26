"""Polarising film, United Scientific PLF030, as bought and cut (ADR-0026): register row S-078, two 3 x 3 in squares. A strip
lies over each of the photo station's light strips and a square stands over the lens, turned 90 degrees to them (ADR-0013
Amendment 1, ICD-06 section 1).

Frame of the model: lowest corner on the origin, flat, `x` by `y`.
"""
from build123d import Align, Box

PAGE = "https://www.zoro.com/united-scientific-polarizing-film-3x-3-pk-2-plf030/i/G6394343/"
SHEET = 76.2              # mm the square it is cut from   [verified: PAGE, 2026-12-11] "3x 3" in
T = 0.3                   # mm thick                       [assumed]: the page gives none; as cad/parts/photo_station.py FILM_T
COLOUR = (0.35, 0.37, 0.36, 0.55)   # grey, see-through [assumed]
EVIDENCE = f"cut from a {SHEET:g} mm square [verified: {PAGE}, 2026-12-11]; {T:g} mm thick [assumed], and that the film is linear [assumed]: the page states neither"


def build(x, y):
    if max(x, y) > SHEET:
        raise ValueError(f"{x:g} x {y:g} mm cannot be cut from a {SHEET:g} mm square")
    return Box(x, y, T, align=(Align.MIN,) * 3)
