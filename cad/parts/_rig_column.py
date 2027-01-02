"""The column of B-002's stage 2 lift rig (T-0580): P-008, what carries the head on the lift, and P-010, what the lift stands on. One of each is printed.

Not parts of the machine. The rig is to try the machine's own lift, so it takes as much of it as it can: the bought column, plate, wheels, nut, motor,
coupler and switch, and two of the machine's own prints, the **root block (P-028)** with the home switch's cradle and the lift nut's arm, and the
**reach motor mount (P-029)**. Left to draw was what the rig lacks:

  rig_bracket  P-008: a bar in the place of beam, rail and carriage. It lies on the root block's left column as the flat does, held by the same two
               M3 x 10 and nuts, stands against the column's front face, which squares it, and comes down to b in front with the carriage's own footprint:
               the head hangs from it by the plate's four carriage holes, as from the handle (P-007), and the plunger stops against it
  rig_foot     P-010: what the cart bridge (P-030) is in the machine: the column's socket, the lift motor's shelf, and a post for the mast loop's foot (P-035)
  rig_deck     P-010: a table in front, its top where the bottom bins' underside is, less the shuttle's plate (P-009), with the slot that leads and stops the
               shuttle (`_rig_shuttle.py`). It comes off for B-002 step 39 (c)
  rig_stop     P-010: the home switch's stop, its underside in the machine's ceiling plane, set down on the column's end

Frame: retriever_envelope.py's cart frame: x from the column (+ toward the cap), y the bin frame, z 0 at the bottom bins' underside. The cup stands over
the **rear pocket row** (y 145.5), a place the machine picks at, so what passes the pockets here passes them there by the same gaps.

Where the rig is not the machine, all named in `differs()`:
- the lift motor hangs 8.5 mm lower, because its shaft is cut for the machine and not for the rig (B-002 step 49). Coupler, screw and stroke then stand where
  the machine's do; the screw, not cut either, ends 25 mm higher, in free air;
- a stiff plastic bar stands for 20 cm of steel flat, rail and belt: nothing of the reach's play or spring is in the rig's readings;
- no top bush: the machine has none.
`verify()` proves the rest and is run by every build of the four pieces.
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

from build123d import Align, Axis, Cylinder, Plane, Polygon, Pos, Rot, chamfer, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import beam_root as BR            # noqa: E402
import cart_bridge as CB          # noqa: E402
import mast_loop_foot as MF       # noqa: E402
import pick_head as PH            # noqa: E402
import reach_motor_mount as RM    # noqa: E402
import retriever_envelope as R    # noqa: E402
import rig_handle as RH           # noqa: E402
from bought import nema17         # noqa: E402

S, B = R.S, R.B
box, vol, common = B.box, B._vol, B._common
_C = (Align.CENTER, Align.CENTER, Align.MIN)

CUP_Y = R.ROW_REAR                          # 145.5: the cup over the rear pocket row
CEILING = float(R.NZ * R.H)                 # 200: the plane the home lever meets on the top level
GAP = S.GAP                                 # 2.0: the machine's passing gap

# --- P-008, the bracket [assumed design values unless tagged] ------------------------------------------------------
BR_TOP = R.BAND - 0.1                       # b + 14.9: inside the beam's band, so the stop meets it as the ceiling would meet the beam
BR_BACK = BR.FLAT_Y[1]                      # 210: ends where the flat ends; the home switches' wires pass behind it
BR_X = (BR.COL_L[0], BR.COL_L[1])           # -15.9 to 4.0 on the column
BR_SEAT = BR.UNDER_FLAT + BR.FLAT_T         # b + 10.88: the screws' washers lie as high as on the flat, so the same screws reach the same nuts
BR_TONGUE, BR_TOP_Y = (-9.8, 2.0), 176.3     # x, and y from where: between the two cheeks the root block holds the rail's end with (x -10 and 2.2, from y 176.5), 0.2 a side
BR_CHEEKS = (-20.0, 20.0)
BR_POCKET = BR.FLAT_WASHER_D + 0.8          # 7.8: round a washer
BR_HOLE = 3.6                               # the M3's hole: play enough to push the bar against the column

# --- P-010, the foot -------------------------------------------------------------------------------------------------
SHAFT_MORE = nema17.SHAFT_L - S.SHAFT_CUT   # 8.5: what the machine cuts off the motor's shaft
FACE_Z = S.LM_FACE_Z - SHAFT_MORE           # -24.5: the lift motor's face; its shaft then ends where the machine's does
TABLE = FACE_Z - nema17.BODY - 0.5          # -73: the table. The motor hangs 0.5 over it
FLOOR_T = 5.0
WALL_Y = (191.0, 196.0)                     # the front wall, between the deck and the motor
BACK_Y = (239.2, 244.0)                     # the back wall: 0.5 behind the motor, 0.2 behind the column
FOOT_X = (-100.0, 100.0)
MOT_ROOM = (-77.5, -33.9)                   # x the lift motor's room: 0.7 and 0.6 beside it
MOT_WALL = 5.0
SOCKET_X = 16.0                             # half the socket block: 5.8 of wall beside the column
SHELF_X1 = -S.WINDOW_HALF                   # -34.5: nothing of the foot over FOOT_TOP from here to +34.5
M5_SEAT_Y = R.CART["mast"][2] - 14.0          # 205: 14 of part and a 1 mm washer leave 5 of an M5 x 20 in the slot
M5_BORE = 11.0
LEAD_HOLE = (20.0, 24.0)                    # mm wide, high: the motor's leads leave through the back wall
POST_X = (84.0, 100.0)                      # the loop post; its thin top carries P-035 as the track motor mount's web does
POST_TOP = (-6.0, R.MF_Z1)                  # z: from here up only the 3 mm web stands
DECK_SCREWS = ((-91.5, -50.0), (50.0, -50.0))    # x, z: two M3 x 16 from the deck through the front wall
M3_CLEAR, M3_NUT = 3.4, (5.7, 2.0)          # as pick_head.py's pocket; 2 deep, the nut is pressed in from behind

# --- P-010, the deck -------------------------------------------------------------------------------------------------
SHUTTLE_T = 4.0                             # the plate P-009 stands the pockets on
DECK_TOP = -SHUTTLE_T                       # -4: then a pocket's underside is the bottom bins'
DECK_X = 120.0                              # half its width: two pockets at the 72 mm pitch, moved by one pitch, reach 110.3 (T-0528)
DECK_Y = (76.0, WALL_Y[0])                   # its front 19 mm carry the slot (T-0619)
DECK_LEG_Y = 95.0                           # the legs reach the table from here back; in front of it they end as brackets
DECK_T, DECK_WALL = 3.0, 3.0
DECK_LEGS = (-DECK_X, -45.0, 42.0, DECK_X - DECK_WALL)       # x their left sides
DECK_WINDOW = ((113.0, 173.0), (-63.0, -12.0))               # y, z: cut out of each leg
DECK_SLOT = ((-107.5, 107.5), (79.5, 89.0))  # x, y: the slot the shuttle's key runs in (_rig_shuttle.py, T-0619). Its ends are the two stops: as much longer than the key as the pockets stand apart
DECK_SLOT_Z = -14.5                         # the legs under it are cut down to here, for the key
DECK_BRACKET_Z = -24.0                      # where a leg's front part ends
DECK_SLOT_EDGE = 0.5                        # mm broken off the slot's edge at the top, which is the first layer: squeezed wide, it would pinch the key [assumed]
DECK_LIP = 15.0                             # mm the rear wall comes down all along; to the screws in two places

# --- P-010, the stop -------------------------------------------------------------------------------------------------
ST_X = (-27.0, 4.5)                         # over the cradle's ear (to -26.3; its top is the feelers' face), the lever and the bracket
ST_FRONT, ST_BACK = 176.5, 253.0            # 14 mm behind the column, for the same M5 x 20
ST_ARM = 10.0
ST_SEAT = 8.0                               # mm of it on the column's end
ST_M5_Z = (140.0, 158.0)
ST_WHEEL = (7.5, 241.0, 177.0)              # beside |x| 7.5, as the mast cap, nothing stands before y 241 (the machine's back cover) under z 177: the lift's wheels come up to 174.2 there


def cyl_y(x, z, d, y0, y1):
    return BR.along_y(x, z, d, y0, y1)


def hex_y(x, z, af, y0, y1):
    """A hexagon along y, two corners up and down."""
    r = af / math.sqrt(3)
    pts = [(x + r * math.sin(math.radians(60 * k)), z + r * math.cos(math.radians(60 * k))) for k in range(6)]
    return extrude(Plane.XZ.offset(-y0) * Polygon(*pts, align=None), y1 - y0, dir=(0, 1, 0))


# --- the pieces in place -----------------------------------------------------------------------------------------------
def bracket():
    """P-008 in the lift's frame: z from b."""
    y0, y1 = CUP_Y - PH.CAR_L / 2, BR.ROOT_Y0
    s = box(*PH.CAR_X, y0, y1, 0.0, BR_TOP) - box(*BR_CHEEKS, BR_TOP_Y, y1 + 0.1, -0.1, BR.UNDER_FLAT)
    s += box(*BR_TONGUE, BR_TOP_Y - 0.1, y1, 0.0, BR.UNDER_FLAT + 0.1) + box(*BR_X, y1, BR_BACK, BR.UNDER_FLAT, BR_TOP)
    for x, y in BR.FLAT_SCREWS:
        s -= Pos(x, y, BR.UNDER_FLAT - 0.1) * Cylinder(BR_HOLE / 2, 10.0, align=_C)
        s -= Pos(x, y, BR_SEAT) * Cylinder(BR_POCKET / 2, 10.0, align=_C)
    for x, y in PH.CAR_HOLES:               # the head's four M2 x 10 and their nuts, as in the handle
        s -= Pos(x, CUP_Y + y, -0.1) * Cylinder(PH.M2_CLEAR / 2, RH.screw_in() + RH.HOLE_OVER + 0.1, align=_C)
        out, deep = (PH.CAR_X[0] - 0.1, x + 2.5) if x < PH.RAIL_X else (x - 2.5, PH.CAR_X[1] + 0.1)
        s -= box(out, deep, CUP_Y + y - RH.NUT_SLOT[0] / 2, CUP_Y + y + RH.NUT_SLOT[0] / 2, RH.NUT_Z, RH.NUT_Z + RH.NUT_SLOT[1])
    return s


def foot():
    ax, ay = S.LM_AXIS
    left = MOT_ROOM[0] - MOT_WALL
    s = box(*FOOT_X, WALL_Y[0], BACK_Y[1], TABLE, TABLE + FLOOR_T)
    s += box(*FOOT_X, *WALL_Y, TABLE, S.FOOT_TOP)
    s += box(left, SHELF_X1, *WALL_Y, TABLE, FACE_Z + S.SHELF_T) + box(left, SHELF_X1, *BACK_Y, TABLE, FACE_Z + S.SHELF_T)
    s += box(left, MOT_ROOM[0], WALL_Y[0], BACK_Y[1], TABLE, FACE_Z + S.SHELF_T)
    s += box(left, SHELF_X1, WALL_Y[0], BACK_Y[1], FACE_Z, FACE_Z + S.SHELF_T)
    s += box(-SOCKET_X, SOCKET_X, WALL_Y[0], BACK_Y[1], TABLE, S.FOOT_TOP)
    s -= box(*MOT_ROOM, WALL_Y[1] - 0.1, BACK_Y[0], TABLE - 1, FACE_Z)                           # the motor, from below
    s -= Pos(ax, ay, FACE_Z - 1) * Cylinder(S.SHELF_HOLE / 2, S.SHELF_T + 2, align=_C)
    for sx, sy in motor_screws():
        s -= Pos(sx, sy, FACE_Z - 1) * Cylinder(CB.M3_CLEAR / 2, S.SHELF_T + 2, align=_C)
    s -= box(ax - LEAD_HOLE[0] / 2, ax + LEAD_HOLE[0] / 2, BACK_Y[0] - 0.1, BACK_Y[1] + 0.1, TABLE - 1, TABLE + LEAD_HOLE[1])
    m = R.CART["mast"]
    s -= box(m[0] - B.FIT, m[1] + B.FIT, m[2] - B.FIT, m[3] + B.FIT, R.MAST_Z0, S.FOOT_TOP + 1)
    for z in S.M5_MAST_Z:
        s -= cyl_y(0, z, M5_BORE, WALL_Y[0] - 0.1, M5_SEAT_Y) + cyl_y(0, z, CB.M5_CLEAR, WALL_Y[0], m[2])
    s += box(*POST_X, R.WE_WEB_Y[0], BACK_Y[1], TABLE, POST_TOP[0]) + box(*POST_X, *R.WE_WEB_Y, TABLE, POST_TOP[1])
    for x, z in MF.SCREWS:
        s -= cyl_y(x, z, MF.M2_CLEAR, R.WE_WEB_Y[0] - 0.1, R.WE_WEB_Y[1] + 0.1)
    for x, z in DECK_SCREWS:
        s -= cyl_y(x, z, M3_CLEAR, WALL_Y[0] - 0.1, WALL_Y[1] + 0.1) + hex_y(x, z, M3_NUT[0], WALL_Y[1] - M3_NUT[1], WALL_Y[1] + 0.1)
    return s


def deck():
    s = box(-DECK_X, DECK_X, *DECK_Y, DECK_TOP - DECK_T, DECK_TOP)
    (wy, wz), top = DECK_WINDOW, DECK_TOP - DECK_T
    for x in DECK_LEGS:
        s += box(x, x + DECK_WALL, DECK_LEG_Y, DECK_Y[1], TABLE, top + 0.01) - box(x - 1, x + DECK_WALL + 1, *wy, *wz)
        s += box(x, x + DECK_WALL, DECK_Y[0], DECK_LEG_Y + 0.01, DECK_BRACKET_Z, top + 0.01)
    (sx, sy), e = DECK_SLOT, DECK_SLOT_EDGE
    s += box(-DECK_X, DECK_X, DECK_Y[0], sy[0], DECK_SLOT_Z, top + 0.01)                          # the slot's front edge, as a bar on the legs
    s += box(-DECK_X, sx[0], *sy, DECK_SLOT_Z, top + 0.01) + box(sx[1], DECK_X, *sy, DECK_SLOT_Z, top + 0.01)      # the two stops
    s -= box(*sx, *sy, DECK_SLOT_Z, DECK_TOP + 1)
    s -= chamfer(box(sx[0] - e, sx[1] + e, sy[0] - e, sy[1] + e, DECK_TOP - e, DECK_TOP + e).faces().sort_by(Axis.Z)[0].edges(), e * 0.999)
    rear = (DECK_Y[1] - DECK_WALL, DECK_Y[1])
    s += box(-DECK_X, DECK_X, *rear, top - DECK_LIP, top + 0.01)
    for x, z in DECK_SCREWS:
        s += box(x - 8, x + 8, *rear, z - 8, top)
        s -= cyl_y(x, z, M3_CLEAR, rear[0] - 0.1, rear[1] + 0.1)
    return s


def stop():
    m, top = R.CART["mast"], R.MAST_Z1
    s = box(*ST_X, ST_FRONT, ST_BACK, CEILING, CEILING + ST_ARM)                  # over switch and bracket
    s += box(*ST_X, m[3], ST_BACK, ST_M5_Z[0] - 12.0, CEILING + 0.01)             # down behind the column
    s += box(*ST_X, m[2], ST_BACK, top, top + ST_SEAT + 2.0)              # on its end
    s += box(*ST_X, m[2], m[2] + 7.0, top, CEILING + 0.01)
    s -= box(ST_X[0] - 1, -ST_WHEEL[0], m[2] - 1, ST_WHEEL[1], ST_M5_Z[0] - 13.0, ST_WHEEL[2])
    for z in ST_M5_Z:
        s -= cyl_y(0, z, CB.M5_CLEAR, m[3] - 0.1, ST_BACK + 0.1)
    return s


def motor_screws():
    """All four; the machine leaves one out because its bridge's rib stands over it."""
    return [CB.lm_screw(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]


@lru_cache(maxsize=None)
def pieces():
    return {"rig_bracket": bracket(), "rig_foot": foot(), "rig_deck": deck(), "rig_stop": stop()}


# --- what stands round them --------------------------------------------------------------------------------------------
def bought():
    """What the foot holds, cart frame: column, lift motor with its uncut shaft, coupler, uncut screw."""
    ax, ay = S.LM_AXIS
    at = Pos(ax, ay, FACE_Z)
    z0 = FACE_Z + nema17.SHAFT_L
    return {"column": R.solid(R.CART["mast"]), "motor": at * nema17.body(), "shaft": at * nema17.shaft(), "coupler": R.solid(R.CART["coupler"]),
            "lift screw": Pos(ax, ay, z0) * Cylinder(R.SCREW_D / 2, SCREW_L, align=_C)}


SCREW_L = 200.0        # mm S-020 as bought [verified: release/bom/bom.csv S-020]


@lru_cache(maxsize=1)
def _root():
    return BR.root_block()


@lru_cache(maxsize=1)
def _lift():
    body, lever = BR.z_home_switch()
    out = {"root block": _root(), "home switch": body, "its lever": lever, "reach motor mount": RM.mount(), "lift nut": BR.lift_nut()}
    out.update({n: R.solid(R.LIFT[n]) for n in ("lift plate", "lift wheels, left", "lift wheels, right", "reach motor")})
    out.update(PH.in_place(0.0, CUP_Y, 0.0))
    return out


def lift(b):
    """What rides the lift but the bracket, at height b: the machine's own pieces."""
    return {k: Pos(0, 0, b) * v for k, v in _lift().items()}


def differs():
    """{what stands elsewhere than in the machine: mm}, derived, for the finding and B-002."""
    return {"lift motor lower": SHAFT_MORE, "lift screw's top higher": round(FACE_Z + nema17.SHAFT_L + SCREW_L - R.SCREW_Z1, 2),
            "lift screw's foot": round(FACE_Z + nema17.SHAFT_L - R.SCREW_Z0, 6), "shaft in the coupler": round(FACE_Z + nema17.SHAFT_L - (S.COUPLER_TOP - R.COUPLER_L), 2)}


def verify(parts=None, eps=1e-3):
    """Raise on the first failure; return the figures the finding quotes."""
    p = {**pieces(), **(parts or {})}
    br, ft, dk, st = (p[k] for k in ("rig_bracket", "rig_foot", "rig_deck", "rig_stop"))
    out = {}
    for n, s in p.items():
        assert len(s.solids()) == 1, f"{n} is not one solid"
    # 1. the bracket on the machine's root block: on the column, against its front, its screws in the machine's own nuts
    blk = _root()
    assert common(br, blk) < eps, "the bracket and the root block share volume"
    assert common(Pos(0, 0, -0.05) * br, blk) > eps and common(Pos(0, 0.05, 0) * br, blk) > eps, "the bracket does not stand on the column and against its front"
    for s in BR.flat_screws():
        assert common(s, br) < eps, "a screw of the flat has no room in the bracket"
        assert s.bounding_box().max.Z <= BR_TOP, "a screw's head stands over the bracket"
    # 2. the head on the bracket: everything as far from it as from the carriage, and the hard stop where it is
    to = Pos(0, -CUP_Y, PH.HEAD_DROP)
    near = (to * br)
    out["hard_stop_mm2"] = round(PH.stop_check(face=near))
    assert out["hard_stop_mm2"] == round(PH.stop_check()), "the plunger meets less of the bracket than of the carriage"
    plate = PH.mount()
    assert vol(near & plate) < eps, "the bracket and the mount plate share volume"
    beside = plate & box(-40, 40, -40, 40, PH.HEAD_DROP + 0.01, PH.HEAD_DROP + 40)
    out["air_to_what_stands_on_the_plate_mm"] = round(min(s.distance_to(near) for s in beside.solids()), 2)
    assert out["air_to_what_stands_on_the_plate_mm"] >= 0.5, "the bracket is too near what stands on the plate"
    for s, n in zip(RH.screws(), RH.nuts()):
        assert vol(s & near) < eps and vol(n & near) < eps, "an M2 of the head or its nut has no room in the bracket"
    for u in (0.0, PH.TRIP, PH.TRAVEL):
        for name, part in PH.bought_parts(u).items():
            assert vol(near & part) < eps, f"the {name} at u = {u:g} meets the bracket"
    ride = {n: s for n, s in lift(0.0).items() if n not in ("root block", "pick_head_mount")}
    for n, s in ride.items():
        assert common(br, s) < eps, f"the bracket meets the {n}"
    # 3. the foot holds what the cart bridge holds, where it holds it
    got = bought()
    for n, s in got.items():
        assert common(ft, s) < eps, f"the foot and the {n} share volume"
    assert common(Pos(0, 0, 0.05) * ft, got["column"]) > eps, "the column does not stand on the foot"
    for dx, dy in ((0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
        assert common(Pos(dx, dy, 0) * ft, got["column"]) > eps, "the column is loose in its socket"
    assert common(Pos(0, 0, -0.05) * ft, got["motor"]) > eps, "the motor's face does not lie under the shelf"
    assert got["motor"].bounding_box().min.Z > TABLE, "the motor stands on the table before it meets the shelf"
    out["differs_mm"] = differs()
    assert out["differs_mm"]["lift screw's foot"] == 0.0, "the lift screw does not stand where the machine's does"
    for s in (got["coupler"], got["lift screw"]):
        assert ft.distance_to(s) >= (S.SHELF_HOLE - R.COUPLER_D) / 2 - 1e-6, "coupler or screw rubs on the foot"
    for z in S.M5_MAST_Z:
        out["m5_into_slot_mm"] = [round(M5_SEAT_Y - w + CB.M5_L - R.CART["mast"][2], 2) for w in sorted(S.M5_WASHER_T, reverse=True)]
        assert 4.0 <= min(out["m5_into_slot_mm"]) and max(out["m5_into_slot_mm"]) <= 6.0, "an M5 x 20 does not fill its tee nut, or meets the slot's floor"
    assert abs((ST_BACK - R.CART["mast"][3]) - (R.CART["mast"][2] - M5_SEAT_Y)) < 1e-6, "the stop's M5 x 20 reach elsewhere than the foot's"
    loop = MF.foot()
    assert common(loop, ft) < eps and common(Pos(0, 0.05, 0) * loop, ft) > eps, "the mast loop's foot does not lie on its post"
    # 4. deck and foot: screwed face to face; the deck's top one shuttle under the bins
    assert common(dk, ft) < eps and common(Pos(0, 0.05, 0) * dk, ft) > eps, "the deck does not stand against the foot"
    assert abs(dk.bounding_box().min.Z - ft.bounding_box().min.Z) < 1e-6, "deck and foot stand on different tables"
    for x, z in DECK_SCREWS:
        s = cyl_y(x, z, 3.0, DECK_Y[1] - DECK_WALL, DECK_Y[1] - DECK_WALL + 16.0)          # M3 x 16 (F-004), through to its tip
        assert common(s, ft) < eps and common(s, dk) < eps, "a screw of the deck runs into something"
    # 5. the lift from the lowest pick to past its home: clear of all of it, the pockets on the deck included
    pocket = [box(x - 35.8, x + 35.8, CUP_Y - 48.5, CUP_Y + 48.5, 0.0, R.WALL_H) for x in (-75.0, 0.0, 75.0)]     # where the shuttle puts them (_rig_shuttle.PITCH, which proves the rest)
    still = {"foot": ft, "deck": dk, "stop": st, "coupler": got["coupler"], "mast loop's foot": loop, **{f"pocket {k}": s for k, s in enumerate(pocket)}}
    top = CEILING - R.BAND                                                                    # 185: where the beam's band would meet the ceiling
    gaps = {}
    for b in (R.B_MIN, R.B_MAX, top - 0.01):
        for ln, ls in {**lift(b), "bracket": Pos(0, 0, b) * br}.items():
            if b > R.B_MAX and ln == "its lever":
                continue                                                                      # pressed by then
            for sn, ss in still.items():
                if sn.startswith("pocket") and ln.startswith(("pick", "peel")):
                    continue                                                                  # the head works inside them
                if (sn, ln) == ("stop", "its lever"):
                    continue
                d = ls.distance_to(ss)
                if d < gaps.get((ln, sn), (99, 0))[0]:
                    gaps[ln, sn] = (round(d, 2), round(b, 1))
    out["smallest_gaps_mm"] = dict(sorted(gaps.items(), key=lambda kv: kv[1])[:8])
    for (ln, sn), (d, b) in gaps.items():
        least = 0.0 if sn == "stop" and ln in ("root block", "bracket", "home switch") else 0.9 if sn.startswith("pocket") else 1.5     # 1.0 over the pockets' walls, as the beam comes down in the machine
        assert d >= least, f"the {ln} comes within {d} mm of the {sn} at b {b}"
    # 6. home: the lever meets the stop over its whole width and nothing else of the lift gets there first
    lever = Pos(0, 0, R.B_MAX + 1.0) * BR.z_home_switch()[1]
    lb = lever.bounding_box()
    sb = [box(lb.min.X, lb.max.X, S.ZH_LINE[0], S.ZH_LINE[1], CEILING, CEILING + 1.0)]
    assert vol(sb[0] - st) < eps, "the home lever does not find the stop over its whole line"
    assert common(Pos(0, 0, top - 0.05) * br, st) < eps < common(Pos(0, 0, top + 0.2) * br, st), "the bracket does not meet the stop where the beam would meet the ceiling"
    out["sizes_mm"] = {n: [round(v, 1) for v in (s.bounding_box().size.X, s.bounding_box().size.Y, s.bounding_box().size.Z)] for n, s in p.items()}
    out["cm3"] = {n: round(s.volume / 1000, 1) for n, s in p.items()}
    return out


@lru_cache(maxsize=1)
def _verified():
    return verify()


TURN = {"rig_bracket": (Axis.X, 180), "rig_foot": None, "rig_deck": (Axis.X, 180), "rig_stop": (Axis.Y, 90)}   # bracket and deck on their tops, the stop on its side


def piece(name):
    """One piece as it prints."""
    _verified()
    s = pieces()[name]
    s = s if TURN[name] is None else s.rotate(*TURN[name])
    lo = s.bounding_box()
    return Pos(-lo.center().X, -lo.center().Y, -lo.min.Z) * s


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
