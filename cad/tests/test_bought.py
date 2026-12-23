"""Bought parts as they really are (ADR-0026, T-0127): each model has the sizes its datasheet states, the manifest
draws it in the box it already stated, and a model that does not fit that box is refused."""
import re
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAD))
import assembly  # noqa: E402
import bought  # noqa: E402
from bought import nema17, vslot2020  # noqa: E402


@pytest.fixture(scope="module")
def manifest():
    return assembly.build()


def _size(solid):
    b = solid.bounding_box()
    return [round(v, 3) for v in (b.size.X, b.size.Y, b.size.Z)]


def test_the_rail_is_a_real_section():
    bar = vslot2020.build(800.0)
    assert bar.is_valid and len(bar.solids()) == 1 and _size(bar) == [800.0, 20.0, 20.0]
    assert _size(vslot2020.build(240.0, "z")) == [20.0, 20.0, 240.0]
    area = vslot2020.section().area
    assert abs(bar.volume - 800.0 * area) < 1.0
    # four slots and a centre hole: well under a solid bar, and not thinner than the makers' sections by much.
    # The makers publish 162 and 169 mm2; the drawn one is heavier because three of its slot dimensions are [assumed].
    assert vslot2020.AREA_PUBLISHED[0] * 0.95 < area < vslot2020.AREA_PUBLISHED[1] * 1.15
    # the slot is open at the face to the stated width, on all four sides
    from build123d import Box, Pos
    for x, y in ((0, 9.9), (0, -9.9), (9.9, 0), (-9.9, 0)):
        probe = Pos(x, y, 0) * Box(vslot2020.SLOT - 0.05 if x == 0 else 0.1, 0.1 if x == 0 else vslot2020.SLOT - 0.05, 1)
        assert (vslot2020.section() & probe).area < 1e-6


def test_the_motor_has_the_datasheet_sizes():
    body, shaft = nema17.body(), nema17.shaft()
    assert body.is_valid and shaft.is_valid and len(body.solids()) == 1 and len(shaft.solids()) == 1
    assert _size(body) == [nema17.FLANGE, nema17.FLANGE, nema17.BODY + nema17.PILOT_H]
    assert _size(shaft) == [nema17.SHAFT_D, nema17.SHAFT_D, nema17.SHAFT_L - nema17.PILOT_H]
    from build123d import Box, Cylinder, Pos
    top = shaft & (Pos(0, 0, nema17.SHAFT_L - nema17.FLAT_L / 2) * Box(10, 10, nema17.FLAT_L - 0.1))   # the flat: 4.5 mm across, over the last 15 mm
    assert _size(top)[0] == nema17.FLAT_ACROSS
    assert round(shaft.bounding_box().max.Z, 3) == nema17.SHAFT_L
    for sx in (-1, 1):                                # an M3 screw goes 4.5 mm into each corner, 31 mm apart
        for sy in (-1, 1):
            screw = Pos(sx * nema17.HOLE_PITCH / 2, sy * nema17.HOLE_PITCH / 2, -nema17.HOLE_DEPTH / 2) * Cylinder(1.45, nema17.HOLE_DEPTH - 0.1)
            assert (body & screw).volume < 1e-6


def test_the_manifest_draws_the_models_where_it_already_put_the_parts(manifest):
    doc, solids = manifest
    parts = doc["parts"]
    inst = {i["id"]: i for i in doc["instances"]}
    for name in bought.RAILS:
        lo, hi = parts[name]["bbox_mm"]
        assert parts[name]["model"]["name"].startswith("2020 V-slot") and parts[name]["mesh"]
        assert sorted(round(h - l, 3) for l, h in zip(lo, hi))[:2] == [20.0, 20.0]
    assert parts["track_rail"]["fidelity"] == parts["top_guide_rail"]["fidelity"] == "designed"   # the seats are checked on the real section
    assert "@track_rail" in solids and "@top_guide_rail" in solids
    turn = bought.rotation_distance()
    for name, (_, up, axis, stepper, _) in bought.MOTORS.items():
        part, shaft = parts[name], inst[name + "_shaft"]
        seated = "designed"                            # T-0112 seated the lift and reach motors, T-0190 the track motor on the cart
        assert part["fidelity"] == seated and part["mesh"] and part["model"]["moving"] == [name + "_shaft"]
        m, _ = bought.motor_model(name)                # the reach motor is the NEMA 11 of ADR-0016 Amendment 3 (T-0168)
        lo, hi = part["bbox_mm"]                       # the body still starts at the box's corner: only the pilot stands out of it
        assert [round(h - l, 3) for l, h in zip(lo, hi)] == [m.FLANGE, m.FLANGE, m.BODY + m.PILOT_H]
        assert (lo[2], hi[2]) == ((0.0, m.BODY + m.PILOT_H) if up > 0 else (-m.PILOT_H, m.BODY))
        assert shaft["position_mm"] == inst[name]["position_mm"] and shaft["moves_with"] == inst[name]["moves_with"]
        assert shaft["turns"]["with"] == axis and shaft["turns"]["mm_per_turn"] == turn[stepper] > 0
        x, y, _ = shaft["turns"]["through_mm"]         # the shaft's axis is the middle of the body
        assert abs(x - inst[name]["position_mm"][0] - m.FLANGE / 2) < 1e-6 and abs(y - inst[name]["position_mm"][1] - m.FLANGE / 2) < 1e-6
    assert assembly.interferences(doc, solids) == []


def test_the_reach_models_have_their_catalogue_sizes():
    """T-0168: NEMA 11, MGN7H, the F623ZZ idler and the 16T pulley as their pages give them."""
    from bought import f623zz, gt2_16t, mgn7, nema11
    assert _size(nema11.body()) == [nema11.FLANGE, nema11.FLANGE, nema11.BODY + nema11.PILOT_H]
    assert round(nema11.shaft().bounding_box().max.Z, 3) == nema11.SHAFT_L == 20.0
    assert _size(mgn7.rail()) == [7.0, 150.0, 4.8] and _size(mgn7.carriage()) == [17.0, 30.8, 6.5]
    assert (mgn7.rail() & mgn7.carriage()).volume < 1e-6                       # the carriage clears its rail
    assert _size(f623zz.build()) == [11.5, 11.5, 8.0] and _size(gt2_16t.build()) == [13.0, 13.0, 11.0]
    for m in (nema11, f623zz, gt2_16t, mgn7):
        assert "[verified:" in m.EVIDENCE and re.search(r"2026-12-(05|11)", m.EVIDENCE)


def test_every_verified_tag_in_a_bought_model_names_its_page():
    """T-0202: a `[verified:` tag carries the URL it was read from, in the model's EVIDENCE and in its source's comments.
    A name the module binds to a URL (CAT, URL) counts, and so does "same" after a tag that named one."""
    import importlib
    import pkgutil

    def bad_tags(text, urls):
        out, seen = [], False
        for tag in re.findall(r"\[verified:([^\]]*)\]", text):
            t = tag.strip().lstrip("{")
            named = re.match(r"https?://", t) or any(re.match(rf"{u}\b", t) for u in urls)
            if not (named or (seen and re.match(r"same\b", t))):
                out.append(tag)
            seen = seen or bool(named)
        return out

    assert bad_tags("[verified: 2026-12-05]", set()) and bad_tags("[verified: CAT p. 1]", set())   # the rule bites
    assert not bad_tags("[verified: https://a.b, 2026-12-05] [verified: same]", set())
    for info in pkgutil.iter_modules(bought.__path__):
        m = importlib.import_module(f"bought.{info.name}")
        urls = {k for k, v in vars(m).items() if isinstance(v, str) and re.match(r"https?://", v)}
        assert not bad_tags(getattr(m, "EVIDENCE", ""), set()), f"{info.name}.EVIDENCE: {bad_tags(m.EVIDENCE, set())}"
        assert not bad_tags(Path(m.__file__).read_text(), urls), f"{info.name}.py: {bad_tags(Path(m.__file__).read_text(), urls)}"


def test_a_model_that_does_not_fit_the_manifests_box_is_refused():
    parts = {"track_rail": {"kind": "bought", "fidelity": "designed", "bbox_mm": [[0, 0, 0], [808.0, 25.0, 20.0]], "note": "x"}}
    with pytest.raises(ValueError, match="not a 20 mm section"):
        bought.dress(parts, [{"id": "track_rail", "part": "track_rail", "position_mm": [0, 0, 0]}], {})
    parts = {"lift_motor": {"kind": "bought", "fidelity": "placeholder", "bbox_mm": [[0, 0, 0], [42.3, 48.0, 42.3]], "note": "x"}}
    with pytest.raises(ValueError, match="upright"):
        bought.dress(parts, [{"id": "lift_motor", "part": "lift_motor", "position_mm": [0, 0, 0], "module": "m", "moves_with": None}], {})


def test_the_firmware_states_a_travel_per_turn_for_every_motor():
    turn = bought.rotation_distance()
    assert {m[3] for m in bought.MOTORS.values()} <= set(turn)


# ---- models of parts only demo/components.json places (ADR-0026 decision 4, T-0133) ----
from bought import d2f, s016  # noqa: E402


def test_the_switch_has_the_datasheet_case_and_a_lever_that_trips():
    body = d2f.body()
    assert body.is_valid and len(body.solids()) == 1
    b = body.bounding_box()
    assert [round(b.size.X, 3), round(b.size.Y, 3)] == [d2f.LENGTH, d2f.DEPTH]          # the lugs and plunger stay inside the case's footprint
    assert round(b.min.Z, 3) == -d2f.HEIGHT / 2 - d2f.LUG[2] and round(b.max.Z, 3) == d2f.HEIGHT / 2 + d2f.PLUNGER[2]
    assert _size(d2f.lever()) == [d2f.LEVER_L, d2f.LEVER_W, d2f.LEVER_T]
    # two mounting holes go right through the case
    from build123d import Cylinder, Pos, Rot
    for sx in (-1, 1):
        assert (body & (Pos(sx * d2f.HOLE_PITCH / 2, 0, d2f.HOLE_Z) * Rot(90, 0, 0) * Cylinder(d2f.HOLE_D / 2 - 0.05, d2f.DEPTH))).volume < 1e-6
    # pressed is lower than at rest; pressed is past the trip point and the rest position within the maker's free position
    assert d2f.PRESSED_DEG < d2f.FREE_DEG
    # pressed, the lever's tip stays over the case's top (with the read hinge, 1.25 up, it lies level there: T-0254)
    import math
    assert d2f.HINGE_UP + d2f.LEVER_L * math.sin(math.radians(d2f.PRESSED_DEG)) >= 0.0
    assert d2f.PRESSED_TIP <= d2f.OP - d2f.OT_MIN + 1e-9 and d2f.OP < d2f.FREE_TIP <= d2f.FP_MAX
    # the lever is long enough to reach both tip heights from its hinge
    assert d2f.HINGE[2] + d2f.LEVER_L > d2f.FREE_TIP - d2f.HOLE_Z


def test_the_spring_has_the_makers_sizes_and_fits_the_budget():
    m = s016.body()
    lo, hi = m.bounding_box().min, m.bounding_box().max
    assert hi.X - lo.X == pytest.approx(s016.OD, abs=0.06) and hi.Y - lo.Y == pytest.approx(s016.OD, abs=0.06)
    assert hi.Z - lo.Z == pytest.approx(s016.FREE, abs=0.05) and lo.Z == pytest.approx(-s016.FREE / 2, abs=0.05)
    # the coil count is the maker's: the centre line turns TOTAL_COILS times
    assert len(m.verts) == (round(s016.TOTAL_COILS * s016.SEGMENTS) + 1) * s016.SIDES
    data, _ = assembly.glb_bytes(m, "s016", s016.COLOUR)
    assert len(data) < 60_000                                                              # ADR-0026 decision 6
    # pressed solid it would be the maker's solid height, near enough (the drawn coils, wire touching wire)
    assert s016.TOTAL_COILS * s016.WIRE == pytest.approx(s016.SOLID, rel=0.1)


def test_every_loose_model_has_tagged_evidence_and_a_body():
    import re
    for name, (block, bodies, moves) in bought.loose().items():
        assert re.search(r"\[verified: https?://", block["evidence"]), name
        assert "body" in bodies and set(moves) <= set(bodies), name


def test_the_roller_and_its_pin_are_their_datasheet_sizes():
    """T-0147: the MR52ZZ bearing (5 x 2 x 2.5 mm) and the 2 x 10 mm dowel pin, as the pages state them."""
    from bought import dowel, mr52zz
    brg, pin = mr52zz.build(), dowel.build()
    assert brg.is_valid and _size(brg) == [5.0, 5.0, 2.5] and pin.is_valid and _size(pin) == [2.0, 2.0, 10.0]
    from build123d import Cylinder
    assert (brg & Cylinder(mr52zz.ID / 2 - 0.01, 10)).volume < 1e-6          # the bore is open: the pin passes through
    assert "[verified:" in mr52zz.EVIDENCE and "[verified:" in dowel.EVIDENCE


def test_the_display_has_the_makers_outline():
    from bought import touch_display2 as TD
    panel = TD.build()
    assert panel.is_valid and len(panel.solids()) == 1 and _size(panel) == [TD.WIDTH, TD.DEPTH, TD.HEIGHT]
    assert len(TD.holes()) == 4 and all(abs(x) < TD.WIDTH / 2 and 0 < z < TD.HEIGHT for x, z in TD.holes())


def _sections(solid, zs):
    """The solid's overall width across x at each height."""
    from build123d import Box, Pos
    return [round((solid & Pos(0, 0, z) * Box(60, 60, 0.01)).bounding_box().size.X, 2) for z in zs]


def test_the_lift_nut_sits_flange_on_the_arms_top_and_barrel_down_in_it():
    """ADR-0016 Amendment 3 C8 (T-0322): the model as demo/components.json turns and places it, in the arm's own box.
    Turned the wrong way up it would stand 11.5 mm over the arm, which is the way the old nut met the tower."""
    import json
    from build123d import Pos, Rot
    from bought import t8_nut
    import retriever_envelope as R
    comp = next(c for c in json.loads((ROOT / "demo/components.json").read_text())["components"] if c["id"] == "lift-nut")
    assert tuple(comp["size_mm"]) == t8_nut.ENVELOPE and comp["cad"]["at"] == [0, 0, 0]
    n = Pos(0, 0, comp["cad"]["offset_mm"][2]) * Rot(*comp["rotation_deg"]) * t8_nut.build()     # z from the arm's underside
    bb = n.bounding_box()
    top = R.NUT_ARM_T
    assert (round(bb.min.Z, 3), round(bb.max.Z, 3)) == (top - 10.0, top + 3.5 + 1.5)
    assert _sections(n, [top - 5, top - 0.1, top + 0.1, top + 3.4, top + 3.6]) == [10.2, 10.2, 22.0, 22.0, 10.2]
