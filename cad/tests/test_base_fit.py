"""What stands in the bases (T-0183): the seats drawn in `bin_shell.base_fit()` hold the parts where T-0089's layout
(`lanes/mech/base_layout.py`) and `demo/components.json` put them, and keep out of what they must keep out of.

The layout script is mech's; it is run here, not changed. Seven of the eight bought parts stand exactly where it says.
The eighth, the regulator, is the Mean Well DDR-15G-5 ADR-0019 chose after T-0089 sized an unchosen 25 mm box; it is
checked here against the layout's own keep-outs and every other part's keep-clear box instead.
"""
import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402

LAYOUT = ROOT / "lanes" / "mech" / "base_layout.py"
COMPONENTS = {c["id"]: c for c in json.loads((ROOT / "demo" / "components.json").read_text())["components"]}
# demo id -> base_layout.py name
SAME_PLACE = {"pump": "pump", "valve": "valve", "tee": "tee", "board": "control board", "pi": "Raspberry Pi 4",
              "dc-jack": "24 V jack"}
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
    grow = (10.0, 10.0, 0.5, 1.0, 2.0, 5.0)                                        # terminals at its x ends; air (RK-11)
    clear = (reg[0] - grow[0], reg[1] + grow[1], reg[2] - grow[2], reg[3] + grow[3], reg[4] - grow[4], reg[5] + grow[5])
    keep = dict(layout["KEEP"])
    sx0, sx1, sy0, sy1 = B.PI_SHELF                                               # the shelf as drawn (y from 64, not 60)
    keep["Pi shelf, base 1"] = (sx0, sx1, sy0, sy1, B.DECK_TOP - B.DECK_T - B.BASE_H, B.DECK_TOP - B.BASE_H)
    hits = {k: layout["overlap"](clear, kb) for k, kb in keep.items()}
    hits.update({n: layout["overlap"](clear, c) for n, c in layout["clear"].items() if n != "light regulator"})
    assert max(hits.values()) == 0.0, {k: v for k, v in hits.items() if v}
    lo, hi = layout["BASES"]["base 1"]
    assert lo <= clear[0] and clear[1] <= hi and clear[2] >= 0.0 and clear[5] <= layout["LIMIT_TOP"]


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
    for cid in ("valve", "tee"):
        assert abs(_box(COMPONENTS[cid])[4] - (B.DECK_TOP - B.BASE_H)) < 1e-6
    pump = _box(COMPONENTS["pump"])
    assert abs(pump[4] - (-B.BASE_H + B.SHELL + 5.0)) < 1e-6                     # 5 mm rubber feet [assumed]
    for x, y in B.PUMP_FEET:
        assert pump[0] < x < pump[1] and pump[2] < y < pump[3]
    for (bx0, bx1), (by0, by1) in B.STRAPS:                                         # a strap slot each side, through the deck
        for x in (bx0 - B.STRAP_SLOT[2] - B.STRAP_SLOT[0] / 2, bx1 + B.STRAP_SLOT[2] + B.STRAP_SLOT[0] / 2):
            probe = B.box(x - 0.5, x + 0.5, (by0 + by1) / 2 - 0.5, (by0 + by1) / 2 + 0.5, B.DECK_TOP - B.DECK_T, B.DECK_TOP)
            assert B._vol(decks["board"] & (B.Pos(-B.W, 0, 0) * probe)) < 1e-6


def test_nothing_is_added_in_the_joint_reserve_or_the_trough():
    for which, (lo, hi) in (("pi", B.DECK_X), ("board", B.DECK_X)):
        add, _ = B.base_fit(which)
        for a in add + [B.build_deck(which)]:
            b = a.bounding_box()
            assert lo - 1e-6 <= b.min.X and b.max.X <= hi + 1e-6, f"{which}: a seat stands in the joint reserve"
            assert b.max.Y <= B.TROUGH_Y0 + 1e-6, f"{which}: a seat stands in the trough"
    add, _ = B.base_fit("tower")
    assert all(a.bounding_box().max.X <= B.TOWER - B.SHELL - B.FIT_RESERVE + 1e-6 for a in add)
    assert all(a.bounding_box().max.Y <= B.TROUGH_Y0 for a in add)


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
            hits = {n: layout["overlap"](part, body) for n, body in bodies.items() if n != "light regulator"}   # T-0089's unchosen one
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
    room = B.box(-70.4, 425.0, B.LOOP_LANES_Y[0], 153.0, B.SHELL - B.BASE_H, B.LOOP_TOP - 1.0 - B.BASE_H)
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
