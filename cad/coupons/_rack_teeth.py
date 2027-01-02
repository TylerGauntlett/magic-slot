"""B-003 coupons TC-10 and TC-11 (T-0599): three teeth of the track rack, and the hook that hangs a weight from the tip of one.

Shared geometry and the weights; `rack_teeth.py` and `tooth_hook.py` are the two print files. Frame: origin at the tip corner the
weight hangs on (top tooth, upper flank); x along the rack, up when it hangs; y out of the teeth; z = 0 on the print plate, as the base prints.

How it loads the tooth as the pinion does:
  * **The teeth are `_rack.rack()`'s own**, on the base's own 3 mm floor, which also carries the lower edge of every tooth in the machine.
  * **It hangs itself.** One cord hole in each piece, both on one line through that tip corner, so the weight pulls along that line
    whatever the cords are tied to. Nothing is clamped and no angle is set by hand.
  * **The line leans LEAN = 25 degrees from the rack**, toward the curb. Square to the flank would be 20, the pinion's push without friction;
    5 more make the level nose touch the tip corner and nothing further in, for a print or a seat a few degrees off. `weight_n()` takes the
    lean into account: it gives the weight that stresses the root as the pinion's push does, so it is more than that push.
  * The nose is as wide as the pinion (10 mm), flush with the teeth's open face: 1 mm further from the floor than the pinion, so a little harsher.
  * Both pieces are strong enough with their skin alone, because they print with the base's settings: two walls and thin infill.
"""
import contextlib
import io
import math
import runpy
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Cylinder, GeomType, Plane, Polygon, Pos, chamfer, extrude, fillet, section

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "parts"))
import _rack as K  # noqa: E402

S = K.S
N_TEETH = 3
LEAN = 25.0                      # degrees [assumed design value] see above
FLOOR = 3.0                      # mm, the base's floor (`SHELL` in bin_shell.py; the test holds them together)
FACE_TOP = FLOOR + K.CURB_Z1_BIN - K.FLOOR_Z_BIN        # 16: the teeth's open face
TIP = K.tooth_half_width(K.TIP_Y)
X0 = -TIP - (N_TEETH - 0.5) * K.PITCH                   # the rack piece's lower end
CURB = K.CURB_Y0 - K.TIP_Y                              # -14: back of the curb
FOOT = K.ROOT_Y - K.TIP_Y                               # -2.25: floor of the gaps
END = 2.0                        # mm of plain curb below the last gap
CORD_D = 9.0                     # mm cord hole [assumed: a 4 to 5 mm cord doubled, or a small carabiner]
RING = 10.5                      # mm outside radius round it
UP, DOWN = 38.0, 27.0            # mm from the tip corner to the two cord holes
ARM_X = 14.0                     # the coupon's arm starts here: clear of the nose
EASE = 0.4                       # mm taken off the nose's two long edges, so a squashed first layer does not carry the load
HOOK_T = S.PIN_FACE + 2 * EASE   # 10.8: 10 mm of it bears, as wide as the pinion
MID_Z = FACE_TOP - HOOK_T / 2    # 10.6: the middle of the load, and of both cord holes
NOSE_IN, NOSE_OUT = -1.5, 1.0    # mm the nose reaches past the tips, and the hook's back stands off them
NOSE_H, SPINE, FOOT_X = 10.0, 25.0, -14.0
ARM_BACK = -20.0                 # back of the arm, 6 mm behind the curb's
WALL = 0.87                      # mm of skin: two walls of 0.42 and 0.45 mm [assumed: Bambu's 0.20mm Standard]
SKIN = 1.6                       # mm top and bottom skin together, 5 and 3 layers of 0.2 [assumed: the same]

_c, _s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
HOLE_UP, HOLE_DOWN = (UP * _c, UP * _s), (-DOWN * _c, -DOWN * _s)
_MIN = (Align.MIN, Align.MIN, Align.MIN)


def _box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=_MIN)


def _hole(at, t):
    return Pos(*at, t / 2) * Cylinder(CORD_D / 2, t + 2)


def teeth():
    """The rack's own piece, moved here. Its lower face stands on the floor."""
    return Pos(-X_TIP, -K.TIP_Y, 0) * K.rack(teeth=N_TEETH, base_h=-K.FLOOR_Z_BIN + FLOOR, shell=FLOOR)


X_TIP = (N_TEETH - 0.5) * K.PITCH + TIP                 # the loaded corner in the rack's own frame


def coupon():
    """TC-10. Prints as it stands here, teeth upright, no supports."""
    t = 2 * MID_Z
    x1 = X0 + N_TEETH * K.PITCH
    part = _box(X0 - END, x1, CURB, 0, 0, FLOOR) + teeth()
    part += _box(X0 - END, X0, CURB, FOOT, 0, FACE_TOP) + _box(x1, ARM_X, CURB, FOOT, 0, FACE_TOP)
    hx, hy = HOLE_UP
    arm = Polygon((ARM_X - 1, ARM_BACK), (ARM_X - 1, FOOT), (ARM_X + 3, FOOT), (hx - RING, hy), (hx - RING, hy + 1), (hx, hy + 1), (hx + RING, hy),
                  (hx + RING, hy - 6), (ARM_X + 18, ARM_BACK), align=None)
    part += extrude(arm, t, dir=(0, 0, 1)) + Pos(hx, hy, t / 2) * Cylinder(RING, t)
    part = (part - _hole(HOLE_UP, t)).clean()
    bend = [e for e in part.edges().filter_by(Axis.Z) if math.dist((e.center().X, e.center().Y), (ARM_X + 3, FOOT)) < 1e-3]
    assert len(bend) == 1, "the arm's inner corner is not where it was"
    return fillet(bend, 4.0)


def hook():
    """TC-11, seated on the tip corner. Lies flat to print: `on_plate()`."""
    u = lambda y: -y * _s / _c                          # the nose's underside: square to the pull, through the tip corner
    ys = NOSE_OUT + SPINE
    hx, hy = HOLE_DOWN
    out = Polygon((u(NOSE_IN), NOSE_IN), (NOSE_H, NOSE_IN), (NOSE_H, ys - 6), (NOSE_H - 6, ys), (hx - RING + 6, ys), (hx - RING, ys - 6), (hx - RING, hy),
                  (hx, hy - RING), (FOOT_X, hy - RING), (FOOT_X, NOSE_OUT), (u(NOSE_OUT), NOSE_OUT), align=None)
    part = extrude(out, HOOK_T, dir=(0, 0, 1))
    inner = [e for e in part.edges().filter_by(Axis.Z) if abs(e.center().Y - NOSE_OUT) < 1e-6]
    part = fillet([e for e in inner if e.center().X < -5], 3.0)
    part = fillet([e for e in part.edges().filter_by(Axis.Z) if abs(e.center().Y - NOSE_OUT) < 1e-6 and e.center().X > -5], 0.8)
    bears = [e for e in part.edges().filter_by(GeomType.LINE) if abs(e.center().Z - HOOK_T / 2) > 1 and -1.5 < e.center().X < 1.5 and NOSE_IN < e.center().Y < NOSE_OUT and e.length > 0.9]
    assert len(bears) == 2, f"{len(bears)} edges found under the nose, not 2"
    part = chamfer(bears, EASE)
    return Pos(0, 0, FACE_TOP - HOOK_T) * (part - _hole(HOLE_DOWN, HOOK_T))


def on_plate(part):
    b = part.bounding_box()
    return Pos(-b.min.X, -b.min.Y, -b.min.Z) * part


def stress(weight, lean=LEAN):
    """MPa at the tooth's root for `weight` N hung at the tip, `lean` degrees from the rack: section_check.py's sum for the pinion's push, at any lean."""
    a, b, t = math.radians(lean), S.RK_FACE, S.RK_ROOT
    arm = S.RK_H - S.RK_TIP * math.tan(a)
    return S.rk_corner() * weight * (math.cos(a) * arm / (b * t ** 2 / 6) - math.sin(a) / (b * t))


def weight_n(push):
    """The weight (N) that stresses the root as `push` N of the pinion along the wall does."""
    return S.rk_mpa(push) / stress(1.0)


def weights():
    """{what: (push along the wall in N, weight to hang in kg)} from section_check.py's own rows, run whole (about 10 s)."""
    with contextlib.redirect_stdout(io.StringIO()):
        g = runpy.run_path(str(ROOT / "lanes" / "mech" / "section_check.py"), run_name="__main__")
    push = {k: float(g[v]) / S.rk_mpa(1.0) for k, v in (("steady", "rk_steady"), ("blow", "rk_worst"))}
    return {k: (n, weight_n(n) / 9.81) for k, n in push.items()}


def skin_mpa(weight):
    """The most the two pieces' narrowest places carry with their skin alone (MPa), by place: bending off the pull's line, and the pull."""
    out = {}
    for name, x, y0, y1, t in (("coupon beside the nose", 2.0, CURB, FOOT, FACE_TOP), ("coupon at the arm", ARM_X + 3, ARM_BACK, FOOT, 2 * MID_Z),
                               ("hook at the nose", 0.0, NOSE_OUT, NOSE_OUT + SPINE, HOOK_T), ("hook at its foot", FOOT_X, NOSE_OUT, NOSE_OUT + SPINE, HOOK_T)):
        w = y1 - y0
        off = abs(x * _s / _c - (y0 + y1) / 2) * _c                     # from the pull's line to the section's middle
        z = WALL * t * w + SKIN * w ** 2 / 6
        out[name] = weight * (off / z + 1 / (2 * WALL * t + SKIN * w))
    return out


def picture(parts=None):
    """How the two pieces hang, seen from the teeth's open side, as SVG: cut through the middle of the hook, the pull straight down."""
    k, mx, my = 6.0, 290.0, 300.0                                       # px a mm, and where the tip corner stands
    a = math.radians(90 - LEAN)
    px = lambda x, y: (mx + k * (x * math.cos(a) - y * math.sin(a)), my - k * (x * math.sin(a) + y * math.cos(a)))
    shapes = []
    for part, colour in zip(parts or (coupon(), hook()), ("#c9c9c9", "#f0a860")):
        for face in section(part, section_by=Plane.XY.offset(MID_Z)).faces():
            d = ""
            for wire in [face.outer_wire(), *face.inner_wires()]:
                pts = []
                for e in wire.order_edges():
                    n = 1 if e.geom_type == GeomType.LINE else 24
                    pts += [e @ (i / n) for i in range(n)]
                d += "M" + " L".join("%.1f %.1f" % px(v.X, v.Y) for v in pts) + " Z "
            shapes.append(f'<path d="{d.strip()}" fill="{colour}" stroke="#222" stroke-width="1.5" fill-rule="evenodd"/>')
    top, low = px(*HOLE_UP), px(*HOLE_DOWN)
    r = k * CORD_D / 2 - 6
    cord = lambda x0, y0, x1, y1: f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="#1565c0" stroke-width="6" stroke-linecap="round"/>'
    say = lambda x, y, *lines: "".join(f'<text x="{x}" y="{y + 20 * i}">{t}</text>' for i, t in enumerate(lines))
    line = lambda x0, y0, x1, y1: f'<path d="M{x0} {y0} L{x1} {y1}" stroke="#222" stroke-width="1"/>'
    return "\n".join(['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 640" font-family="sans-serif" font-size="16">',
                      '<rect width="760" height="640" fill="#fff"/>', *shapes, cord(top[0], top[1] - r, top[0], 8), cord(low[0], low[1] + r, low[0], 628),
                      say(375, 24, "to the bar"), say(310, 620, "to the bucket"), say(520, 120, "rack_teeth (TC-10)", "hangs from its arm"),
                      say(20, 120, "tooth_hook (TC-11)", "its nose lies on the", "top tooth"), line(130, 168, mx - 3, my - 6),
                      say(520, 330, "the top tooth", "takes the weight;", "the two below it", "stay untouched"), line(514, 326, mx + 8, my + 5), "</svg>", ""])


if __name__ == "__main__":
    if "--picture" in sys.argv:                                         # the drawing in B-003 step 30
        (Path(__file__).parent / "rack_teeth.svg").write_text(picture(), encoding="utf-8")
        sys.exit()
    for what, (n, kg) in weights().items():
        print(f"{what}: {n:.1f} N along the wall, hang {kg:.2f} kg ({kg * 2.20462:.1f} lb); skin alone " + ", ".join(f"{k} {v:.1f} MPa" for k, v in skin_mpa(kg * 9.81).items()))
