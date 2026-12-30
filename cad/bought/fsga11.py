"""Schmalz FSGA 11 SI-55 M5-AG bellows suction cup, as bought (ADR-0026, T-0536): register row S-005.

Frame of the model: the cup's axis is z, the relaxed lip at z = -13 and the thread's end at z = +13, so the origin is the middle of the
26 mm the part is tall ("Height H 21.00" to the nut's shoulder, and "Thread length LG1 5.0" on top of it).

The maker's drawing is one for the whole family and not to scale (its H and LG1 disagree by a quarter), so what it does not print is
scaled off the maker's photograph on the same sheet, about 0.3 mm. "Dmax(S)" 13 is the bellows pressed flat; relaxed they are drawn slimmer.
Drawn relaxed in every frame: the page does not shorten it on a pile. Not drawn: the thread, lettering.
"""
from build123d import Axis, Circle, Cylinder, Plane, Polyline, Pos, RegularPolygon, extrude, make_face, revolve

SHEET = ("https://media.schmalz.com/MAM_Library/Dokumente/Datenblatt_Artikel/1/100/10010600086/"
         "12de301843bf_Datasheet_Article_10.01.06.00086_en-EN.pdf")

H = 21.0             # mm lip to the nut's shoulder      [verified: SHEET, 2026-12-30] "Height H 21.00 mm"
THREAD = (5.0, 5.0)  # mm M5, length                     [verified: SHEET, 2026-12-30] "Thread G1 M5-M", "Thread length LG1 5.0 mm"
BORE = 2.5           # mm                                [verified: SHEET, 2026-12-30] "Nominal diameter dn 2.50 mm"
HEX_AF = 7.0         # mm                                [verified: SHEET, 2026-12-30] "Key width SW1 7.0 mm"
LIP_D = 10.4         # mm                                [verified: SHEET, 2026-12-30] "Diameter Ds 10.4 mm"
MOUTH_D = 5.1        # mm the opening behind the lip     [verified: SHEET, 2026-12-30] "d2 5.1 mm"
D_MAX = 13.0         # mm pressed flat                   [verified: SHEET, 2026-12-30] "Diameter Dmax(S) 13.0 mm"
STROKE = 4.0         # mm                                [verified: SHEET, 2026-12-30] "Spring stroke Z 4.0 mm"
SLEEVE_TOP = 17.6    # mm over the lip: the silicone ends here, the nut shows above it; scaled off the photograph
# (diameter, height over the lip) of the relaxed silicone's outside, scaled off the photograph
OUTSIDE = [(LIP_D, 0.0), (11.0, 0.6), (8.2, 4.4), (8.2, 5.2), (11.7, 7.4), (11.5, 8.0), (10.0, 10.4), (10.9, 15.0), (10.9, 17.0), (10.3, SLEEVE_TOP)]
WALL = 0.9           # mm of silicone in the lip [assumed]
COLOUR = (0.88, 0.90, 0.90, 1.0)       # clear silicone, as the photograph shows; the page draws it solid
METAL = (0.76, 0.77, 0.79, 1.0)        # "Nipple material Aluminum"

ENVELOPE = (D_MAX, D_MAX, H + THREAD[1])
EVIDENCE = (f"{H:g} mm to the shoulder and {THREAD[1]:g} mm of M5 thread, lip {LIP_D:g}, {D_MAX:g} across when pressed, nut {HEX_AF:g} across flats, bore {BORE:g}, "
            f"stroke {STROKE:g} [verified: {SHEET}, 2026-12-30]; the bellows' outline scaled off the photograph on that sheet, about 0.3 mm. Not drawn: the thread")
Z0 = -ENVELOPE[2] / 2


def body():
    """The silicone: a turned outline, hollow behind the lip."""
    pts = [(0, 3.2), (MOUTH_D / 2, 3.0), (LIP_D / 2 - WALL / 2, 0.0)] + [(d / 2, z) for d, z in OUTSIDE] + [(0, SLEEVE_TOP)]
    face = make_face(Plane.XZ * Polyline(*pts, close=True))
    b = revolve(face, Axis.Z)
    return Pos(0, 0, Z0) * (b - Pos(0, 0, SLEEVE_TOP / 2) * Cylinder(BORE / 2, SLEEVE_TOP + 1))


def nipple():
    d, long = THREAD
    n = Pos(0, 0, SLEEVE_TOP) * extrude(RegularPolygon(HEX_AF / 2, 6, major_radius=False), H - SLEEVE_TOP)
    n += Pos(0, 0, H) * extrude(Circle(d / 2), long)
    return Pos(0, 0, Z0) * (n - Pos(0, 0, H) * Cylinder(BORE / 2, 2 * long + 10))


def bodies():
    return {"body": (body(), COLOUR), "nipple": (nipple(), METAL)}
