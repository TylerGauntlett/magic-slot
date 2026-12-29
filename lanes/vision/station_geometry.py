#!/usr/bin/env python3
"""The photo station of ADR-0013 Amendment 1 in numbers: what the camera sees round the card, and how evenly two
strips in bay 1 light it (T-0208).

    python3 lanes/vision/station_geometry.py          # prints the tables ICD-06 section 1 and 1a quote; exits 1 if a check fails

Inputs are read from the files that own them (`cad/parts/pocket_study.py` is not importable without build123d, so
its four constants are parsed as text and checked against the twin's). Everything printed is [derived] from those
inputs; the light figures are [derived from assumed]: bare Lambertian line sources, no diffuser, no light bounced
off the walls, the model `simulation/camera/camera.py` uses. B-001 part A measures the real station.
"""
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "simulation", "twin"))
import movetime  # noqa: E402
import params as P  # noqa: E402


def _const(name):
    src = open(os.path.join(ROOT, "cad", "parts", "pocket_study.py")).read()
    return [float(v) for v in re.search(rf"^{name} *= *([0-9.]+)(?:, *([0-9.]+))?", src, re.M).groups() if v]


CARD_W, CARD_L = _const("CARD_W, CARD_L")            # 63.5 x 88.9: ICD-01's card
CLEAR, = _const("CLEARANCE")                         # 0.7 a side
LEAD_IN, = _const("LEAD_IN")                         # 2.5
LEAD_DEG, = _const("LEAD_ANGLE_DEG")                 # 30
POCKET_W, POCKET_L = CARD_W + 2 * CLEAR, CARD_L + 2 * CLEAR     # 64.9 x 90.3

LENS_Z = 30.0                                        # lens face [derived] ADR-0013 Amendment 1 (demo/components.json "camera")
LEVEL1 = P.PITCH_Z_MM                                # 100: underside of level 1
WALL_TOP = LEVEL1 + P.POCKET_WALL_TOP_MM             # 140.8
CARD_Z = WALL_TOP + P.CARD_CLEARANCE_MM              # 142.8 [derived from assumed]
THROAT_Z = WALL_TOP - LEAD_IN / math.tan(math.radians(LEAD_DEG))   # 136.47: where the station pocket's (position 7's) narrow part ends
D = CARD_Z - LENS_Z                                  # 112.8 lens to card
TOL = 1.45                                           # mm off centre, each way: 0.75 placing budget + 0.7 in the feed tray (ADR-0013 Amendment 1)
WINDOW_WALL = 2.5                                    # mm of wall kept outside the gap (ICD-06 section 1a)
STRIP_X = 29.9                                       # strip centre from the axis (cad T-0061: 29.7 to 29.9)
STRIP_Z = 32.0                                       # strip face (cad T-0061)
STRIP_W = 5.0                                        # S-004
BAY_L = POCKET_L                                     # bay 1's length, 90.3
CUT = 25.0                                           # S-004 cuts every 25 mm
OFFSETS = (-2.0, 0.0, 0.9)                           # level 1's calibrated offset range (ICD-03 SET_LEVEL_OFFSET DZ, fw T-0128)
SENSOR_PX = (4608, 2592)                             # Camera Module 3, long x short side (ADR-0006)
VFOV_DEG = 41.0                                      # its vertical (short-side) field, standard lens (ADR-0006)


def px_per_mm(d):
    """Pixels per mm at the card plane, `d` mm from the lens: focal length from the 41 deg field, square pixels (T-0237).
    31.5 at 110 mm, ADR-0006's figure."""
    return SENSOR_PX[1] / (2 * d * math.tan(math.radians(VFOV_DEG / 2)))


def field(d):
    """(long, short) mm the sensor sees at the card plane: both sides from one px/mm, since the pixels are square."""
    return SENSOR_PX[0] / px_per_mm(d), SENSOR_PX[1] / px_per_mm(d)


def gap(card_z=CARD_Z, throat_z=THROAT_Z, lens_z=LENS_Z):
    """(across, along) mm between a centred card's edge and position 7's narrow edge, at the card plane, seen from the lens."""
    k = (card_z - lens_z) / (throat_z - lens_z)
    return POCKET_W / 2 * k - CARD_W / 2, POCKET_L / 2 * k - CARD_L / 2


def strip_points(length, n_len=61, n_wid=3):
    ys = np.linspace(-length / 2, length / 2, n_len)
    xs = np.linspace(-STRIP_W / 2, STRIP_W / 2, n_wid)
    return np.array([(sx * STRIP_X + x, y, STRIP_Z) for sx in (-1, 1) for x in xs for y in ys])


def irradiance(pts, normal, length, strips=(-1, 1)):
    """Light arriving at each point (N x 3) on a face with unit `normal`, from Lambertian strips facing +z."""
    s = strip_points(length)
    s = s[np.isin(np.sign(s[:, 0]), strips)]
    v = s[None, :, :] - pts[:, None, :]
    r = np.linalg.norm(v, axis=-1)
    cos_face = np.clip((v @ np.asarray(normal, float)) / r, 0, None)
    cos_strip = np.clip(-v[..., 2] / r, 0, None)
    return (cos_face * cos_strip / r ** 2).sum(axis=1) / len(s) * 2    # per unit of strip, both strips = 2


def card_light(length):
    xs, ys = np.linspace(-CARD_W / 2, CARD_W / 2, 33), np.linspace(-CARD_L / 2, CARD_L / 2, 45)
    g = np.array([(x, y, CARD_Z) for y in ys for x in xs])
    e = irradiance(g, (0, 0, -1), length).reshape(len(ys), len(xs))
    return e


def wall_light(length, long_wall=True):
    """Mean light on the part of position 7's wall the window shows (its top, just under the narrow edge), same units."""
    gx, gy = gap()
    half = (POCKET_W / 2, CARD_W / 2 + gx) if long_wall else (POCKET_L / 2, CARD_L / 2 + gy)
    z_low = LENS_Z + half[0] * D / (half[1] + WINDOW_WALL)            # the wall height seen at the window's outer edge
    zs = np.linspace(z_low, THROAT_Z, 9)
    if long_wall:
        pts = np.array([(POCKET_W / 2, y, z) for z in zs for y in np.linspace(-POCKET_L / 2, POCKET_L / 2, 31)])
        return irradiance(pts, (-1, 0, 0), length), z_low
    pts = np.array([(x, POCKET_L / 2, z) for z in zs for x in np.linspace(-POCKET_W / 2, POCKET_W / 2, 31)])
    return irradiance(pts, (0, -1, 0), length), z_low


# ---------------------------------------------------------------- the bridge across position 7's opening (T-0468)

def _bridge_section():
    """(y0, y1, thickness): the bar of ADR-0020 Amendment 1, from ICD-01 section 5's row, y from the lens axis."""
    src = open(os.path.join(ROOT, "docs", "interfaces", "ICD-01-mechanical.md")).read()
    y0, y1, t = map(float, re.search(r"a bridge across position 7's opening, Y_bin ([\d.]+) to ([\d.]+), ([\d.]+) mm thick", src).groups())
    rear = P.REAR_ROW_Y_BIN_MM                        # 145.5: the rear row's middle, where the lens is
    return y0 - rear, y1 - rear, t


def lit_past_bridge(pts, normal, length=75.0, y0=None, y1=None):
    """(without, with) the bar: the light at each point, `irradiance` with the strips' samples the bar hides taken out."""
    b0, b1, t = _bridge_section()
    y0, y1 = b0 if y0 is None else y0, b1 if y1 is None else y1
    s = strip_points(length, 151)
    v = s[None] - pts[:, None]
    r = np.linalg.norm(v, axis=-1)
    w = np.clip((v @ np.asarray(normal, float)) / r, 0, None) * np.clip(-v[..., 2] / r, 0, None) / r ** 2
    low, high = (pts[:, None, 1] + (z - pts[:, None, 2]) / v[..., 2] * v[..., 1] for z in (LEVEL1, LEVEL1 + t))
    hidden = (np.maximum(low, high) > y0) & (np.minimum(low, high) < y1)
    return w.sum(1) / len(s) * 2, (w * ~hidden).sum(1) / len(s) * 2


def bridge(offset=0.0, y0=None, y1=None):
    """What the bar does to the picture and to the light. `offset`: level 1's calibrated offset; y0, y1: another bar."""
    b0, b1, t = _bridge_section()
    y0, y1 = b0 if y0 is None else y0, b1 if y1 is None else y1
    d, under = D + offset, LEVEL1 + offset - LENS_Z
    xs, ys = np.linspace(-CARD_W / 2, CARD_W / 2, 33), np.linspace(-CARD_L / 2, CARD_L / 2, 91)
    full, left = (e.reshape(len(ys), len(xs)) for e in
                  lit_past_bridge(np.array([(x, y, CARD_Z) for y in ys for x in xs]), (0, 0, -1), y0=y0, y1=y1))
    c = full[len(ys) // 2, len(xs) // 2]
    side = irradiance(np.array([(x, y0, z) for z in np.linspace(LEVEL1, LEVEL1 + t, 5) for x in np.linspace(-32, 32, 31)]),
                      (0, -1, 0), 75.0).mean() / c
    below = irradiance(np.array([(x, y, LEVEL1) for y in np.linspace(y0, y1, 5) for x in np.linspace(-32, 32, 31)]),
                       (0, 0, -1), 75.0).mean() / c
    wall = lit_past_bridge(np.array([(x, POCKET_L / 2, z) for z in np.linspace(129, THROAT_Z, 9) for x in np.linspace(-32, 32, 31)]),
                           (0, -1, 0), y0=y0, y1=y1)
    f, focus = 4.74, d                                # focal length [verified in ADR-0006]; focused on the card
    blur_disc = f ** 2 * abs(under - focus) / (1.8 * under * (focus - f)) / f * (focus - f)       # mm at the card plane
    return dict(top=y0 * d / (under + t), under=y0 * d / under, far=y1 * d / under, side=side, below=below,
                evenness=(full.min() / full.max(), left.min() / left.max()), lost=1 - left / full, ys=ys,
                lost_all=1 - left.sum() / full.sum(), wall_lost=1 - wall[1].sum() / wall[0].sum(),
                blur_sigma=blur_disc / 4, light=full / full.max())


def level_of(light, reflects):
    """sRGB-like level of a surface, the card's white (0.85) at the card's centre being 230; gamma 2.2 [assumed]."""
    return 255 * min(1.0, (230 / 255) ** 2.2 * light * reflects / 0.85) ** (1 / 2.2)


def print_bridge():
    b = bridge()
    print("\n## The bridge across position 7's opening (ADR-0020 Amendment 1; drawn by T-0465)")
    print(f"in the picture, mm from the axis at the card plane: side face {b['top']:.2f} to {b['under']:.2f}, underside "
          f"{b['under']:.2f} to {b['far']:.2f}; its edge out of focus with a sigma of {b['blur_sigma']:.2f} mm")
    edge = CARD_L / 2 + gap()[1] + WINDOW_WALL
    for dz in OFFSETS:
        print(f"offset {dz:+.1f}: the bar starts {bridge(dz)['top'] - edge:.2f} mm outside the window ({edge:.2f} mm) of a perfectly placed calibration")
    print(f"light on it / card centre: side face {b['side']:.2f}, underside {b['below']:.2f}. It reads (side, underside): "
          + "; ".join(f"{n} {level_of(b['side'], r):.0f}, {level_of(b['below'], r):.0f}"
                      for n, r in (("black print", 0.05), ("mid-grey", 0.2), ("light grey", 0.3), ("white", 0.85))))
    at = {y: b["lost"][np.abs(b["ys"] - y).argmin()].mean() for y in (30, 32, 34, 36, 40, 44.4)}
    print("light lost across the card, by distance from its middle: " + ", ".join(f"{y} mm {100 * v:.0f} %" for y, v in at.items())
          + f"; worst spot {100 * b['lost'].max():.0f} %, whole card {100 * b['lost_all']:.1f} %, end wall behind it {100 * b['wall_lost']:.0f} %")
    print(f"darkest / brightest on the card: {b['evenness'][0]:.2f} without the bar, {b['evenness'][1]:.2f} with it")
    sys.path.insert(0, os.path.join(ROOT, "software", "recognition"))
    import synth                                      # the bar the tests draw has these figures typed: hold them to the sum
    s = synth.StationBridge()
    typed = [(s.top_mm, b["top"], .1), (s.under_mm, b["under"], .1), (s.far_mm, b["far"], .1), (s.blur_mm, b["blur_sigma"], .03),
             (s.side_level, level_of(b["side"], 0.2), 3), (s.under_level, level_of(b["below"], 0.2), 3)]
    same = all(abs(have - want) <= by for have, want, by in typed)
    print("synth.StationBridge holds these figures:", "yes" if same else "NO: correct it")
    return same and b["top"] > edge


# ---------------------------------------------------------------- what the card mirrors: the camera's pale flat cable (T-0474)

GLOSS, FOIL = 0.045, 0.6                              # share a card mirrors: a varnish of index 1.54 seen square on; a foil card [assumed]
PALE, MATTE, PLAIN_GLOSS = 0.85, 0.05, 0.04           # white cable; matte black print; what plain black PLA adds as a mirror (index 1.46) [assumed]
GREY = 0.3                                            # the grey print, at its lightest [assumed]
CARD_WHITE = 0.85


def _cad(path, name):
    return float(re.search(rf"^{name} *= *([0-9.]+)", open(os.path.join(ROOT, "cad", path)).read(), re.M).group(1))


def _cable_place():
    """(x0, x1, y0, y1, z) of the ribbon's top over bay 1's floor, mm from the lens axis, z in the bin: from the socket's edge to
    the far side of its lane. Its front end is taken to be the bay's front wall: 16 mm more than is drawn, so that the slot's
    place need not be known here."""
    lens, socket = _cad("parts/photo_station.py", "CABLE_LANE_X"), _cad("bought/camera_module3.py", "SOCKET_T")
    w = _cad("parts/photo_station.py", "CABLE_W")
    edge = _cad("bought/camera_module3.py", "BOARD_X") - _cad("bought/camera_module3.py", "LENS_FROM_FAR")
    back = LENS_Z - (_cad("bought/camera_module3.py", "OVERALL") - socket)               # the board's back, Z 21.45
    return edge, lens + w / 2, -BAY_L / 2, w / 2, back - socket / 2 + 0.15


def _patch(u, v):
    """Middles and area of a grid: u, v = (from, to, n)."""
    mid = lambda a, b, n: (np.arange(n) + 0.5) * (b - a) / n + a                          # noqa: E731
    g = np.array([(x, y) for x in mid(*u) for y in mid(*v)])
    return g, (u[1] - u[0]) * (v[1] - v[0]) / len(g)


def light_from_above(at):
    """Light at a point low in bay 1 on a face that looks up, over the light at the card's centre, by what sends it: the card
    (all white), position 7's walls, the underside of level 1's bin seen past bay 1's own walls. No strip shines on it: they
    stand higher and shine up. One bounce; the rails and the lens's cap, which take some of it away, are left out."""
    bay = _const_bay_top()
    half = (POCKET_W / 2, POCKET_L / 2)
    out = lambda p, q: (np.abs((p + (q - p) * ((bay - p[..., 2:3]) / (q[..., 2:3] - p[..., 2:3])))[..., :2]) <= half).all(-1)   # noqa: E731
    centre = irradiance(np.array([(0.0, 0.0, CARD_Z)]), (0, 0, -1), 75.0)[0]

    def sent(pts, normal, area, reflects, hidden=False):
        light = irradiance(pts, normal, 75.0)
        if hidden:                                    # bay 1's walls keep the strips' light off it, and hide it from the point
            s = strip_points(75.0, 31)
            light = light * np.array([out(s, np.broadcast_to(q, s.shape)).mean() for q in pts]) * out(np.broadcast_to(at, pts.shape), pts)
        v = pts - np.asarray(at, float)
        r = np.linalg.norm(v, axis=1)
        return (reflects * light * np.clip(v[:, 2] / r, 0, None) * np.clip(-(v @ np.asarray(normal, float)) / r, 0, None)
                / (math.pi * r ** 2)).sum() * area / centre
    g, a = _patch((-CARD_W / 2, CARD_W / 2, 24), (-CARD_L / 2, CARD_L / 2, 32))
    card = sent(np.c_[g, np.full(len(g), CARD_Z)], (0, 0, -1), a, CARD_WHITE)
    walls = 0.0
    for s in (-1, 1):
        g, a = _patch((-half[1], half[1], 24), (LEVEL1, THROAT_Z, 10))
        walls += sent(np.c_[np.full(len(g), s * half[0]), g], (-s, 0, 0), a, GREY)
        g, a = _patch((-half[0], half[0], 18), (LEVEL1, THROAT_Z, 10))
        walls += sent(np.c_[g[:, 0], np.full(len(g), s * half[1]), g[:, 1]], (0, -s, 0), a, GREY)
    g, a = _patch((-250, 250, 100), (-250, 250, 100))
    g = g[(np.abs(g) > half).any(1)]
    under = sent(np.c_[g, np.full(len(g), LEVEL1)], (0, 0, -1), a, GREY, hidden=True)
    return dict(card=card, walls=walls, under=under, all=card + walls + under)


def _const_bay_top():
    return P.POCKET_WALL_TOP_MM                       # 40.8: bay 1's own wall tops


def cable():
    """Where a glossy card shows the ribbon and how strongly, as a share of what the card's white sends to the lens. Both pass
    the lens's film alike (light a matt surface sends back has lost the strips' polarisation), so the crossed films take
    neither away and the share stands."""
    x0, x1, y0, y1, z = _cable_place()
    k = D / (D + CARD_Z - z)                          # the card is halfway to the ribbon's mirror image, about
    light = light_from_above((x0 / 2 + x1 / 2, 0.0, z))
    floor = light_from_above((x0 / 2 + x1 / 2, 0.0, 3.0))["all"]
    blur = 4.74 / 1.8 * (1 - k) / 4                   # sigma at the card plane: aperture x (image - focus) / image, over 4
    pale = PALE * light["all"] / CARD_WHITE
    plain = MATTE * floor / CARD_WHITE + PLAIN_GLOSS  # a glossy floor mirrors, at most, the lit white card itself
    return dict(x=(k * x0, k * x1), y=(k * y0, k * y1), z=z, scale=k, light=light, blur_sigma=blur, pale=pale, plain=plain,
                matte=MATTE * floor / CARD_WHITE, per_degree=2 * math.radians(1) * (CARD_Z - z) * k)


def shown(own, extra):
    """Level of a part of the card that reflects `own`, with `extra` (share of the card's white) mirrored on top."""
    return level_of(1.0, own + extra * CARD_WHITE)


def print_cable():
    c = cable()
    x0, x1, y0, y1, z = _cable_place()
    print("\n## The camera's flat cable (ADR-0013 Amendment 3): seen, and mirrored? (T-0474)")
    print(f"it lies at Z {z:.1f}, {LENS_Z - z:.1f} mm below the lens face, and the lens looks up: not in view")
    print(f"mirrored in a flat card: {c['x'][0]:.1f} to {c['x'][1]:.1f} mm across, {c['y'][0]:.1f} to {c['y'][1]:.1f} along (its true front end, y -29, "
          f"shows at {-29.2 * c['scale']:.1f}); {c['per_degree']:.1f} mm farther for each degree the card tilts; edge out of focus, sigma {c['blur_sigma']:.2f} mm")
    print(f"light on it, over the card's centre: {c['light']['all']:.3f} (card {c['light']['card']:.3f}, position 7's walls {c['light']['walls']:.3f}, "
          f"level 1's underside {c['light']['under']:.3f}); none straight from the strips")
    print("| What lies there | Its own light, share of the card's white | Mirrored by an ordinary card | by a foil card | A black (0.03) of 50 on the card reads, ordinary | foil |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name, own in (("the pale cable", c["pale"]), ("plain black PLA", c["plain"]), ("matte black", c["matte"])):
        print(f"| {name} | {own:.3f} | {GLOSS * own:.4f} | {FOIL * own:.4f} | {shown(.03, GLOSS * own):.0f} | {shown(.03, FOIL * own):.0f} |")
    print(f"card's white 230 with the cable on it: {shown(CARD_WHITE, GLOSS * c['pale']):.1f}; a black with nothing mirrored: {shown(.03, 0):.0f}")
    import synth
    m = synth.StationMirror()
    typed = [(m.x0_mm, c["x"][0], .1), (m.x1_mm, c["x"][1], .1), (m.y0_mm, c["y"][0], .1), (m.y1_mm, c["y"][1], .1),
             (m.light, GLOSS * c["pale"], .0005), (m.blur_mm, c["blur_sigma"], .03)]
    same = all(abs(have - want) <= by for have, want, by in typed)
    print("synth.StationMirror holds these figures:", "yes" if same else "NO: correct it")
    return same and z < LENS_Z and c["plain"] < c["pale"]


def main():
    global STRIP_Z
    ok = True
    gx, gy = gap()
    print(f"card {CARD_W} x {CARD_L}; position 7 (the station pocket) opening {POCKET_W:.1f} x {POCKET_L:.1f}; narrow edge at Z {THROAT_Z:.2f}; "
          f"card face Z {CARD_Z:.1f}; lens Z {LENS_Z:.1f}; lens to card {D:.1f} mm; {px_per_mm(D):.2f} px/mm")
    print("\n## The gap round the card (at the card plane, from the lens)")
    print(f"centred card: {gx:.2f} mm across, {gy:.2f} mm along, each side")
    print(f"card off centre by the tolerance {TOL}: {gx - TOL:.2f} to {gx + TOL:.2f} across, {gy - TOL:.2f} to {gy + TOL:.2f} along")
    print(f"off centre allowed before an edge is hidden: {gx:.2f} across, {gy:.2f} along; spare over the tolerance "
          f"{gx - TOL:.2f} and {gy - TOL:.2f}")
    ok &= gx > TOL and gy > TOL
    wx, wy = CARD_W / 2 + gx + WINDOW_WALL, CARD_L / 2 + gy + WINDOW_WALL
    fy, fx = (v / 2 for v in field(D))                # card's long side along the sensor's long side
    print(f"window (gap + {WINDOW_WALL} mm of wall): {2 * wx:.1f} x {2 * wy:.1f} mm at the card plane = card + "
          f"{gx + WINDOW_WALL:.2f} across, + {gy + WINDOW_WALL:.2f} along; field {2 * fy:.1f} x {2 * fx:.1f} (long x short)")
    ok &= wx < fx and wy < fy
    print(f"ICD-06's old window (card + tolerance + 2.5 = {TOL + 2.5:.2f} a side) would hold {TOL + 2.5 - gx:.2f} mm of "
          f"wall across and {TOL + 2.5 - gy:.2f} along: mostly gap")
    print("\n## Level 1's calibrated offset (the bin, its walls and the travel height move together; the lens does not)")
    for dz in OFFSETS:
        g = gap(CARD_Z + dz, THROAT_Z + dz)
        print(f"offset {dz:+.1f}: lens to card {D + dz:.1f} mm, {px_per_mm(D + dz):.2f} px/mm, "
              f"a flat card at {1000 / (D + dz):.2f} dioptres (the focus: bowed_focus.py), gap {g[0]:.2f} x {g[1]:.2f}")
        ok &= D + dz >= 100.0 and g[0] > TOL
    print("\n## Lowering the card into position 7's narrow part instead")
    down = CARD_Z - THROAT_Z
    print(f"down {down:.2f} mm or more: {2 * movetime.move_s(dz=down):.2f} s a card, "
          f"{2 * movetime.move_s(dz=down) * 100 / 60:.1f} min per 100; walls {CLEAR} mm from a centred card, the card "
          f"up to {TOL} off centre: it meets the lead-in whenever it is more than {CLEAR} off, "
          f"{100 * (1 - (CLEAR / TOL) ** 2):.0f} % of cards if the error is uniform each way")
    print("\n## Light from two strips at x = +-%.1f, Z %.1f (%.1f mm under the card)" % (STRIP_X, STRIP_Z, CARD_Z - STRIP_Z))
    h = CARD_Z - STRIP_Z
    print(f"each strip's mirror image on a glossy card: {STRIP_X * D / (D + h):.1f} mm from the centre (on the card: polarisers)")
    print("| Strip length | Darkest / brightest on the card | Where darkest | Corner / centre | Long wall / card centre | End wall / card centre |")
    print("| --- | --- | --- | --- | --- | --- |")
    rows = {}
    for length in (25.0, 50.0, 75.0, BAY_L):
        e = card_light(length)
        c = e[e.shape[0] // 2, e.shape[1] // 2]
        iy, ix = np.unravel_index(np.argmin(e), e.shape)
        where = ("corner" if ix in (0, e.shape[1] - 1) else "end middle") if iy in (0, e.shape[0] - 1) else "side"
        lw, zl = wall_light(length, True)
        ew, _ = wall_light(length, False)
        rows[length] = e.min() / e.max()
        print(f"| {length:.1f} mm{' (does not cut: 25 mm steps)' if length % CUT else ''} | {e.min() / e.max():.3f} | "
              f"{where} | {e[0, 0] / c:.3f} | {lw.mean() / c:.3f} ({lw.min() / c:.3f} to {lw.max() / c:.3f}) | "
              f"{ew.mean() / c:.3f} ({ew.min() / c:.3f} to {ew.max() / c:.3f}) |")
    # what the walls read in the picture: sRGB-like 2.2 gamma, a card's white (reflecting 0.85) at the centre exposed to 230
    lw, _ = wall_light(75.0, True)
    ew, _ = wall_light(75.0, False)
    c = (lambda e: e[e.shape[0] // 2, e.shape[1] // 2])(card_light(75.0))
    level = lambda light, refl: 255 * ((230 / 255) ** 2.2 * light * refl / 0.85) ** (1 / 2.2)
    print("walls in the picture, card white at 230 [assumed: gamma 2.2, card white reflects 0.85, grey print 0.2 to 0.3, white print 0.85]: "
          f"mid-grey {level(lw.mean() / c, 0.2):.0f} to {level(ew.mean() / c, 0.3):.0f}, "
          f"white {level(lw.mean() / c, 0.85):.0f} to {level(ew.mean() / c, 0.85):.0f}")
    print(f"longest piece that fits bay 1 ({BAY_L:.1f} mm) at {CUT:.0f} mm cuts: {CUT * math.floor(BAY_L / CUT):.0f} mm")
    ok &= rows[75.0] >= 0.70                           # B-001 A6 asks for no visible band: within about half a stop
    # the value that breaks it: the strip height at which the 75 mm pair falls under 0.70
    z0 = STRIP_Z
    for z in np.arange(z0, CARD_Z - 20, 2.0):
        STRIP_Z = float(z)
        if (lambda e: e.min() / e.max())(card_light(75.0)) < 0.70:
            print(f"evenness of the 75 mm pair falls under 0.70 when the strips are nearer than {CARD_Z - z:.0f} mm to the "
                  f"card (they are {CARD_Z - z0:.1f}; ADR-0006's 40 mm gave 0.37)")
            break
    STRIP_Z = z0
    print(f"power: 2 x 75 mm at 8 W/m = {2 * 0.075 * 8:.1f} W (budget 5 W, ADR-0005)")
    ok &= print_bridge()
    ok &= print_cable()
    print("\nchecks:", "ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
