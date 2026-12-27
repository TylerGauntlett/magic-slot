"""What holds the polarising film over the station's lens (P-036, two prints; T-0472, ICD-06 section 1, ADR-0013 Amendment 1).

- `lens_film_cap`: a square socket that drops over the camera's 10.8 mm lens holder and rests on the holder's flat top, round the
  barrel, with a round cup above. The square keeps it from turning, its weight keeps it down: no glue, and it lifts off.
- `lens_film_ring`: turns in the cup. The 12 mm square of film lies in a square pocket in its underside, so film and ring turn
  together, and the ring over it keeps it in. Two sprung arms press on the cup's wall: the ring stays where it is left. It stands
  1 mm proud of the cup and has two notches for a fingernail or a small screwdriver.

The barrel moves inside the holder when the camera focuses; the holder does not. The film is LENS_FILM_GAP (1.0 mm) over the barrel's
tip and nothing touches the barrel. Built in the camera's axis (lens axis x = y = 0) and the machine's Z, so `in_place()` only
moves it to bay 1; the B-001 stand's camera stands at the same height, so the same two prints fit it.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Cone, Cylinder, Plane, Polygon, Pos, Rot, extrude

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photo_station as PH  # noqa: E402
from bought import camera_module3 as CM  # noqa: E402

# --- the camera ------------------------------------------------------------------------------------------------------
BOARD_FACE_Z = PH.LENS_Z - CM.DEPTH + CM.BOARD_T              # 22.57
HOLDER_TOP_Z = PH.LENS_Z - CM.DEPTH + CM.HOLDER_BASE + CM.HOLDER_H   # 26.895 the holder's flat top, where the cap rests [derived]
FOCAL = 4.74                 # mm [verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-01] (ADR-0006)
NEAREST = 100.0              # mm its nearest focus [verified: same]
FOCUS_TRAVEL = FOCAL ** 2 / (NEAREST - FOCAL)                 # 0.236 mm the barrel moves, infinity to nearest [derived: thin lens]
FOCUS_ROOM = 2 * FOCUS_TRAVEL                                 # 0.47 mm kept free: the drawing does not say where in its travel the tip is
                             # drawn, and the coil can push past the rated end (B-001 tries 10.5 dioptres) [assumed]
HALF_ANGLES = (66.0 / 2, 41.0 / 2)                            # deg the camera's field [verified: same]
VIEW_SLOPE = math.hypot(*(math.tan(math.radians(a)) for a in HALF_ANGLES))   # 0.750: the picture's corner, mm out per mm up [derived]
SCREW_HEAD = PH.CAM_SCREW_HEAD   # (3.8, 2.0) mm the camera's screws, F-008 (T-0478): too tall to go under the skirt, so they stand beside it and under the cup

# --- the cap ---------------------------------------------------------------------------------------------------------
HOLDER_FIT = 0.15            # mm socket to holder, per side [assumed] B-006's range
SKIRT_H, SKIRT_WALL = 2.4, 1.2   # mm the socket's grip down the holder's side, and its wall [assumed]
WINDOW_R = 5.0               # mm the round opening under the film
FILM_Z = PH.LENS_Z + PH.LENS_FILM_GAP        # 31.0 the cup's floor, on which the film lies
CUP_R, CUP_WALL, CUP_H = 10.0, 1.3, 1.8      # mm bore, wall, height over the floor

# --- the ring --------------------------------------------------------------------------------------------------------
RING_FIT = 0.2               # mm ring to cup, per side
RING_R = CUP_R - RING_FIT
RING_H = CUP_H + 1.0         # 2.8: 1 mm proud
FILM_FIT, POCKET_H = 0.2, 0.6   # mm film to pocket, per side; depth: twice the film's assumed 0.3
WINDOW_TOP_R = 6.6           # mm the ring's opening at its top, widening with the view
ARM_T, ARM_SLOT, ARM_A = 0.9, 0.8, 32.0      # mm the sprung arm, the slot behind it; deg either side of its middle
BUMP_R, BUMP_A = 0.8, 27.0   # mm, deg: the rounded bump near the arm's tip
SQUEEZE = 0.3                # mm the bump is pushed in by the cup; 0.15 to 0.45 with 0.15 mm of print error [assumed]
NOTCH = (2.0, 1.0)           # mm wide, deep

_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)
PIECES = ("lens_film_cap", "lens_film_ring")


def _cyl(r, z0, z1):
    return Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=_CMIN)


def _sq(half, z0, z1):
    return Pos(0, 0, z0) * Box(2 * half, 2 * half, z1 - z0, align=_CMIN)


def _sector(r, a0, a1, z0, z1):
    """A wedge from the axis out past radius `r`, a0 to a1 degrees (under 180)."""
    pts = [(0, 0)] + [(2 * r * math.cos(math.radians(a)), 2 * r * math.sin(math.radians(a))) for a in (a0, (a0 + a1) / 2, a1)]
    return Pos(0, 0, z0) * extrude(Plane.XY * Polygon(*pts, align=None), z1 - z0)


def cap():
    inner = CM.HOLDER / 2 + HOLDER_FIT
    outer = inner + SKIRT_WALL
    r, top = CUP_R + CUP_WALL, FILM_Z + CUP_H
    z0 = HOLDER_TOP_Z - SKIRT_H
    z_rim = FILM_Z - 0.45                                         # the 45 degree cone under the cup ends here
    s = _sq(outer, z0, FILM_Z) + _cyl(r, z_rim, top)
    s += Pos(0, 0, z_rim - (r - outer)) * Cone(outer, r, r - outer, align=_CMIN)
    s -= _sq(inner, z0 - 1, HOLDER_TOP_Z)
    s -= _cyl(WINDOW_R, z0, top)
    s -= _cyl(CUP_R, FILM_Z, top + 1)
    s -= Pos(0, 0, top - 0.4) * Cone(CUP_R, CUP_R + 0.41, 0.41, align=_CMIN)      # lead-in for the ring
    return s


def ring(turned=0.0, sprung=True):
    """The ring in the cup, as left by the printer, turned `turned` degrees. `sprung` False draws the arms pressed in by the cup."""
    z0, z1 = FILM_Z, FILM_Z + RING_H
    s = _cyl(RING_R, z0, z1)
    s -= _sq(PH.LENS_FILM / 2 + FILM_FIT, z0 - 1, z0 + POCKET_H)
    s -= Pos(0, 0, z0 + POCKET_H - 0.001) * Cone(WINDOW_R, WINDOW_TOP_R, RING_H - POCKET_H + 0.002, align=_CMIN)
    arc = _cyl(RING_R - ARM_T, z0 - 1, z1 + 1) - _cyl(RING_R - ARM_T - ARM_SLOT, z0 - 2, z1 + 2)
    tip = _cyl(RING_R + 1, z0 - 1, z1 + 1) - _cyl(RING_R - ARM_T - ARM_SLOT, z0 - 2, z1 + 2)
    out = RING_R + (RING_FIT + SQUEEZE if sprung else RING_FIT)   # the bump's crest
    for side in (0, 180):
        s -= Rot(0, 0, side) * (arc & _sector(RING_R, -ARM_A, ARM_A, z0 - 1, z1 + 1))
        s -= Rot(0, 0, side) * (tip & _sector(RING_R, ARM_A, ARM_A + 5.0, z0 - 1, z1 + 1))
        s += Rot(0, 0, side + BUMP_A) * Pos(out - BUMP_R, 0, 0) * _cyl(BUMP_R, z0, z1)
        s -= Rot(0, 0, side + 90) * Pos(RING_R, 0, z1 - NOTCH[1]) * Box(3.4, NOTCH[0], 2 * NOTCH[1], align=_CMIN)
    return Rot(0, 0, turned) * s


def view(z1=FILM_Z + RING_H + 1.0):
    """All the light the picture can use: from anywhere on the barrel's tip, out to the picture's corner, all round. More than the
    real cone, whose origin is a smaller opening inside the barrel."""
    r0, h = CM.BARREL_D / 2, z1 - PH.LENS_Z
    return Pos(0, 0, PH.LENS_Z) * Cone(r0, r0 + h * VIEW_SLOPE, h, align=_CMIN)


def barrel():
    """The room the barrel is given: from the holder's top to its tip pushed out by FOCUS_ROOM."""
    return _cyl(CM.BARREL_D / 2, HOLDER_TOP_Z, PH.LENS_Z + FOCUS_ROOM)


def checks():
    play = HOLDER_FIT + RING_FIT                                  # how far the ring's middle can be off the lens
    seen = lambda z: CM.BARREL_D / 2 + (z - PH.LENS_Z) * VIEW_SLOPE   # noqa: E731
    arm_l = math.radians(ARM_A + BUMP_A) * (RING_R - ARM_T / 2)
    outer = CM.HOLDER / 2 + HOLDER_FIT + SKIRT_WALL                # the skirt's outside, from the lens axis
    beside = min(max(abs(x), abs(y)) for x, y in PH.cam_holes()) - SCREW_HEAD[0] / 2 - outer - HOLDER_FIT
    slope = min(math.hypot(x, y) for x, y in PH.cam_holes()) - SCREW_HEAD[0] / 2     # the head's nearest point: the cup's 45 degree underside is lowest there
    under = FILM_Z - 0.45 - (CUP_R + CUP_WALL - slope) - BOARD_FACE_Z - SCREW_HEAD[1]
    rows = [
        ("barrel's tip to the film with the barrel pushed out, mm", PH.LENS_FILM_GAP - FOCUS_ROOM, 0.5),
        ("barrel to the cap's opening, mm, the cap off centre by its fit", WINDOW_R - CM.BARREL_D / 2 - HOLDER_FIT, 1.0),
        ("cap's opening outside the view at the film, mm", WINDOW_R - HOLDER_FIT - seen(FILM_Z), 0.3),
        ("ring's opening outside the view over its pocket, mm", WINDOW_R - play - seen(FILM_Z + POCKET_H), 0.3),
        ("ring's opening outside the view at its top, mm", WINDOW_TOP_R - play - seen(FILM_Z + RING_H), 0.3),
        ("film past the opening it covers, mm, pushed aside by its fit", PH.LENS_FILM / 2 - FILM_FIT - WINDOW_R, 0.5),
        ("pocket's depth over the film's, mm", POCKET_H - PH.FILM_T, 0.2),
        ("skirt beside the camera's screw heads, mm, off centre by its fit", beside, 1.0),
        ("cup over the camera's screw heads, mm", under, 1.0),
        ("skirt over the camera's board, mm", HOLDER_TOP_Z - SKIRT_H - BOARD_FACE_Z, 1.0),
        ("squeeze left with 0.15 mm of print error, mm", SQUEEZE - 0.15, 0.1),
        ("bent arm: strain under PLA's 1 %, spare %", 1.0 - 150 * ARM_T * (SQUEEZE + 0.15) / arm_l ** 2, 0.2),
        ("cup inside the strips' rails, mm", PH.BAY_RAIL_IN - CUP_R - CUP_WALL, 5.0),
    ]
    bad = [r for r in rows if r[1] < r[2]]
    if bad:
        raise AssertionError(f"lens film holder: {bad}")
    return rows


def in_place(cx, cy, turned=0.0):
    """{piece: solid} in the bin frame with the lens axis at (cx, cy), the ring's arms pressed in as the cup leaves them."""
    return {"lens_film_cap": Pos(cx, cy, 0) * cap(), "lens_film_ring": Pos(cx, cy, 0) * ring(turned, sprung=False)}


def print_pose(piece):
    """The cap stands on its square skirt; the ring lies on its top face, the film's pocket up."""
    s = cap() if piece == "lens_film_cap" else ring().rotate(Axis.X, 180)
    return Pos(0, 0, -s.bounding_box().min.Z) * s


def build():
    checks()
    return print_pose("lens_film_cap")


if __name__ == "__main__":
    for name, value, least in checks():
        print(f"{name}: {value:.2f} (at least {least:g})")
