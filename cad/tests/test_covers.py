"""The magnetic covers (ADR-0018, T-0124): the checks in bin_shell.verify() must be able to fail, and the magnet pairs
as drawn must hold what lanes/cad/magnet_pull.py says they hold."""
import importlib.util
import sys
import types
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
    """verify()'s look at the back: through to the posts' backs, since the plug's pocket is closed only there (T-0309)."""
    lo_y = B.LIP_Y0 - 0.1
    hi = [B.P.BLOCKS_WIDE * B.W + B.CAP, B.FRAME_Y1, B.NZ * B.H + B.LID_T]
    depths = (0.1 + B.LIP_T / 2,) + tuple(B.Y_BACK - lo_y + d for d in B.WALL_DEPTHS) + (B.FRAME_Y1 - lo_y - B.POST_SKIN / 2,)
    area = 0.0
    for c in range(B.P.BLOCKS_WIDE):
        area += B.see_through([c * B.W, lo_y, -B.BASE_H], [(c + 1) * B.W, hi[1], hi[2]], 1, pieces, depths)
    return area


def test_a_missing_back_cover_opens_the_back(wall):
    """T-0251: per column the opening a missing cover leaves is its width between the joint frames' posts, not 216."""
    solids = [s for _, _, s in wall]
    assert _back_area(solids) < 2.0
    without = [s for t, _, s in wall if t != "back1"]
    lo, hi = B.COVER_X
    assert _back_area(without) > 0.9 * (hi - lo) * B.COVER_TOP          # about 39,000 mm2: the whole cover's area
    no_post = [s for t, _, s in wall if t != "frame1"]
    assert _back_area(no_post) > 1000.0                                   # and the post is what closes the seam


def _widened(wall, tag):
    """The wall with `tag` (lid1 or back1) drawn 216 mm wide again, as before the joint frames (T-0251's plant)."""
    c = int(tag[-1])
    wide = B.box(c * B.W, (c + 1) * B.W, B.Y_BACK, B.Y_BACK + B.SHELL, 0, B.COVER_TOP) if tag.startswith("back") else \
        B.box(c * B.W, (c + 1) * B.W, -B.SHELL, B.Y_BACK + B.SHELL, B.NZ * B.H, B.NZ * B.H + B.LID_T)
    at = {t: s for t, _, s in wall}
    at[tag] = at[tag] + wide
    return at, {t: B.SAME_KIND.get(p, p) for t, p, _ in wall}


@pytest.mark.parametrize("tag", ["lid1", "back1"])
def test_a_cover_widened_back_to_216_meets_the_frames(wall, tag):
    """ADR-0027 / O-5: lids and back covers lie between joint frames; one drawn 216 wide fails both checks."""
    at = {t: s for t, _, s in wall}
    kind = {t: B.SAME_KIND.get(p, p) for t, p, _ in wall}
    widths = B.covers_between_frames(at, kind)                             # as drawn: passes
    assert widths["lid1"] == widths["back1"] == (B.W + B.COVER_X[0], B.W + B.COVER_X[1])
    assert widths["lid0"][0] == 0.0 and widths["back0"][0] == B.COVER_SEAM  # the starter's first column, from the tower
    planted, kind = _widened(wall, tag)
    with pytest.raises(AssertionError, match="wider than its column between frames"):
        B.covers_between_frames(planted, kind)
    only = {t: planted[t] for t in planted if t in (tag, "frame0", "frame1", "strut0", "strut1") or t.startswith("bin") and t.endswith("1")}
    with pytest.raises(AssertionError, match=f"in the way of {tag} coming off"):
        B.covers_come_off(only, kind)


def test_the_joint_frame_hooks_into_the_top_bins(wall):
    """T-0251: the strut's tension goes into the top bins' lintels through a tab at each side of the seam: it bears on
    the slot's rear face as drawn and loses that bearing if the slot is cut 1 mm deeper (planted)."""
    at = {t: s for t, _, s in wall}
    kind = {t: B.SAME_KIND.get(p, p) for t, p, _ in wall}
    out = B._frame_checks(at, kind, B.top_rail_body())
    assert out["joint_frames"] == B.P.BLOCKS_WIDE and out["hook_tabs_bearing"]["frame0"] == 2
    assert out["joint_frame_printed_mm"][-1] <= 250.0
    slot_deeper = dict(at)
    top = f"bin1{B.NZ - 1}"
    slot_deeper[top] = at[top] - B.box(B.W, B.W + B.SLOT_X[1], B.SLOT_Y[1], B.SLOT_Y[1] + 1.0, B.NZ * B.H - B.TAB_DOWN - 1, B.NZ * B.H)
    with pytest.raises(AssertionError, match="tab does not bear on the rear face"):
        B._frame_checks(slot_deeper, kind, B.top_rail_body())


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


def _load(monkeypatch, name, *where, change=None):
    """The script as a fresh module under its own name, so whoever imports it next gets this one; `change` = (old, new) in its source."""
    path = ROOT.joinpath("lanes", *where)
    src = path.read_text()
    if change:
        assert src.count(change[0]) == 1, f"{path.name} no longer states {change[0]!r} once"
        src = src.replace(*change)
    m = types.ModuleType(name)
    m.__file__ = str(path)
    monkeypatch.setitem(sys.modules, name, m)
    exec(compile(src, str(path), "exec"), m.__dict__)
    return m


def test_one_word_changes_the_magnets_grade_for_the_reeds_and_for_the_pulls(monkeypatch):
    """T-0505: GRADE in magnet_pull.py is the only statement of the grade. Set to N52, the reeds' field (cover_sensor.py) goes
    with the remanence and every pull (magnet_pull.py, cover_check.py) with its square; T-0459 found that it moved nothing."""
    monkeypatch.setattr(sys, "path", list(sys.path))
    got = {}
    for grade in ("N48", "N52"):
        mp = _load(monkeypatch, "magnet_pull", "cad", "magnet_pull.py", change=('GRADE = "N48" ', f'GRADE = "{grade}" '))
        cs = _load(monkeypatch, "cover_sensor", "elec", "scripts", "cover_sensor.py")
        assert cs.MP is mp
        rows = cs.check(3, cs.CAP, 7.0, verbose=False)[2]
        got[grade] = {"br": mp.BR, "field": rows[0][2], "pair": mp.pair_pull(1.0) * mp.table()[1], "steel": mp.steel_pull_n(),
                      "lid": mp.take_off_n()["tower lid"]}
        if grade == "N48":
            cc = _load(monkeypatch, "cover_check", "mech", "cover_check.py")
            assert cc.MP is mp and cc.lift["tower lid"] == pytest.approx(got[grade]["lid"], abs=0.02)
        else:                                                      # ADR-0018 quotes N48's lid: a new grade must stop here
            with pytest.raises(AssertionError, match="quotes 8.6 N for the lid plate"):
                _load(monkeypatch, "cover_check", "mech", "cover_check.py")
    a, b = got["N48"], got["N52"]
    k = b["br"] / a["br"]
    assert k > 1.05
    assert b["field"] / a["field"] == pytest.approx(k, rel=1e-6)
    assert b["pair"] / a["pair"] == pytest.approx(k * k, rel=1e-6)
    assert b["steel"] / a["steel"] == pytest.approx(k * k, rel=1e-6)
    assert b["lid"] > a["lid"] + 1.0
    assert a["steel"] == 10.1                                      # the seller's own figure stands for the magnet he sells


def _weights_off(mp):
    """{cover: (typed g, drawn g)} for each of magnet_pull.COVERS more than MASS_TOL_G off the drawn cover."""
    drawn = {"lid plate": ("bin_lid", "bin_lid_first"), "tower lid": ("bin_tower_lid",), "cap lid": ("bin_cap_lid",),
             "back cover (pulled back at its head)": ("bin_back", "bin_back_first")}
    assert set(drawn) == set(mp.COVERS)
    g = {k: max(B.PIECES[p]().volume / 1000 * B.PLA_G_CM3 for p in pieces) for k, pieces in drawn.items()}      # the heavier
    return {k: (mp.COVERS[k][1], round(g[k], 1)) for k in g if abs(mp.COVERS[k][1] - g[k]) > mp.MASS_TOL_G}


def test_the_typed_cover_weights_are_the_drawn_ones(monkeypatch):
    """T-0505: magnet_pull.py types the weights because its readers run without build123d. The cap lid stood at 76 g for a
    drawn 109 g until then: planted back, this fails."""
    mp = _load(monkeypatch, "magnet_pull", "cad", "magnet_pull.py")
    assert mp.MASS_TOL_G <= 2 and _weights_off(mp) == {}
    pair, _, lifted = mp.COVERS["cap lid"]
    mp.COVERS["cap lid"] = (pair, 76, lifted)
    assert set(_weights_off(mp)) == {"cap lid"}


def test_the_top_rail_stands_on_the_tower_socket_and_the_frames_ribs_and_the_checks_fail_when_broken(wall, monkeypatch):
    """T-0252 (ADR-0027 section 2), replacing T-0147's two-socket test: the top rail is cut 543 + 216 mm like the track
    rail; the tower socket carries its tower end against the stop and stands SOCKET_Y_PLAY off it across; the cap carries
    no socket; every joint frame's rib is in the slot of both pieces at a seam, with no play across. Each check fails
    with a plant: a socket put back in the cap, the pad moved onto the rail, no hole for the
    pad screw or one too short or too long (T-0328), a frame without its rib, a rib cut short."""
    at = {t: s for t, _, s in wall}
    kind = {t: B.SAME_KIND.get(p, p) for t, p, _ in wall}
    top, track = B.top_rail_body(), B.track_rail_body()
    for nx, want in ((2, [543.0]), (3, [543.0, 216.0]), (4, [543.0, 216.0, 216.0])):
        assert [round(b - a, 3) for a, b in B.top_rail_pieces(nx)] == want == [round(b - a, 3) for a, b in B.track_rail_pieces(nx)]
        assert B.top_rail_span(nx) == (-111.0, nx * B.W)
    assert B.RAIL_END_GAP == 6.0                                                # derived from section_check.py's datum
    out = B._top_rail_checks(at, kind, top)                                     # as drawn: passes
    assert out["top_rail_pieces_mm"] == [543.0, 216.0] and out["tower_socket_y_play_mm"] == B.SOCKET_Y_PLAY
    assert B._common(at["tower_base"], track) < 1e-3 and B._vol(at["tower_base"] & B.Pos(0, 0, -0.01) * track) > 1e-4
    assert B._vol(at["cap_base"] & B.Pos(0, 0, -0.5) * track) < 1e-3          # ADR-0027: the cap carries no track rail (T-0187)
    lv = (B.NZ - 1) * B.H
    planted = dict(at)                                                          # T-0191's cap socket, put back
    planted["cap1"] = at["cap1"] + B.box(660.0, 700.0, B.GUIDE_Y - 12, B.Y_BACK, B.NZ * B.H - 22, B.NZ * B.H - 20)
    with pytest.raises(AssertionError, match="cap1 still has something of a top-rail socket"):
        B._top_rail_checks(planted, kind, top)
    x_in = -B.TOWER + B.SHELL
    planted = dict(at)                                                          # the pad back on the rail: it locates again
    planted["tower1"] = at["tower1"] + B.box(x_in, x_in + B.END_SEAT_L, B.GUIDE_Y + B.RAIL / 2, B.Y_BACK, lv + 80, lv + 98)
    with pytest.raises(AssertionError, match="rear pad is not 0.5 mm off"):
        B._top_rail_checks(planted, kind, top)
    # T-0328: the pad screw, set to touch the rail anywhere in that play
    assert out["pad_screw_at_mm"] == (-91.0, 183.4) and out["pad_screw_head_y_mm"][1] <= B.FRAME_Y1
    planted = dict(at)                                                          # no hole: nothing to set
    planted["tower1"] = at["tower1"] + B.box(-95.0, -87.0, B.RAIL_BACK + B.SOCKET_Y_PLAY, B.Y_BACK + B.SHELL, 180.5, 186.0)
    with pytest.raises(AssertionError, match="no tapped hole for the pad screw"):
        B._top_rail_checks(planted, kind, top)
    with monkeypatch.context() as m:                                            # 1 mm shorter: home before it meets the rail
        m.setattr(B, "PAD_SCREW_L", 4.0)
        with pytest.raises(AssertionError, match="head is home before its tip meets"):
            B._pad_screw_checks(at, "tower1", top)
    with monkeypatch.context() as m:                                            # as long as the M3 x 8 already on the list
        m.setattr(B, "PAD_SCREW_L", 8.0)
        with pytest.raises(AssertionError, match="stands out behind the joint frames' posts"):
            B._pad_screw_checks(at, "tower1", top)
    planted = dict(at)                                                          # something behind the machine in the key's way
    planted["cap1"] = at["cap1"] + B.box(-95.0, -87.0, 270.0, 275.0, 180.0, 190.0)
    with pytest.raises(AssertionError, match="cannot be driven from straight behind"):
        B._pad_screw_checks(planted, "tower1", top)
    no_rib = dict(at)
    no_rib["frame1"] = at["frame1"] - B.box(2 * B.W - 20, 2 * B.W + 20, B.GUIDE_Y - 4, B.GUIDE_Y + 4, B.NZ * B.H - 8, B.NZ * B.H - 1e-3)
    with pytest.raises(AssertionError, match="frame1 has no rib"):
        B._frame_checks(no_rib, kind, top)
    short = dict(at)
    short["frame1"] = at["frame1"] - B.box(2 * B.W + 4, 2 * B.W + 20, B.GUIDE_Y - 4, B.GUIDE_Y + 4, B.NZ * B.H - 8, B.NZ * B.H - 1e-3)
    with pytest.raises(AssertionError, match="frame1's rib does not run"):
        B._frame_checks(short, kind, top)
    loose = dict(at)                                                            # a plain rib 0.2 mm narrower each side than the slot
    seam, z = 2 * B.W, B.NZ * B.H
    loose["frame1"] = at["frame1"] - B.box(seam - 11, seam + 13, B.GUIDE_Y - 4, B.GUIDE_Y + 4, z - 8, z - 1e-3) + \
        B.box(seam - B.FRAME_HALF, seam + B.SEAM_TONGUE, B.GUIDE_Y - B.RAIL_SLOT / 2 + 0.2, B.GUIDE_Y + B.RAIL_SLOT / 2 - 0.2, z - 1.5, z)
    with pytest.raises(AssertionError, match="rib has play across"):
        B._frame_checks(loose, kind, top)
    L = B.lid_load_kg()
    assert L["spans_mm"] == [307.0, 216.0, 216.0] and L["addon_span_mm"] == B.W   # tower socket to x 216, then frame to frame
    assert L["kg"] == L["lift_kg"] < L["centre_kg"] and L["rear_edge_kg"] > 10 * L["kg"]   # T-0188: the lift's budget governs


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
