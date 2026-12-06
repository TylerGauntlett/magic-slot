"""The lift's positioning tolerance at travel height, re-derived for the ADR-0016 retriever (T-0094).

ADR-0003 gave the lift +-2 mm "to enter a level", against 56.5 mm of headroom. Under ADR-0016 a travelling card
clears the wall tops by CARD_CLEARANCE_MM (2.0) and the beam band clears the bin above by LID_CLEARANCE_MM (1.9), so
+-2 mm touches something. This script sums what moves the lift away from its calibrated travel height, chooses a
tolerance, and checks it against both clearances, worst case and root-sum-square. It also sweeps the largest
unmeasured terms and prints the value at which each budget stops closing.

Nothing here is measured. Every term is [assumed] or carried from the document named beside it. Run:
    python3 lanes/mech/lift_tolerance.py         (exit 1 if a budget does not close)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))
import params as P  # noqa: E402

# --- the chosen tolerance -------------------------------------------------------------------------------------
LIFT_TOL_MM = 0.5   # +- at travel height, about the level's calibrated travel height (ICD-01 section 4, T-0094)

# --- what the drive itself contributes (these must fit inside LIFT_TOL_MM) -------------------------------------
# (name, +- mm, tag)
DRIVE = [
    ("zero across homes (TH-H4 spread 0.10 at the edge of its middle band, half of it)", 0.05,
     "[assumed] lanes/qa/thresholds.md TH-H4"),
    ("level offset measured by touch on the highest wall top (3 sd of TH-H2's 0.030)", 0.09,
     "[assumed] TH-H2; ICD-03 section 6 (d)"),
    ("T8 nut backlash, anti-backlash nut, arrival from either side", 0.10,
     "[assumed] ADR-0003 (anti-backlash nut)"),
    ("step position: 8 mm lead / 200 full steps = 0.04 mm, half of it", 0.02,
     "[derived] ADR-0003 (0.04 mm per full step)"),
    ("PLA bins against the steel screw, 10 K from calibration, over the 200 mm from the switch",
     (68e-6 - 12e-6) * 200 * 10, "[assumed] textbook expansion of PLA 68e-6/K and steel 12e-6/K"),
]

# --- what the structure adds on one side only -------------------------------------------------------------------
# Ceiling side: the bin above comes nearer than nominal, measured from the level's calibrated wall top.
CEILING = [
    ("bin above: its height over the wall top below it, 0.2 % of 59.2 mm (TH-C1)", 0.002 * 59.2, "[assumed] TH-C1"),
    ("stacking seat between two bins", 0.10, "[assumed]"),
    ("upper shelf sag after calibration, empty to full, with creep", 0.15,
     "[derived from assumed PLA] lanes/mech/findings/T-0093.md via lanes/fw/findings/T-0098.md"),
]
# Card side: what a held card needs below the cup lip plane besides the lift's own error. Curl and sag of the
# held card are what CARD_CLEARANCE_MM was set for; this script gives them what is left.
CARD_CURL_NEEDED_MM = 1.0   # [assumed] a held, unsleeved card's edge below the lip plane; B-002 informs (ADR-0016)


def budget(clearance, terms, label):
    used = LIFT_TOL_MM + sum(v for _, v, _ in terms)
    left = clearance - used
    rss = math.sqrt(LIFT_TOL_MM ** 2 + sum(v ** 2 for _, v, _ in terms))
    ok = left >= 0.0
    print(f"{label}: clearance {clearance:.2f}; lift +-{LIFT_TOL_MM:.2f} + others {used - LIFT_TOL_MM:.2f} "
          f"= {used:.2f} worst case, {rss:.2f} root-sum-square; left {left:.2f} mm  {'ok' if ok else 'FAIL'}")
    return ok, left


def main() -> int:
    ok = True
    drive_wc = sum(v for _, v, _ in DRIVE)
    drive_rss = math.sqrt(sum(v ** 2 for _, v, _ in DRIVE))
    print("Lift error at travel height after level calibration (+- mm):")
    for name, v, tag in DRIVE:
        print(f"  {v:5.3f}  {name}  {tag}")
    drv_ok = drive_wc <= LIFT_TOL_MM
    ok &= drv_ok
    print(f"  drive, worst case {drive_wc:.3f}, root-sum-square {drive_rss:.3f}, against the tolerance "
          f"+-{LIFT_TOL_MM}: {'ok' if drv_ok else 'FAIL'}")
    print()
    c_ok, c_left = budget(P.LID_CLEARANCE_MM, CEILING, "ceiling (beam band to the bin above)")
    k_ok, k_left = budget(P.CARD_CLEARANCE_MM, [("held card curl and sag", CARD_CURL_NEEDED_MM, "[assumed]")],
                          "card (held card to the wall tops)")
    ok &= c_ok and k_ok
    print()
    # What breaks it: the single value at which each side stops closing, others held.
    print("What breaks it (others held):")
    print(f"  lift tolerance above +-{min(P.LID_CLEARANCE_MM - sum(v for _, v, _ in CEILING), P.CARD_CLEARANCE_MM - CARD_CURL_NEEDED_MM):.2f} mm")
    print(f"  held card curl over {P.CARD_CLEARANCE_MM - LIFT_TOL_MM:.2f} mm below the lip plane "
          f"(then CARD_CLEARANCE_MM must grow, and the level pitch with it, or the curl is taken from LID_CLEARANCE_MM)")
    print(f"  shelf sag after calibration over {0.15 + c_left:.2f} mm (B-005)")
    print(f"  backlash over {0.10 + LIFT_TOL_MM - drive_wc:.2f} mm (B-002 stage 2): the drive alone leaves the tolerance")
    print()
    print("ADR-0003's +-2 mm against the same clearances: "
          f"ceiling {P.LID_CLEARANCE_MM - 2.0 - sum(v for _, v, _ in CEILING):+.2f}, "
          f"card {P.CARD_CLEARANCE_MM - 2.0:+.2f} before any curl: does not close")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
