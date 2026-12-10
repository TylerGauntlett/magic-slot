"""Lee Spring CI 010D 13 S316 compression spring, as bought (ADR-0026). Register row S-016.

One body: the coiled wire, at its free length, axis along z, centred on the origin. It moves by getting shorter: the
page scales it along its axis to the length the twin's state gives and keeps its fixed end where it is (a uniform
scale also thins the wire a little across the coils; at 0.25 mm wire nobody sees it).

Written as a mesh, not a build123d sweep: a swept helix of 25 coils tessellates to several hundred kilobytes, over the
60 kB a bought part may take (ADR-0026 decision 6). The mesh is the wire's centre line, a helix with one closed coil at
each end (the page says "Squared" ends), carrying a five-sided tube of the wire's diameter.
Not drawn because no page read gives it: the wind direction ("Factory Option"; drawn right-handed).
"""
import math

PAGE = "https://www.leespring.com/compression-specific/291511"

OD = 3.05            # mm outside diameter          [verified: PAGE, 2026-12-05] "Outside Diameter 0.12 inch / 3.05 mm"
WIRE = 0.25          # mm wire diameter              [verified: PAGE, 2026-12-05] "Wire Diameter 0.01 inch / 0.25 mm"
FREE = 38.1          # mm free length                [verified: PAGE, 2026-12-05] "Free Length 1.5 inch / 38.1 mm"
SOLID = 6.93         # mm solid height               [verified: PAGE, 2026-12-05] "Solid Height 0.273 inch / 6.93 mm"
RATE = 0.07          # N/mm                          [verified: PAGE, 2026-12-05] "Spring Rate 0.4 lb/inch / 0.07 N/mm"
TOTAL_COILS = 25.48  #                               [verified: PAGE, 2026-12-05] "Total Coils 25.48", "Active Coils 23.48", "Ends: Squared"
ACTIVE_COILS = 23.48
HOLE = 3.18          # mm, the bore it works in      [verified: PAGE, 2026-12-05] "Hole Diameter 0.125 inch / 3.18 mm"
ROD = 2.34           # mm, the pin it works over     [verified: PAGE, 2026-12-05] "Rod Diameter 0.092 inch / 2.34 mm"
SEGMENTS = 10        # facets per coil of the centre line   a drawing choice: 10 keeps the mesh under the budget
SIDES = 5            # facets round the wire                a drawing choice
COLOUR = (0.78, 0.79, 0.80, 1.0)        # passivated 316 stainless

ENVELOPE = (OD, OD, FREE)
EVIDENCE = (f"{OD:g} mm outside, {WIRE:g} mm wire, {FREE:g} mm free, {SOLID:g} mm solid, {RATE:g} N/mm, {TOTAL_COILS:g} coils "
            f"({ACTIVE_COILS:g} active), squared ends, for a {HOLE:g} mm bore or a {ROD:g} mm pin [verified: {PAGE}, 2026-12-05]. "
            f"Not drawn: the wind direction (a factory option; drawn right-handed)")


class Mesh:
    """Just enough of a build123d shape for cad/assembly.py's glTF writer: tessellate() and bounding_box()."""

    class _V:
        def __init__(self, x, y, z):
            self.X, self.Y, self.Z = x, y, z

    def __init__(self, verts, tris):
        self.verts, self.tris = [self._V(*v) for v in verts], tris

    def tessellate(self, *_):
        return self.verts, self.tris

    def bounding_box(self):
        lo = self._V(*(min(getattr(v, a) for v in self.verts) for a in "XYZ"))
        hi = self._V(*(max(getattr(v, a) for v in self.verts) for a in "XYZ"))
        return type("BB", (), {"min": lo, "max": hi})()


def _centre_z(t):
    """Height of the centre line after t coils: a closed coil (pitch = wire) at each end, the active coils between."""
    dead = (TOTAL_COILS - ACTIVE_COILS) / 2
    pitch = (FREE - WIRE - 2 * dead * WIRE) / ACTIVE_COILS
    if t <= dead:
        return WIRE / 2 + t * WIRE
    if t <= dead + ACTIVE_COILS:
        return WIRE / 2 + dead * WIRE + (t - dead) * pitch
    return WIRE / 2 + dead * WIRE + ACTIVE_COILS * pitch + (t - dead - ACTIVE_COILS) * WIRE


def body():
    """The spring at its free length, axis z, centred on the origin. Ends capped so the tube is closed."""
    r = (OD - WIRE) / 2
    n = int(round(TOTAL_COILS * SEGMENTS))
    verts, tris = [], []
    for i in range(n + 1):
        t = TOTAL_COILS * i / n
        a = 2 * math.pi * t
        c = (r * math.cos(a), r * math.sin(a), _centre_z(t) - FREE / 2)
        radial, up = (math.cos(a), math.sin(a), 0.0), (0.0, 0.0, 1.0)      # the wire's cross-section, near enough square to the helix
        for k in range(SIDES):
            b = 2 * math.pi * k / SIDES
            u, w = math.cos(b) * WIRE / 2, math.sin(b) * WIRE / 2
            verts.append((c[0] + radial[0] * u, c[1] + radial[1] * u, c[2] + w))
        if i:
            p, q = (i - 1) * SIDES, i * SIDES
            for k in range(SIDES):
                k1 = (k + 1) % SIDES
                tris += [(p + k, p + k1, q + k1), (p + k, q + k1, q + k)]
    last = n * SIDES
    for k in range(1, SIDES - 1):
        tris += [(0, k + 1, k), (last, last + k, last + k + 1)]
    return Mesh(verts, tris)


def moves():
    """The coil is scaled along its axis to the length the twin's state gives (cad/bought/__init__.py `loose()`)."""
    return {"body": {"axis": [0, 0, 1], "free_mm": FREE, "solid_mm": SOLID,
                     "why": "scaled along its axis to the length the twin's state gives, between solid and free [verified lengths]"}}


def bodies():
    return {"body": (body(), COLOUR)}


if __name__ == "__main__":
    m = body()
    bb = m.bounding_box()
    print(f"S-016: {len(m.verts)} vertices, {len(m.tris)} triangles, about {12 * len(m.verts) + 12 * len(m.tris)} bytes; "
          f"box {[round(getattr(bb.max, a) - getattr(bb.min, a), 3) for a in 'XYZ']}")

