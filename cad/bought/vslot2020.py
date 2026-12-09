"""A generic 2020 V-slot aluminium section (ADR-0026), drawn for the bars the register buys: S-023, 1.5 m bars from
Printed Solid, cut into the track rails, the top rail and the mast (ADR-0027, C-127).

What this is, and is not (T-0134): the section is drawn from what two OTHER makers publish (Alux, Systeal), because
those pages give section figures and the register's seller's page was not read for them. It is the 2020 V-slot
section those two drawings agree on, not a measurement of S-023's bar. That S-023's bar has this section is
[assumed]; where the two makers' figures disagree (the centre hole) or neither states one, it says so. Run this file to
print the section's area against the makers' figures: that is the check on the dimensions nobody states.
"""
from build123d import Circle, Polygon, Pos, Rot, extrude

ALUX = "https://www.aluxprofile.com/aluminium-slot-profile-2020-v-slot/a3663?m=4257"
SYSTEAL = "https://www.systeal.com/en/profiles-20-series/1221-v-slot-aluminium-profile-20x20-6mm-slot.html"

SIZE = 20.0          # mm outside, square        [verified: ALUX, 2026-12-05] "20 mm x 20 mm"; SYSTEAL "20x20"
SLOT = 6.0           # mm slot opening            [verified: ALUX, 2026-12-05] "6 mm (tolerance -0/+0.3 mm)"; SYSTEAL "6 mm"
SLOT_DEPTH = 5.5     # mm face to slot floor      [verified: ALUX, 2026-12-05] "Slot Depth: 5.5 mm"
BORE = 4.2           # mm centre hole             [verified: SYSTEAL, 2026-12-05] "4,2 mm (for M5 thread)"; ALUX's bar has 5.5: it varies by maker
V_FACE = 9.16        # mm width of the V at the face, flanks at 45 degrees   [assumed] no page read states it
LIP = 1.8            # mm face to the underside of the lip                    [assumed] as cad/parts/bin_shell.py RAIL_LIP; no page states it
CAVITY = 11.0        # mm width of the cavity under the lips                  [assumed] as bin_shell.rail_body(); no page states it
CAVITY_WALL = 1.6    # mm of straight cavity wall before it tapers at 45 degrees to the floor   [assumed] leaves a 1.5 mm web between neighbouring slots
AREA_PUBLISHED = (162.1, 169.0)   # mm2 [verified: ALUX "162,10 [mm2]", SYSTEAL "169", 2026-12-05]
COLOUR = (0.78, 0.80, 0.82, 1.0)  # clear-anodised aluminium [verified: ALUX "silver-grey anodised", 2026-12-05]

EVIDENCE = (f"a generic 2020 V-slot section from two makers' drawings, not read from the register's bar (S-023), which is "
            f"[assumed] to match: outside {SIZE:g} mm, slot {SLOT:g} mm, slot depth {SLOT_DEPTH:g} mm [verified: {ALUX}, 2026-12-05]; "
            f"centre hole {BORE:g} mm [verified: {SYSTEAL}, 2026-12-05]; V {V_FACE:g} mm at the face, lip {LIP:g} mm, "
            f"cavity {CAVITY:g} mm [assumed]: no page read states them")


def _slot():
    """One slot, in a frame with the face on y = SIZE / 2 and the slot on x = 0: V mouth, neck, cavity, tapered floor."""
    f, v, s, c = SIZE / 2, V_FACE / 2, SLOT / 2, CAVITY / 2
    neck = v - s                                      # depth at which the 45 degree V reaches the slot width
    floor = c - (SLOT_DEPTH - LIP - CAVITY_WALL)      # half-width of the slot floor after the 45 degree taper
    pts = [(v, 0.01), (v, 0), (s, -neck), (s, -LIP), (c, -LIP), (c, -LIP - CAVITY_WALL), (floor, -SLOT_DEPTH)]
    pts = pts + [(-x, y) for x, y in reversed(pts)]
    return Polygon(*[(x, f + y) for x, y in pts], align=None)


def section():
    """The cross-section as a face in the XY plane, centred."""
    from build123d import Rectangle
    face = Rectangle(SIZE, SIZE) - Circle(BORE / 2)
    for k in range(4):
        face -= Rot(0, 0, 90 * k) * _slot()
    return face


def build(length, along="x"):
    """A bar `length` mm long with its minimum corner on the origin, lying along x (a rail) or standing along z."""
    bar = extrude(section(), length)                  # along +z, section centred on the axis
    bar = Pos(SIZE / 2, SIZE / 2, 0) * bar
    if along == "x":
        bar = Pos(0, SIZE, 0) * (Rot(0, 90, 0) * Rot(0, 0, 90) * bar)
        b = bar.bounding_box()
        bar = Pos(-b.min.X, -b.min.Y, -b.min.Z) * bar
    elif along != "z":
        raise ValueError(f"along must be 'x' or 'z', not {along!r}")
    return bar


if __name__ == "__main__":
    a = section().area
    print(f"section area {a:.1f} mm2; makers publish {AREA_PUBLISHED[0]} and {AREA_PUBLISHED[1]} mm2")
