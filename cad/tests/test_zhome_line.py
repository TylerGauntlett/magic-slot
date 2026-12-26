"""The lift's stop in the tower and the Z home line (T-0228, T-0253): the stop cannot sit above the ceiling plane and comes
1.5 mm down; the beam band clears it; the lever walked along its line at two, three and four columns meets no step
without a lead-in and no gap over 2 mm; and the walk fails when a lead-in or a piece is taken away."""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402
import _zhome_line as Z  # noqa: E402

S = B.section()


def test_the_stop_is_where_mech_puts_it():
    stop = B.build_tower_stop()
    lo = stop.bounding_box().min
    assert abs(lo.Z - B.HS_LEG[2]) < 1e-6
    tab = stop & B.box(-200, 0, S.HS_STOP_Y[0] - 1, S.HS_STOP_Y[1], 150, 250)
    # the tab's underside in the ceiling plane, x -61.7 to -54.9 and y 178.8 to 195 (section_check.py HS_STOP_X, HS_STOP_Y),
    # less its 1.85 mm lead-ins over the line (T-0460); the flat between them is over the lever at PARK, with 1 mm or more either side
    plane = B.NZ * B.H
    behind = B._vol(stop & B.box(*S.HS_STOP_X, B.HS_TAB[1][1], S.HS_STOP_Y[1], plane, plane + 0.05))
    assert abs(behind - (S.HS_STOP_X[1] - S.HS_STOP_X[0]) * (S.HS_STOP_Y[1] - B.HS_TAB[1][1]) * 0.05) < 1e-3
    flat = (S.HS_STOP_X[0] + B.HS_LEAD, S.HS_STOP_X[1] - B.HS_LEAD)
    assert abs(B._vol(stop & B.box(*flat, S.HS_STOP_Y[0], B.HS_TAB[1][1], plane, plane + 0.05))
               - (flat[1] - flat[0]) * (B.HS_TAB[1][1] - S.HS_STOP_Y[0]) * 0.05) < 1e-3
    assert B._vol(stop & B.box(S.HS_STOP_X[0], flat[0] - 0.05, S.HS_STOP_Y[0], 181, plane, plane + 0.05)) < 1e-6   # led in
    lever = Z.X_WELL + Z.LEVER_DX
    assert flat[0] + 1.0 <= lever <= flat[1] - 1.0, (flat, lever)
    assert B._vol(stop & B.box(-200, 0, 0, 300, 0, B.NZ * B.H - 1e-3)) > 0              # only the leg hangs below the plane:
    over_band = B.box(-69.5 - 0.01, 0, 0, 300, 0, B.NZ * B.H - 1e-3)                     # nothing of it over the band's root or the switch
    assert B._vol(stop & over_band) < 1e-6 and B._vol(tab) > 0


def test_the_stop_cannot_rise_above_the_plane_and_comes_down_1_5():
    up, down = B.stop_travel()
    assert up == 0.0, "the stop can rise above the ceiling plane"
    assert abs(down - B.HS_DOWN) < 1e-6 and abs(B.HS_DOWN - S.HS_SLOT) < 1e-9, f"the stop comes down {down}, not {S.HS_SLOT}"
    # and the slots stop it, not the lid: at its highest the plate is HS_RECESS - HS_PLATE_T under the recess's roof
    lid = B.Pos(-B.TOWER, 0, B.NZ * B.H) * B.build_lid(B.TOWER, end=True)
    stop = B.build_tower_stop()
    assert B._common(stop, lid) < 1e-6 and stop.distance_to(lid) >= B.HS_RECESS - B.HS_PLATE_T - 1e-6


def test_the_beam_band_clears_the_stop_at_both_ends_of_its_slots():
    c = Z.stop_clearance()
    assert c["highest"][0] >= 1.0, c          # retriever_envelope.FLOORS for the band's parts
    assert c["lowest"][0] > 0.3, c            # lowered only where the tower stands that much higher than column 0 (T-0198)


@pytest.fixture(scope="module")
def io():
    return B.build_shell(io=True)


def _opening():
    """Position 7's opening in the input/output bin: x0, x1, y0, y1."""
    i, j = B.station_in_io()
    ps = B._station()
    return B.POCKET_X[i] - ps.OPEN_X, B.POCKET_X[i] + ps.OPEN_X, B.POCKET_Y[j] - ps.OPEN_Y, B.POCKET_Y[j] + ps.OPEN_Y


def test_the_bridge_crosses_position_7_and_nothing_else_does(io):
    x0, x1, y0, y1 = _opening()
    b0, b1 = B.ZH_BRIDGE_Y
    assert (b0, b1, B.ZH_BRIDGE_T) == (178.3, 181.5, 3.0)
    bridge = B.box(B.ZH_FAR + 0.02, x1 + 5, b0, b1, 0, B.ZH_BRIDGE_T)           # 5 mm into the land on the right: no lead-in at the opening
    assert abs(B._common(io, bridge) - bridge.volume) < 1e-3, "the bridge is not whole from side to side"
    # on the left the land is 3.55 mm and the well's lead-in 4.7: it runs 1.15 into the bridge and leaves its root 1.85 thick
    root = B.box(x0 - 0.02, x0 + 0.02, b0, b1, B.ZH_FAR - x0 + 0.05, B.ZH_BRIDGE_T)
    assert root.bounding_box().size.Z >= 1.75 and abs(B._common(io, root) - root.volume) < 1e-3, "the bridge's left root is thinner than 1.8 mm"
    for a, b in ((y0, b0), (b1, y1)):
        assert B._common(io, B.box(x0 + 0.01, x1 - 0.01, a + 0.01, b - 0.01, 0, B.WALL_H - 5)) < 1e-6, "the floor beside the bridge is not open"
    assert B._common(io, B.box(x0 + 0.01, x1 - 0.01, b0, b1, B.ZH_BRIDGE_T + 0.01, B.WALL_H - 5)) < 1e-6, "something stands on the bridge"


def test_without_the_bridge_the_walk_fails(io):
    """T-0465: the strip taken out again leaves a 65 mm gap whose edges are faces: the free lever rises into it and catches."""
    x0, x1, _, _ = _opening()
    open_ = B.Pos(0, 0, B.H) * (io - B.box(x0, x1, B.ZH_BRIDGE_Y[0] - 0.1, B.ZH_BRIDGE_Y[1] + 0.1, -1, B.ZH_BRIDGE_T + 1))
    assert Z.walk(3, 0) == []
    swap = {"bin01": Z.segments_of(open_)}
    assert {w for _, _, _, w in Z.walk(3, 0, swap=swap)} == {"bin01"}
    assert [g for g in Z.gaps(3, 0, swap=swap) if g[2] > 60 and g[0] > 0 and not g[3]]


def test_the_lead_ins_are_drawn(io):
    lid = B.build_lid()
    for x, side in ((B.COVER_X[0], 1), (B.COVER_X[1], -1)):
        corner = B.box(x + side * 0.05 - 0.02, x + side * 0.05 + 0.02, 179.5, 180.0, 0, 0.5)
        assert B._common(lid, corner) < 1e-6, "a lid's edge across the Z home line has no lead-in"
    for shell, left in ((B.build_shell(), B.ZH_LEAD), (io, B.ZH_FAR)):         # 4.7 mm only at the well (ADR-0020 Amendment 1, T-0465)
        for x, side, depth in ((0.0, 1, left), (B.W, -1, B.ZH_LEAD)):
            x0, x1 = sorted((x + side * 0.05, x + side * 0.10))
            assert B._common(shell, B.box(x0, x1, 179.5, 180.0, 0, depth - 0.15)) < 1e-6, f"a bin's floor edge at x {x:g} is not led in {depth} mm"
            assert B._common(shell, B.box(x0, x1, 179.5, 180.0, depth + 0.05, depth + 0.15)) > 1e-4, f"the lead-in at x {x:g} is deeper than {depth} mm"
    frame = B.build_frame()
    assert B._common(frame, B.box(-B.FRAME_HALF + 0.03, -B.FRAME_HALF + 0.07, 179.5, 180, 0, 0.5)) < 1e-6


@pytest.mark.parametrize("ncols", [2, 3, 4])
def test_the_lever_walks_its_line(ncols):
    out = Z.lever_line(ncols)
    assert out["level_1"]["gaps_over_2mm"] == []                       # the top: lids, struts, tower lid, tab, 0.2 mm seams
    assert out["level_0"]["gaps_over_2mm"][0][0] < -50 and out["level_0"]["gaps_over_2mm"][0][1] < 5   # the well
    assert len(out["level_0"]["gaps_over_2mm"]) == 1                    # nothing else: the bridge, and seams narrower than the lever (T-0465)


def test_the_walk_fails_on_a_step_without_a_lead_in():
    # a lid drawn without its lead-ins, sitting 0.98 mm low beside its neighbours
    plain = B.Pos(B.W, 0, B.NZ * B.H) * B.box(*B.COVER_X, -B.SHELL, B.Y_BACK + B.SHELL, 0, B.LID_T)
    swap = {"lid1": Z.segments_of(plain)}
    assert Z.walk(3, 1, swap=swap) == []                               # flush, as drawn, it does not catch
    caught = Z.walk(3, 1, lower={"lid1": B.ZH_LEAD - 0.02}, swap=swap)
    assert caught and {w for _, _, _, w in caught} == {"lid1"}
    # and a drawn lid lowered more than its lead-in catches too
    assert Z.walk(3, 1, lower={"lid1": B.ZH_LEAD + 0.3})
    # the stop lowered past its own lead-in
    assert Z.walk(3, 1, lower={"tower_stop": B.HS_LEAD + 0.15})


@pytest.fixture(scope="module")
def old_seam():
    """The two lids at the tower's seam with the 1.0 mm lead-in they had until T-0460: {tag: segments}."""
    keep = B.ZH_LEAD_TOWER
    B.ZH_LEAD_TOWER = B.ZH_LEAD
    try:
        return {"lid0": Z.segments_of(B.Pos(0, 0, B.NZ * B.H) * B.build_lid(first=True)),
                "tower_lid": Z.segments_of(B.Pos(-B.TOWER, 0, B.NZ * B.H) * B.build_lid(B.TOWER, end=True))}
    finally:
        B.ZH_LEAD_TOWER = keep


def test_the_walk_catches_the_old_lead_in_at_the_towers_seam(old_seam):
    """T-0460: each lid with 1.0 mm, its stack low by what seam_steps() gives (1.96 mm), catches the lever; as drawn, 2.5, it does not."""
    assert B.ZH_LEAD_TOWER == S.LT.ZH_LEAD_TOWER >= Z.seam_step() > B.ZH_LEAD
    cases = Z.seam_cases(3)
    for what, tag, way in (("the columns", "lid0", 1), ("the tower", "tower_lid", -1)):
        assert Z.walk(3, 1, lower=cases[what]) == []
        caught = Z.walk(3, 1, lower=cases[what], swap={tag: old_seam[tag]})
        assert caught and {(d, w) for d, _, _, w in caught} == {(way, tag)}, (what, caught[:3])
        assert Z.walk(3, 1, swap=old_seam) == []                       # level lids never showed it


def test_only_the_two_edges_at_the_towers_seam_lead_in_further():
    def led(lid, x, side, depth):
        """The 45 degree cut at this edge is `depth` high: open just inside it, solid just outside."""
        y = (179.5, 180.0)
        at = lambda d: B._common(lid, B.box(*sorted((x + side * 0.05, x + side * 0.10)), *y, d - 0.05, d))
        return at(depth - 0.15) < 1e-6 and at(depth + 0.1) > 1e-4
    first, plain = B.build_lid(first=True), B.build_lid()
    tower, cap = B.build_lid(B.TOWER, end=True), B.build_lid(B.CAP, end=True, framed=True)
    assert led(first, B.FIRST_X0["lid"], 1, B.ZH_LEAD_TOWER) and led(tower, B.TOWER, -1, B.ZH_LEAD_TOWER)
    assert led(first, B.COVER_X[1], -1, B.ZH_LEAD)
    assert led(plain, B.COVER_X[0], 1, B.ZH_LEAD) and led(plain, B.COVER_X[1], -1, B.ZH_LEAD)
    assert led(cap, B._bb(cap)[3], -1, B.ZH_LEAD)


def test_the_walk_fails_on_a_gap_over_2mm():
    gs = Z.gaps(3, 1, omit=("strut0",))                                # the first joint frame left out: a 20.4 mm gap
    wide = [g for g in gs if g[2] > B.ZH_GAP_MAX]
    assert wide and not wide[0][3], "a gap with 1 mm lead-ins on its sides passes"
    assert Z.walk(3, 1, omit=("strut0",))                              # and the lever, risen into it, catches the far lid


def test_the_switch_can_be_set_in_the_standing_wall():
    """T-0418: with the tower's lid off, the key turns on both screws and the feelers reach under column 0's lid; a thing in the way fails."""
    key, lid, short = Z.setting_room()
    assert key >= 2.0 and lid >= 2.0 and short >= 5.0
    post = B.box(-20.0, -18.0, 175.0, 215.0, 150.0, 200.0)
    with pytest.raises(AssertionError, match="the post stands in the way of the key's long arm"):
        Z.setting_room((36.0,), extra=[("post", post)])
