"""The wall is a 2 x 2 starter, one 1 x 2 add-on column and the end cap (ADR-0027, Tyler's O-5; T-0192).

`assembly.unit_errors()` runs in every build (`cad/build.py`, `assembly.py --check`). These tests say what the
grouping is, and that each of its checks fails when the drawing is broken. One build is shared; about a minute.
"""
import copy
import json
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(CAD / "parts"))
import assembly  # noqa: E402


@pytest.fixture(scope="module")
def built():
    manifest, solids = assembly.build()
    return manifest, solids


def _unit(manifest, uid):
    return next(u for u in manifest["wall"]["units"] if u["id"] == uid)


def test_the_mvp_is_a_starter_one_add_on_and_the_cap(built):
    manifest, _ = built
    wall = manifest["wall"]
    assert [u["id"] for u in wall["units"]] == ["starter", "addon-1", "cap"]
    assert [u["columns"] for u in wall["units"]] == [[0, 1], [2], []]
    assert [u["x_mm"] for u in wall["units"]] == [[-120.0, 432.0], [432.0, 648.0], [648.0, 730.0]]
    assert [u["joins_at_x_mm"] for u in wall["units"]] == [None, 432.0, 648.0]
    # ADR-0027 section 7: 634, 850 and 1,066 mm outside at two, three and four columns; + 216 per column
    assert wall["grows"] == {"column_mm": 216.0, "columns_min": 2, "columns_max": 4, "cap_moves_mm_per_column": 216.0,
                             "outside_width_mm": {"2": 634.0, "3": 850.0, "4": 1066.0}}
    assert wall["outside_mm"][0] == wall["grows"]["outside_width_mm"][str(wall["blocks_wide"])]
    every = [i for u in wall["units"] for i in u["instances"]]
    assert len(every) == len(set(every)) == sum(1 for i in manifest["instances"] if i["unit"])
    assert [i["id"] for i in manifest["instances"] if i["unit"] is None] == ["prop"]       # a tool, in no unit


def test_the_grey_bin_is_the_one_that_holds_position_7(built):
    """ICD-06 section 1a: position 7's walls stand round the card in the picture (grey); bay 1, under the card, is black (T-0506)."""
    import bin_shell
    import print_set
    part = {i["id"]: i["part"] for i in built[0]["instances"]}
    (c7, l7, *_), (c1, l1, *_) = bin_shell.station_pockets()
    assert print_set.row(part[f"bin{c7}{l7}"]) == print_set.GREY and print_set.row(part[f"bin{c1}{l1}"]) == print_set.BLACK
    assert [n for n in print_set.needed() if print_set.row(n) == print_set.GREY] == [part[f"bin{c7}{l7}"]]        # and no other piece of the machine


def test_an_add_on_column_is_seventeen_printed_pieces_two_rail_pieces_ten_magnets_two_reeds_and_two_contact_halves(built):
    manifest, _ = built
    addon = _unit(manifest, "addon-1")
    assert addon["parts"] == assembly.ADDON_KIT == {
        "bin_base": 1, "bin_shell": 2, "bin_window": 2, "bin_clip": 3, "bin_frame": 1, "bin_strut": 1, "bin_lid": 1, "bin_back": 1,
        "bin_keeper_top": 2, "bin_keeper_back": 2, "bin_reed_holder": 1, "cover_magnet_z": 5, "cover_magnet_y": 5, "cover_reed": 2,
        "contact_plug": 1, "contact_socket": 1, "track_rail_addon": 1, "top_guide_rail_addon": 1}                  # T-0270: the cover loop's reeds and sensing magnets
    assert addon["printed_pieces"] == 17 and len(addon["instances"]) == 33
    # nothing of the starter's own kinds, and no tray: the input/output bin, the camera bin, the two fitted bases, the
    # first column's wider covers and the board's tray exist once, in the starter
    only_starter = {"bin_base_pi", "bin_base_board", "bin_shell_io", "bin_shell_cam", "bin_lid_first", "bin_back_first",
                    "bin_tray", "bin_plug", "bin_board_tray", "bin_deck_pi", "bin_deck_board", "tray_nose", "track_rail", "top_guide_rail"}
    assert only_starter <= set(_unit(manifest, "starter")["parts"]) and not only_starter & set(addon["parts"])
    cap = _unit(manifest, "cap")
    assert cap["parts"] == {"bin_cap": 1, "bin_cap_base": 1, "bin_cap_lid": 1, "bin_cap_top": 1, "cover_magnet_z": 5,
                            "cover_reed": 1, "contact_socket": 1}


def test_the_rails_are_cut_at_the_seam_between_the_units(built):
    manifest, _ = built
    box = {i["id"]: assembly._instance_box(manifest, i) for i in manifest["instances"] if i["position_mm"]}
    unit = {i["id"]: i["unit"] for i in manifest["instances"]}
    for first, second in (("track_rail", "track_rail_2"), ("top_guide_rail", "top_guide_rail_2")):
        assert (unit[first], unit[second]) == ("starter", "addon-1")
        assert box[first][0] == -111.0 and box[first][3] == box[second][0] == 432.0 and box[second][3] == 648.0   # 543 + 216


def test_the_grouping_passes_every_check(built):
    manifest, solids = built
    assert assembly.unit_errors(manifest, solids) == []


def test_a_part_outside_its_unit_is_reported(built):
    manifest, solids = built
    broken = copy.deepcopy(manifest)
    loop = next(i for i in broken["instances"] if i["id"] == "base_umbilical")     # the cable loop: fixed at x 415, in the starter
    loop["position_mm"][0] += 20.0                                                  # 3 mm into the add-on... inside the 12 mm reach
    assert not [e for e in assembly.unit_errors(broken, solids) if e.startswith("base_umbilical")]
    loop["position_mm"][0] += 20.0
    assert [e for e in assembly.unit_errors(broken, solids) if e.startswith("base_umbilical (starter) spans")]
    broken = copy.deepcopy(manifest)
    next(i for i in broken["instances"] if i["id"] == "lid2")["position_mm"][0] -= 12.0   # an add-on's lid over the starter
    assert [e for e in assembly.unit_errors(broken, solids) if e.startswith("lid2 (addon-1) spans")]


def test_electronics_in_an_add_on_are_reported(built):
    """R15: all components fit in the starter. A bought part that is not rail or cover magnet in an add-on fails."""
    manifest, solids = built
    broken = copy.deepcopy(manifest)
    _unit(broken, "addon-1")["parts"]["camera"] = 1
    errors = assembly.unit_errors(broken, solids)
    assert any("an add-on column is" in e for e in errors) and any("belongs in the starter (R15)" in e for e in errors)


def test_the_starter_alone_check_fails_when_the_cap_does_not_fit(built):
    """The cap goes onto the starter's right face with nothing shared; half a millimetre further left it bites."""
    manifest, solids = built
    B = assembly._shell()
    starter = assembly._static_items(manifest, solids, lambda i: i["unit"] == "starter")
    cap = assembly._static_items(manifest, solids, lambda i: i["unit"] == "cap")
    assert assembly._shared(B, starter, cap, -B.W) == []
    bites = {(a, b) for a, b, _ in assembly._shared(B, starter, cap, -B.W - 0.5)}
    assert ("base1", "cap_base moved") in bites and ("bin10", "cap0 moved") in bites and ("strut1", "cap_lid moved") in bites, bites


def test_a_second_add_on_meets_the_first_only_at_the_leaf(built):
    """Two add-ons side by side share nothing but the first one's standing leaf under the second's track rail, which
    folds flat by design (T-0187); the same pair is taken out of the MVP's own check at every seam."""
    manifest, solids = built
    B = assembly._shell()
    addon = assembly._static_items(manifest, solids, lambda i: i["unit"] == "addon-1")
    assert [(a, b) for a, b, _ in assembly._shared(B, addon, addon, B.W)] == [("base2", "track_rail_2 moved")]
    bites = {(a, b) for a, b, _ in assembly._shared(B, addon, addon, B.W - 0.5)}
    assert {("base2", "base2 moved"), ("bin20", "bin20 moved"), ("track_rail_2", "track_rail_2 moved"),
            ("top_guide_rail_2", "top_guide_rail_2 moved")} <= bites, bites


def test_the_cart_and_the_roller_cross_the_seam_on_their_way_to_the_add_on():
    """Between the well and the add-on's pockets every wheel on the track rail and the follower on the top rail pass
    x 432, where both rails are cut. The collision sweep (`simulation/blueprint/collide.py`) moves the retriever along
    straight segments between exactly these positions, so it sweeps the crossing; see finding T-0192 for its count."""
    import bin_shell as B
    import retriever_envelope as R
    seam_track, seam_top = B.track_rail_pieces()[0][1], B.top_rail_pieces()[0][1]
    assert seam_track == seam_top == 432.0
    assert R.X_WELL < 0 < seam_track < R.X_LAST and R.X_LAST > 2 * B.W           # the last position is in the add-on
    at = lambda x: {name: bx for name, group, bx in R.retriever(x, R.b_travel(0), R.ROW_REAR, card=False) if group == "cart"}
    well, last = at(R.X_WELL), at(R.X_LAST)
    wheels = [n for n in well if "wheel" in n]
    roller = [n for n in well if "follower" in n]
    assert len(wheels) >= 2 and roller, sorted(well)
    for name in wheels:
        assert well[name][1] < seam_track < last[name][0], (name, well[name], last[name])
    for name in roller:
        assert well[name][1] < seam_top < last[name][0], (name, well[name], last[name])


# --- the order a column goes on (ADR-0027 Amendments 3 and 4, T-0310, T-0332). The poses are demo/grow.json's; that nothing is met on the
# way is simulation/blueprint/join_check.py's to say. Here: what the pieces stand on while the person's hands are elsewhere.
def _parked_strut():
    """Where grow.json leaves the last joint frame's strut while the new bins go in: (dx, dy, dz)."""
    step = next(s for s in json.loads((CAD.parent / "demo" / "grow.json").read_text())["steps"] if s["op"] == "bins_on")
    ways = [m["poses"] for m in step["moves"] if m["ids"] == ["strut1"]]
    assert len(ways) == 2 and ways[0][-1] == ways[1][0] and ways[1][-1] == [0, 0, 0], "the last strut does not come out, wait and go back"
    return ways[0][-1]


def test_the_last_strut_waits_on_the_lid_beside_it(built):
    """It stands on its hook tabs, drawn level; let go, its tail comes down 6 mm onto the same lid."""
    from build123d import Pos
    B, (_, solids) = assembly._shell(), built
    dx, dy, dz = _parked_strut()
    strut, lid = solids["@strut1"], solids["@lid1"]
    assert B._common(Pos(dx, dy, dz) * strut, lid) < 1e-3 and B._common(Pos(dx, dy, dz - 0.05) * strut, lid) > 1e-3, "it hangs in the air"
    s, lb = (Pos(dx, dy, dz) * strut).bounding_box(), lid.bounding_box()
    assert s.max.X < 2 * B.W - 5, "it stands over the new column's bins"
    assert lb.min.X < s.min.X and s.max.X < lb.max.X and s.max.Y < lb.max.Y, "its tail does not come down on the lid"
    # its wires (T-0270) come up the post and stay on: how far its rear end goes from where they enter it
    assert (dx ** 2 + dy ** 2 + (dz + 1) ** 2) ** 0.5 < 30.0, "more slack than ADR-0027 asks of the loop's wires"


def test_no_rail_piece_is_ever_let_go_while_a_column_goes_on(built):
    """T-0332: the post's piece of every standing frame stays, with the rail on it; the new bins come down in front of it,
    and it is the strut alone that stands in their way. The same step then serves the third column and the fourth."""
    B, (_, solids) = assembly._shell(), built
    doc = json.loads((CAD.parent / "demo" / "grow.json").read_text())
    moved = [i for s in doc["steps"] for m in s["moves"] for i in m.get("ids", [])]
    assert not {"frame0", "frame1", "top_guide_rail", "strut0"} & set(moved) and moved.count("strut1") == 2
    assert moved.count("frame2") == moved.count("top_guide_rail_2") == 1
    depth = max(solids[f"@bin2{lv}"].bounding_box().max.Y for lv in range(B.NZ))
    way = B.box(2 * B.W, 3 * B.W, -B.SHELL, depth + 1.0, 0, B.NZ * B.H + 300.0)           # what the two new bins sweep, from above
    assert B._common(solids["@frame1"], way) < 1e-6 < B._common(solids["@strut1"], way)


def test_the_snaps_legs_can_bend_and_the_old_ones_could_not(built, monkeypatch):
    """T-0332: the frame's snap is held under the strain limit; the legs drawn before (1.9 mm thick, 0.7 mm in 3.2 mm) fail."""
    import bin_shell as B
    assert B.snap_leg_strain() <= B.SNAP_STRAIN_MAX < B.PLA_YIELD_STRAIN
    assert B.snap_leg_strain(1.9, 0.7, 3.2) > 10 * B.SNAP_STRAIN_MAX
    # the solid is what the formula is told: a leg SNAP_T thick, clear all round up to its root, bent in without meeting its twin
    _, legs = B.frame_snap()
    frame, z = B.build_frame(), B.SNAP_ROOT
    ribs = B.SEAT_RIB_W / 2
    for s in (-1, 1):
        ya, yb = sorted((B.GUIDE_Y + s * (ribs - B.SNAP_T), B.GUIDE_Y + s * ribs))
        assert abs(B._common(frame, B.box(3.0, 4.0, B.GUIDE_Y - 5 if s < 0 else B.GUIDE_Y, B.GUIDE_Y if s < 0 else B.GUIDE_Y + 5, 0.0, z)) -
                   (z * B.SNAP_T + (5.0 - B.SNAP_REACH) * z)) < 1e-3
        assert B._common(frame, B.box(3.0, 4.0, ya, yb, 0.0, z)) == pytest.approx(z * B.SNAP_T, abs=1e-3)
    assert B._common(B.Pos(0, 0.4, 0) * legs[0], B.Pos(0, -0.4, 0) * legs[1]) < 1e-6
    monkeypatch.setattr(B, "SNAP_T", 1.9)
    at = {t: s for t, _, s in B.wall_assembly()}
    kind = {t: B.SAME_KIND.get(p, p) for t, p, _ in B.wall_assembly()}
    with pytest.raises(AssertionError, match="snap legs would be strained"):
        B._frame_checks(at, kind, B.top_rail_body())


def test_every_snap_under_a_rail_can_bend_and_is_checked(monkeypatch):
    """T-0333: the saddles' and the tower socket's snaps are held under the strain limit, are drawn as the formula is told, and a
    stiffer leg, a missing leg or a shelf that presses on the lips fails."""
    import bin_shell as B
    from build123d import Pos
    assert set(B.snap_strains()) == {"joint frame", "base saddles", "tower socket"}
    assert all(s <= limit for s, limit in B.snap_strains().values())
    # a saddle: the legs stand free from the lips' height down to their root
    base, x, z = B.PIECES["bin_base"](), B.SADDLE_X[0], B.TRACK_Z0
    slab = B.box(x - 0.5, x + 0.5, B.TRACK_Y - B.SADDLE_REACH + 0.25, B.TRACK_Y + B.SADDLE_REACH - 0.25, z - B.SADDLE_ROOT, z)
    assert B._common(base, slab) == pytest.approx(2 * B.SADDLE_LEG_T * B.SADDLE_ROOT, abs=1e-3)
    # the socket: beside the barb two strips and air, and air under them
    top, x_stop, z = B.PIECES["bin_tower_top"](), B.SHELL + B.STOP_T["tower"], B.H - B.RAIL
    xa, xb = (x_stop + v for v in B.BOW_FROM_STOP)
    half = B.BOW_OUT + B.BOW_POCKET[1] - 0.01
    room = B.box(xa + 0.01, xb - 0.01, B.GUIDE_Y - half, B.GUIDE_Y + half, z - B.BOW_POCKET[0] + 0.01, z + 1.0)
    assert B._common(top, room) == pytest.approx(2 * B.BOW_T * 1.0 * (xb - xa - 0.02), abs=1e-3)
    # the checks bite
    keep = ("base", "base_pi", "base_board", "tower_base", "tower_top")
    wall = [(t, p, s) for t, p, s in B.wall_assembly() if p in keep]
    at, kind = {t: s for t, _, s in wall}, {t: B.SAME_KIND.get(p, p) for t, p, _ in wall}
    n = 3 * B.P.BLOCKS_WIDE + 2
    track, top_rail = B.track_rail_body(), B.top_rail_body()
    B._snap_checks(at, kind, track, top_rail, n)
    with pytest.raises(AssertionError, match="seats drawn"):
        B._snap_checks(at, kind, track, top_rail, n + 1)
    t = next(t for t in at if kind[t] == "tower_top")
    cut = B.box(-200, 0, B.GUIDE_Y, B.GUIDE_Y + 5, B.P.BLOCKS_HIGH * B.H - B.RAIL + 0.01, B.P.BLOCKS_HIGH * B.H - 10)
    with pytest.raises(AssertionError, match="socket: the back leg does not hold"):
        B._snap_checks({**at, t: at[t] - cut}, kind, track, top_rail, n)
    b = next(t for t in at if kind[t] == "base")
    with pytest.raises(AssertionError, match="clear of the rail's lips"):
        B._snap_checks({**at, b: Pos(0, 0, -0.2) * at[b]}, kind, track, top_rail, n)
    monkeypatch.setattr(B, "SADDLE_ROOT", 1.0)
    with pytest.raises(AssertionError, match="snap legs of the base saddles would be strained"):
        B._snap_checks(at, kind, track, top_rail, n)


def test_the_prop_holds_the_new_upper_bin_and_comes_out_at_the_back(built):
    from build123d import Pos
    B, (manifest, solids) = assembly._shell(), built
    late, cap = set(_unit(manifest, "addon-1")["instances"]), set(_unit(manifest, "cap")["instances"])
    drawn = {i["id"]: solids["@" + i["id"]] for i in assembly.static_instances(manifest) if "@" + i["id"] in solids}
    clips = {"clip210", "clip211", "clip212"}
    low = {i: s for i, s in drawn.items() if i not in late | cap | {"strut1"}} | {i: drawn[i] for i in ("base2", "track_rail_2", "bin20", "pane20")}
    low["strut1"] = Pos(*_parked_strut()) * drawn["strut1"]
    high = low | {i: drawn[i] for i in {"bin21", "pane21", "reed_lid2"} | clips}
    prop = B.build_prop()
    xs = 2 * B.W + B.W / 2

    def meets(at, others):
        s = Pos(*at) * prop
        b = s.bounding_box()
        near = [i for i, o in others.items() if all(getattr(b.min, k) < getattr(o.bounding_box().max, k) and getattr(o.bounding_box().min, k) < getattr(b.max, k) for k in "XYZ")]
        return [i for i in near if B._common(s, others[i]) > 1e-3]
    assert [m for z in (120, 60, 20, 5, 1, 0) for m in meets((xs, 0, z), low)] == []                   # in from above
    assert [m for y in (0, 1, 2, 5, 10, 20, 40, 60, 80, 100, 150) for m in meets((xs, y, 0.1), high)] == []      # out at the back
    assert "bin20" in meets((xs, 0, -0.05), low) and "bin21" in meets((xs, 0, B.PROP_GAP + 0.05), high)  # it stands, and is what the bin leans on
    assert drawn["bin21"].center().Y > B.LINTEL_Y, "the upper bin would stand by itself: no prop needed"
