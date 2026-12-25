"""The two cable drag chains as bought (ADR-0026, T-0406, T-0423): bridge type, black nylon, links that open along the outer radius.

  CHAINS["10x10"]  register row S-039, the track loop: igus E2.10.10.018.0, 10 x 10 mm inside, R18
  CHAINS["7x7"]    register row S-083, the mast loop: igus E04.07.015.0, 7 x 7 mm inside, R15

Height is across the bend (the radius lies in it), width is along the links' pins. Both are drawn at the outside and the pitch of the
chain in the register (T-0445; T-0406 had drawn closed chains of the same inside). The links' outline is [assumed], and nothing in the
machine is screwed to a chain: cable ties hold every end, because no page read gives the end brackets' hole spacing.

Link's frame: pivot to pivot along x, centred on the origin; +y toward the inside of the bend; the pins along z.
"""
import math

from build123d import Polygon, Pos, extrude

IGUS10, IGUS7 = "https://www.igus.com/product/series-E2-10", "https://www.igus.com/product/series-E04"
TME10 = "https://www.tme.com/us/en-us/details/e2.10.10.018.0/cable-chains/igus/"
EZ25 = "https://blog.igus.ca/wp-content/uploads/2025/11/EZ-Chain-2025.pdf"      # igus's 2025 catalogue, series E04, E04.07.R
COLOUR = (0.13, 0.13, 0.14, 1.0)     # black [assumed: the chains read by T-0406 are]

CHAINS = {
    "10x10": {"inside": 10.0, "h": 15.0, "w": 17.4, "r": 18.0, "pitch": 20.0, "bom": "S-039",
              "evidence": f"inside 10 x 10 mm, bend R18, pitch 20 mm [verified: {IGUS10}, 2026-12-24]; 15 x 17.4 mm outside "
                          f"[verified: {TME10}, 2026-12-24]; the links' outline [assumed]"},
    "7x7": {"inside": 7.0, "h": 10.0, "w": 13.0, "r": 15.0, "pitch": 16.7, "bom": "S-083",
            "evidence": f"inside 7 x 7 mm, bend R15, pitch 16.7 mm [verified: {IGUS7}, 2026-12-24]; 10 x 13 mm outside "
                        f"[verified: {EZ25}, 2026-12-25]; the links' outline [assumed]"},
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
