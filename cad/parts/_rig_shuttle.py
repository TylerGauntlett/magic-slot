"""P-009, the shuttle of B-002's lift rig, with its key and spacers, and the piece of the input/output bin that stands on it (T-0619). For the bench only.

The lift of the rig goes up and down and nowhere else, so the pockets move: two test pockets (P-005) side by side on a plate that a hand slides along
the deck, from one stop to the other. Pocket A (left, the "first") is under the cup at the right stop, pocket B (right, the "second") at the left one.

  rig_shuttle     the plate, 4 mm, with low fences round two places and a grip in front, 70 mm away from the cup
  rig_key         screwed under it, runs in the deck's slot. Slot less key is the travel, and the travel is PITCH: one print sets each length
  rig_spacer_*    a strip with a tongue that drops into a notch in a fence. Pocket B's place is FILL too wide both ways. Filled by the 3.5 alone B stands
                  at PITCH; by 1.0 + 2.5 or 1.5 + 2.0, either way round, it stands 1.0, 1.5, 2.0 or 2.5 mm off, away from pocket A or toward the front
  rig_bay         bay A of `bin_shell_io`, cut out of the machine's own piece to stand in pocket A's place: steps 32 and 51, and 23 to 25 and 31 on a table
  rig_bay_tail    what lies behind it in the bin, the tunnels for the tray's runners: step 25 only, on a table

Nothing thick fits behind a pocket: in the machine, as here, root block and reach motor pass 2 mm behind it. So the rear fence is 2.5 mm high, under the
root block at its lowest, and has a gap where the reach motor comes down; it also stays under the insert's slot and its tape (P-006).
The **tray's runners** reach 60 mm behind their bay, where the rig's column stands, so under the cup goes `rig_tray`, the machine's tray with its runners ended at the bay's back.
On the table, where its seat, pull and droop are measured, the bay takes a whole `bin_tray`.

Frame: `_rig_column.py`'s cart frame, the shuttle in mid travel: pocket A's middle at x -PITCH / 2, B's at +PITCH / 2. `at(k)` is how far it stands aside.
"""
import sys
from functools import lru_cache
from pathlib import Path

from build123d import Axis, Cylinder, Pos, RegularPolygon, Rot, extrude, fillet

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import _rig_column as C           # noqa: E402
import bin_shell as BS            # noqa: E402
import pick_head as PH            # noqa: E402
import pocket_study as PS         # noqa: E402
import rig_pocket as RP           # noqa: E402

R, box, common = C.R, C.box, C.common

# --- [assumed design values unless tagged] ------------------------------------------------------------------------
PITCH = 75.0          # mm between the two pockets' middles, and the travel. 3 more than the machine's: room for a fence between them (T-0528: a wider pitch does no harm)
PLAY_X = RP.OUT_X * RP.PRINT_ERR / 100      # 0.14 a side: pocket and place may both be printed off by TH-C1's 0.2 mm in 100
PLAY_Y = RP.OUT_Y * RP.PRINT_ERR / 100      # 0.19 a side
SHIFTS = RP.SPACERS                         # 1.0, 1.5, 2.0, 2.5: B-002 step 22
FILL = 3.5            # mm pocket B's place is longer both ways, and A's in front (the bay is that much longer than a pocket)
FENCE_T, FENCE_H = 3.0, 8.0
LOW_H = 2.5           # mm the rear fence and A's front fence: under the pocket's floor (3.0) and the tray (3.2)
Y0, Y1 = C.CUP_Y - RP.OUT_Y / 2 - PLAY_Y, C.CUP_Y + RP.OUT_Y / 2 + PLAY_Y          # a pocket's ends, with its play
FRONT = Y0 - FILL                           # 93.3: both places' front face
A_X = (-PITCH / 2 - RP.OUT_X / 2 - PLAY_X, -PITCH / 2 + RP.OUT_X / 2 + PLAY_X)
B_X = (PITCH / 2 - RP.OUT_X / 2 - PLAY_X, PITCH / 2 + RP.OUT_X / 2 + PLAY_X + FILL)
REAR_A, REAR_B = (A_X[0], -6.0), (28.5, 68.5)     # x of the rear fence: none of it where the reach motor comes down beside pocket A or B
PLATE_X = (A_X[0] - FENCE_T, B_X[1] + FENCE_T)
PLATE_REAR = 194.4    # where no fence stands: 1.6 in front of the reach motor

# strip: bar along the pocket, tongue into the fence, flag to pull it by
BAR_L = 40.0
TONGUE = (6.0, 2.4, LOW_H - 0.3)            # wide, deep, high
NOTCH = (6.4, 2.8)
FLAG = (14.0, 15.0)   # wide, up to z
MARK = (1.2, 1.5, 3.0)                      # notches in the flag's top: wide, deep, apart
STRIPS = {"rig_spacer_1": (1.0, 1), "rig_spacer_1_5": (1.5, 2), "rig_spacer_2": (2.0, 3), "rig_spacer_2_5": (2.5, 4), "rig_spacer_3_5": (FILL, 0)}   # thick, marks
B_REAR_X = sum(REAR_B) / 2                  # 48.5: the strip behind pocket B stands 11 mm off its middle, which it still spans

(SLOT_X, SLOT_Y) = C.DECK_SLOT
KEY_PLAY = 0.25       # mm a side in the slot
KEY_L = SLOT_X[1] - SLOT_X[0] - PITCH       # 140
KEY_Y = (SLOT_Y[0] + KEY_PLAY, SLOT_Y[1] - KEY_PLAY)
KEY_Z0 = -13.0        # its underside
KEY_SCREW_X = (-55.0, 55.0)                 # two M3 x 10 from above
HEAD_D, HEAD_IN = 6.4, 1.5                  # the heads' seats: 1.5 deep, so they stay under the tray as it is pulled out
NUT_UP = -9.3         # z the nut lies against: 1.8 thick, and the screw's tip at -11.5 is through it
GRIP_X, GRIP_Y, GRIP_H = (6.0, 52.0), (54.0, 66.0), 20.0     # right of the way the tray comes out by
APRON = 78.0          # the plate's front edge over the key

BAY_CX = BS.POCKET_X[0]                     # 36: bay A, whose left end is the bin's own, so the switch's wires leave it as in the machine (step 31)
BAY_X = (BAY_CX - RP.OUT_X / 2, BAY_CX + RP.OUT_X / 2)
BAY_Y1 = 97.0         # bin frame: 1.05 behind the bay's rear face, and as far back as a pocket stands
BAY_TO_Y = C.CUP_Y - BS.POCKET_Y[0]         # 97: a bay's middle under the cup
TAIL_Y1 = BS.BAY_REAR + BS.TAIL + 4.0
TAIL_Z = BS.TUNNEL_Z1 + 3.0


def at(k):
    """How far the shuttle stands aside with pocket k (0 = A, 1 = B) under the cup."""
    return PITCH / 2 if k == 0 else -PITCH / 2


def shuttle():
    z = (C.DECK_TOP, 0.0)
    s = box(*PLATE_X, APRON, PLATE_REAR, *z) + box(GRIP_X[0] - 4, GRIP_X[1] + 4, GRIP_Y[0], APRON + 0.01, *z)
    grip = box(*GRIP_X, *GRIP_Y, -0.01, GRIP_H)
    s += fillet(grip.edges().filter_by(Axis.Z) + grip.faces().sort_by(Axis.Z)[-1].edges(), 3.0)
    y = (FRONT - FENCE_T, PLATE_REAR)
    s += box(PLATE_X[0], A_X[0], *y, -0.01, FENCE_H) + box(A_X[1], B_X[0], *y, -0.01, FENCE_H) + box(B_X[1], PLATE_X[1], *y, -0.01, FENCE_H)
    s += box(A_X[0] - 0.01, A_X[1] + 0.01, y[0], FRONT, -0.01, LOW_H) + box(B_X[0] - 0.01, B_X[1] + 0.01, y[0], FRONT, -0.01, FENCE_H)
    for x0, x1 in (REAR_A, REAR_B):
        s += box(x0, x1, PLATE_REAR - 0.01, Y1 + FENCE_T, *z) + box(x0, x1, Y1, Y1 + FENCE_T, -0.01, LOW_H)
    w, d = NOTCH[0] / 2, NOTCH[1]
    for x in (-PITCH / 2, PITCH / 2):                                                            # in front of A and of B
        s -= box(x - w, x + w, FRONT - d, FRONT + 0.01, 0.0, FENCE_H + 1)
    s -= box(B_REAR_X - w, B_REAR_X + w, Y1 - 0.01, Y1 + d, 0.0, FENCE_H)                         # behind B
    s -= box(B_X[0] - d, B_X[0] + 0.01, C.CUP_Y - w, C.CUP_Y + w, 0.0, FENCE_H + 1)               # between A and B
    s -= box(B_X[1] - 0.01, B_X[1] + d, C.CUP_Y - w, C.CUP_Y + w, 0.0, FENCE_H + 1)               # right of B
    for x in KEY_SCREW_X:
        s -= Pos(x, sum(KEY_Y) / 2, C.DECK_TOP - 1) * Cylinder(C.M3_CLEAR / 2, 6, align=C._C)
        s -= Pos(x, sum(KEY_Y) / 2, -HEAD_IN) * Cylinder(HEAD_D / 2, 3, align=C._C)
    return s


def key():
    s = box(-KEY_L / 2, KEY_L / 2, *KEY_Y, KEY_Z0, C.DECK_TOP)
    for x in KEY_SCREW_X:
        y = sum(KEY_Y) / 2
        s -= Pos(x, y, KEY_Z0 - 1) * Cylinder(C.M3_CLEAR / 2, 12, align=C._C)
        s -= _hex_z(x, y, C.M3_NUT[0], KEY_Z0 - 0.1, NUT_UP)
    return s


def _hex_z(x, y, af, z0, z1):
    """A hexagon along z, two of its flats along x, the key's long way."""
    return Pos(x, y, z0) * extrude(RegularPolygon(af / 2, 6, major_radius=False, rotation=30), z1 - z0)


def strip(name):
    """A spacer: its bar from x 0 to its thickness (the pocket's side), the middle of its length at y 0, its foot at z 0, the tongue toward -x."""
    t, n = STRIPS[name]
    s = box(0, t, -BAR_L / 2, BAR_L / 2, 0, FENCE_H) + box(0, t, -FLAG[0] / 2, FLAG[0] / 2, 0, FLAG[1])
    s += box(-TONGUE[1], 0.01, -TONGUE[0] / 2, TONGUE[0] / 2, 0, TONGUE[2])
    for k in range(n):
        y = (k - (n - 1) / 2) * MARK[2]
        s -= box(-1, t + 1, y - MARK[0] / 2, y + MARK[0] / 2, FLAG[1] - MARK[1], FLAG[1] + 1)
    return s


def _named(t):
    return next(n for n, (u, _) in STRIPS.items() if abs(u - t) < 1e-9)


def strips(shift=(0.0, 0.0), a=True):
    """The strips in their notches for pocket B moved by `shift` mm (away from A, toward the front): {where: solid}. `a`: pocket A's front one too."""
    sx, sy = shift
    out = {"front of A": Pos(-PITCH / 2, FRONT, 0) * Rot(0, 0, 90) * strip(_named(FILL))} if a else {}
    if sx:
        out["left of B"] = Pos(B_X[0], C.CUP_Y, 0) * strip(_named(sx))
    out["right of B"] = Pos(B_X[1], C.CUP_Y, 0) * Rot(0, 0, 180) * strip(_named(FILL - sx))
    if sy:
        out["behind B"] = Pos(B_REAR_X, Y1, 0) * Rot(0, 0, -90) * strip(_named(sy))
    out["front of B"] = Pos(PITCH / 2, FRONT, 0) * Rot(0, 0, 90) * strip(_named(FILL - sy))
    return out


@lru_cache(maxsize=1)
def _io():
    return BS.build_shell(io=True)


def bay():
    """Bay A out of the input/output bin, in the bin's frame: as wide as a test pocket, from the bin's face to where a pocket ends."""
    return _io() & box(*BAY_X, -BS.SHELL - 1, BAY_Y1, -1, BS.H + 10)


def bay_tail():
    return _io() & box(*BAY_X, BAY_Y1, TAIL_Y1, -1, TAIL_Z)


def tray(slide=0.0, tails=False):
    """The machine's tray in bay A, the bin's frame, its runners ended at the bay's back unless `tails`."""
    t = BS.build_tray(BAY_CX, slide)
    return t if tails else t & box(-200, 400, -300, BAY_Y1 - slide, -5, 200)


def on_shuttle(solid):
    """From the bin's frame into pocket A's place, pushed back against the rear fence."""
    return Pos(-PITCH / 2 - BAY_CX, BAY_TO_Y, 0) * solid


@lru_cache(maxsize=None)
def pieces():
    return {"rig_shuttle": shuttle(), "rig_key": key(), **{n: strip(n) for n in STRIPS}, "rig_bay": bay(), "rig_bay_tail": bay_tail(), "rig_tray": tray()}


def _held(pocket, stands, name, play):
    """A pocket in its place meets nothing, and no more than its play either way."""
    for n, s in stands.items():
        assert common(pocket, s) < 1e-3, f"{name} has no room: it meets the {n}"
    for d, p in (((1, 0), play[0]), ((-1, 0), play[0]), ((0, 1), play[1]), ((0, -1), play[1])):
        moved = Pos(d[0] * (p + 0.05), d[1] * (p + 0.05), 0) * pocket
        assert any(common(moved, s) > 1e-3 for s in stands.values()), f"{name} is loose: more than {p:.2f} mm toward {d}"


def verify(parts=None, deck=None):
    """Raise on the first failure; return the figures the finding quotes."""
    p = {**pieces(), **(parts or {})}
    sh, ky, by = p["rig_shuttle"], p["rig_key"], p["rig_bay"]
    dk = C.pieces()["rig_deck"] if deck is None else deck
    out = {}
    for n, s in p.items():
        assert len(s.solids()) == 1, f"{n} is not one solid"
    # 1. shuttle and key on the deck: the key meets a stop where a pocket is under the cup, and nothing on the way
    assert common(sh, ky) < 1e-3 and common(Pos(0, 0, -0.05) * sh, ky) > 1e-3, "the key does not lie against the shuttle"
    for k in (0, 1):
        x, far = at(k), 0.05 if k == 0 else -0.05
        for n, s in (("shuttle", sh), ("key", ky)):
            assert common(Pos(x, 0, 0) * s, dk) < 1e-3, f"the {n} meets the deck before pocket {'AB'[k]} is under the cup"
        assert common(Pos(x + far, 0, 0) * ky, dk) > 1e-3, f"no stop where pocket {'AB'[k]} is under the cup"
        assert common(Pos(x, 0, -0.05) * sh, dk) > 1e-3, "the shuttle does not lie on the deck"
    for x in (-30.0, -15.0, 0.0, 15.0, 30.0):
        assert common(Pos(x, 0, 0) * sh, dk) + common(Pos(x, 0, 0) * ky, dk) < 1e-3, f"the shuttle sticks at x {x:g}"
    for d in (-1, 1):
        assert common(Pos(0, d * (KEY_PLAY + 0.05), 0) * ky, dk) > 1e-3, "the key is loose in its slot"
    out["yaw_play_at_the_cup_mm"] = round(2 * KEY_PLAY / KEY_L * (C.CUP_Y - sum(KEY_Y) / 2), 2)
    # 2. both pockets in their places, upright on the plate, B also at each of its four shifts both ways; each lifts straight out
    pocket = RP.build()
    a = Pos(-PITCH / 2, C.CUP_Y, 0) * pocket
    play = (PLAY_X, PLAY_Y)
    _held(a, {"shuttle": sh, **strips()}, "pocket A", play)
    assert common(Pos(0, 0, -0.05) * a, sh) > 1e-3, "pocket A does not stand on the plate"
    for shift in [(0.0, 0.0)] + [(s, 0.0) for s in SHIFTS] + [(0.0, s) for s in SHIFTS]:
        b = Pos(PITCH / 2 + shift[0], C.CUP_Y - shift[1], 0) * pocket
        st = strips(shift)
        name = f"pocket B moved by {shift}"
        for n, s in st.items():
            assert common(s, sh) < 1e-3, f"{name}: the strip {n} meets the shuttle"
        _held(b, {"shuttle": sh, **{f"strip {n}": s for n, s in st.items()}}, name, play)
        assert common(a, b) < 1e-3, f"{name}: it meets pocket A"
        assert common(Pos(0, 0, -0.05) * b, sh) > 1e-3, f"{name}: it does not stand on the plate"
        for up in (1.0, FENCE_H - 1):
            assert all(common(Pos(0, 0, up) * b, s) < 1e-3 for s in (sh, *st.values())), f"{name}: it does not lift out"
    # 3. the bay in pocket A's place, and the tray's way out of it over everything in front
    byr = on_shuttle(by)
    _held(byr, {"shuttle": sh}, "the bay", (PLAY_X, FILL - (BAY_Y1 + BS.SHELL - RP.OUT_Y) + 2 * PLAY_Y))
    assert common(Pos(0, 0, -0.05) * byr, sh) > 1e-3, "the bay does not stand on the plate"
    bare = {"shuttle": sh, **{f"strip {n}": s for n, s in strips(a=False).items()}}
    for slide in (0.0, 30.0, BS.BAY_REAR):
        t = on_shuttle(tray(slide))
        for n, s in {**bare, "bay": byr}.items():
            assert common(t, s) < 1e-3, f"the tray meets the {n} when it is {slide:g} mm out"
    # 4. the lift at its lowest and its highest with either place under the cup: clear of all of it, but for the head, which works inside the pocket
    br, gaps = C.pieces()["rig_bracket"], {}
    walls = Pos(0, C.CUP_Y, 0) * box(-RP.OUT_X / 2, RP.OUT_X / 2, -RP.OUT_Y / 2, RP.OUT_Y / 2, 0, PS.HEIGHT)
    setups = {"pockets": {"shuttle": sh, "key": ky, **{f"strip {n}": s for n, s in strips((0.0, 2.5)).items()}, "pocket A": Pos(-PITCH / 2, 0, 0) * walls, "pocket B": Pos(PITCH / 2, -2.5, 0) * walls},
              "bay": {"bay": byr, "tray": on_shuttle(tray())}}
    fixed = {n: s for n, s in C.bought().items()} | {"foot": C.pieces()["rig_foot"]}
    for k in (0, 1):
        for what, stands in setups.items():
            low = R.B_MIN + (BS.TRAY_DATUM - BS.FLOOR if what == "bay" and k == 0 else 0.0)
            for b in (low, R.B_MAX):
                for ln, ls in {**C.lift(b), "bracket": Pos(0, 0, b) * br, **fixed}.items():
                    for sn, ss in stands.items():
                        ss = Pos(at(k), 0, 0) * ss
                        head = ln.startswith(("pick", "peel"))
                        if head and what == "bay" and k == 0:
                            assert common(ls, ss) < 1e-3, f"the {ln} meets the {sn} at b {b:.1f}"
                            continue
                        if head and sn in ("pocket A", "pocket B"):
                            continue
                        d = ls.distance_to(ss)
                        if d < gaps.get((ln, sn), (99,))[0]:
                            gaps[ln, sn] = (round(d, 2), "AB"[k], round(b, 1))
    out["smallest_gaps_mm"] = dict(sorted(gaps.items(), key=lambda kv: kv[1])[:8])
    for (ln, sn), (d, k, b) in gaps.items():
        least = 0.9 if sn.startswith("pocket") or sn == "bay" else 1.5                               # 1.0 over the walls, as in the machine
        assert d >= least, f"the {ln} comes within {d} mm of the {sn} at b {b} with place {k} under the cup"
    # 5. step 21's and 58's flat plate is the shuttle's own floor: the cup can hold a card 2 mm over it
    out["lip_over_bare_plate_at_the_lowest_mm"] = round(R.B_MIN - PH.HEAD_DROP, 2)
    assert out["lip_over_bare_plate_at_the_lowest_mm"] <= 2.0 + PS.CARD_T, "the lift does not come down to 2 mm over the bare plate"
    # 6. the bay's rear half behind it, for step 25: the machine's own tunnels, and the tray with its runners whole goes through both
    whole = tray(tails=True)
    assert common(whole, by) + common(whole, p["rig_bay_tail"]) < 1e-3, "a tray with its runners does not go into the bay and its tail"
    assert common(Pos(0, 0, 1.0) * whole, p["rig_bay_tail"]) > 1e-3, "the tail does not hold the runners down"
    out["runners_behind_the_bay_mm"] = round(whole.bounding_box().max.Y - BAY_Y1, 1)
    out["sizes_mm"] = {n: [round(v, 1) for v in (s.bounding_box().size.X, s.bounding_box().size.Y, s.bounding_box().size.Z)] for n, s in p.items()}
    out["cm3"] = {n: round(s.volume / 1000, 1) for n, s in p.items()}
    return out


@lru_cache(maxsize=1)
def _verified():
    return verify()


def piece(name):
    """One piece as it prints: all stand as they are used but the key, which lies on the face that meets the shuttle."""
    _verified()
    s = pieces()[name]
    s = s.rotate(Axis.X, 180) if name == "rig_key" else s
    lo = s.bounding_box()
    return Pos(-lo.center().X, -lo.center().Y, -lo.min.Z) * s


if __name__ == "__main__":
    for k, v in verify().items():
        print(f"{k}: {v}")
