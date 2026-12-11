"""MGN7H miniature linear rail and carriage (LDO MGN7H-1R-150, preload Z1), as bought (ADR-0026; ADR-0016 Amendment 3, C1).

Two bodies, because one moves: the rail and the carriage. Frame of both, upright as the catalogue draws them: the
rail's foot on z = 0, its length along y from y = 0, its centre on x = 0; the carriage centred on y = 0. Turn both
upside down (Rot(0, 180, 0)) to hang them under the beam, as the machine does.
Sizes are HIWIN's for an MGN7H; that LDO's rail has them is [assumed] (T-0164 review).
"""
from build123d import Align, Box, Pos

CAT = "https://s3.amazonaws.com/www.motionusa.com/hiwin/2025/MG Series-2025.pdf"
CAT23 = "https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf"   # same figures, p. 97 and 99
H, H1 = 8.0, 1.5                       # mm assembly height; carriage underside above the rail foot [verified: CAT p. 88, 2026-12-05]
RAIL_W, RAIL_H = 7.0, 4.8              # mm [verified: CAT p. 88, 2026-12-05]
BLOCK_W, BLOCK_L = 17.0, 30.8          # mm [verified: CAT p. 88, 2026-12-05]
RAIL_L = 150.0                         # mm [verified: https://west3d.com/products/mgn7h-1r-150-linear-rails-with-carriages, 2026-12-05]
HOLE_PITCH = 15.0                      # mm rail's M2 holes [verified: CAT p. 88, 2026-12-05]
CBORE_D, CBORE_H = 4.2, 2.3            # mm counterbore of a rail hole, D x h [verified: CAT p. 88 and CAT23 p. 99, 2026-12-11] (T-0202)
THRU_D = 2.4                           # mm a rail hole's through bore, d [verified: CAT p. 88, 2026-12-11]
HOLE_END = 5.0                         # mm E, the catalogue's end distance; beam_root.py centres the ten holes (7.5 each end) [verified: CAT p. 88, 2026-12-11]
RAIL_BOLT = "M2 x 6"                   # the catalogue's rail bolt [verified: CAT p. 88, 2026-12-11]; CAT23 p. 99 says M2 x 8. Both assume
                                       # a deep tapped base: the beam is a 2.38 mm flat, so beam_root.py uses M2 x 5 and checks it
CAR_B, CAR_C = 12.0, 13.0              # mm the carriage's four holes, across x by along y [verified: CAT p. 88, 2026-12-11] (C is MGN7H's)
CAR_THREAD, CAR_THREAD_L = 2.0, 2.5    # M2, 2.5 mm of thread (M x l) [verified: CAT p. 88 and CAT23 p. 97, 2026-12-11]
GROOVE = (1.0, 1.2)                    # mm ball groove on each side of the rail, depth x height [assumed]
CHANNEL = 0.1                          # mm drawn between rail and carriage, so the two bodies do not share volume [assumed]
COLOUR = (0.66, 0.67, 0.70, 1.0)       # stainless steel [assumed]
EVIDENCE = (f"MGN7H: H {H:g}, H1 {H1:g}, rail {RAIL_W:g} x {RAIL_H:g} mm, carriage {BLOCK_W:g} x {BLOCK_L:g} mm, M2 holes at "
            f"{HOLE_PITCH:g} mm [verified: {CAT}, p. 88, 2026-12-05]; counterbore {CBORE_D:g} x {CBORE_H:g}, carriage holes "
            f"{CAR_B:g} x {CAR_C:g} M2 x {CAR_THREAD_L:g} [verified: {CAT}, p. 88, 2026-12-11], HIWIN's sizes; LDO's part, Z1 preload, 150 mm "
            f"[verified: https://www.onetwo3d.co.uk/product/ldo-linear-rails-mgn7h, 2026-12-05]; that LDO's rail has HIWIN's sizes [assumed]")
RAIL_ENVELOPE = (RAIL_W, RAIL_L, RAIL_H)
BLOCK_ENVELOPE = (BLOCK_W, BLOCK_L, H - H1)


def rail():
    """The rail with its two ball grooves. Its counterbored M2 holes are not drawn: ten of them took the mesh over the
    60 kB a bought part may take (ADR-0026 decision 6); beam_root.py places the screws by HOLE_PITCH."""
    r = Box(RAIL_W, RAIL_L, RAIL_H, align=(Align.CENTER, Align.MIN, Align.MIN))
    for s in (-1, 1):
        r -= Pos(s * (RAIL_W / 2 - GROOVE[0] / 2), RAIL_L / 2, RAIL_H - 1.5) * Box(GROOVE[0], RAIL_L + 1, GROOVE[1])
    return r


def carriage():
    c = Pos(0, 0, H1) * Box(BLOCK_W, BLOCK_L, H - H1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return c - Box(RAIL_W + 2 * CHANNEL, BLOCK_L + 1, RAIL_H + CHANNEL, align=(Align.CENTER, Align.CENTER, Align.MIN))
