"""How far a held card may hang, and what the peel posts alone may do to it (T-0471; TH-P16, B-002 step 38).

Two things, in the quantity B-002 step 38 reads: the relaxed cup lip's height less the card's UNDERSIDE's height, both over
the same plate. A flat card pressed on the lip reads one card's thickness, 0.3 mm. mech's budget counts that thickness
apart (ICD-01 section 4: lip 43.1 = wall top 40.8 + 2.0 + 0.3), so a reading is mech's "curl" plus 0.3.

  1. The room, from mech's own figures (`lanes/mech/lift_tolerance.py`): what a reading may be, case by case. PASS and
     PASS_IF_LEVELS_REACH are TH-P16's two marks; this script fails when mech's figures no longer hold them, and
     `release_checks.py` check 7 holds the pages to them.
  2. An ESTIMATE of what the posts do to a flat card: the bellows draws the card up past the post tips, so it bends over
     them and its long edges go down. Geometry of a thin elastic strip, two ways of holding its middle. It is not evidence:
     how far the bellows really closes against the card's stiffness is unknown, so it is swept. Step 38 measures it.

Every figure is [assumed] or derived from assumed. Run: python3 lanes/qa/held_card_hang.py   (exit 1 if a mark does not hold)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lanes" / "mech"))
import lift_tolerance as L  # noqa: E402  (runs nothing on import)

P = L.P
CARD_T = round(P.CARD_THICKNESS_MM, 1)      # 0.3: what ICD-01 section 4 puts in the lip's 43.1
READ_ERR = 0.10     # mm [assumed] two depth-rod readings, 0.05 each

# --- the marks (judgment calls of T-0471) ---------------------------------------------------------------------------
PASS = 1.2                      # mm: any tower ICD-01 allows
PASS_IF_LEVELS_REACH = 1.5      # mm: only when no level's offset came out at dz_max (the calibration was not clipped)

DRIVE = sum(v for _, v, _ in L.DRIVE)       # 0.372
NEED = sum(v for _, v, _ in L.NEED_DZ)      # 1.46, tower at its lowest
SHORT = max(0.0, NEED - P.LEVEL_DZ_MAX_MM)  # 0.56
LOW_OK = P.LEVEL_DZ_MAX_MM - (NEED - L.STACK_WC)    # how much lower the tower may stand before the offset is clipped


def held(mark, short):
    """`mark`, if a card that reads it still clears the wall tops with `short` of the lift unmade; else an error. Check 7 reads it."""
    if most_read(short, DRIVE) - READ_ERR < mark or most_read(short, L.LIFT_TOL_MM) < mark:
        raise ValueError(f"TH-P16: a card reading {mark:g} mm no longer clears the wall tops, by lift_tolerance.py's figures")
    return mark


def most_read(short, lift):
    """The largest step 38 reading that still clears the wall tops."""
    return P.CARD_CLEARANCE_MM + CARD_T - short - lift


# --- the posts --------------------------------------------------------------------------------------------------------
_head = (ROOT / "cad/parts/pick_head.py").read_text()       # read as text: importing it needs build123d


def _drawn(name):
    return [float(x) for x in re.findall(r"[\d.]+", re.search(rf"(?m)^{name} *= *([^#\n]*)", _head).group(1))]


SETBACKS, SPACING, STROKE, LIP_D = _drawn("SETBACKS"), _drawn("POST_SPACING")[0], _drawn("CUP_STROKE")[0], _drawn("CUP_LIP_D")[0]
CARD_HALF = 31.5                # mm half the card's short side, across which the posts stand [verified: ICD-01 section 2, 63 mm]


def flat_card_reading(setback, used, spacing=SPACING):
    """(least, most) reading at the middle of a flat card's long edge, the bellows closed by `used`. Past the posts the card is
    straight, at the slope it has there: 3 d / span with the middle free to bend, 1.5 d / arm with it held flat by the lip."""
    d = used - setback
    if d <= 0:
        return CARD_T - used, CARD_T - used
    tail, arm = CARD_HALF - spacing / 2, spacing / 2 - LIP_D / 2
    return tuple(d * k * tail - setback + CARD_T for k in (3 / spacing, 1.5 / arm))


def main():
    ok = True
    print("1. THE ROOM: the largest reading of step 38 that clears the wall tops (mm) [derived from assumed]")
    print(f"   lift: the drive's own terms {DRIVE:.2f} / the whole +-{L.LIFT_TOL_MM:g} ICD-01 allows; a reading may be {READ_ERR:g} out")
    for name, short in (("tower level with column 0, or higher (offset not clipped)", 0.0),
                        (f"tower up to {LOW_OK:.2f} lower (offset still not clipped)", 0.0),
                        (f"tower {L.STACK_WC:.2f} lower, the worst case (offset clipped, {SHORT:.2f} unmade)", SHORT)):
        print(f"   {most_read(short, DRIVE):.2f} / {most_read(short, L.LIFT_TOL_MM):.2f}  {name}")
    for name, mark, short in (("pass", PASS, SHORT), ("pass if every offset is under dz_max", PASS_IF_LEVELS_REACH, 0.0)):
        a, b = most_read(short, DRIVE) - mark - READ_ERR, most_read(short, L.LIFT_TOL_MM) - mark
        good = a >= 0 and b >= 0
        ok &= good
        print(f"   mark {mark:.1f} ({name}): {a:+.2f} left with the drive's terms and the reading's error, {b:+.2f} with the whole +-{L.LIFT_TOL_MM:g}: "
              f"{'ok' if good else 'FAIL'}")
    print("\n2. ESTIMATE, a FLAT card over the posts: reading at its long edge (mm), least to most; not evidence, step 38 measures it")
    for spacing in (SPACING, 40.0):
        print(f"   posts {spacing:g} mm apart{' (drawn)' if spacing == SPACING else ' (the most B-002 lets cad use)'}; bellows closed by")
        used = [1.0, 2.0, 3.0, STROKE]
        print("     set-back " + "".join(f"{u:>16.1f}" for u in used))
        for s in SETBACKS:
            cells = (flat_card_reading(s, u, spacing) for u in used)
            print(f"     {s:>8.0f} " + "".join(f"{f'{a:+.2f} to {b:+.2f}':>16}" for a, b in cells))
    print("   A card curled ends down adds up to the height of its arch.")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
