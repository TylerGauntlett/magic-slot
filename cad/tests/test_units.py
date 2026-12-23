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


def test_an_add_on_column_is_sixteen_printed_pieces_two_rail_pieces_ten_magnets_and_two_reeds(built):
    manifest, _ = built
    addon = _unit(manifest, "addon-1")
    assert addon["parts"] == assembly.ADDON_KIT == {
        "bin_base": 1, "bin_shell": 2, "bin_window": 2, "bin_clip": 3, "bin_frame": 1, "bin_lid": 1, "bin_back": 1,
        "bin_keeper_top": 2, "bin_keeper_back": 2, "bin_reed_holder": 1, "cover_magnet_z": 5, "cover_magnet_y": 5, "cover_reed": 2,
        "track_rail_addon": 1, "top_guide_rail_addon": 1}                  # T-0270: the cover loop's reeds and sensing magnets
    assert addon["printed_pieces"] == 16 and len(addon["instances"]) == 30
    # nothing of the starter's own kinds, and no tray: the input/output bin, the camera bin, the two fitted bases, the
    # first column's wider covers and the board's tray exist once, in the starter
    only_starter = {"bin_base_pi", "bin_base_board", "bin_shell_io", "bin_shell_cam", "bin_lid_first", "bin_back_first",
                    "bin_tray", "bin_plug", "bin_board_tray", "bin_deck_pi", "bin_deck_board", "tray_nose", "track_rail", "top_guide_rail"}
    assert only_starter <= set(_unit(manifest, "starter")["parts"]) and not only_starter & set(addon["parts"])
    cap = _unit(manifest, "cap")
    assert cap["parts"] == {"bin_cap": 1, "bin_cap_base": 1, "bin_cap_lid": 1, "bin_cap_top": 1, "cover_magnet_z": 5,
                            "cover_reed": 1}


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
    loop = next(i for i in broken["instances"] if i["id"] == "base_umbilical")     # the cable loop: fixed at x 425, in the starter
    loop["position_mm"][0] += 10.0                                                  # 3 mm into the add-on... inside the 12 mm reach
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
    assert ("base1", "cap_base moved") in bites and ("bin10", "cap0 moved") in bites and ("frame1", "cap_lid moved") in bites, bites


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


# --- the order a column goes on (ADR-0027 Amendment 3, T-0310). The poses are demo/grow.json's; that nothing is met on the
# way is simulation/blueprint/join_check.py's to say. Here: what the pieces stand on while the person's hands are elsewhere.
def _parked_frame():
    """Where grow.json leaves the last joint frame while the new bins go in: (dx, dy, dz)."""
    step = next(s for s in json.loads((CAD.parent / "demo" / "grow.json").read_text())["steps"] if s["op"] == "bins_on")
    ways = [m["poses"] for m in step["moves"] if m["ids"] == ["frame1"]]
    assert len(ways) == 2 and ways[0][-1] == ways[1][0] and ways[1][-1] == [0, 0, 0], "the last frame does not come off, wait and go back"
    return ways[0][-1]


def test_the_last_joint_frame_waits_on_the_lid_beside_it(built):
    from build123d import Pos
    B, (_, solids) = assembly._shell(), built
    dx, dy, dz = _parked_frame()
    frame, lid = solids["@frame1"], solids["@lid1"]
    assert B._common(Pos(dx, dy, dz) * frame, lid) < 1e-3 and B._common(Pos(dx, dy, dz - 0.05) * frame, lid) > 1e-3, "it hangs in the air"
    assert (Pos(dx, dy, dz) * frame).bounding_box().max.X < 2 * B.W - 5, "it stands over the new column's bins"
    # its weight falls between its hook tabs (y 11 to 14) and its rib over the rail, and over the lid
    c = (Pos(dx, dy, dz) * frame).center()
    assert B.SLOT_Y[1] < c.Y < B.GUIDE_Y and lid.bounding_box().min.X < c.X < lid.bounding_box().max.X
    # its wires (T-0270) come from the base below it and stay on: how far the post's foot goes from where it stood
    assert (dx ** 2 + dy ** 2 + (dz + 1) ** 2) ** 0.5 < 30.0, "more slack than ADR-0027 Amendment 3 asks of the loop's wires"


def test_the_top_rail_stays_on_the_socket_and_the_first_frame_while_the_last_is_off(built):
    """Moments about the first frame's snap (x 216), N mm: what is left of it must hold the rail's tower end down on the
    socket's ledge against what is right of it. Aluminium 2.70 g/cm3 on the lighter maker's section; the lids' rear share
    is taken with their front edge bearing at y 5 [assumed]."""
    from bought import vslot2020
    B, (_, solids) = assembly._shell(), built
    x0, x1 = B.top_rail_pieces()[0]
    rail = min(vslot2020.AREA_PUBLISHED) * (x1 - x0) * 2.70e-6 * 9.81
    dx, dy, _dz = _parked_frame()

    def on_rail(tag, mx=0.0, my=0.0):               # (N on the rail, x)
        s, c = solids["@" + tag], solids["@" + tag].center()
        return s.volume * 1e-6 * B.PLA_G_CM3 * 9.81 * (c.Y + my - 5.0) / (B.GUIDE_Y - 5.0), c.X + mx
    loads = [(rail, (x0 + x1) / 2), on_rail("lid0"), on_rail("lid1"), on_rail("frame1", dx, dy)]
    left, right = (sum(f * abs(x - B.W) for f, x in loads if (x < B.W) == side) for side in (True, False))
    assert left > right, (left, right)
    print(f"tower end down {left:.0f} against {right:.0f} N mm; the first frame's snap carries about {sum(f for f, _ in loads):.1f} N")


def test_the_prop_holds_the_new_upper_bin_and_comes_out_at_the_back(built):
    from build123d import Pos
    B, (manifest, solids) = assembly._shell(), built
    late, cap = set(_unit(manifest, "addon-1")["instances"]), set(_unit(manifest, "cap")["instances"])
    drawn = {i["id"]: solids["@" + i["id"]] for i in assembly.static_instances(manifest) if "@" + i["id"] in solids}
    clips = {"clip210", "clip211", "clip212"}
    low = {i: s for i, s in drawn.items() if i not in late | cap | {"frame1"}} | {i: drawn[i] for i in ("base2", "track_rail_2", "bin20", "pane20")}
    low["frame1"] = Pos(*_parked_frame()) * drawn["frame1"]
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
