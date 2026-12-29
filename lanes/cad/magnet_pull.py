#!/usr/bin/env python3
"""Pull between the two 6 x 3 mm disc magnets of a cover pair, against the gap between them (T-0124).

    python3 lanes/cad/magnet_pull.py          print the table the finding quotes; fails if a cover would not hold

Why it exists: ADR-0018 gave the seats an envelope of "no more than 1.0 mm of plastic and air" between the two
magnets of a pair and assumed 2.5 N a pair. Drawn, the partner of every lid and back cover sits behind the 1.8 mm
lips of a 2020 rail slot (aluminium, which does nothing to a magnetic field: it counts as air), so the gaps are
about 2 mm. This script says what that costs.

Model: each magnet is a uniformly magnetised cylinder, replaced by two discs of magnetic surface charge +-M on its
end faces (M = Br / mu0); the force between two coaxial magnets is the sum of the four disc-to-disc Coulomb forces,
integrated numerically. It ignores demagnetisation and edge effects, which is why it is used for the *ratio* between
gaps and calibrated at contact against the seller's figure, not trusted for absolute newtons on its own.

THE MAGNETS' GRADE IS STATED HERE AND NOWHERE ELSE (T-0505): `GRADE` below. elec's cover_sensor.py (the reeds' fields),
mech's cover_check.py and section_check.py (the holds) and cad/assembly.py read it from this module. The seller's figure is
for the magnet he sells, so it is held to that grade's remanence (`SELLER_BR`), and every pull goes with BR squared.
"""
import math

import numpy as np

MU0 = 4e-7 * math.pi
D, T = 6.0e-3, 3.0e-3        # m: disc 6 x 3 mm [verified: https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets, 2026-12-05]
GRADE = "N48"                # S-041 as bought: change this one word and the fields and the pulls follow
BR_RANGE = {"N48": (1.37, 1.42),   # T [verified: https://supermagnete.de/eng/data_table.php, 2026-12-28]
            "N52": (1.42, 1.48)}   # T: lowest [verified: same page, 1.42 to 1.47]; highest [verified:
                                   # https://www.first4magnets.com/us/neodymium-magnet-information/grades-of-neodymium-magnets, 1.43 to 1.48, 2026-12-28]
BR_USED = {"N48": 1.40, "N52": 1.48}   # T the checks run at: N48 as ADR-0018's neighbour check (T-0126) [assumed]; N52 at its
                             # strong end, where a reed opens latest and a lid is hardest to lift
BR = BR_USED[GRADE]          # T: read when a pull or a field is worked out, so `magnet_grades.py` can sweep it
SELLER_PULL_N = 10.1         # N: one N48 magnet on thick steel, no gap, seller's calculation [verified: same page, 2026-12-05]
SELLER_BR = BR_USED["N48"]   # T: the remanence that figure is taken to be for (he sells N48) [assumed]
GRID = (20, 40)              # rings and points per ring on each disc: converged to 0.1 % from a 0.5 mm gap up
GRID_NEAR = (60, 120)        # finer, for the near-contact point used to calibrate (the coarse grid is wrong under 0.3 mm)
NEAR_MM = 0.1                # "contact" for the calibration: 0.1 mm, the recess of one seat

# Gaps between the two magnet faces as drawn in cad/parts/bin_shell.py (T-0124), mm
GAPS_DRAWN = {
    "back cover to its rail keeper": 2.1,   # 0.1 keeper skin clearance + 1.8 lip + 0 rail-to-boss + 0.1 + 0.1 seat recesses
    "lid plate to its rail keeper": 2.1,    # 0.1 + 1.8 lip + 0 lid on the rail top + 0.1 + 0.1
    "tower or cap lid to its boss": 1.0,    # 0.1 recess + 0.8 boss below the wall top + 0.1 recess
}
NEED_N = {"back cover to its rail keeper": 0.10, "lid plate to its rail keeper": 0.0, "tower or cap lid to its boss": 0.0}
# What a pair must hold [derived from assumed, ADR-0018]: a back cover fails below 0.10 N a pair (machine tipped 15
# degrees while turned round); a lid lies on the rail under its own weight, so its magnets only keep it from shifting.
MAX_LIFT_N = 15.0            # N: a cover must come off under this by hand (ADR-0018, proposed to qa as a pass mark) [assumed]
COVERS = {                   # cover: (its pairs, mass in g, whether its weight is lifted with it). The masses are the drawn covers'
                             # [derived: bin_shell.py's solids, PLA 1.24 g/cm3 assumed], a lid plate's and a back cover's the heavier
                             # one's (the starter's first column). Typed, because the scripts that read this file run without
                             # build123d; cad/tests/test_covers.py fails when one is over MASS_TOL_G off the drawing (T-0505)
    "lid plate": ("lid plate to its rail keeper", 316, True),
    "tower lid": ("tower or cap lid to its boss", 180, True),
    "cap lid": ("tower or cap lid to its boss", 109, True),
    "back cover (pulled back at its head)": ("back cover to its rail keeper", 152, False),
}
MASS_TOL_G = 2               # g: 0.02 N, under the last digit any page quotes


def _puller(n_r, n_t):
    """A function (gap_mm, br=None) -> attraction (N) between two coaxial magnets in the same orientation, of remanence
    `br` (T); without it, of the module's BR at the time of the call.

    The two discs of each pair get different grids (staggered by half a step round the ring) so that no two charge
    points coincide when the faces are close.
    """
    def grid(offset):
        r = (np.arange(n_r) + 0.5) / n_r * D / 2
        th = (np.arange(n_t) + offset) / n_t * 2 * math.pi
        rr, tt = np.meshgrid(r, th, indexing="ij")
        return (rr * np.cos(tt)).ravel(), (rr * np.sin(tt)).ravel(), ((D / 2 / n_r) * rr * (2 * math.pi / n_t)).ravel()
    x1, y1, a1 = grid(0.5)
    x2, y2, a2 = grid(0.0)
    rho2 = (x1[:, None] - x2[None, :]) ** 2 + (y1[:, None] - y2[None, :]) ** 2
    aa = a1[:, None] * a2[None, :]

    def disc(dz):          # axial force between two discs dz apart (repulsive positive), over the remanence squared
        return 1 / (4 * math.pi * MU0) * float(np.sum(aa * dz / (rho2 + dz * dz) ** 1.5))

    def pull(gap_mm, br=None):
        g, f = gap_mm / 1000.0, 0.0
        # A occupies [-T, 0], B [g, g + T]: A's top +M at 0, bottom -M at -T; B's bottom -M at g, top +M at g + T
        for za, qa in ((0.0, 1), (-T, -1)):
            for zb, qb in ((g, -1), (g + T, 1)):
                f += qa * qb * disc(zb - za)
        return -f * (BR if br is None else br) ** 2
    return pull


pair_pull = _puller(*GRID)


def steel_pull_n():
    """Pull of one magnet of today's BR on thick steel, no gap (N): the seller's figure, by the remanence squared."""
    return SELLER_PULL_N * (BR / SELLER_BR) ** 2


def table():
    """(the model at contact for the seller's magnet, the scale that brings it to his figure, [(gap, a pair's pull)] at BR).
    The scale does not move with BR; the pulls do."""
    contact = _puller(*GRID_NEAR)(NEAR_MM, SELLER_BR)
    scale = SELLER_PULL_N / contact
    rows = [(gap, pair_pull(gap) * scale) for gap in (0.4, 0.5, 1.0, 1.5, 2.0, 2.1, 2.5, 3.0, 4.0)]
    return contact, scale, rows


def take_off_n(scale=None):
    """Force in N to take each cover of COVERS off by hand: its two pairs, and its weight if it is lifted with them."""
    scale = scale if scale is not None else table()[1]
    return {cover: 2 * pair_pull(GAPS_DRAWN[pair]) * scale + (grams / 1000 * 9.81 if lifted else 0.0)
            for cover, (pair, grams, lifted) in COVERS.items()}


def main():
    contact, scale, rows = table()
    print(f"magnets: {GRADE}, {BR:.2f} T")
    print(f"model at {NEAR_MM} mm: {contact:.1f} N against the seller's {SELLER_PULL_N} N on steel; every figure below is "
          f"scaled by {scale:.2f} to the seller's")
    print("gap mm | pull of a pair, N")
    for gap, f in rows:
        print(f"{gap:6.1f} | {f:5.2f}")
    print(f"ADR-0018 assumed 2.5 N at 1.0 mm; the model gives {pair_pull(1.0) * scale:.1f} N there")
    ok = True
    for what, gap in GAPS_DRAWN.items():
        held = pair_pull(gap) * scale
        quarter = held / 4                                   # ADR-0018's own margin: a quarter, for skin, tolerance and glue
        print(f"{what}: gap {gap} mm, {held:.2f} N a pair; a quarter of that {quarter:.2f} N; needs {NEED_N[what]} N")
        ok &= quarter > NEED_N[what]
    for cover, force in take_off_n(scale).items():
        lifted = COVERS[cover][2]
        print(f"{cover}: {force:.1f} N to take off (two pairs{' and its weight' if lifted else ''}); at most {MAX_LIFT_N} N")
        ok &= force < MAX_LIFT_N
    if not ok:
        raise SystemExit("a cover pair holds less than it needs, or a cover takes too much force to take off")
    return scale


if __name__ == "__main__":
    main()
