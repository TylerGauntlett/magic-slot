"""Every bought part of the manifest is drawn and names its row of the parts register (T-0453; ADR-0026, ADR-0023 OP-4 and OP-8)."""
import csv
import re
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD.parent, CAD, CAD / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import assembly  # noqa: E402
import bin_shell as B  # noqa: E402
import photo_station as PH  # noqa: E402
import retriever_envelope as R  # noqa: E402
from bought import dowel, drawn_model, polarising_film, v_wheel as V  # noqa: E402

ROWS = {r["id"]: r for r in csv.DictReader((CAD.parent / "release/bom/bom.csv").open())}


@pytest.fixture(scope="module")
def built():
    return assembly.build()


def _box(manifest, iid):
    return assembly._instance_box(manifest, next(i for i in manifest["instances"] if i["id"] == iid))


def _common(solids, a, b):
    return B._common(solids["@" + a], solids["@" + b])


def test_every_bought_part_has_a_model_with_its_register_row(built):
    manifest, _ = built
    placed = {i["part"] for i in manifest["instances"]}
    bought = {n: p for n, p in manifest["parts"].items() if p["kind"] == "bought" and n in placed}
    assert len(bought) > 45
    for name, part in bought.items():
        model = part.get("model")
        assert isinstance(model, dict), f"{name} has no model"
        assert model["bom_id"] in ROWS, f"{name}'s row is {model['bom_id']!r}"
        assert ROWS[model["bom_id"]]["use"] == "machine", f"{name} names {model['bom_id']}, which is not bought for the machine"
        assert re.search(r"\[verified: https?://", model["evidence"]) and (CAD.parent / model["file"]).is_file(), name
        assert "bom_id" not in part, f"{name} states a row outside its model, where order_point.py does not look"


def test_the_rows_op8_waited_for_are_the_parts_they_name(built):
    manifest, _ = built
    want = {"cover_magnet_y": "S-041", "cover_magnet_z": "S-041", "cover_reed": "S-042", "reach_shim": "S-071", "reach_pin_tip": "F-014",
            "reach_pin_corner": "F-015", "contact_plug": "S-051", "contact_socket": "S-051", "pump_foot": "S-072", "valve_screw": "F-029", "strip_film": "S-078",
            "lens_film": "S-078", "beam": "S-046", "camera_cable": "S-002", "display_cable": "S-056", "follower_pin": "F-016", "lift_carriage": "S-024",
            "lift_wheels_left": "S-024", "lift_wheels_right": "S-024", "reach_belt": "S-070", "track_cart": "S-024", "track_wheels_front": "S-024",
            "track_wheels_rear": "S-024", "tray_nose": "F-010"}
    assert {n: manifest["parts"][n]["model"]["bom_id"] for n in want} == want
    for (d, length), (row, page, _) in dowel.ROWS.items():
        assert f"{d:g} x {length:g} mm" in ROWS[row]["part"] and ROWS[row]["url"] == page
    count = {}
    for i in manifest["instances"]:
        count[i["part"]] = count.get(i["part"], 0) + 1
    joints = B.P.BLOCKS_WIDE + 1
    assert count["contact_plug"] == count["contact_socket"] == joints <= int(ROWS["S-051"]["qty"])
    assert count["pump_foot"] == 4 and count["valve_screw"] == 2 and count["strip_film"] == 2 and count["lens_film"] == 1


def test_a_drawn_model_names_a_file_that_exists():
    with pytest.raises(ValueError, match="is not a file"):
        drawn_model("x", "cad/parts/nothing.py", "S-046", "", (1, 1, 1), (0, 0, 0, 1))


def test_the_joint_contacts_meet_face_to_face_in_their_seats(built):
    """Each pair's noses are flush with the joint and touch; no half cuts into the base it sits in, and each flange has its step behind it."""
    manifest, solids = built
    hosts = {i["id"]: i["seated_in"] for i in manifest["instances"] if i["part"].startswith("contact_")}
    for j in range(B.P.BLOCKS_WIDE + 1):
        plug, socket = _box(manifest, f"contact_plug{j}"), _box(manifest, f"contact_socket{j}")
        assert plug[3] == pytest.approx(j * B.W) and socket[0] == pytest.approx(j * B.W)
        for half, way in ((f"contact_plug{j}", 1), (f"contact_socket{j}", -1)):
            host = hosts[half]
            assert _common(solids, half, host) < 1e-6, half
            assert B._common(B.Pos(-way * 0.05, 0, 0) * solids["@" + half], solids["@" + host]) > 1.0, f"{half} has no step behind its flange"


def test_the_pumps_feet_stand_on_the_floor_inside_their_collars(built):
    manifest, solids = built
    for k, (x, y) in enumerate(B.PUMP_FEET):
        bb = _box(manifest, f"pump_foot{k}")
        assert bb[2] == pytest.approx(B.SHELL + B.foot_pad(x, y) - B.BASE_H, abs=0.011) and ((bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2) == pytest.approx((x, y))
        assert _common(solids, f"pump_foot{k}", "base1") < 1e-6
        assert B.FOOT_SEAT[0] - (bb[3] - bb[0]) == pytest.approx(0.8)          # 8.8 mm collar round an 8 mm foot


def test_the_film_lies_in_the_strips_channels_and_over_the_lens(built):
    manifest, solids = built
    for i in (0, 1):
        film, strip = _box(manifest, f"strip_film{i}"), _box(manifest, f"light_strip{i}")
        assert film[:2] + film[3:5] == pytest.approx(strip[:2] + strip[3:5])
        assert film[2] - strip[5] == pytest.approx(PH.DIFFUSER_T) and film[5] < PH.SEAT_FLOOR_Z + PH.SEAT_DEPTH
        assert _common(solids, f"strip_film{i}", "bin00") < 1e-6
    film, lens = _box(manifest, "lens_film"), _box(manifest, "camera_lens")
    assert film[2] - lens[5] == pytest.approx(PH.LENS_FILM_GAP) and all(film[k] < lens[k] and lens[k + 3] < film[k + 3] for k in (0, 1))
    assert manifest["parts"]["lens_film"]["fidelity"] == "designed"           # test_lens_film.py: what holds it (T-0472)
    with pytest.raises(ValueError, match="cannot be cut"):
        polarising_film.build(5.0, 90.0)


def test_the_gantry_wheels_leave_their_boxes_only_where_a_real_wheel_must(built):
    """The box (retriever_envelope.py) was a stand-in: a real pair dips into the rail's groove, and its axles go through the plate and
    past the wheel. Across the rail, away from it, it stays within the 0.25 mm the plate's holes stand further out than WHEEL_OFF."""
    manifest, _ = built
    drawn = {n: bx for n, _, bx in R.retriever(R.X_WELL, R.b_travel(0), R.ROW_REAR + B.P.REACH_HOME_TO_REAR_ROW_MM, card=False)}
    for name, along, across, axle, rail_side in (("track_wheels_front", 0, 1, 2, 1), ("track_wheels_rear", 0, 1, 2, 0),
                                                 ("lift_wheels_left", 2, 0, 1, 1), ("lift_wheels_right", 2, 0, 1, 0)):
        bb, env = _box(manifest, name), drawn[manifest["parts"][name]["replaces_envelope"]]
        lo, hi = [bb[k] - env[2 * k] for k in range(3)], [bb[k + 3] - env[2 * k + 1] for k in range(3)]
        assert lo[along] > -1e-3 and hi[along] < 1e-3, (name, lo, hi)
        out, dip = (-lo[across], hi[across]) if rail_side else (hi[across], -lo[across])
        assert out <= 0.25 + 1e-3 and 2.0 < dip < 2.4, (name, out, dip)       # the groove's V is 2.35 deep for this crown
        assert bb[axle + 3] - bb[axle] == pytest.approx(V.HEAD_K + V.PLATE_T + V.BACK, abs=2e-3)


def test_the_gantry_kits_fit_what_is_bolted_to_them(built):
    """The kit as bought against the printed parts on it, nothing of which knew the axles' heads and nuts as solids before (T-0453)."""
    manifest, solids = built
    at = {i["id"]: i["position_mm"] for i in manifest["instances"]}
    put = lambda n: B.Pos(*at[n]) * solids[n]   # noqa: E731
    for group, prints in ((("track_cart", "track_wheels_front", "track_wheels_rear"), ("cart_bridge",)),
                          (("lift_carriage", "lift_wheels_left", "lift_wheels_right"), ("beam_root", "reach_motor_mount"))):
        for kit in group:
            for other in prints:
                assert B._common(put(kit), put(other)) < 1e-3, f"{kit} cuts into {other}"
        plate, wheels = put(group[0]), [put(n) for n in group[1:]]
        assert all(B._common(plate, w) < 1e-3 for w in wheels), "an axle does not pass through its hole in the plate"
