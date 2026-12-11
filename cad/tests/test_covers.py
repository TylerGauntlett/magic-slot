"""The magnetic covers (ADR-0018, T-0124): the checks in bin_shell.verify() must be able to fail, and the magnet pairs
as drawn must hold what lanes/cad/magnet_pull.py says they hold."""
import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402


@pytest.fixture(scope="module")
def wall():
    return B.wall_assembly()


def _back_area(pieces):
    lo_y = B.LIP_Y0 - 0.1
    hi = [B.P.BLOCKS_WIDE * B.W + B.CAP, B.Y_BACK + B.SHELL, B.NZ * B.H + B.LID_T]
    depths = (0.1 + B.LIP_T / 2,) + tuple(B.Y_BACK - lo_y + d for d in B.WALL_DEPTHS)
    area = 0.0
    for c in range(B.P.BLOCKS_WIDE):
        area += B.see_through([c * B.W, lo_y, -B.BASE_H], [(c + 1) * B.W, hi[1], hi[2]], 1, pieces, depths)
    return area


def test_a_missing_back_cover_opens_the_back(wall):
    solids = [s for _, _, s in wall]
    assert _back_area(solids) < 2.0
    without = [s for t, _, s in wall if t != "back1"]
    assert _back_area(without) > 1000.0


def test_every_cover_has_two_pairs_on_one_axis(wall):
    pairs = B.cover_pairs()
    assert len(pairs) == 16                                       # two pairs on each of eight covers (ADR-0018)
    assert all(coaxial for *_, coaxial in pairs)
    holders = {h for _, _, h, _ in B.cover_magnets()}
    tags = {t for t, _, _ in wall}
    assert holders <= tags
    covers = {h for n, _, h, _ in B.cover_magnets()[0::2]}
    assert covers == {"lid0", "lid1", "lid2", "back0", "back1", "back2", "tower_lid", "cap_lid"}


def test_the_drawn_gaps_are_the_ones_the_pull_model_checks():
    spec = importlib.util.spec_from_file_location("magnet_pull", ROOT / "lanes" / "cad" / "magnet_pull.py")
    mp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mp)
    drawn = sorted({gap for *_, gap, _ in B.cover_pairs()})
    assert drawn == sorted(set(mp.GAPS_DRAWN.values()))
    mp.main()                                                     # raises if a pair holds less than its cover needs


def test_the_rails_stand_in_sockets_that_fail_when_broken(wall):
    """T-0147 (ADR-0016 Amendment 2, B3): the socket checks in bin_shell.verify() must be able to fail."""
    at = {t: s for t, _, s in wall}
    top, track = B.top_rail_body(), B.track_rail_body()
    tower, cap = at["tower1"], at["cap1"]
    assert B._common(tower, top) < 1e-3 and B._common(cap, top) < 1e-3
    assert B._vol(tower & B.Pos(-0.01, 0, 0) * top) > 1e-4                    # pushed against the tower's stop
    assert B._vol(cap & B.Pos(1.99, 0, 0) * top) < 1e-3 < B._vol(cap & B.Pos(2.01, 0, 0) * top)   # 2.0 mm short of the cap's
    longer = B.rail_body(B.top_rail_span()[0], B.top_rail_span()[1] + 2.5, B.GUIDE_Y, B.NZ * B.H, up=-1, far_slot=True)
    assert B._common(cap, longer) > 1e-3                                       # a rail 2.5 mm too long meets the stop
    assert B._common(at["tower_base"], track) < 1e-3 and B._vol(at["tower_base"] & B.Pos(0, 0, -0.01) * track) > 1e-4
    assert B._vol(at["cap_base"] & B.Pos(0, 0, -0.5) * track) < 1e-3          # ADR-0027: the cap carries no track rail (T-0187)
    # nothing of a socket behind its web hangs below the ledge, where the umbilical passes; the gusset is in front
    ledge = B.NZ * B.H - B.RAIL - B.SOCKET_WALL
    for s in (tower, cap):
        assert B._vol(s & B.box(-B.TOWER + B.SHELL, B.P.BLOCKS_WIDE * B.W + B.CAP - B.SHELL, B.GUIDE_Y - B.RAIL / 2, B.Y_BACK, ledge - 30, ledge)) < 1e-3
    assert B._vol(tower & B.box(-B.TOWER, -B.TOWER + 40, B.GUIDE_Y - B.RAIL / 2 - B.SOCKET_WALL, B.GUIDE_Y - B.RAIL / 2,
                                ledge - B.GUSSET, ledge)) > 10.0
    L = B.lid_load_kg()
    assert L["kg"] == L["lift_kg"] < L["centre_kg"] < 2.5                       # T-0188: the lift's budget, not the full 1.9 mm (ICD-01 section 5)


def test_the_base_joint_checks_fail_when_broken(wall):
    """T-0187's proposal, T-0202: bin_shell._base_joint() must fail with the pins cut off, a 11 mm tongue, or no leaf."""
    at = {t: s for t, _, s in wall}
    kind = {t: k for t, k, _ in wall}
    track = B.track_rail_body()
    B._base_joint(at, kind, track)                                             # as drawn: passes
    W, H0 = B.W, B.BASE_H
    no_pins = dict(at)
    for y, z in B.PIN_YZ:
        no_pins["base0"] = no_pins["base0"] - B.box(W, W + 20, y - 4, y + 4, z - H0 - 4, z - H0 + 4)
    with pytest.raises(AssertionError, match="pins of base0"):
        B._base_joint(no_pins, kind, track)
    x0 = B.track_rail_pieces()[1][0]
    left = f"base{round(x0 / W) - 1}"
    short = dict(at)
    short[left] = at[left] - B.box(x0 + 11.0, x0 + 13.0, B.TRACK_Y - B.SADDLE_W, B.TRACK_Y + B.SADDLE_W, -H0, -H0 + B.TRACK_Z0 + 5)
    with pytest.raises(AssertionError, match="does not project 12"):
        B._base_joint(short, kind, track)
    xe = B.track_rail_pieces()[-1][1]
    last = f"base{B.P.BLOCKS_WIDE - 1}"
    no_leaf = dict(at)
    no_leaf[last] = at[last] - B.Pos(0, 0, -H0) * B.leaf_zone(xe)
    with pytest.raises(AssertionError, match="leaf at the end of the line"):
        B._base_joint(no_leaf, kind, track)


def test_each_contact_half_sits_on_a_step_with_its_nose_flush(wall):
    """T-0202: the Adafruit 5467 seats are the maker's size; each half's flange bears on a step at its nose's length plus
    its thickness behind the face, so its nose is flush with the face and the pins' springs cannot push it in."""
    at = {t: s for t, _, s in wall}
    y, z = B.CONTACT_YZ
    for base, xf, s, half in (("base0", B.W, -1, "plug"), ("base1", B.W, 1, "socket")):
        fy, fz, ft, ny, nz, nf = B.CONTACT_HALF[half]
        step = nf + ft
        # a thin slice of the ring between the nose's outline and the flange's, just in front of and just behind the step
        ring_y = (y + ny / 2 + B.CONTACT_FIT + 0.1, y + fy / 2 - 0.1)
        for depth, full in ((step - 0.3, False), (step + 0.3, True)):
            x0 = xf + s * (depth - 0.1)
            x1 = xf + s * (depth + 0.1)
            probe = B.box(min(x0, x1), max(x0, x1), ring_y[0], ring_y[1], z - 1.0 - B.BASE_H, z + 1.0 - B.BASE_H)
            v = B._vol(at[base] & probe)
            assert (v > 0.9 * probe.volume) if full else (v < 1e-6), f"{half} seat in {base}: at depth {depth:.1f} the ring is {v:.3f} mm3"
        # the face's opening takes the flange with its fit
        face = B.box(min(xf, xf + s * 0.2), max(xf, xf + s * 0.2), y - fy / 2, y + fy / 2, z - fz / 2 - B.BASE_H, z + fz / 2 - B.BASE_H)
        assert B._vol(at[base] & face) < 1e-6, f"the {half} flange does not enter the face of {base}"
    assert B.CONTACT_HALF["plug"][0] == pytest.approx(29.4) and B.CONTACT_HALF["socket"][1] == 7.5   # the drawings' figures
