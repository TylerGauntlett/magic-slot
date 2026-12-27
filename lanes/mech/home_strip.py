#!/usr/bin/env python3
"""The room for the card strip the X home switch is set with, and the hex key's way to the switch's two screws (T-0393).

The assembly guide sets the switch (chapter 18, "Slide the home switch until it clicks against the cart") with a strip of a Magic card,
10 mm wide, standing upright between the cart plate's left edge and the nib on the switch's stem, BEHIND the lever. A strip that also
covers the lever sets the switch one card late. T-0380 found the room once, by hand; this file holds it on every build, on the drawn
parts: the lever in front, the cart bridge and the lift's root block behind.

  room   the strip's plane, one card thick, from the nib's face to the plate's edge. Everything drawn that enters it takes its y away;
         what is left behind the lever, and still in front of the nib and the plate, must take the strip with `HAND` to spare each side.
  key    a straight 4 mm bar from in front of the track rail to each screw's head, the strip standing in its place, must meet nothing.

Each is asked with the switch at both ends of its slots and in the middle, and with the lift at its lowest and at every height above.

    python3 lanes/mech/home_strip.py          the room and the ways, as drawn; needs build123d
    python3 lanes/mech/home_strip.py --test   the same, and that the check bites (planted faults)

Geometry only: whether a hand finds the place is for the first build. Frame: the bin frame of ICD-01. Run by cad.yml.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "parts"))
import _xhome as X               # noqa: E402
import beam_root as BR           # noqa: E402
import bin_shell as B            # noqa: E402
import cart_bridge as CB         # noqa: E402
import retriever_envelope as R   # noqa: E402
from build123d import Pos        # noqa: E402

S = X.S
STRIP_W = 10.0                                 # mm the strip's width [assumed design value]: release/guide/ASSEMBLY.md, tools table
CARD_L = S.CARD_L                              # 88.9 mm: it is cut as long as the card
CARD_T = S.HOME_NIB                            # 0.305 mm [verified: simulation/twin/params.py, a card's thickness]
HAND = 0.5                                     # mm to spare on each side of the strip, at least [assumed design value]
NIP = (S.XH_NIB_X, S.XH_NIB_X + CARD_T)        # x of the strip's two faces, the stem unbent
MAST = NIP[1] - R.CART["cart plate"][0]        # the mast's x with the plate's edge on the strip
Z = (S.FLOOR_Z, S.CART_PLATE_Z[0] + CARD_L)    # from standing on the floor to held as high as the plate still nips it
SHIFTS = (-S.XH_SLOT, 0.0, S.XH_SLOT)
KEY_FROM = 60.0                                # mm y the key's bar starts at: in front of the plate and the rail, as _xhome.check() has it
EPS = 1e-3


def fixed():
    """What stands still: the drawn tower base with the stem, nib and stop post on it, the track rail, the switch's wires."""
    return {"tower base": Pos(-B.TOWER, 0, -B.BASE_H) * B.build_base_fit("tower"), "track rail": R.rail(B.TRACK_Y, R.TRACK_TOP - R.RAIL, 1),
            "switch's wires": X.wires()}


def riding():
    """What rides, the cart nipping the strip: the drawn bridge, the drawn root block with the lift at its lowest, and the envelope of
    everything on the cart and the lift, the lift's swept over its whole travel."""
    out = {"drawn cart bridge": CB.in_place(MAST)["cart_bridge"], "drawn root block, lift at its lowest": Pos(MAST, 0, R.B_MIN) * BR.root_block()}
    return {**out, **{n: R.solid(bx) for n, _, bx in X.rides(R, MAST) if n != "cart plate"}}


def _y(solid, y0=100.0, y1=B.Y_BACK):
    """[(y0, y1)] the solid takes from the strip's plane; the faces of nib and plate that nip the strip do not count."""
    cut = solid & B.box(NIP[0] + EPS, NIP[1] - EPS, y0, y1, *Z)
    return [(b.min.Y, b.max.Y) for b in (s.bounding_box() for s in cut.solids())] if cut is not None else []


def room(still, rides, shift=0.0):
    """(y0, what ends it in front, y1, what ends it behind) of the free stretch of the strip's plane at the nib, behind the lever."""
    nib = sum(S.XH_WEB_Y) / 2
    lo, hi = (R.CART["cart plate"][2], "the plate's front corner"), (R.CART["cart plate"][3], "the plate's rear corner")
    for n, s in {**still, **rides, **X.hardware(shift)}.items():
        for a, b in _y(s):
            if b <= nib:
                lo = max(lo, (b, n))
            elif a >= nib:
                hi = min(hi, (a, n))
            else:
                return nib, n, nib, n
    # The lever is what the strip must stay behind, wherever it stands along x: it moves through this plane as the switch is set.
    lo = max(lo, (X.hardware(shift)["lever"].bounding_box().max.Y, "lever"))
    return (*lo, *hi)


def keys(still, rides, strip_y):
    """[(screw, switch's place, what is in the way)]; empty when a key reaches both screws from the front at every setting."""
    strip = B.box(*NIP, *strip_y, *Z)
    bad = []
    for shift in SHIFTS:
        hw = X.hardware(shift)
        for name, z in zip(("upper", "lower"), X.HOLES_Z):
            bar = X._cyl_y(S.XH_DATUM_X + shift, z, KEY_FROM, S.XH_CASE_Y[0] - X.M2["head_k"], X.DRIVER_D)
            plate = R.solid(R._shift(R.CART["cart plate"], MAST))
            other = "lower" if name == "upper" else "upper"
            for n, s in {**still, **rides, "cart plate": plate, "strip": strip, "lever": hw["lever"], f"{other} screw": hw[f"{other} screw"]}.items():
                if B._common(bar, s) > EPS:
                    bad.append((name, shift, n))
    return bad


def check(still, rides):
    """(ok, lines)"""
    lines, ok, least = [], True, None
    for shift in SHIFTS:
        got = room(still, rides, shift)
        free = got[2] - got[0]
        ok &= free >= STRIP_W + 2 * HAND
        least = got if least is None or free < least[2] - least[0] else least
    y0, front, y1, back = least
    free = y1 - y0
    lines.append(f"{'ok' if free >= STRIP_W + 2 * HAND else 'FAIL'}  strip's room behind the lever: y {y0:.2f} ({front}) to {y1:.2f} ({back}), {free:.2f} mm for a "
                 f"{STRIP_W:g} mm strip and {HAND:g} each side")
    mid = (y0 + y1) / 2
    grip = min(S.XH_WEB_Y[1], mid + STRIP_W / 2) - max(S.XH_WEB_Y[0], mid - STRIP_W / 2)
    worst = min(S.XH_WEB_Y[1], y1) - max(S.XH_WEB_Y[0], y1 - STRIP_W)
    lines.append(f"    the nib behind the strip: {grip:.2f} mm of its {S.XH_WEB_T:g} with the strip in the middle of its room, {worst:.2f} with it as far back as it goes (not judged)")
    bad = keys(still, rides, (mid - STRIP_W / 2, mid + STRIP_W / 2))
    ok &= not bad
    lines.append("ok  a 4 mm bar reaches both screws from the front, the strip in place, at both ends of the slots" if not bad else
                 "FAIL  no way for the key: " + "; ".join(f"{n} in the way of the {s} screw with the switch at {sh:+g}" for s, sh, n in bad))
    return ok, lines


def test(still, rides):
    """The check bites: each planted fault, by itself, turns it red, and for its own reason."""
    def red(want, still_=None, rides_=None):
        ok, lines = check({**still, **(still_ or {})}, {**rides, **(rides_ or {})})
        said = " ".join(ln for ln in lines if ln.startswith("FAIL"))
        assert not ok and want in said, f"planted {want!r}: {lines}"
    bridge, root = "drawn cart bridge", "drawn root block, lift at its lowest"
    red(bridge, rides_={bridge: Pos(0, -6.0, 0) * rides[bridge]})
    red(root, rides_={root: Pos(0, -3.0, 0) * rides[root]})
    red("tower base", still_={"tower base": still["tower base"] + B.box(-75.0, NIP[1], 192.0, 193.5, -30.0, -5.0)})      # the rear leg's face brought out to the nib
    red("way of the lower screw", rides_={bridge: rides[bridge] + B.box(-90.0, MAST - 32.0, 130.0, 134.0, -5.0, 0.0)})
    red("track rail in the way of the upper", still_={"track rail": B.box(-90.0, -60.0, 155.0, 175.0, -31.0, 4.0)})
    print("ok  the check bites (5 planted faults)")


def main(argv):
    still, rides = fixed(), riding()
    ok, lines = check(still, rides)
    print("\n".join(lines))
    if "--test" in argv:
        test(still, rides)
    print("home_strip: " + ("holds" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
