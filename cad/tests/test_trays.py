"""ADR-0016 Amendment 4 as re-placed by T-0165 and drawn by T-0182: the tray's lip and magnet, the seated switch in the
input/output bin's lintel, its plug and the nose, and the Z home switch's cradle. The drawn checks themselves run in
`bin_shell.verify()` (`_tray_hold_checks`) and `beam_root.check()`; these tests hold the blueprint and the print set to them."""
import json
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
ROOT = CAD.parent
for p in (CAD, CAD / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import bin_shell as B  # noqa: E402


@pytest.fixture(scope="module")
def S():
    return B.section()


def test_the_four_review_points_have_rows_that_hold(S):
    """Each point the review of T-0165 left (R-20261206-0448) is a row of section_check.py part 14, beside a row that keeps
    the placement that did not hold; the section check passes as a whole (it raises on import otherwise)."""
    names = [r[0] for r in S.rows]
    for want in ("seated switch: lug shaft to the lintel's back face (mm)", "seated switch: lug shaft's floor to the lintel's slope (mm)",
                 "seated switch: lug shaft opens into the hollow (wires' way out, mm of rise)",
                 "seated switch: plug's hole inside the window across x (mm of rim)",
                 "seated switch: lever tip rests on solid plug beyond its hole (mm)",
                 "beam tube loop: tip idler's pin under the flat's top, where the leg lies (mm)"):
        assert want in names, want
    assert sum("T-0165 as placed" in n for n in names) == 3
    assert not S.fails


def test_the_blueprint_places_each_seated_switch_from_its_plug(S):
    comps = json.loads((ROOT / "demo" / "components.json").read_text())["components"]
    switches = {e["id"]: e for e in comps if e["id"].startswith("tray-switch-")}
    assert len(switches) == 3
    plug_y = (-B.SHELL + S.PLUG_IN) / 2
    for tray, (pocket, *_rest) in enumerate(zip(B.P.TRAY_POCKETS, B.tray_pockets())):
        e = switches[f"tray-switch-{pocket}"]
        assert e["cad"]["ref"] == f"instance:plug{B.tray_pockets()[tray][3]}" and e["rotation_deg"] == [90, 0, 0]
        # the case's centre behind its plug's, and 0.58 to its left: the plug is as wide as the lever's room, which the case does not
        # stand in the middle of (seated_switch(), T-0254). The page had it on the plug's middle until T-0554
        plug_x = sum(S.pocket_x_rd) / 2
        assert e["cad"]["offset_mm"] == pytest.approx([S.sw_x0 + S.SW[0] / 2 - plug_x, S.sw_yc - plug_y, 0], abs=1e-3)
        assert (S.win[0] + S.win[1]) / 2 == pytest.approx(S.sw_zc)                              # and its z
        assert e["position_mm"] is None


def test_no_printed_tray_part_is_over_250_and_the_machine_is_251_deep_over_the_lips(S):
    for piece in ("bin_tray", "bin_plug", "bin_shell_io"):
        bb = B.PIECES[piece]().bounding_box()
        assert max(bb.size.X, bb.size.Y, bb.size.Z) <= 250.0, piece
    assert B.OUTSIDE[1] + S.FLANGE_T == 251.0


def test_the_z_home_cradle_is_on_the_root_block():
    import beam_root as BR
    out = BR.check()
    lo, hi = out["z_home_slots_z_above_b_mm"]
    assert hi - lo == pytest.approx(2 * BR.HS_SLOT + BR.HS_SLOT_W)
    thread, to_flat, to_tube = out["z_home_thread_tip_to_flat_and_nut_to_tube_mm"]
    assert thread >= 1.2 and to_flat >= 0.1 and to_tube >= 1.5


# --- the tray switches' wires out of the input/output bin (T-0415) ---------------------------------------------------
@pytest.fixture(scope="module")
def io():
    return B.build_shell(io=True)


def test_the_tray_wires_have_a_way_out_of_the_bin(io):
    """The left end and both webs are open in one line, and a filament with a pair taped to it goes from every window out."""
    assert B.tray_wire_faults(io) == []
    assert B.TW_END_Y[1] - B.TW_END_Y[0] >= 8.0 and B.TW_Z >= 6.0
    assert B.TW_END_Y[1] < B.BEAM_TIP_Y                                              # nothing that moves comes further forward
    assert min(B.fish_path(cx, B.FISH_D)[1] for cx in B.POCKET_X) >= 50.0            # the filament's bend: under 2 % strain


@pytest.mark.parametrize("x0, x1, said", [(0.0, B.SIDE_T, "the left end is closed"), (71.0, 73.0, "the web at x 72 is closed"),
                                         (143.0, 145.0, "the web at x 144 is closed"), (40.0, 55.15, "the filament from window A meets plastic")])
def test_a_hole_that_closes_again_is_found(io, x0, x1, said):
    shut = io + B.box(x0, x1, 0.0, 14.4, 58.0, 96.0)
    assert any(f.startswith(said) for f in B.tray_wire_faults(shut)), said


def test_a_wire_label_does_not_go_in_at_a_switch_window_and_the_lap_does(io):
    """T-0585: guide steps 0.8 and 20.5 pull the trays' pairs through without a label, because a label that does not bend sticks at
    all three windows. If this fails because the way got wider, the pairs may have their labels before the pull: change the steps.
    The same label 20 mm long goes in at all three, so the search can say yes to one and it is the length that sticks."""
    assert B.stiff_windows(io, B.LAP) == "ABC"
    assert B.stiff_windows(io, B.LABEL_ON_PAIR) == ""
    assert B.stiff_windows(io, (20.0, *B.LABEL_ON_PAIR[1:])) == "ABC"


def test_no_tray_wire_can_reach_the_levers_room(io, S):
    """The ramp opens the pocket's side only behind the lever: in front of it the wall is whole, and below it stops the case."""
    d2f = B._d2f()
    x = B.POCKET_X[0] + B._switch_room()[0][0]
    front = B.box(x - 3.0, x, 0.0, B.TW_RAMP_Y0, *S.win)
    below = B.box(x - 3.0, x, B.TW_RAMP_Y0, S.pocket_y1, S.win[0], B.TW_RAMP_Z)
    for wall in (front, below):
        assert B._common(wall, io) == pytest.approx(B._vol(wall), rel=1e-6)
    case, _ = B.seated_switch(B.POCKET_X[0])
    assert B._common(case, io) < 1e-6 and B._common(B.Pos(0, 0, 0.3) * case, io) > 2.0         # the ceiling left still holds it down
    assert B.TW_RAMP_Y0 > S.case_y0 and B.TW_RAMP_Z - S.sw_z0 >= 2.0 and d2f.LENGTH == S.SW[0]


def test_the_blueprint_draws_the_three_pairs_on_that_way(io):
    paths = {e["id"]: e for e in json.loads((ROOT / "demo" / "components.json").read_text())["paths"]}
    assert "w-trays" not in paths
    from build123d import Align, Cylinder, Plane, Vector
    for pocket, cx in zip(B.P.TRAY_POCKETS, B.POCKET_X):
        e = paths[f"w-tray-{pocket}"]
        assert set(e["connects_to"]) == {"pi", f"tray-switch-{pocket}"}
        pts = [Vector(*p) - Vector(0, 0, B.H) for p in e["points_mm"] if p[2] > B.H + 1]     # the io bin stands on level 1
        assert pts[0].X < 0 < pts[-1].X - cx and len(pts) >= 5
        for p, q in zip(pts, pts[1:]):
            rod = Plane(origin=p, z_dir=q - p) * Cylinder(e["diameter_mm"] / 2, (q - p).length, align=(Align.CENTER, Align.CENTER, Align.MIN))
            assert B._common(rod, io) < 1e-3, f"{e['id']} meets plastic between {p} and {q}"
        assert all(p[1] + e["diameter_mm"] / 2 < B.BEAM_TIP_Y for p in e["points_mm"] if p[2] > 0)    # up the tower, clear of the lift
