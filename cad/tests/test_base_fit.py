"""What stands in the bases (T-0183): the seats drawn in `bin_shell.base_fit()` hold the parts where T-0089's layout
(`lanes/mech/base_layout.py`) and `demo/components.json` put them, and keep out of what they must keep out of.

The layout script is mech's; it is run here, not changed. The bought parts stand exactly where it says. The regulator is also
set into its seat as the solid it is drawn as (`cad/bought/ddr15g5.py`), because its box does not show its steps, feet and tab (T-0552).
"""
import importlib.util
import json
import math
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "parts"))
sys.path.insert(0, str(HERE.parent / "bought"))
import _xhome as X  # noqa: E402
import bin_shell as B  # noqa: E402
import dc_jack_335_373 as JACK_MODEL  # noqa: E402
import ddr15g5 as REG  # noqa: E402
import pi_supply_15w as PI_SUPPLY  # noqa: E402

LAYOUT = ROOT / "lanes" / "mech" / "base_layout.py"
COMPONENTS = {c["id"]: c for c in json.loads((ROOT / "demo" / "components.json").read_text())["components"]}
# demo id -> base_layout.py name
SAME_PLACE = {"pump": "pump", "valve": "valve", "tee": "tee", "board": "control board", "pi": "Raspberry Pi 4",
              "dc-jack": "24 V jack", "regulator": "light regulator"}
OFFSET = {"pi": (0.0, B.BASE_H), "board": (B.W, B.BASE_H), "tower": (-B.TOWER, B.BASE_H)}   # bin x of the piece's x = 0; z shift


@pytest.fixture(scope="module")
def layout():
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(LAYOUT))


@pytest.fixture(scope="module")
def pieces():
    return {w: B.build_base_fit(w) for w in ("pi", "board", "tower")}


@pytest.fixture(scope="module")
def decks():
    """The two deck plates (T-0311), in their bases' frames."""
    return {w: B.build_deck(w) for w in ("pi", "board")}


def _box(c):
    (x, y, z), (sx, sy, sz) = c["position_mm"], c["size_mm"]
    return (x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z - sz / 2, z + sz / 2)


def _in_piece(which, x, y, z):
    """Bin frame to the piece's frame."""
    ox, oz = OFFSET[which]
    return x - ox, y, z + oz


def test_the_layout_script_still_passes():
    run = subprocess.run([sys.executable, str(LAYOUT)], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    assert "base layout passed" in run.stdout


@pytest.mark.parametrize("cid", sorted(SAME_PLACE))
def test_a_part_stands_where_the_layout_puts_it(layout, cid):
    body = layout["bodies"][SAME_PLACE[cid]]
    assert all(abs(a - b) < 1e-6 for a, b in zip(_box(COMPONENTS[cid]), body)), f"{cid}: {_box(COMPONENTS[cid])} against {body}"


def test_the_sensor_stands_at_its_place_on_two_bosses(layout):
    s, body = _box(COMPONENTS["vacuum-sensor"]), layout["bodies"]["vacuum sensor"]
    assert abs((s[0] + s[1]) / 2 - (body[0] + body[1]) / 2) < 1e-6 and abs((s[2] + s[3]) / 2 - (body[2] + body[3]) / 2) < 1e-6
    assert abs(s[4] - (B.DECK_TOP - B.BASE_H + B.SENSOR_BOSS[1])) < 1e-6          # on the bosses' tops
    grown = layout["clear"]["vacuum sensor"]                                       # the SparkFun board fits the layout's room
    assert s[0] >= grown[0] - 0.3 and s[1] <= grown[1] + 0.3 and s[2] >= grown[2] - 0.3 and s[3] <= grown[3] + 0.3


def test_the_regulator_keeps_out_of_everything_the_layout_keeps_clear(layout):
    reg = _box(COMPONENTS["regulator"])
    x0, x1, y0, y1 = B.REG_BODY
    assert [round(v, 6) for v in reg[:4]] == [x0, x1, y0, y1]
    assert abs(reg[4] - (B.SHELL + B.REG_FEET - B.BASE_H)) < 1e-6
    ends = [layout["clear"][n] for n in ("regulator's input wires", "regulator's output wires")]     # 10 mm for the wires at each x end
    assert ends[0][0] == pytest.approx(reg[0] - 10.0) and ends[1][1] == pytest.approx(reg[1] + 10.0)
    for n in ("light regulator", "regulator's input wires", "regulator's output wires"):
        clear = layout["clear"][n]
        hits = {k: layout["overlap"](clear, kb) for k, kb in {**layout["KEEP"], **layout["clear"]}.items() if k != n}
        assert "floor wire lane" in hits and "Pi shelf, base 1" in hits
        assert max(hits.values()) == 0.0, {k: v for k, v in hits.items() if v}
        lo, hi = layout["BASES"]["base 1"]
        assert lo <= clear[0] and clear[1] <= hi and clear[2] >= 0.0 and clear[5] <= layout["LIMIT_TOP"]


def _regulator(turn=(0, 0, 0), move=(0, 0, 0)):
    """The regulator's real solid in the Pi base's frame, as the page's rotation lays it, then turned about the bin's axes and moved."""
    from build123d import Compound, Rot
    c = COMPONENTS["regulator"]
    x, y, z = c["position_mm"]
    solid = Compound([b for b, _ in REG.bodies().values()])
    return B.Pos(x + move[0], y + move[1], z + B.BASE_H + move[2]) * Rot(*turn) * Rot(*c["rotation_deg"]) * solid


def _shared(a, b):
    both = a & b
    return 0.0 if both is None else B._vol(both)


def test_the_real_regulator_goes_into_its_seat_one_way_round(layout, pieces, decks):
    """T-0552: the solid, not its box; its feet, steps and spring tab decide what fits."""
    base, deck = pieces["pi"], decks["pi"]
    plug = [v + B.BASE_H * (i > 3) for i, v in enumerate(layout["clear"]["Pi USB-C plug (power)"])]
    for up in (0.0, 2.0, 5.0, 10.0, 15.0, 25.0, 45.0):                               # straight up and out, the Pi's plug in its socket
        reg = _regulator(move=(0, 0, up))
        for what in (base, deck, B.box(*plug)):
            assert _shared(reg, what) < 1e-3, f"the regulator is caught {up} mm up"
    for dx, dy in ((0.45, 0), (-0.45, 0), (0, 0.45), (0, -0.45)):                     # the maker's +/- 0.5 mm on a length, half of it at each side
        assert _shared(_regulator(move=(dx, dy, 0)), base) < 1e-3
    for dx, dy in ((0.8, 0), (-0.8, 0), (0, 0.8), (0, -1.1)):                         # and it is held in all four directions
        assert _shared(_regulator(move=(dx, dy, 0)), base) > 1.0, f"nothing holds it toward ({dx}, {dy})"
    assert _shared(_regulator(move=(0, 0, -0.1)), base) > 10.0, "it does not lie on its rails"
    for turn in ((180, 0, 0), (0, 180, 0), (0, 0, 180)):                              # face back; ends swapped; both
        assert _shared(_regulator(turn=turn), base) > 10.0, f"it also goes in turned by {turn}"
    b = _regulator().bounding_box()
    assert b.min.Y >= 6.5, "it stands in the floor wire lane"
    face = _regulator() & B.box(0, B.W, 0, B.REG_BODY[2] + 1.0, 0, B.BASE_H)
    assert _shared(face, face) > 100.0 and face.bounding_box().size.X < REG.STEP_2 + 1.0, "its printed face is not at the front"


def test_the_regulators_wires_and_screws_are_free(pieces):
    """No stop stands beside the terminal blocks' ends or in front of a terminal screw, so it can be wired in place too."""
    x0, x1, y0, _ = B.REG_BODY
    block = (y0 + REG.STEP_1_AT, B.REG_SIDE[0])
    assert block[1] - block[0] >= 20.0
    z0, z1 = B.SHELL + B.REG_FEET, B.SHELL + B.REG_FEET + REG.WIDTH
    for xa, xb in ((x0 - 10.0, x0), (x1, x1 + 10.0)):
        assert _shared(pieces["pi"], B.box(xa, xb, *block, z0, z1)) < 1e-6
    r = REG.SCREW[0] / 2
    for x in (x0 + REG.SCREW_IN, x1 - REG.SCREW_IN):
        assert _shared(pieces["pi"], B.box(x - r, x + r, y0, block[0], z0, z1)) < 1e-6


def test_the_pi_and_the_board_sit_on_their_standoffs(decks):
    pi = _box(COMPONENTS["pi"])
    assert abs(pi[4] - (B.DECK_TOP + B.PI_STANDOFF[1] - B.BASE_H)) < 1e-6
    for x, y in B.PI_HOLES:
        assert pi[0] + 3.0 < x < pi[1] - 3.0 and pi[2] + 3.0 < y < pi[3] - 3.0
        probe = B.box(x - 2.5, x - 1.5, y - 0.5, y + 0.5, B.DECK_TOP + 0.5, B.DECK_TOP + 1.5)   # in the boss, beside the pilot
        assert B._vol(decks["pi"] & probe) > 0.9, f"no standoff under the Pi's hole at ({x}, {y})"
    board, tray = _box(COMPONENTS["board"]), B.build_board_tray()
    x0, _, y0, _ = B.TRAY_RECT
    assert abs(board[4] - (B.SHELL + B.BOARD_UNDER - B.BASE_H)) < 1e-6           # 7 mm over the PLA floor (RK-11)
    assert abs(tray.bounding_box().max.Z - B.BOARD_UNDER) < 1e-6
    for hx, hy in B.BOARD_HOLES:
        x, y = B.BOARD_AT[0] + hx, B.BOARD_AT[1] + hy
        assert board[0] < x < board[1] and board[2] < y < board[3]
        ring = B.box(x - x0 + 1.6, x - x0 + 3.2, y - y0 - 0.3, y - y0 + 0.3, B.BOARD_UNDER - 1.0, B.BOARD_UNDER - 0.1)
        assert B._vol(tray & ring) > 0.4, f"no standoff under the board's hole at ({x}, {y})"


def test_the_deck_parts_stand_on_the_deck_and_the_pump_on_its_feet(decks):
    from bought import kq2t04
    for cid, pad in (("valve", 0.0), ("tee", B.TEE_AXIS - kq2t04.D / 2)):             # the round tee lies on its seat's pad, 0.9 high (T-0563)
        assert abs(_box(COMPONENTS[cid])[4] - (B.DECK_TOP - B.BASE_H + pad)) < 1e-6, cid
    pump = _box(COMPONENTS["pump"])
    assert (pump[1] - pump[0], pump[3] - pump[2]) == pytest.approx(B.PUMP_BODY)
    assert ((pump[0] + pump[1]) / 2, (pump[2] + pump[3]) / 2) == pytest.approx(B.PUMP_AT)
    assert pump[4] == pytest.approx(B.SHELL + B.PUMP_UP - B.BASE_H)


def test_the_round_pump_lies_level_between_its_feet():
    """The maker's drawing has no flat under the pump (T-0566): each foot touches its round, is whole under it, and the weight lies between them."""
    from bought import bumper_foot, kvp04
    assert B.PUMP_ROUND == (kvp04.MOTOR[0], kvp04.DIA) and B.PUMP_BODY == (kvp04.DIA, kvp04.LENGTH)
    assert B.FOOT == (bumper_foot.D, bumper_foot.H, bumper_foot.ROUND)
    at = B.Pos(*B.PUMP_AT, B.SHELL + B.PUMP_UP + kvp04.DIA / 2 - B.BASE_H)
    pump = {k: at * v[0] for k, v in kvp04.bodies().items()}
    ends = {"metal": (-kvp04.END + kvp04.REAR[1], kvp04.MOTOR_FACE), "body": (kvp04.MOTOR_FACE, kvp04.FACE)}
    for k, (name, _, foot) in enumerate(B.pump_feet()):
        on, f = ("metal", "body")[k // 2], foot.bounding_box()
        y0, y1 = (B.PUMP_AT[1] + e for e in ends[on])
        assert y0 <= f.min.Y and f.max.Y <= y1, f"{name} is not whole under the {on}"
        assert all(B._common(foot, p) < 1e-3 for p in pump.values()), name
        assert B._common(B.Pos(0, 0, 0.05) * foot, pump[on]) > 1e-4, f"{name} does not touch the pump"
    for p in pump.values():                                                          # the collars stay clear of it
        assert all(B._common(B.Pos(B.W, 0, -B.BASE_H) * a, p) < 1e-6 for a in B.base_fit("board")[0])


def test_nothing_is_added_in_the_joint_reserve_or_the_trough():
    for which, (lo, hi) in (("pi", B.DECK_X), ("board", B.DECK_X)):
        add, _ = B.base_fit(which)
        for a in add + [B.build_deck(which)]:
            b = a.bounding_box()
            assert lo - 1e-6 <= b.min.X and b.max.X <= hi + 1e-6, f"{which}: a seat stands in the joint reserve"
            assert b.max.Y <= B.TROUGH_Y0 + 1e-6, f"{which}: a seat stands in the trough"
    add, _ = B.base_fit("tower")
    assert all(a.bounding_box().max.X <= B.TOWER - B.SHELL - B.FIT_RESERVE + 1e-6 for a in add)
    behind = [a for a in add if a.bounding_box().max.Y > B.TROUGH_Y0]              # only what the cart meets on purpose (T-0379)
    assert len(behind) == 2 and sum(map(B._vol, behind)) == pytest.approx(B._vol(X.stem()) + B._vol(X.post()), abs=1e-3)


def test_a_deck_lies_on_its_wall_and_posts_and_its_screws_are_free(layout, pieces, decks):
    under, top = B.DECK_TOP - B.DECK_T, B.DECK_TOP
    head = 2.4                                                                     # mm, an M3 pan head [assumed]
    for which, deck in decks.items():
        base, ox = pieces[which], OFFSET[which][0]
        assert deck.is_valid and len(deck.solids()) == 1 and B._vol(deck & base) < 1e-3
        x0, x1 = B.DECK_X
        rest = B.box(x0, x1, *B.DECK_WALL_Y, under - 0.1, under)
        assert B._vol(base & rest) == pytest.approx(rest.volume, abs=1e-3), f"{which}: the deck wall does not reach the deck"
        for xa, xb, xs, ys in B.DECK_POSTS[which]:
            assert xa <= xs - B.DECK_SCREW[1] / 2 - 1.6 and xs + B.DECK_SCREW[1] / 2 + 1.6 <= xb, "a post's wall is under 1.6 mm"
            shank = B._cyl_z(xs - ox, ys, under - B.DECK_SCREW[2] + 0.1, top, B.DECK_SCREW[1] / 2 - 0.05)
            assert B._vol(base & shank) < 1e-3 and B._vol(deck & shank) < 1e-3, f"{which}: no way for the screw at x {xs}"
            assert B._vol(base & B._cyl_z(xs - ox, ys, under - 1.0, under, 3.0)) > 5.0, f"{which}: no post under the screw at x {xs}"
            seat = B._cyl_z(xs - ox, ys, top + 0.01, top + head, 2.8)
            assert B._vol(deck & seat) < 1e-3, f"{which}: a rib stands where the screw's head at x {xs} goes"
            hb = (xs - 2.8, xs + 2.8, ys - 2.8, ys + 2.8, top - B.BASE_H, top + head - B.BASE_H)
            hits = {n: layout["overlap"](hb, body) for n, body in layout["bodies"].items()}
            assert max(hits.values()) == 0.0, f"{which}: the screw's head at x {xs} meets {hits}"


def test_the_ribs_and_posts_keep_out_of_what_stands_beside_them(layout):
    for which in ("pi", "board"):
        ribs = [(a, b, c, d, B.DECK_TOP - B.BASE_H, B.DECK_TOP + B.DECK_RIB_H - B.BASE_H) for a, b, c, d in B.DECK_RIBS[which]]
        posts = [(a, b, B.DECK_POST_Y0[which], B.DECK_WALL_Y[0], B.SHELL - B.BASE_H, B.DECK_TOP - B.BASE_H) for a, b, _, _ in B.DECK_POSTS[which]]
        bodies = dict(layout["bodies"], **{c: _box(COMPONENTS[c]) for c in ("regulator", "vacuum-sensor", "board", "tee", "valve")})
        for part in ribs + posts:
            hits = {n: layout["overlap"](part, body) for n, body in bodies.items()}
            assert max(hits.values()) == 0.0, f"{which}: {part} meets {[n for n, v in hits.items() if v]}"


def test_the_decks_hold_their_load_off_the_loop():
    run = subprocess.run([sys.executable, str(ROOT / "lanes" / "cad" / "deck_sag.py")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


def test_the_loop_notch_rises_at_45_degrees_and_clears_the_pin(pieces):
    """T-0311: no part of a facing side wall is printed over air, and the rear pin's socket keeps its wall above the slope."""
    y0, y1 = B.LOOP_LANES_Y
    for which, xs in (("pi", (0.0, B.W - B.SHELL)), ("board", (0.0, B.W - B.SHELL)), ("tower", (B.TOWER - B.SHELL,))):
        for x in xs:
            for y in (y0 + 5.0, (y0 + y1) / 2, y1 - 5.0):
                z = B.LOOP_TOP + y - y0
                assert B._vol(pieces[which] & B.box(x, x + B.SHELL, y - 0.1, y + 0.1, B.SHELL, z - 0.2)) < 1e-6
                if not any(abs(y - py) < 4 and abs(z + 1 - pz) < 4 for py, pz in B.PIN_YZ):
                    assert B._vol(pieces[which] & B.box(x, x + B.SHELL, y - 0.1, y + 0.1, z + 0.2, z + 1.2)) > 0.5
    y, z = B.PIN_YZ[1]
    socket = B.PIN_D0 / 2 + B.PIN_FIT
    assert (z - (B.LOOP_TOP + y - y0)) / 2 ** 0.5 - socket >= 1.6, "the rear socket's wall over the slope is under four lines"
    assert y - B.PIN_BOSS / 2 >= B.PORT[1], "the rear pin's boss stands in the side port"
    assert z + B.PIN_D0 / 2 < 55.0, "the rear pin stands where B-006's strap and pad bear"


def test_the_loop_room_and_the_bases_share_no_volume(pieces, decks):
    room = B.box(-75.4, 425.0, B.LOOP_LANES_Y[0], 153.0, B.SHELL - B.BASE_H, B.LOOP_TOP - 0.6 - B.BASE_H)     # the chain lies inside it: test_loops.py
    for which in pieces:
        ox, oz = OFFSET[which]
        for what in (pieces, decks):
            if which in what:
                assert B._vol((B.Pos(ox, 0, -oz) * what[which]) & room) < 1e-3, f"the {which} base or deck stands in the loop's room"
    plain = B.Pos(B.W, 0, -B.BASE_H) * B.build_base()                            # undrawn, it would block the loop
    assert B._vol(plain & room) > 100.0


def test_the_jack_grommet_knockout_and_x_home_groove_are_in_the_tower_base(pieces):
    t, jack = pieces["tower"], COMPONENTS["dc-jack"]
    y, z, d = B.JACK
    assert (y, z - B.BASE_H) == (jack["position_mm"][1], jack["position_mm"][2])
    hole = B.box(0, B.SHELL, y - 1, y + 1, z - 1, z + 1)
    assert B._vol(t & hole) < 1e-6, "no hole for the jack"
    across, _ = B.JACK_RIBS                                                          # T-0552: an end of 10.0 passes, one of 11 meets only the ribs
    assert _shared(t, B._cyl_x(y, z, 0.0, B.SHELL, across / 2 - 0.01)) < 1e-6
    ribs = _shared(t, B._cyl_x(y, z, 0.0, B.SHELL, 5.5))
    assert 1.0 < ribs < 10.0, f"an 11 mm end meets {ribs} mm3 of rib"
    assert _shared(t, B.Pos(B.TOWER + jack["position_mm"][0], y, z) * JACK_MODEL.body()) < 1e-3
    ky, kz, kd, skin = B.KNOCKOUT
    assert B._vol(t & B.box(0, skin, ky - 1, ky + 1, kz - 1, kz + 1)) > 1.0          # the skin stays
    assert B._vol(t & B.box(skin + 0.1, B.SHELL, ky - 1, ky + 1, kz - 1, kz + 1)) < 1e-6
    c0, c1, deep, ys = B.XHOME
    groove = B.box(c0 + 0.5, c1 - 0.5, 1.0, ys, B.SHELL - deep + 0.2, B.SHELL - 0.2)
    assert B._vol(t & groove) < 1e-6, "the X home groove is not open along the outer wall"
    sx = B.TOWER + B.XHOME_SWITCH_X
    assert B._vol(t & B.box(c1, sx, ys - 1.0, ys + 1.0, B.SHELL - deep + 0.2, B.SHELL - 0.2)) < 1e-6
    assert B._vol(t & B.box(c0, c1, 0.0, ys + 1.5, B.SHELL + 0.01, B.BASE_H)) == pytest.approx(
        B._vol(B.build_base(B.TOWER, end="tower") & B.box(c0, c1, 0.0, ys + 1.5, B.SHELL + 0.01, B.BASE_H)), abs=1e-3), \
        "something stands over the groove that the plain tower base does not have"


# --- the board tray's fixing, the Pi cord's way in, the straps, every screw (T-0412) ---------------------------------
def _screws_of(which, screws=None):
    ox = OFFSET[which][0]
    return [(n, x - ox, *rest) for n, w, x, *rest in (screws or B.base_screws()) if w == which]


def _tray_in_base():
    return B.Pos(B.TRAY_RECT[0] - B.W, B.TRAY_RECT[2], B.SHELL) * B.build_board_tray()


def test_every_screw_in_the_bases_ends_inside_what_it_goes_into(pieces, decks):
    assert len(B.base_screws()) == 18                                              # decks 6, tray 2, board 4, Pi 4, sensor 2
    assert B.screw_faults(pieces["pi"], decks["pi"], None, _screws_of("pi")) == []
    assert B.screw_faults(pieces["board"], decks["board"], _tray_in_base(), _screws_of("board")) == []


def test_the_screw_check_bites(monkeypatch, pieces, decks):
    longer = [(*s[:6], s[6] + 2.0, s[7]) for s in B.base_screws()]                 # every screw 2 mm longer: each one is named
    for which, tray in (("pi", None), ("board", _tray_in_base())):
        bad = B.screw_faults(pieces[which], decks[which], tray, _screws_of(which, longer))
        assert {b.split(":")[0] for b in bad} == {s[0] for s in _screws_of(which)}
    monkeypatch.setattr(B, "TRAY_BOSS", (7.6, 2.0))                                # the tray as T-0183 drew it: 2 mm under an M3 x 8
    bad = B.screw_faults(pieces["board"], decks["board"], _tray_in_base(), _screws_of("board"))
    assert [b for b in bad if b.startswith("board tray 1: the tip comes out")]
    monkeypatch.setattr(B, "PI_STANDOFF", (6.0, 2.0, 2.2))                         # and the Pi's bosses at 2 mm
    bad = B.screw_faults(pieces["pi"], B.build_deck("pi"), None, _screws_of("pi"))
    assert len({b.split(":")[0] for b in bad}) == 4 and sum("the tip comes out" in b for b in bad) == 3    # the fourth meets the post under it


def test_the_board_tray_is_screwed_down_and_comes_out_again(layout, pieces, decks):
    tray = _tray_in_base()
    assert tray.is_valid and len(tray.solids()) == 1
    assert B._vol(tray & pieces["board"]) < 1e-3 and B._vol(tray & decks["board"]) < 1e-3
    board = layout["bodies"]["control board"]
    for x, y in B.TRAY_SCREWS:
        z = B.SHELL + B.TRAY_BOSS[1]
        assert z < B.SHELL + B.BOARD_UNDER, "the boss is as high as the board"
        way = (x - 3.0, x + 3.0, y - 3.0, y + 3.0, z - B.BASE_H, 0.0)                # the head (5.6) and a driver's shaft straight up, out of the base
        hits = {n: layout["overlap"](way, b) for n, b in layout["bodies"].items() if n != "control board's far end"}
        assert max(hits.values()) == 0.0, f"no way to the tray's screw at x {x}: {hits}"
        up = B._cyl_z(x - B.W, y, z + 0.01, B.BASE_H, 3.0)
        assert all(B._vol(p & up) < 1e-3 for p in (pieces["board"], decks["board"], tray))
        assert x < board[0] or x > board[1], "the screw is under the board"
    for dz in (5.0, 20.0, 40.0):                                                     # straight up, past the deck, its posts and the wall
        moved = B.Pos(0, 0, dz) * tray
        assert B._vol(moved & pieces["board"]) < 1e-3 and B._vol(moved & decks["board"]) < 1e-3


def test_the_pi_cords_plug_goes_in_and_its_bung_closes_the_slot(pieces):
    t, (pw, ph) = pieces["tower"], PI_SUPPLY.PLUG[:2]                                # the plug as its maker draws it (T-0552)
    gy, gz, gw, gh = B.GROMMET
    assert (gw - pw) / 2 >= 1.25 and (gh - ph) / 2 >= 1.15
    assert B._vol(t & B.box(-1, B.SHELL + 1, gy - gw / 2, gy + gw / 2, gz - gh / 2, gz + gh / 2)) < 1e-6
    n0, n1, nh = B.PLUG_NOTCH                                                       # then through both facing walls, over the 24 V pair (2.2 mm)
    over = B.box(-B.SHELL, B.SHELL, (n0 + n1 - pw) / 2, (n0 + n1 + pw) / 2, B.SHELL + 2.7, B.SHELL + 2.7 + ph)
    assert B.SHELL + 2.7 + ph <= B.SHELL + nh
    assert B._vol(t & (B.Pos(B.TOWER, 0, 0) * over)) < 1e-6 and B._vol(pieces["pi"] & over) < 1e-6
    bung = B.build_cord_bung()
    assert bung.is_valid and len(bung.solids()) == 1 and B._vol(bung & t) < 1e-3
    assert bung.bounding_box().min.X > 0.0, "the bung stands out of the wall"
    assert B._vol(t & (B.Pos(-0.6, 0, 0) * bung)) > 0.1, "nothing snaps behind the wall"
    cord = B._cyl_x(gy, gz - gh / 2, -0.5, 5.0, B.CORD_D / 2)
    assert B._vol(cord & t) < 1e-3 and B._vol(cord & bung) < 1e-3
    lo, hi = (0.0, gy - 12, gz - 9), (B.SHELL, gy + 12, gz + 8)
    assert B.see_through(lo, hi, 0, [t]) > 100.0 and B.see_through(lo, hi, 0, [t, bung, cord], thin=0.05, probe=0.1) < 0.1


def _tee():
    """The tee as bought, where the page has it, in the board deck's frame."""
    from bought import kq2t04
    at = B.Pos(*_in_piece("board", *COMPONENTS["tee"]["position_mm"]))
    return {k: at * v for k, (v, _) in kq2t04.bodies().items()}


def test_the_tee_stands_in_its_seat_and_cannot_lean(decks):
    """T-0558: the bought tee between two walls, on a pad under its straight way; free by a hand's fit, stopped by the walls when it leans."""
    from bought import kq2t04
    from build123d import Axis
    tee, deck = _tee(), decks["board"]
    assert COMPONENTS["tee"]["size_mm"] == pytest.approx(kq2t04.ENVELOPE)
    (x0, x1), (y0, y1) = B.STRAPS[1]
    assert (x1 - x0, y1 - y0) == pytest.approx(kq2t04.ENVELOPE[:2])
    whole = tee["body"] + tee["buttons"]
    assert B._vol(whole & deck) < 1e-3, "the tee meets its seat"
    assert B._vol((B.Pos(0, 0, -0.1) * whole) & deck) > 0.05, "nothing carries the tee"
    play = (B.TEE_SEAT[1] - kq2t04.D) / 2
    assert 0.2 <= play <= 0.3 and B.TEE_SEAT[3] >= B.TEE_AXIS + 3.0
    for s in (-1, 1):
        assert B._vol((B.Pos(0, s * (play + 0.1), 0) * tee["body"]) & deck) > 1.0
        hub = Axis((0, (y0 + y1) / 2, B.DECK_TOP + B.TEE_AXIS), (1, 0, 0))
        assert B._vol(tee["body"].rotate(hub, s * 8.0) & deck) > 0.5, "the tee can lean by 8 degrees"


def test_the_tees_two_ties_go_round_its_arms_and_lie_inside_the_deck(decks, layout):
    """Each tie (S-076: 2.4 x 1.1) goes over an arm between seat and button, down through two slots and across in a groove under the deck."""
    from bought import kq2, kq2t04
    tee, deck, under, (gw, gd) = _tee(), decks["board"], B.DECK_TOP - B.DECK_T, B.STRAP_GROOVE
    assert gd >= 1.1 and gw >= 2.4 + 1.0 and B.DECK_T - gd >= 0.8                  # the tie and four layers over it
    (x0, x1), (y0, y1) = B.STRAPS[1]
    xm, ym, at, near = (x0 + x1) / 2 - B.W, (y0 + y1) / 2, B.TEE_TIE[0], B.TEE_TIE[2]
    assert at - 1.2 >= B.TEE_SEAT[0] and at + 1.2 <= kq2t04.L1 - kq2.BUTTON_T - kq2.NECK[1], "the tie is not on the arm alone"
    top = B.DECK_TOP + B.TEE_AXIS + kq2t04.D / 2
    slots, grooves = B.tee_ties()
    assert len(slots) == 4 and len(grooves) == 2
    for s in (-1, 1):
        xa, xb = xm + s * at - 1.2, xm + s * at + 1.2
        tie = B.box(xa, xb, ym - near - 1.3, ym + near + 1.3, under, under + 1.1) + B.box(xa, xb, ym - near - 1.3, ym + near + 1.3, top, top + 1.1)
        for sy in (-1, 1):
            tie += B.box(xa, xb, *sorted((ym + sy * (near + 0.2), ym + sy * (near + 1.3))), under, top + 1.1)
        assert B._vol(tie & deck) < 1e-3 and B._vol(tie & (tee["body"] + tee["buttons"])) < 1e-3
        box = (xa + B.W, xb + B.W, ym - near - 1.3, ym + near + 1.3, B.DECK_TOP - B.BASE_H, top + 1.1 - B.BASE_H)
        assert max(layout["overlap"](box, b) for n, b in layout["bodies"].items() if n != "tee") == 0.0
        assert max(layout["overlap"](box, (*b, *_deck_z())) for b in B.DECK_RIBS["board"]) == 0.0
        assert B._vol(deck & B.box(xa, xb, ym - 4.0, ym + 4.0, under + gd, B.DECK_TOP)) == pytest.approx(2.4 * 8.0 * (B.DECK_T - gd), rel=1e-6)


def _deck_z():
    return B.DECK_TOP - B.BASE_H, B.DECK_TOP + B.DECK_RIB_H - B.BASE_H


def test_the_valves_screws_hold_it_and_stay_inside_the_deck(layout, decks):
    """T-0541: two #6-32 flat heads from below. Whatever head of the published range is in the box, it stays out of the chain's way,
    is stopped by the plastic, and its thread ends inside the valve's 7/32 in."""
    from bought import flat_6_32 as F
    under, top = B.DECK_TOP - B.DECK_T, B.DECK_TOP
    hole, mouth, angle, length = B.VALVE_SCREW
    slope = math.tan(math.radians(angle / 2))
    assert (length, angle) == (F.L, F.ANGLE) and hole >= F.D + 0.25
    (xa, ya), (xb, yb) = B.valve_screws()
    assert math.hypot(xb - xa, yb - ya) == pytest.approx(B.VALVE_HOLES)
    body = layout["bodies"]["valve"]
    assert ((xa + xb) / 2, (ya + yb) / 2) == pytest.approx(((body[0] + body[1]) / 2, (body[2] + body[3]) / 2))
    for head in (F.HEAD_D_MIN, F.HEAD_D):
        deep = (mouth - head) / 2 / slope                                            # how far the head lies inside the underside
        assert deep >= 0.1, "the head stands out under the deck"
        assert deep + (head - hole) / 2 / slope <= B.DECK_T - 0.1, "the countersink goes right through"
        into = length + deep - B.DECK_T
        assert 3 * 25.4 / 32 <= into <= B.VALVE_DEEP - 0.5, f"{into:.2f} mm of screw in the valve"
    for (x, y), (_, _, screw) in zip(B.valve_screws(), B.valve_fasteners()):
        s = B.Pos(-B.W, 0, B.BASE_H) * screw
        assert B._vol(decks["board"] & s) < 1e-3 and s.bounding_box().min.Z >= under
        assert B._vol(decks["board"] & (B.Pos(0, 0, 0.3) * s)) > 1.0, "the plastic does not stop the head"
        assert B._vol(decks["board"] & B._cyl_z(x - B.W, y, top - 0.5, top, 8.0)) > 60.0, "no plate round the screw"
    xm, (y0, y1) = sum(B.STRAPS[0][0]) / 2 - B.W, B.STRAPS[0][1]                        # no slot is left for a tie over the vent
    ring = [B.box(x - 0.5, x + 0.5, (y0 + y1) / 2 - 5, (y0 + y1) / 2 + 5, under, top) for x in (xm - 25.0, xm + 25.0)]
    assert all(B._vol(decks["board"] & r) == pytest.approx(r.volume, rel=1e-6) for r in ring)


# --- the motor cables' spare length on the board deck (T-0456) ---------------------------------------------------------
def _coil():
    """The coil's box in the bin frame."""
    b = B.coil_box()
    return (*b[:4], b[4] - B.BASE_H, b[5] - B.BASE_H)


def test_the_spare_cables_coil_has_a_place_of_its_own(layout, pieces, decks):
    """The coil as a box: clear of every part with its plugs and air, the wire lanes, the chain's lanes, the trough and the bins' floor."""
    coil = _coil()
    hits = {n: layout["overlap"](coil, c) for n, c in {**layout["clear"], **layout["KEEP"]}.items()}
    assert "control board" in hits and "pump" in hits and "floor wire lane" in hits and any("loop" in n for n in hits)
    assert max(hits.values()) == 0.0, {n: v for n, v in hits.items() if v}
    lo, hi = layout["BASES"]["base 2"]
    assert lo + B.FIT_RESERVE <= coil[0] and coil[1] <= hi - B.FIT_RESERVE and coil[3] <= B.TROUGH_Y0
    assert layout["LIMIT_TOP"] - coil[5] >= 5.0                                      # what a thicker cable may still take: wires of 1.8 mm end at base height 65 of 68
    drawn = B.box(coil[0] - B.W, coil[1] - B.W, coil[2], coil[3], B.coil_box()[4] + 0.01, B.coil_box()[5])
    for what in (pieces["board"], decks["board"], B.Pos(B.TRAY_RECT[0] - B.W, B.TRAY_RECT[2], B.SHELL) * B.build_board_tray()):
        assert B._vol(what & drawn) < 1e-3


def test_the_coil_holds_the_whole_spare_length():
    """What is over of the three 2,000 mm cables by `cable_runs.py` (ICD-02 section 4's table), and the box is as high as that length needs."""
    path = ROOT / "lanes" / "elec" / "scripts" / "cable_runs.py"
    spec = importlib.util.spec_from_file_location("_t0456_cable_runs", path)
    runs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runs)
    cut = runs.cut_lengths()
    assert B.COIL_SPARE == {"W03": 2000 - cut["track motor X"][1], "W04": 2000 - cut["lift motor Z"][1], "W05": 2000 - cut["reach motor Y"][1]}
    x0, x1, y0, y1, z0, z1 = B.coil_box()
    wire = sum(B.COIL_SPARE.values()) * B.COIL_WIRES * math.pi / 4 * B.COIL_WIRE ** 2
    assert wire / ((x1 - x0) * (y1 - y0) * (z1 - z0)) <= B.COIL_FILL


def test_the_coils_ties_go_in_from_above_and_hold_it(layout, decks):
    """Each saddle carries the coil and has an open way for a tie (S-076): down in front, round, up behind, with nothing above either mouth
    but the open base; deck screwed down, board, pump, valve and tee in place, chain under the deck."""
    y0, y1, h = B.COIL_SADDLE
    w, r_in, r_out, straight = B.COIL_TIE
    top, ym = B.DECK_TOP + h, (y0 + y1) / 2
    assert w >= 2.4 + 1.0 and r_out - r_in >= 1.1 + 0.5
    assert ym == pytest.approx(sum(B.COIL_Y) / 2) and len(B.COIL_SADDLES) == 3
    for xa, xb in B.COIL_SADDLES:
        assert B.COIL_X[0] <= xa and xb <= B.COIL_X[1]
        xm, zc, mid = (xa + xb) / 2 - B.W, top - straight, (r_in + r_out) / 2
        tie = B._cyl_x(ym, zc, xm - 1.2, xm + 1.2, mid + 0.55) - B._cyl_x(ym, zc, xm - 2, xm + 2, mid - 0.55) - B.box(xm - 2, xm + 2, y0, y1, zc, top)
        for s in (-1, 1):
            ys = sorted((ym + s * (mid - 0.55), ym + s * (mid + 0.55)))
            tie += B.box(xm - 1.2, xm + 1.2, *ys, zc, B.BASE_H)                       # and straight up out of the base
            hits = {n: layout["overlap"]((xm + B.W - 1.2, xm + B.W + 1.2, *ys, top - B.BASE_H, 0.0), b) for n, b in layout["bodies"].items()}
            assert max(hits.values()) == 0.0, {n: v for n, v in hits.items() if v}
        assert B._vol(decks["board"] & tie) < 1e-6, f"the saddle at x {xa:g} has no way for its tie"
        assert tie.bounding_box().min.Z >= B.DECK_TOP                                 # over the plate: the chain under it is not touched
        core = B.box(xm - 1.2, xm + 1.2, ym - 1, ym + 1, top - 3.0, top)
        assert B._vol(decks["board"] & core) == pytest.approx(core.volume, rel=1e-6), "nothing for the tie to pull against"
    ends = [(a - 1.0, b + 1.0) for a, b in B.LOOP_TIES]                               # the chain's ties: their heads stand on the deck, under the coil
    assert all(xb <= a or b <= xa for xa, xb in B.COIL_SADDLES for a, b in ends) and h >= 5.0 + 2.0


def test_nothing_stands_over_the_coil(layout):
    """Laid in from above: from the coil up to the bins' floor its whole box is free of every part in the bases."""
    c = _coil()
    over = (*c[:4], c[4], 0.0)
    hits = {n: layout["overlap"](over, b) for n, b in {**layout["bodies"], **layout["WIRES"]}.items()}
    assert max(hits.values()) == 0.0, {n: v for n, v in hits.items() if v}


# --- the X home switch's stem and the stop post (T-0379; sized by mech, T-0373) ---------------------------------------
def test_the_drawn_stem_and_post_stand_in_the_room_mech_checked(layout, pieces):
    """Drawn from section_check.py's XH_* names; all of it inside base_layout.py's boxes but for the 45 degree undersides and the fillets."""
    S, put = X.S, B.Pos(-B.TOWER, 0, -B.BASE_H)
    drawn = X.stem() + X.post()
    assert X.POST_STEP == layout["POST_STEP"] and X.WEB_X0 == pytest.approx(layout["web_x"][0])
    room = None
    for n, bx in {**{k: v for k, v in layout["SEAT"].items() if "stem" in k}, **layout["POST"]}.items():
        room = B.box(*bx) if room is None else room + B.box(*bx)
    for bx in ((X.WEB_X0, X.LEG_X[0], S.XH_LEGS_Y[0][0], S.XH_LEGS_Y[1][1], X.HEAD_Z0 - 5.0, X.HEAD_Z0),         # behind the legs, under the head
               (X.LEG_X[1], S.XH_NIB_X, *S.XH_WEB_Y, S.XH_NIB_Z[0] - 4.2, S.XH_NIB_Z[0]),                          # under the nib
               (X.POST_STEP[0], S.XH_POST_X, *S.XH_POST_Y, X.POST_STEP[1], X.POST_STEP[1] + 4.0),
               (X.LEG_X[0] - X.FILLET, X.LEG_X[1] + X.FILLET, S.XH_LEGS_Y[0][0], S.XH_LEGS_Y[1][1], S.FLOOR_Z, S.FLOOR_Z + X.FILLET)):
        room += B.box(*bx)
    above = drawn & B.box(-200, 100, 0, 250, S.FLOOR_Z, 50)
    assert B._vol(above - room) < 1e-2
    assert B._vol(above - put * pieces["tower"]) < 1e-2, "the tower base does not hold all of it"
    for y in S.XH_LEGS_Y:                                                              # each leg is mech's section where it bends
        cut = X.stem() & B.box(-90, -60, *y, -45.0, -44.0)
        assert B._vol(cut) == pytest.approx(S.XH_LEG_T * S.XH_LEG_W, rel=1e-6)


def test_the_demo_places_the_switch_and_its_wire_where_cad_draws_them():
    c, case = COMPONENTS["x-home-switch"], X.hardware()["switch"].bounding_box()       # its x runs from the lugs' ends to the plunger's
    assert c["rotation_deg"] == [0, 90, 0]                                             # hinge up, lever toward the cart
    centre = (case.min.X + X.d2f.LUG[2] + X.d2f.HEIGHT / 2, (case.min.Y + case.max.Y) / 2, (case.min.Z + case.max.Z) / 2)
    assert centre == pytest.approx(c["position_mm"], abs=0.01)
    doc = json.loads((ROOT / "demo" / "components.json").read_text())
    wire = next(e for part in doc.values() if isinstance(part, list) for e in part if isinstance(e, dict) and e.get("id") == "w-x-home")
    assert [tuple(p) for p in wire["points_mm"][-5:]] == X.WIRE_PATH[1:]


def test_the_cart_homes_against_the_drawn_switch_and_ends_on_the_drawn_post(pieces):
    out = X.check(pieces["tower"])
    assert out["lever_past_its_trip_at_the_nib_mm"] == pytest.approx(B.P.CARD_THICKNESS_MM, abs=1e-3)       # the gauge is a Magic card
    assert out["trip_to_the_stop_post_least_mm"] == pytest.approx(X.S.xh_room, abs=0.01)                      # drawn as mech worked it out


@pytest.mark.parametrize("name, value, says", [
    ("XH_NIB_X", X.S.XH_NIB_X - 3.0, "past its trip before the nib"),                   # the nib 3 mm away from the cart: the lever is crushed
    ("XH_NIB_X", X.S.XH_NIB_X + 0.3, "may never trip"),
    ("XH_POST_X", X.S.XH_POST_X + 1.5, "before the cart has run on"),
    ("XH_POST_X", X.S.XH_POST_X - 3.0, "with the cart on the post|before the post stops"),            # the wheels reach the legs, the lift motor the wall
])
def test_the_check_bites(monkeypatch, name, value, says):
    monkeypatch.setattr(X.S, name, value)
    with pytest.raises(AssertionError, match=says):
        X.check()


def test_the_check_fails_when_a_driver_cannot_reach_the_lower_screw(monkeypatch):
    monkeypatch.setattr(X, "POST_TOP", -2.0)
    with pytest.raises(AssertionError, match="no way for the driver"):
        X.check()


OLD_RIBS = ((231.0, 417.0, 126.0, 128.0), (231.0, 233.0, 68.0, 128.0), (285.0, 287.0, 68.0, 128.0), (343.5, 345.5, 83.0, 128.0),
            (412.75, 414.75, 75.5, 128.0), (231.0, 417.0, 83.0, 85.0))                  # the board deck's ribs before T-0562, its comb at x 238


def _tube(run):
    """A drawn tube as a solid in the board deck's frame: a rod along each piece, a ball at each point."""
    from build123d import Cylinder, Sphere, Vector
    pts = [Vector(*_in_piece("board", *p)) for p in run["points_mm"]]
    out = None
    for a, b in zip(pts, pts[1:]):
        rod = B.Plane(origin=a, z_dir=b - a) * Cylinder(run["diameter_mm"] / 2, (b - a).length, align=(B.Align.CENTER, B.Align.CENTER, B.Align.MIN))
        for s in (rod, B.Pos(*b) * Sphere(run["diameter_mm"] / 2)):
            out = s if out is None else out + s
    return out


def test_the_valves_tubes_lie_free_on_the_board_deck(layout, decks, monkeypatch):
    """T-0562: both tubes pass the drawn deck, and the layout's check of them turns red on the deck as it was."""
    air, beside = layout["tube_air"], layout["beside_the_tubes"]
    monkeypatch.setitem(B.DECK_RIBS, "board", OLD_RIBS)
    monkeypatch.setitem(B.LEVER_RACKS, "board", (238.0, 94.0, 3, 1))
    old = B.build_deck("board")
    for run in layout["VALVE_TUBES"].values():
        pts, d = run["points_mm"], run["diameter_mm"]
        tube = _tube(run)
        assert B._vol(decks["board"] & tube) < 1e-3 and B._vol(old & tube) > 5.0, run["id"]
        assert layout["least_bend"](pts) >= layout["TUBE_BEND"]
        assert air(pts, d, beside())[0] >= layout["TUBE_AIR"] - 1e-9
        assert air(pts, d, beside(OLD_RIBS))[0] < 0, f"{run['id']}: the check does not see the old ribs"
    assert air(layout["VALVE_TUBES"]["t-pump-valve"]["points_mm"], 4.0, beside(None, 238.0))[0] < 0      # nor may the comb go back
    assert layout["least_bend"]([(0, 0, 0), (0, 13, 0), (7.3, 20.3, 0)]) > 10 > layout["least_bend"]([(0, 0, 0), (0, 5, 0), (5, 5, 0)])


def test_the_valves_fittings_turn_free_over_the_board_deck(decks):
    """T-0562: a thread stops where it stops, so the nut must clear the deck with a corner down too."""
    sys.path.insert(0, str(HERE.parent))
    from bought import ev3, kq2h03_32a as FIT
    x, y, z = COMPONENTS["valve"]["position_mm"]
    z += ev3.PORT_Z - ev3.HEIGHT / 2
    for side in (-1, 1):
        near = x + side * ev3.BASE[1] / 2                                             # the valve's flat, the fitting's shoulder
        nut = near + side * FIT.GASKET[1]
        px, py, pz = _in_piece("board", nut, y, z)
        swept = B._cyl_x(py, pz, *sorted((px, px + side * FIT.HEX_H)), FIT.CORNERS / 2 + 0.4)
        assert B._vol(decks["board"] & swept) < 1e-6, "less than 0.4 mm under a corner of the nut"
        body = B._cyl_x(py, pz, *sorted((px, px + side * (FIT.ABOVE - FIT.GASKET[1]))), FIT.BODY_D / 2 + 0.4)
        assert B._vol(decks["board"] & body) < 1e-6
        floor = B.box(px - 0.5, px + 0.5, py - 1, py + 1, B.DECK_TOP - B.DECK_T, B.DECK_TOP - B.NUT_POCKET[3])
        assert B._vol(decks["board"] & floor) == pytest.approx(floor.volume)          # 1.2 mm of plate stay over the chain
    assert B.DECK_T - B.NUT_POCKET[3] >= 1.0
