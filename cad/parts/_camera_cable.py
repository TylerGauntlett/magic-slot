"""The camera's flat cable as a body, from the camera's socket to the Pi's (T-0274; ADR-0013 Amendment 3). Not a printed part.

The cable is a ribbon, and three things a centre line does not show decide its route:

  * **A flat cable turns in its own plane only by a 45 degree fold**, and that fold takes a flat 16 x 16 mm square. T-0269's line
    (17 mm down beside the board, then 4.5 mm across, then forward) has no place for the square.
  * **Its contacts are on opposite faces at its two ends** (the maker's drawing RP-008146: strip above and support tape below at
    one end, the other way round at the other), and each fold turns it over. So the route decides which way the contacts
    face at the Pi. They must face the HDMI side there (-x as the Pi lies) and the board at the camera.
  * **It should not be bent sharply**: every bend is `BEND_R` or more. The two folds cannot be, and are counted on their own.

The route: straight out of the socket at its own height, folded forward beside the camera (the foot of the strip rail is
set back for its edge, `photo_station.RAIL_RECESS`), forward 13 mm over the floor's slot, straight down through the slot
in front of y 128, forward under bin00 over the Pi, folded toward +x, and down into the socket. Nothing of it touches
bay 1's floor. Folding it on the floor instead, curled back under the board, fits too, but then the contacts face the wrong way
at the Pi (`contacts_at_pi()`, tests).

Frame: the bin frame of ICD-01, which bin00 and the wall share. `solid()` is what the manifest, the interference check, the
collision sweep and the page see; `check()` runs in every build of `bin_shell_cam`.
"""
import math

from build123d import Edge, Face, Solid, Vector, Wire

import photo_station as PH

W = PH.CABLE_W               # 16.0 mm [verified: RP-008146-DS-1, in photo_station.py]
T = 0.309                    # mm drawn thickness: the stiffened ends' [verified: https://pip-assets.raspberrypi.com/categories/786-raspberry-pi-camera-module-3/documents/RP-008146-DS-1-standard-camera-cable-200mm-reference-drawing.pdf,
                             # 2026-12-22, "Contact Header Thickness 0.309"]; between them it is 0.137 (0.027 conductor, two 0.055 films, same)
TAPE = 6.3 + 0.5             # mm support tape at each end, at its longest [verified: same, "6.300 ±0.50"]: stiff, must not be folded
INSERT = 4.0                 # mm of it inside a socket [assumed], as lanes/elec/scripts/pi_reach.py CSI_INSERT
LENGTH = 200.0               # mm the cable S-002 comes with [verified: same]
BEND_R = 4.0                 # mm least bend radius, on the centre line. No figure for RP-008146: its maker says only "don't bend it at a sharp angle"
                             # [verified: https://www.raspberrypi.com/quickstart/raspberry-pi-camera-module-3/, 2026-12-22]. 4 mm is what Molex
                             # qualifies a 1 mm pitch flat cable at (ICD-02 section 5), 13 times this one's stiffened thickness against
                             # the 6 to 10 times general guides ask of a cable that does not move; [assumed] here until B-001
FOLDS_MAX = 2                # 45 degree folds, pressed flat once at assembly and never opened: their own case, no radius [assumed] until
                             # B-001. Folded flat cable is a stock form of 1 mm pitch cable ("can be folded into different shapes", 90 degrees
                             # among them [verified: https://gct.co/flat-flexible-cable, 2026-12-22])
RUN_Z = -10.0                # mm the run under bin00: under its floor, over the Pi and its plugs [assumed design value]
PI_CSI = (64.0, 81.5, -37.0) # the Pi's camera socket, where the cable leaves it [derived: lanes/elec/scripts/pi_reach.py (PI_HOLES, RP-008343)];
                             # cad/tests/test_camera_cable.py holds it to that script
PI_CORNER_X = 70.5           # mm where the run turns down: past the socket, so the bend clears the fold; it leans back 16 degrees [assumed design value]
PI_STRAIGHT = 6.0            # mm straight above the socket [assumed design value]


def _v(axis, u, w, z):
    """A point of a ribbon that travels along `axis` ("x" or "y"): u along it, w across it."""
    return Vector(u, w, z) if axis == "x" else Vector(w, u, z)


def _flat(points, z):
    """A flat piece: the outline `points` (x, y) with its middle at height z."""
    return Solid.extrude(Face(Wire.make_polygon([Vector(x, y, z - T / 2) for x, y in points], close=True)), Vector(0, 0, T))


def _profile(axis, corners, w0, w1):
    """Straight pieces and `BEND_R` bends along the (u, z) polyline `corners`, w0 to w1 across. Returns (solids, length)."""
    across = _v(axis, 0, w1 - w0, 0)
    out, total, at = [], 0.0, corners[0]

    def straight(a, b):
        d = math.dist(a, b)
        assert d > -1e-9
        if d < 1e-6:
            return 0.0
        n = (-(b[1] - a[1]) / d * T / 2, (b[0] - a[0]) / d * T / 2)
        pts = [(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])]
        out.append(Solid.extrude(Face(Wire.make_polygon([_v(axis, u, w0, z) for u, z in pts], close=True)), across))
        return d

    for p, c, q in zip(corners, corners[1:], corners[2:]):
        a, b = [((c[k] - p[k]) / math.dist(p, c)) for k in (0, 1)], [((q[k] - c[k]) / math.dist(c, q)) for k in (0, 1)]
        turn = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
        cut = BEND_R * math.tan(turn / 2)
        s, e = (c[0] - a[0] * cut, c[1] - a[1] * cut), (c[0] + b[0] * cut, c[1] + b[1] * cut)
        assert (s[0] - at[0]) * a[0] + (s[1] - at[1]) * a[1] > -1e-9, f"no room for a {BEND_R} mm bend at {c}"
        assert (q[0] - e[0]) * b[0] + (q[1] - e[1]) * b[1] > -1e-9, f"no room for a {BEND_R} mm bend at {c}"
        total += straight(at, s) + BEND_R * turn
        side = 1 if a[0] * b[1] - a[1] * b[0] > 0 else -1
        o = (s[0] - a[1] * BEND_R * side, s[1] + a[0] * BEND_R * side)                   # the bend's centre
        mid = [(s[k] + e[k]) / 2 - o[k] for k in (0, 1)]
        dirs = [((x - o[0]) / BEND_R, (z - o[1]) / BEND_R) for x, z in (s, e)]
        dirs.insert(1, tuple(m / math.hypot(*mid) for m in mid))
        (i0, i1, i2), (o0, o1, o2) = ([_v(axis, o[0] + d[0] * r, w0, o[1] + d[1] * r) for d in dirs] for r in (BEND_R - T / 2, BEND_R + T / 2))
        ring = Wire([Edge.make_three_point_arc(i0, i1, i2), Edge.make_line(i2, o2), Edge.make_three_point_arc(o2, o1, o0), Edge.make_line(o0, i0)])
        out.append(Solid.extrude(Face(ring), across))
        at = e
    return out, total + straight(at, corners[-1])


def route(cx, cy, slot):
    """[(x, y, z)]: the whole centre line's corners, socket to socket. The part above bin00's underside is `photo_station.cable_route()`."""
    top = PH.cable_route(cx, cy, slot)
    x, y, _ = top[-1]
    return top[:-1] + [(x, y, RUN_Z), (x, PI_CSI[1], RUN_Z), (PI_CORNER_X, PI_CSI[1], RUN_Z - T),
                       (PI_CSI[0], PI_CSI[1], PI_CSI[2] + PI_STRAIGHT), PI_CSI]


def pieces(cx, cy, slot):
    """(solids, mm): the cable's pieces in place, in order, and the length of its centre line between the two sockets."""
    (x0, y0, z0), (x1, _, _), (_, y2, _) = PH.cable_route(cx, cy, slot)[:3]
    h, z1 = W / 2, z0 - T                                          # each fold lays the cable on its own other face
    xl, xr = x1 - h, x1 + h
    out = [_flat([(x0, y0 - h), (xr, y0 - h), (xl, y0 + h), (x0, y0 + h)], z0)]                  # out of the socket, to the fold
    ya = y0 - h - 0.5                                                                            # clear of the fold
    out.append(_flat([(xl, y0 + h), (xr, y0 - h), (xr, ya), (xl, ya)], z1))
    yb = PI_CSI[1] + h + 0.5
    down, d1 = _profile("y", [(ya, z1), (y2, z1), (y2, RUN_Z), (yb, RUN_Z)], xl, xr)            # over the slot, down, forward
    out += down
    yl, yh = PI_CSI[1] - h, PI_CSI[1] + h
    out.append(_flat([(xl, yb), (xr, yb), (xr, yl), (xl, yh)], RUN_Z))                           # to the second fold
    xa = xr + 0.2
    out.append(_flat([(xl, yh), (xr, yl), (xa, yl), (xa, yh)], RUN_Z - T))
    last, d2 = _profile("x", [(xa, RUN_Z - T), (PI_CORNER_X, RUN_Z - T), (PI_CSI[0], PI_CSI[2] + PI_STRAIGHT), (PI_CSI[0], PI_CSI[2])], yl, yh)
    return out + last, (x1 - x0) + (y0 - ya) + d1 + (yb - PI_CSI[1]) + (xa - x1) + d2


def solid(cx, cy, slot):
    """The cable as one body."""
    parts, _ = pieces(cx, cy, slot)
    out = parts[0].fuse(*parts[1:])
    return out if isinstance(out, Solid) else out.solids()[0] if len(out.solids()) == 1 else out


def length(cx, cy, slot):
    """mm of cable used: between the sockets, and in them."""
    return pieces(cx, cy, slot)[1] + 2 * INSERT


def contacts_at_pi(legs):
    """Which way the Pi end's contacts face, as a unit vector, for a cable that leaves the camera with its contacts toward the
    board (+z) and goes along `legs`, unit directions in order. A turn that keeps the ribbon's width is a bend; a turn in
    the ribbon's own plane is a 45 degree fold and turns the ribbon over. The contacts change face from end to end."""
    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    n, folds = (0, 0, 1), 0                                         # the camera end's contacts: "facing towards the camera" [verified: the maker's
    for a, b in zip(legs, legs[1:]):                                # quick start, as BEND_R]; its socket is on the board's back, under it
        if sum(p * q for p, q in zip(n, b)) == 0:                   # turns in its own plane
            n, folds = tuple(-v for v in n), folds + 1
        else:                                                       # bends about its width: the normal turns with it
            axis = cross(a, b)
            n = cross(axis, n)
    return tuple(-v for v in n), folds


LEGS = [(1, 0, 0), (0, -1, 0), (0, 0, -1), (0, -1, 0), (1, 0, 0), (0, 0, -1)]
PI_CONTACTS = (-1, 0, 0)     # toward the HDMI sockets, away from the USB end: "with the silver connectors facing the HDMI port" [verified:
                             # https://github.com/chapas/documentation/blob/master/usage/camera/README.md, 2026-12-22, a copy of the maker's guide];
                             # "blue side facing the Ethernet port" [verified: https://picamera.readthedocs.io/en/latest/quickstart.html, 2026-12-22]


def check(shell, cx, cy, slot, rule_y=128.0):
    """The build-time check, on solids (T-0274): `shell` is bin00 as built, in the bin frame. Raises on a wrong route, or on
    anything cut in bay 1's floor behind `rule_y` (ADR-0013 Amendment 1). Returns rows (name, value)."""
    import retriever_envelope as RE

    def common(a, b):
        c = a & b
        if c is None:
            return 0.0
        return sum(s.volume for s in c) if isinstance(c, (list, tuple)) else c.volume
    parts, run = pieces(cx, cy, slot)
    body = solid(cx, cy, slot)
    assert body.is_valid and len(body.solids()) == 1, "the camera cable is not one valid solid"
    # 1. bay 1's floor is whole behind the rule: no slot, no groove under it
    x0, x1, y0, y1 = cx - PH.OPEN_X + 0.1, cx + PH.OPEN_X - 0.1, rule_y, cy + PH.OPEN_Y - 0.1
    full = (x1 - x0) * (y1 - y0) * PH.FLOOR_T
    floor = common(shell, PH.box(x0, x1, y0, y1, 0.0, PH.FLOOR_T))
    assert abs(floor - full) < 1e-6 * full, f"{full - floor:.2f} mm3 is cut in bay 1's floor behind y {rule_y}, where the cart passes under it"
    # 2. the cable is in nothing: not in the bin, not in or under the floor behind the rule
    assert common(body, shell) < 1e-6, f"the camera cable shares {common(body, shell):.3f} mm3 with bin00"
    for s in parts:
        b = s.bounding_box()
        assert b.min.Z >= PH.FLOOR_T or b.max.Y <= rule_y, f"camera cable in or under the floor behind y {rule_y}: y to {b.max.Y:.2f}, z from {b.min.Z:.2f}"
    # 3. clear of everything the retriever sweeps, with and without a card
    for name, where, bx in RE.sweeps(True) + RE.sweeps(False):
        for s in parts:
            b = s.bounding_box()
            assert not (bx[0] < b.max.X and b.min.X < bx[1] and bx[2] < b.max.Y and b.min.Y < bx[3] and bx[4] < b.max.Z and b.min.Z < bx[5]), \
                f"the camera cable lies in the retriever's sweep: {name}, {where}"
    # 4. it can be plugged in: folds clear of the stiff ends, contacts the right way round, long enough
    facing, folds = contacts_at_pi(LEGS)
    assert facing == PI_CONTACTS and folds == FOLDS_MAX, (facing, folds)
    outside = TAPE - INSERT
    first = PH.cable_route(cx, cy, slot)[1][0] - W / 2 - PH.cable_route(cx, cy, slot)[0][0]
    assert first >= outside and PI_STRAIGHT >= outside, f"a fold or bend within the cable's stiff end: {first:.2f} mm from the socket, {outside:.2f} needed"
    used = run + 2 * INSERT
    assert used <= LENGTH - 10.0, f"the camera cable is too short: {used:.1f} mm of {LENGTH}"
    cart = min(v[2] for v in RE.CART.values())
    return [("camera cable, mm used of 200", round(used, 1)), ("camera cable, least bend radius, mm", BEND_R), ("camera cable, folds", folds),
            ("camera cable, first fold to the socket, mm", round(first, 2)), ("bay: slot's back edge in front of the cart's front, mm", round(cart - slot[3], 2))]
