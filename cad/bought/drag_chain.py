"""The two cable drag chains as bought (ADR-0026, T-0406): bridge type, closed links, black nylon.

  CHAINS["10x10"]  register row S-039, the track loop: 10 x 10 mm inside, R18
  CHAINS["7x7"]    the mast loop (no register row yet, proposed to bom by T-0406): 7 x 7 mm inside, R15

Height is across the bend (the radius lies in it), width is along the links' pins. The sellers give the inside, the outside and
the bend; **none gives the pitch, the links' outline or the end connectors' holes** (finding T-0406), so the
pitch (igus's own 10 mm chain has 20 mm) and the outline here are [assumed] and nothing in the machine is screwed to a chain: cable ties hold every end.

Link's frame: pivot to pivot along x, centred on the origin; +y toward the inside of the bend; the pins along z.
"""
import math

from build123d import Polygon, Pos, extrude

VXB10 = "https://vxb.com/products/cnc-cable-drag-chain-10mm-by-10mm-inner-size-1-met"
LOWES10 = ("https://www.lowes.com/pd/Linder-Group-Inc-Drag-Chain-Cable-Carrier-Black-Plastic-Bridge-Type-1-Meter-10x10mm-"
           "Inner-Size-for-CNC-Router-Mill-3D-Printer-Includes-Extra-Connector/105529024")
VXB7 = "https://vxb.com/products/drag-chain-cable-carrier-for-3d-printers-and-cnc-m"
COLOUR = (0.13, 0.13, 0.14, 1.0)     # black [verified: VXB10 "Black Plastic", 2026-12-24]

CHAINS = {
    # The openable igus E2i.10.10.018.0 is 15 x 17.4 outside; the arm, the deck's slots and the lanes take it too.
    # S-039's own page gives no outside: 13.5 x 17.2 is the Linder Group's chain of the same inside; Grobotronics lists 14 x 17
    "10x10": {"inside": 10.0, "h": 13.5, "w": 17.2, "r": 18.0, "pitch": 20.0, "bom": "S-039",
              "evidence": f"inside 10 x 10 mm, bend R18 [verified: {VXB10}, 2026-12-24]; outside 13.5 x 17.2 mm is another seller's "
                          f"chain of that inside [verified: {LOWES10}, 2026-12-24], that S-039's is the same [assumed]; pitch 20 mm and "
                          "the links' outline [assumed]"},
    "7x7": {"inside": 7.0, "h": 10.0, "w": 13.3, "r": 15.0, "pitch": 15.0, "bom": None,
            "evidence": f"inside 7 x 7 mm, outside 10 x 13.3 mm, bend R15, 40 mm over the bend [verified: {VXB7}, 2026-12-24]; "
                        "pitch 15 mm and the links' outline [assumed]"},
}


def link(size, r=None):
    """One closed link, trimmed on its inner side so the links do not meet when the chain lies on radius `r` (its own by default)."""
    c = CHAINS[size]
    h, w, p, r = c["h"], c["w"], c["pitch"], r or c["r"]
    half = p / (2 * r)                                                 # half the angle between two links in the bend
    out = 0.47 * p
    inn = min(out, (r * math.cos(half) - h / 2) * math.tan(half) - 0.1)
    body = extrude(Polygon((-out, -h / 2), (out, -h / 2), (inn, h / 2), (-inn, h / 2), align=None), w)
    bore = extrude(Polygon((-p, -c["inside"] / 2), (p, -c["inside"] / 2), (p, c["inside"] / 2), (-p, c["inside"] / 2), align=None), c["inside"])
    return Pos(0, 0, -w / 2) * body - Pos(0, 0, -c["inside"] / 2) * bore
