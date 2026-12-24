"""The two cable drag chains as bought (ADR-0026, T-0406, T-0423): bridge type, black nylon, links that open along the outer radius.

  CHAINS["10x10"]  register row S-039, the track loop: igus E2.10.10.018.0, 10 x 10 mm inside, R18
  CHAINS["7x7"]    register row S-083, the mast loop: igus E04.07.015.0, 7 x 7 mm inside, R15

Height is across the bend (the radius lies in it), width is along the links' pins. `h`, `w` and `pitch` are what is DRAWN (T-0406, from
closed chains of the same inside); `bought` is what the sellers' pages give for the chain in the register (T-0423). They differ:

  10x10  1.5 mm higher and 0.2 mm wider than drawn; the same pitch. Everything drawn round it still takes it (finding T-0423)
  7x7    pitch 16.7 mm, drawn 15: the mast loop's foot has to stand 4 to 11 mm higher, with 11 links between the ends, not 13

The drawing follows in a cad task, together with what is checked against these figures: retriever_envelope.py (ML_*), mast_loop_foot.py,
tests/test_loops.py and lanes/mech's CHAIN_H. The links' outline is [assumed], and nothing in the machine is screwed to a chain: cable
ties hold every end, because no page read gives the end brackets' hole spacing.

Link's frame: pivot to pivot along x, centred on the origin; +y toward the inside of the bend; the pins along z.
"""
import math

from build123d import Polygon, Pos, extrude

LOWES10 = ("https://www.lowes.com/pd/Linder-Group-Inc-Drag-Chain-Cable-Carrier-Black-Plastic-Bridge-Type-1-Meter-10x10mm-"
           "Inner-Size-for-CNC-Router-Mill-3D-Printer-Includes-Extra-Connector/105529024")
VXB7 = "https://vxb.com/products/drag-chain-cable-carrier-for-3d-printers-and-cnc-m"
IGUS10, IGUS7 = "https://www.igus.com/product/series-E2-10", "https://www.igus.com/product/series-E04"
TME10 = "https://www.tme.com/us/en-us/details/e2.10.10.018.0/cable-chains/igus/"
TME7 = "https://www.tme.com/us/en-us/details/e04.07.018.0/cable-chains/igus/"      # the R18 version of the same 7 x 7 link
COLOUR = (0.13, 0.13, 0.14, 1.0)     # black [assumed: the chains read by T-0406 are]

CHAINS = {
    "10x10": {"inside": 10.0, "h": 13.5, "w": 17.2, "r": 18.0, "pitch": 20.0, "bom": "S-039",
              "bought": {"h": 15.0, "w": 17.4, "pitch": 20.0},     # [verified: TME10; pitch IGUS10, 2026-12-24]
              "evidence": f"inside 10 x 10 mm, bend R18, pitch 20 mm [verified: {IGUS10}, 2026-12-24]; drawn 13.5 x 17.2 mm outside, another "
                          f"chain of that inside [verified: {LOWES10}, 2026-12-24]; the one bought is 15 x 17.4 mm [verified: {TME10}, "
                          "2026-12-24]; the links' outline [assumed]"},
    "7x7": {"inside": 7.0, "h": 10.0, "w": 13.3, "r": 15.0, "pitch": 15.0, "bom": "S-083",
            "bought": {"h": 10.0, "w": 13.0, "pitch": 16.7},       # [verified: TME7 (R18 version); pitch IGUS7, 2026-12-24]
            "evidence": f"inside 7 x 7 mm, bend R15 [verified: {IGUS7}, 2026-12-24]; drawn 10 x 13.3 mm outside, another chain of that inside "
                        f"[verified: {VXB7}, 2026-12-24], with a pitch of 15 mm [assumed]; the one bought is 10 x 13 mm outside [verified: "
                        f"{TME7}, 2026-12-24, its R18 version] with a pitch of 16.7 mm [verified: {IGUS7}, 2026-12-24]; the links' outline [assumed]"},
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
