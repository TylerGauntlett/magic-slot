"""Checks on demo/components.json, the inventory of every bought and electrical part the blueprint draws (T-0103).

CI runs the same checks through `python3 demo/build.py --check` (workflow `demo`); this file also proves that the
checks bite, by breaking a copy of the inventory and expecting each break to be reported.

    python3 -m pytest demo/tests -q
"""
import copy
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build  # noqa: E402

DOC = json.loads(build.COMPONENTS.read_text())
BOM = build.bom_rows()


CAD = build.cad_positions()


def resolved(doc=DOC):
    """A copy of the inventory with every position cad states filled in, as build.py does (T-0110)."""
    doc = copy.deepcopy(doc)
    build.place_from_cad(doc, CAD)
    return doc


def problems(doc=DOC, bom=BOM):
    doc = copy.deepcopy(doc)
    found, _ = build.place_from_cad(doc, CAD)
    return found + build.check_components(doc, bom)


def test_inventory_is_clean():
    assert problems() == []


def test_every_bom_row_is_drawn_or_excluded_with_a_reason():
    drawn = {e["bom_id"] for e in DOC["components"] + DOC["paths"] if e["bom_id"]}
    excluded = {x["bom_id"]: x["reason"] for x in DOC["excluded"]}
    for row in BOM:
        assert row in drawn or excluded.get(row), row
    assert not drawn & set(excluded)


def test_a_new_bom_row_nobody_placed_fails_the_build():
    bom = dict(BOM, **{"S-999": {"id": "S-999", "part": "A part bom added and nobody drew"}})
    assert any("S-999" in p for p in problems(bom=bom))


def test_dropping_a_drawn_part_fails_the_build():
    doc = copy.deepcopy(DOC)
    doc["components"] = [e for e in doc["components"] if e["bom_id"] != "S-017"]      # the control board
    assert any("S-017" in p for p in problems(doc))


def test_an_exclusion_needs_a_reason_and_a_real_row():
    doc = copy.deepcopy(DOC)
    doc["excluded"].append({"bom_id": "S-998", "reason": ""})
    found = problems(doc)
    assert any("no reason" in p for p in found) and any("not a row" in p for p in found)


def test_an_envelope_without_an_evidence_tag_fails():
    doc = copy.deepcopy(DOC)
    doc["components"][0]["size_tag"] = "about 750 mm"
    assert any("evidence tag" in p for p in problems(doc))


def test_a_fixed_part_outside_the_enclosure_fails_unless_it_is_meant_to_be_outside():
    doc = copy.deepcopy(DOC)
    board = next(e for e in doc["components"] if e["id"] == "board")
    board["position_mm"][1] = -40                                     # in front of the front face (Y -3)
    assert any(p.startswith("board: outside the enclosure") for p in problems(doc))
    outside = [e["id"] for e in DOC["components"] if e["outside"]]
    assert sorted(outside) == ["brick", "pi-supply"]                 # the 24 V adapter and the Pi's wall plug, nothing else


def test_positions_go_stale_when_the_twin_moves(monkeypatch):
    monkeypatch.setattr(build.P, "PITCH_Z_MM", 90.0)
    assert any("twin values that have changed" in p for p in problems())


def test_the_full_build_of_the_task_is_present():
    doc = resolved()
    ids = {e["id"]: e for e in doc["components"] + doc["paths"]}
    motion = ["track-motor", "lift-motor", "reach-motor", "track-pinion", "track-rail",
              "lift-screw", "lift-nut", "lift-coupler", "mast-column", "reach-belt", "reach-pulley", "reach-idler",
              "cart-wheel-1", "cart-wheel-4", "lift-wheel-1", "lift-wheel-4"]
    rest = ["board", "pi", "camera", "light-strip-1", "light-strip-2", "pump", "valve", "vacuum-sensor", "cup", "brick",
            "w-mains", "dc-jack", "pi-supply", "x-home-switch", "y-home-switch", "z-home-switch", "cup-switch",
            "tray-switch-10", "tray-switch-11", "tray-switch-12", "w-loop-track", "w-loop-mast", "w-loop-beam"]
    assert not [i for i in motion + rest if i not in ids]
    # one register row per motor (T-0134): the lift's 17HS19 (S-026), the track's 17HS15 (S-047, ADR-0027), the reach's NEMA 11
    assert [ids[m]["bom_id"] for m in ("lift-motor", "track-motor", "reach-motor")] == ["S-026", "S-047", "S-048"]
    assert sum(e.get("bom_id") == "S-026" and "points_mm" not in e for e in ids.values()) == 1
    assert "NEMA 11" in ids["reach-motor"]["name"] and "17HS15" in ids["track-motor"]["name"]
    # the rails and the mast name the bar they are cut from, the chains their chain, the switches their switch (T-0134)
    assert {ids[i]["bom_id"] for i in ("track-rail", "top-guide-rail", "mast-column")} == {"S-023"}
    assert [ids[i]["bom_id"] for i in ("w-loop-track", "w-loop-mast")] == ["S-039", "S-083"]      # one row a size (T-0423)
    assert {ids[i]["bom_id"] for i in ids if i.endswith("-switch")} == {"S-015"}
    assert not [i for i in ids if i.startswith("tray-spring")]          # the tray pop is gone (T-0165): so are its springs
    assert ids["lift-motor"]["rides"] == "track" and ids["lift-nut"]["rides"] == "lift" and ids["cup"]["rides"] == "reach"
    assert ids["track-motor"]["rides"] == "track" and ids["brick"]["outside"]          # on the cart since T-0190 (ADR-0027)
    assert set(DOC["categories"]) == {"motion", "electronics", "power", "pneumatics", "light/camera", "switches", "wiring"}
    assert {e["category"] for e in ids.values()} == set(DOC["categories"])


def test_the_screen_is_drawn():
    """ADR-0025 (superseding ADR-0022 decision 5): the touch screen and its cable are drawn where cad places them, as the
    register's S-043 and S-056, and nothing on the page says the machine has no screen any more (T-0145)."""
    ids = {e["id"]: e for e in DOC["components"]}
    assert (ids["touch-display"]["bom_id"], ids["touch-display"]["cad"]["ref"]) == ("S-043", "instance:touch_display")
    assert (ids["display-cable"]["bom_id"], ids["display-cable"]["cad"]["ref"]) == ("S-056", "instance:display_cable")
    assert not {"S-043", "S-056"} & {x["bom_id"] for x in DOC["excluded"]}
    twice = json.loads((build.ROOT / "demo" / "blueprint.json").read_text())["same_part"]
    assert twice["touch_display"] == ["touch-display"] and twice["display_cable"] == ["display-cable"]   # the manifest draws them
    for iid in ("touch_display", "display_cable"):
        assert CAD["instances"][iid]["box"] and CAD["instances"][iid]["fidelity"] == "designed", iid
    assert CAD["instances"]["touch_display"]["box"][1] < build.enclosure_box()[1][0]     # proud of the front face (T-0144)
    page = (build.ROOT / "demo" / "template.html").read_text()
    assert "no screen" not in page.lower() and not any("no screen" in c["note"].lower() for c in DOC["context"])
    assert "drawScreens(fr)" in page                    # its glass follows the replay


def test_the_display_cable_is_checked_piece_by_piece():
    """The cable is an L-shaped run: its overall box reaches into the beam's band and over the head, no piece of it does
    (review of T-0144). cad_sync.py records the pieces; the conflict list and the overlap check go by them (T-0145)."""
    pieces = CAD["instances"]["display_cable"]["pieces"]
    box = CAD["instances"]["display_cable"]["box"]
    assert len(pieces) == 7
    assert [min(p[k] for p in pieces) for k in range(3)] + [max(p[k] for p in pieces) for k in range(3, 6)] == box
    assert not [c for c in CAD["conflicts"] if "display_cable" in (c["moving"], c["standing"])]
    doc = resolved()
    assert not [c for c in build.interferences(doc, {"display-cable": pieces}) if "display-cable" in (c["a"], c["b"])]
    whole = [c for c in build.interferences(doc) if "display-cable" in (c["a"], c["b"])]
    assert whole, "without its pieces the cable's overall box should be reported: the check would not be biting"


def test_the_camera_cable_is_drawn_and_checked_piece_by_piece():
    """T-0274: the camera's flat cable is cad's body, not a hand-drawn wire, and nothing on the page overlaps it."""
    ids = {e["id"]: e for e in DOC["components"]}
    assert (ids["camera-cable"]["bom_id"], ids["camera-cable"]["cad"]["ref"]) == ("S-002", "instance:camera_cable")
    assert "w-csi" not in {e["id"] for e in DOC["paths"]}
    pieces = CAD["instances"]["camera_cable"]["pieces"]
    assert not [c for c in build.interferences(resolved(), {"camera-cable": pieces}) if "camera-cable" in (c["a"], c["b"])]


def test_overlaps_are_reported_not_hidden():
    doc = resolved()
    found = build.interferences(doc)
    assert all(c["overlap_mm"] > 0.5 for c in found)
    pump = next(e for e in doc["components"] if e["id"] == "pump")
    valve = next(e for e in doc["components"] if e["id"] == "valve")
    pump["connects_to"], valve["connects_to"] = [], []
    valve["position_mm"] = list(pump["position_mm"])                 # put one part inside another
    assert any({c["a"], c["b"]} == {"pump", "valve"} for c in build.interferences(doc))
    template = (build.ROOT / "demo" / "template.html").read_text()
    assert "CP.interferences" in template and "CP.known_conflicts" in template      # and the page lists them


def test_a_known_conflict_about_a_part_that_is_gone_fails_the_build():
    """T-0218: the list named a tray spring for weeks after the springs were deleted."""
    ids = {e["id"] for e in DOC["components"] + DOC["paths"]}
    assert all(p in ids for c in DOC["known_conflicts"] for p in c["parts"])
    doc = copy.deepcopy(DOC)
    doc["known_conflicts"].append({"parts": ["pump", "tray-spring-28-1"], "owner": "bom", "task": "T-0086", "what": "x"})
    assert any("names 'tray-spring-28-1', which is no component" in p for p in problems(doc))
    doc["known_conflicts"][-1]["parts"] = ["pump"]
    assert problems(doc) == []                                       # a conflict between parts that exist is allowed
    doc["known_conflicts"][-1]["parts"] = []
    assert any("names no part" in p for p in problems(doc))


def test_the_words_follow_the_register():
    """T-0218: each wire names the row ICD-02 section 8 gives it, the track motor its own page and size, no part says it has
    no register row, and no text names the trays by their old numbers."""
    ids = {e["id"]: e for e in DOC["components"] + DOC["paths"]}
    assert {i: ids[i]["bom_id"] for i in ("w-24v", "w-lights-in", "w-lights", "w-x-home", "w-i2c", "w-usb")} == \
        {"w-24v": "S-066", "w-lights-in": "S-066", "w-lights": "S-066", "w-x-home": "S-068", "w-i2c": "S-050", "w-usb": "S-059"}
    assert {ids[i]["bom_id"] for i in ("w-track-motor", "w-lift-motor", "w-reach-motor")} == {"S-064"}      # the bought cables, not the motors' own (T-0444)
    assert {ids[i]["bom_id"] for i in ("w-wall-end", "w-y-home", "w-z-home")} == {"S-068"}
    assert all(e["bom_id"] in BOM for e in ids.values())
    assert BOM["S-047"]["url"] in ids["track-motor"]["size_tag"]
    assert "42 x 42 x 39 mm" in ids["track-motor"]["size_tag"] and "48 mm" not in ids["track-motor"]["size_tag"]
    text = json.dumps(DOC)
    assert "no bom row" not in text.lower() and "22 AWG hook-up" not in text
    assert not re.search(r"tray[- ](switch-)?(28|29|30)\b", text)
    assert all("lever stands free" in ids[f"tray-switch-{t}"]["note"] for t in (10, 11, 12))


def test_the_lift_s_home_switch_sits_where_cad_draws_it():
    """T-0218: in the root block's cradle, its lever at the angle cad gives it on the ceiling at travel height (T-0228)."""
    held = CAD["held_levers"]["z-home-switch"]
    z = next(e for e in resolved()["components"] if e["id"] == "z-home-switch")
    half = build.extents(z)
    box = [z["position_mm"][k] - half[k] for k in range(3)] + [z["position_mm"][k] + half[k] for k in range(3)]
    assert max(abs(a - b) for a, b in zip(box, held["case"])) <= build.TOL_MM, (box, held["case"])
    assert z["moved_by"]["by"] == "held" and z["moved_by"]["deg"] == held["lever_deg"]


# --- one position per part (T-0110) ---------------------------------------------------------------------------------
def test_every_part_cad_places_takes_cad_s_position():
    doc = resolved()
    by = {e["id"]: e for e in doc["components"]}
    for e in doc["components"]:
        if not e.get("cad"):
            continue
        box, rides, fidelity = build.cad_box(e["cad"]["ref"], CAD)
        assert e["rides"] == rides and e["fidelity"] == fidelity, e["id"]
    mast = CAD["envelopes"]["mast"]["box"]
    assert by["mast-column"]["position_mm"] == [round((mast[k] + mast[k + 3]) / 2, 3) for k in range(3)]
    rail = CAD["instances"]["track_rail"]["box"]
    assert by["track-rail"]["size_mm"] == [round(rail[k + 3] - rail[k], 3) for k in range(3)]


SAME = json.loads(build.BLUEPRINT.read_text())["same_part"]


def test_no_position_is_typed_beside_cads():
    """ADR-0023 OP-5 as its Amendment 2 reads it (T-0475): a part or run that cad places carries no coordinate of its own, not even cad's
    value, and every component that is one of cad's instances names cad's box."""
    assert build.stated_once.typed_twice(DOC, SAME) == []
    by = {e["id"]: e for e in DOC["components"] + DOC["paths"]}
    assert len(SAME) >= 29
    for iid, ids in SAME.items():
        assert iid in CAD["instances"], iid
        for cid in ids:
            e = copy.deepcopy(by[cid])
            assert build.stated_once.typed_twice({"components": [e], "paths": []}, {iid: [cid]}) == []
            if "points_mm" in e:
                i = e["cad"]["points"][0]
                e["points_mm"][i] = next(p for p in resolved()["paths"] if p["id"] == cid)["points_mm"][i]
            else:
                e["position_mm"] = next(p for p in resolved()["components"] if p["id"] == cid)["position_mm"]
            assert len(build.stated_once.typed_twice({"components": [e], "paths": []}, {iid: [cid]})) == 1, cid
            del e["cad"]                                              # taking the reference off does not hide it
            assert len(build.stated_once.typed_twice({"components": [e], "paths": []}, {iid: [cid]})) == 1, cid


def test_a_position_typed_for_a_part_cad_places_fails_the_build():
    doc = copy.deepcopy(DOC)
    mast = next(e for e in doc["components"] if e["id"] == "mast-column")
    mast["position_mm"] = [-37.0, 229, 60]                            # 6 mm off cad's
    assert any(p.startswith("mast-column: states position_mm") for p in problems(doc))
    mast["position_mm"] = next(e for e in resolved()["components"] if e["id"] == "mast-column")["position_mm"]
    assert any(p.startswith("mast-column: states position_mm") for p in problems(doc))      # cad's own value goes stale just as well


def test_a_part_and_a_run_follow_cads_box():
    """Move cad's boxes and everything placed in them moves by the same amount: nothing about their place is typed here (T-0475)."""
    cad = copy.deepcopy(CAD)
    for box in [i["box"] for i in cad["instances"].values() if i["box"]] + [e["box"] for e in cad["envelopes"].values()]:
        for k, d in enumerate((3.0, -2.0, 1.5)):
            box[k] += d
            box[k + 3] += d
    moved = copy.deepcopy(DOC)
    assert build.place_from_cad(moved, cad)[0] == []
    for was, now in zip(resolved()["components"], moved["components"]):
        want = [a + (d if was.get("cad") else 0) for a, d in zip(was["position_mm"], (3.0, -2.0, 1.5))]
        assert all(abs(a - b) < 0.002 for a, b in zip(now["position_mm"], want)), was["id"]
    for was, now in zip(resolved()["paths"], moved["paths"]):
        first, last = (was.get("cad") or {}).get("points", [0, len(was["points_mm"]) - 1] if was.get("cad") else [1, 0])
        for i, (p, q) in enumerate(zip(was["points_mm"], now["points_mm"])):
            want = [a + (d if first <= i <= last else 0) for a, d in zip(p, (3.0, -2.0, 1.5))]
            assert all(abs(a - b) < 0.002 for a, b in zip(q, want)), (was["id"], i)


def test_the_wheels_sit_on_the_axles_cad_draws():
    """The eight V-wheels lie in cad's drawn pairs: rim to the pair's end, and along the axle where cad/bought/v_wheel.py puts the wheel's
    middle. Its constants are read with the CAD kernel stubbed out, so the check runs without it (T-0475)."""
    from types import SimpleNamespace
    from unittest import mock
    with mock.patch.dict(sys.modules, {"build123d": mock.MagicMock()}):
        V = SimpleNamespace(**{})
        exec(compile((build.ROOT / "cad" / "bought" / "v_wheel.py").read_text(), "v_wheel.py", "exec"), V.__dict__)
    by = {e["id"]: e for e in DOC["components"]}
    along = V.HEAD_K + V.PLATE_T + V.MID
    for n in range(1, 5):
        cart, lift = by[f"cart-wheel-{n}"], by[f"lift-wheel-{n}"]
        assert cart["size_mm"] == lift["size_mm"] == [V.OD, V.OD, V.W]
        assert cart["cad"]["offset_mm"] == [0, 0, -along] and cart["cad"]["at"][2] == 1          # hangs: the heads are on top
        assert lift["cad"]["offset_mm"] == [0, along, 0] and lift["cad"]["at"][1] == 0
    at = {e["id"]: e["position_mm"] for e in resolved()["components"]}
    assert at["cart-wheel-2"][0] - at["cart-wheel-1"][0] == at["lift-wheel-3"][2] - at["lift-wheel-1"][2] == 40.0


def test_a_different_axis_or_fidelity_for_a_part_cad_places_fails_the_build():
    doc = copy.deepcopy(DOC)
    cup = next(e for e in doc["components"] if e["id"] == "cup")
    cup["rides"], cup["fidelity"] = "lift", "proven"
    found = problems(doc)
    assert any(p.startswith("cup: states rides") for p in found) and any(p.startswith("cup: states fidelity") for p in found)


def test_a_box_cad_does_not_have_fails_the_build():
    doc = copy.deepcopy(DOC)
    next(e for e in doc["components"] if e["id"] == "cup")["cad"]["ref"] = "envelope:no such thing"
    assert any("cad does not place envelope:no such thing" in p for p in problems(doc))


def test_designed_means_drawn_in_cad():
    doc = copy.deepcopy(DOC)
    next(e for e in doc["components"] if e["id"] == "pump")["fidelity"] = "designed"
    assert any(p.startswith("pump: 'designed' means") for p in problems(doc))


def test_a_part_that_does_not_fit_its_cad_box_is_reported():
    doc = copy.deepcopy(DOC)
    next(e for e in doc["components"] if e["id"] == "cup")["size_mm"] = [50, 50, 26]       # wider than the 40 mm head
    _, misfits = build.place_from_cad(doc, CAD)
    assert any(m["id"] == "cup" for m in misfits)
    _, misfits = build.place_from_cad(copy.deepcopy(DOC), CAD)
    assert misfits == []                                            # the cart plate was the last one (T-0319)


def test_a_run_cad_places_must_stay_in_cad_s_box():
    doc = copy.deepcopy(DOC)
    next(e for e in doc["paths"] if e["id"] == "reach-belt")["points_mm"][0]["offset_mm"][2] += 40.0
    assert any(p.startswith("reach-belt: points") and "outside" in p for p in problems(doc))


def test_one_frame_and_one_depth():
    """Inventory, page and cad share cad's wall frame: 850 x 247 x 275 mm (the 82 mm cap, T-0191), front face at Y -3 (T-0110)."""
    assert CAD["wall"]["outside_mm"] == [850.0, 247.0, 275.0] and CAD["wall"]["origin_to_outside_min_mm"] == [-120.0, -3.0, -70.0]
    assert build.enclosure_box()[1] == (-3.0, 244.0)
    kin = build.kinematics()["park_mm"]
    pose = CAD["reference_pose"]["envelope"]
    assert kin[:2] == [pose["x"], pose["cup_y"]] and abs(kin[2] - pose["lip"]) < 0.02     # one park pose
    assert "components_park_mm" not in build.kinematics()


def test_a_stale_snapshot_of_cad_is_caught():
    """cad_positions.json is generated from the same cad the page draws (assembly.json); a stale copy fails --check."""
    if not (build.ASSEMBLY_DIR / "assembly.json").exists():
        import pytest
        pytest.skip("no cad/out/blueprint/assembly.json: build it with python3 cad/assembly.py")
    asm = json.loads((build.ASSEMBLY_DIR / "assembly.json").read_text())
    assert build.stale_against(asm, CAD) == []
    old = copy.deepcopy(CAD)
    old["instances"]["track_rail"]["box"][2] -= 17.0               # where T-0103 had the rail
    assert any("track_rail" in p for p in build.stale_against(asm, old))


# ---- evidence tags mean what CLAUDE.md says (T-0111) ----

def tagged(entry_id, tag):
    doc = copy.deepcopy(DOC)
    next(e for e in doc["components"] + doc["paths"] if e["id"] == entry_id)["size_tag"] = tag
    return build.tag_problems(doc, today="2026-12-31")       # the newest page read in the inventory (T-0563)


def test_every_verified_tag_cites_a_page_and_a_date():
    assert build.tag_problems(DOC) == []
    assert tagged("cup", "[verified: https://example.com/part, 2026-12-04] pad 13 mm") == []


def test_a_repo_file_or_by_name_is_not_verification():
    assert tagged("cup", "[verified: release/bom/bom.csv S-005 row, 2026-12-04] pad 13 mm")
    assert tagged("cup", "[verified: docs/decisions/ADR-0002.md, 2026-12-04] pad 13 mm")
    assert tagged("cup", "[assumed] 26 mm; 13 mm pad [verified by name, ADR-0002]")      # anywhere in the text, not only first


def test_a_verified_tag_needs_its_date_and_no_extra_words_inside():
    assert tagged("cup", "[verified: https://example.com/part] pad 13 mm")
    assert tagged("cup", "[verified: https://example.com/part, 2026-12-04, via ADR-0002] pad 13 mm")
    assert tagged("cup", "[verified: https://example.com/part, 2027-01-01] pad 13 mm")     # read on a day still to come


def test_an_envelope_opens_with_its_tag():
    assert tagged("cup", "pad 13 mm [assumed]")
    assert tagged("cup", "[measured: B-002] pad 13.1 mm") == []


def test_the_counts_follow_the_opening_tag():
    c = build.tag_counts(DOC)
    assert sum(c.values()) == len(DOC["components"]) + len(DOC["paths"])
    record = (build.ROOT / "lanes" / "demo" / "RECORD.md").read_text()
    stated = re.search(r"(\d+) of (\d+) envelopes rest on a looked-up page \(`\[verified`\); (\d+) are `\[assumed\]`", record)
    assert stated, "lanes/demo/RECORD.md no longer states the tag counts in the agreed sentence"
    assert [int(g) for g in stated.groups()] == [c["verified"], sum(c.values()), c["assumed"]], \
        "lanes/demo/RECORD.md states other tag counts than demo/components.json has"


# ---- the cable loops lie in the rooms cad gives them (T-0134) ----

def test_a_loop_takes_its_place_from_cads_room_and_only_its_stated_stretch_must_lie_in_it():
    doc = copy.deepcopy(DOC)
    problems, _ = build.place_from_cad(doc, CAD)
    assert problems == []
    runs = {e["id"]: e for e in doc["paths"]}
    assert runs["w-loop-track"]["fidelity"] == "designed"           # drawn link by link since T-0406
    assert runs["w-loop-mast"]["fidelity"] == "designed"            # the same
    for rid, stretch in (("w-loop-track", [3, 4]), ("w-loop-mast", [0, 1]), ("w-loop-beam", [8, 29])):
        assert runs[rid]["cad"]["points"] == stretch
    moved = copy.deepcopy(DOC)
    next(e for e in moved["paths"] if e["id"] == "w-loop-mast")["points_mm"][1]["offset_mm"][1] = -9.0      # out of the chain
    assert any("w-loop-mast: points" in p for p in build.place_from_cad(moved, CAD)[0])
    feed = copy.deepcopy(DOC)
    next(e for e in feed["paths"] if e["id"] == "w-loop-track")["points_mm"][0][1] = 50.0         # the feed may go anywhere
    assert build.place_from_cad(feed, CAD)[0] == []
    short = copy.deepcopy(DOC)
    next(e for e in short["paths"] if e["id"] == "w-loop-beam")["cad"]["points"] = [8, 28]             # a point in cad's room left out of the stretch
    assert any("not in the stretch" in p for p in build.place_from_cad(short, CAD)[0])
    bad = copy.deepcopy(DOC)
    next(e for e in bad["paths"] if e["id"] == "w-loop-beam")["cad"]["points"] = [2, 99]
    assert any("is not a stretch" in p for p in build.place_from_cad(bad, CAD)[0])


# ---- the cables on the cart and the lift lie where elec's script leads them (T-0444) ----

WAY_MM = 2.0        # how far the middle of a drawn cable may leave the script's way: half the tube, the room `way_problems()` keeps clear


def script_ways():
    """{run id: (the way in lanes/elec/scripts/cable_runs.py, the axis it rides, the clear room the script holds round it)}, from the mast's X
    and, on the lift, from the beam's underside. A branch starts where it leaves the way it belongs to."""
    sys.path.insert(0, str(build.ROOT / "lanes" / "elec" / "scripts"))
    import cable_runs as C
    post = len(C.TO_POST) - 1
    return {
        "w-way-cart": (C.WAY, "track", C.TUBE_R),
        "w-track-motor": (C.TO_TRACK_MOTOR[3:], "track", C.TUBE_R),
        "w-lift-motor": (C.TO_LIFT_MOTOR[5:], "track", C.TUBE_R),
        "w-wall-end": (C.TO_WALL_END[-2:], "track", C.TUBE_R),
        "w-way-lift": (C.LIFT_WAY, "lift", C.TUBE_R),
        "w-reach-motor": (C.TO_REACH_MOTOR[1:], "lift", C.TUBE_R),
        "w-y-home": (C.TO_Y_HOME[post:] + [C.Y_HOME], "lift", C.PAIR_R),
        "w-z-home": ([C.TO_HOMES[-1], C.Z_HOME], "lift", C.PAIR_R),
    }


def drawn_line(points, n=24):
    """The line the page draws through a run's points: three.js's CatmullRomCurve3 ("catmullrom"), at the tension template.html gives it."""
    text = (build.ROOT / "demo" / "template.html").read_text()
    t = float(re.search(r'"catmullrom", e\.kind === "belt" \? 0 : ([\d.]+)\)', text).group(1))
    ends = [[2 * a - b for a, b in zip(points[i], points[j])] for i, j in ((0, 1), (-1, -2))]
    pts, out = [ends[0], *points, ends[1]], []
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        for u in (k / n for k in range(n + 1)):
            h = (2 * u**3 - 3 * u**2 + 1, t * (u**3 - 2 * u**2 + u), 3 * u**2 - 2 * u**3, t * (u**3 - u**2))
            out.append([h[0] * q + h[1] * (r - p) + h[2] * r + h[3] * (s - q) for p, q, r, s in zip(a, b, c, d)])
    return out


def from_line(p, line):
    """mm from a point to the nearest place on a line of straight legs."""
    near = []
    for a, b in zip(line, line[1:]):
        leg = [q - r for q, r in zip(b, a)]
        size = sum(v * v for v in leg)
        s = min(1.0, max(0.0, sum((x - y) * v for x, y, v in zip(p, a, leg)) / size)) if size else 0.0
        near.append(math.dist(p, [y + s * v for y, v in zip(a, leg)]))
    return min(near)


def off_the_way(doc):
    """One line per cable on the cart or the lift that is not where the script leads it, both ways round: no drawn place off the way, and no
    corner of the way left out."""
    runs, out = {e["id"]: e for e in resolved(doc)["paths"]}, []
    pose = CAD["reference_pose"]["envelope"]
    for rid, (way, rides, room) in script_ways().items():
        e = runs[rid]
        want = [[x + pose["x"], y, z + (pose["b"] if rides == "lift" else 0.0)] for x, y, z in way]
        if rid == "w-way-lift":
            want.append(runs["w-loop-beam"]["points_mm"][0])          # it goes on into the beam loop
        line = drawn_line(e["points_mm"])
        worst = max([from_line(p, want) for p in line] + [from_line(p, line) for p in want])
        if worst > WAY_MM:
            out.append(f"{rid}: {worst:.1f} mm off the way in cable_runs.py")
        if e["rides"] != rides or e["tail"]:
            out.append(f"{rid}: does not ride the {rides}")
        if e["diameter_mm"] / 2 > room:
            out.append(f"{rid}: thicker than the {2 * room:.0f} mm the script keeps clear")
    return out


def test_the_cables_on_the_cart_follow_elecs_way():
    assert off_the_way(DOC) == []
    runs = {e["id"]: e for e in resolved()["paths"]}
    ends = lambda rid: (runs[rid]["points_mm"][0], runs[rid]["points_mm"][-1])      # noqa: E731
    for a, b in (("w-loop-track", "w-way-cart"), ("w-way-cart", "w-loop-mast"), ("w-loop-mast", "w-way-lift"), ("w-way-lift", "w-loop-beam"),
                 ("w-y-home", "w-z-home")):
        at = min(from_line(ends(b)[0], runs[a]["points_mm"]), math.dist(ends(a)[1], ends(b)[0]))
        assert at < 1.0, f"{b} does not start on {a}: {at:.1f} mm"
    for branch, way in (("w-track-motor", "w-way-cart"), ("w-lift-motor", "w-way-cart"), ("w-wall-end", "w-way-cart"), ("w-reach-motor", "w-way-lift"),
                        ("w-y-home", "w-way-lift")):
        assert from_line(ends(branch)[0], runs[way]["points_mm"]) < 0.01, branch


def test_a_cable_led_off_the_way_is_reported():
    for rid in script_ways():
        for k in range(3):
            doc = copy.deepcopy(DOC)
            for p in next(e for e in doc["paths"] if e["id"] == rid)["points_mm"]:
                p[k] += WAY_MM + 1.0                                  # the whole run beside its way
            assert any(p.startswith(rid + ":") for p in off_the_way(doc)), (rid, k)
    doc = copy.deepcopy(DOC)
    way = next(e for e in doc["paths"] if e["id"] == "w-way-cart")
    del way["points_mm"][4:8]                                         # straight on instead of down behind the rail
    assert any(p.startswith("w-way-cart:") for p in off_the_way(doc))
    doc = copy.deepcopy(DOC)
    next(e for e in doc["paths"] if e["id"] == "w-way-cart")["points_mm"][2:] = []     # every place left is on the way, but it stops short
    assert any(p.startswith("w-way-cart:") for p in off_the_way(doc))


# ---- the lights' two runs meet the regulator at its own two ends (T-0560) ----

def round_the_regulator():
    """(the regulator's box, {name: box} of what stands beside it), machine frame, from cad's constants as `bin_shell.base_fit("pi")` uses them."""
    sys.path.insert(0, str(build.ROOT / "lanes" / "elec" / "scripts"))
    import cable_runs as C
    v, floor = C.cad_value, C.FLOOR_TOP
    x0, x1, y0, y1 = v("REG_BODY")
    arm, high, gap = v("REG_STOP")
    outer, inner, fy0, fy1 = v("REG_FRONT")
    mid, back, posts = (x0 + x1) / 2, y1 + gap, v("DECK_POSTS")["pi"]
    top = floor + high
    out = {"front stop, left": (mid - outer, mid - inner, fy0, fy1, floor, top), "front stop, right": (mid + inner, mid + outer, fy0, fy1, floor, top),
           "side stop, input": (x0 - gap - arm, x0 - gap, *v("REG_SIDE"), floor, top),
           "side stop, output": (x1 + gap, posts[1][0], v("REG_SIDE")[0], back + arm, floor, top),
           "back stops": (x0, posts[1][0], back, back + arm, floor, top)}
    for i, (xa, xb, _, ys) in enumerate(posts):
        out[f"deck post {i + 1}"] = (xa, xb, v("DECK_POST_Y0")["pi"], ys, floor, 0.0)
    (w, d, h, t), (cx, cy, cells, _) = v("LEVER_CELL"), v("LEVER_RACKS")["pi"]
    for k in range(cells + 1):
        out[f"comb wall {k + 1}"] = (cx + k * (w + t), cx + k * (w + t) + t, cy, cy + d + 2 * t, floor, floor + h)
    out["comb, front"] = (cx, cx + cells * (w + t) + t, cy, cy + t, floor, floor + h)
    reg = next(e for e in resolved()["components"] if e["id"] == "regulator")
    half, z = reg["size_mm"][2] / 2, reg["position_mm"][2]
    return (x0, x1, y0, y1, z - half, z + half), out


def light_runs_wrong(doc):
    """One line per fault in how W08 and W09 meet the regulator: the wrong end, or a run inside something."""
    runs, out = {e["id"]: e for e in doc["paths"]}, []
    reg, beside = round_the_regulator()

    def off(p, b):                                                    # mm from a point to a box, 0 inside it
        return math.hypot(*(max(b[2 * k] - p[k], p[k] - b[2 * k + 1], 0.0) for k in range(3)))

    for rid, end, x in (("w-lights-in", -1, reg[0]), ("w-lights", 0, reg[1])):
        line, r = drawn_line(runs[rid]["points_mm"]), runs[rid]["diameter_mm"] / 2
        tip = runs[rid]["points_mm"][end]
        if abs(tip[0] - x) > 0.5 or off(tip, reg) > 0.5:
            out.append(f"{rid}: does not meet the regulator at x {x:g}")
        if any(off(p, reg) < r and abs(p[0] - x) > r + 0.5 or reg[0] + 0.5 < p[0] < reg[1] - 0.5 and off(p, reg) < r for p in line):
            out.append(f"{rid}: passes through the regulator")
        out += [f"{rid}: passes through the {name}" for name, b in beside.items() if min(off(p, b) for p in line) < r]
    return out


def test_the_lights_wires_meet_the_regulator_at_its_own_two_ends():
    """ICD-02 section 7: the input (W08) is at the left end, the output (W09) at the right, toward the comb."""
    assert light_runs_wrong(DOC) == []
    ids = {e["id"]: e for e in DOC["components"] + DOC["paths"]}
    assert "W08" in ids["w-lights-in"]["note"] and "W09" in ids["w-lights"]["note"]
    assert "regulator" not in ids["strip-lead-1"]["connects_to"]


def test_a_light_wire_at_the_wrong_end_or_through_a_part_is_reported():
    def broken(rid, change):
        doc = copy.deepcopy(DOC)
        change(next(e for e in doc["paths"] if e["id"] == rid)["points_mm"])
        return light_runs_wrong(doc)
    right = [137, 44.3, -56.25]
    assert any("w-lights-in: does not meet" in p for p in broken("w-lights-in", lambda p: p.__setitem__(slice(6, None), [[142, 44.3, -56.25], right])))
    assert any("w-lights-in: passes through the regulator" in p for p in broken("w-lights-in", lambda p: p.__delitem__(slice(7, 9))))
    assert any("front stop" in p for p in broken("w-lights-in", lambda p: p.__setitem__(7, [41, 31, -60]) or p.__setitem__(8, [52, 31, -60])))
    assert any("side stop, output" in p for p in broken("w-lights", lambda p: p.insert(1, [139, 57, -60])))
    assert any("deck post 2" in p for p in broken("w-lights", lambda p: p.insert(2, [145, 66, -45])))
    assert any("comb" in p for p in broken("w-lights", lambda p: p.__setitem__(slice(2, 4), [[152.8, 40, -62]])))


# ---- the runs to the board's outputs start at the sockets its model has (T-0604) ----

OUTPUTS = {"w-pump": ("E0", "W06", "pump"), "w-valve": ("FAN0", "W07", "valve"), "w-lights-in": ("FAN1", "W08", None)}     # run: (socket, wire in
#                                                          ICD-02 section 8, the part it ends at; W08's end is held by `light_runs_wrong()`)


def on_the_board():
    """{name: box} of the board's sockets, terminals and other tall things, machine frame, from the board's model. The names of the sockets are the
    ones the model's own rows carry beside them, in their order."""
    sys.path.insert(0, str(build.ROOT / "lanes" / "elec" / "scripts"))
    import cable_runs as C
    v = lambda name: C.cad_value(name, C.SKR)      # noqa: E731
    bx, by = C.cad_value("BOARD_AT")
    top = next(e for e in resolved()["components"] if e["id"] == "board")["position_mm"][2] - v("BOX_Z") / 2 + v("PCB_T")
    text = C.SKR.read_text()
    rows = text[text.index("\nWHITE = "):text.index("\nDARK = ")]
    names = re.sub(r"the (five motor sockets)", "motor " * 5, " ".join(re.findall(r"#(.*)", rows))).split()
    at = [(r, v(kind)[0]) for kind in ("WHITE", "GREEN") for r in v(kind)[1]]
    assert len(names) == len(at), f"{len(at)} connectors, and the model names {names}"
    at += [(r, v(kind)[0]) for kind in ("DARK", "FUSE", "HEATSINK") for r in v(kind)[-1]]
    names = [f"{n} {i + 1}" if n == "motor" else n for i, n in enumerate(names)] + ["EXP1", "fuse", "heatsink"]
    return {n: (bx + x0, bx + x1, by + y0, by + y1, top, top + high) for n, ((x0, x1, y0, y1), high) in zip(names, at, strict=True)}


def board_runs_wrong(doc):
    """One line per fault in how the wires of E0, FAN0 and FAN1 leave the board and, for the pump's and the valve's, in where they go: what stands in
    base 2, the bin over it, the deck, and every other run that stands still, tubes too. The bases' own ribs are not here (finding T-0604)."""
    doc, out = resolved(doc), []
    runs, parts, board = {e["id"]: e for e in doc["paths"]}, {e["id"]: e for e in doc["components"]}, on_the_board()

    def off(p, b):                                                    # mm from a point to a box, 0 inside it
        return math.hypot(*(max(b[2 * k] - p[k], p[k] - b[2 * k + 1], 0.0) for k in range(3)))

    def box(e):
        half = build.extents(e)
        return tuple(v for k in range(3) for v in (e["position_mm"][k] - half[k], e["position_mm"][k] + half[k]))

    def cads(name):
        b = CAD["instances"][name]["box"]
        return tuple(v for k in range(3) for v in (b[k], b[k + 3]))

    base = cads("base1")
    beside = {f"board's {n}": b for n, b in board.items()}
    pcb = box(parts["board"])
    beside["board"] = (*pcb[:5], board["E0"][4])
    beside |= {n: box(parts[n]) for n in ("pump", "valve", "valve-fitting-in", "valve-fitting-out", "tee")}
    beside |= {"deck": cads("deck_board"), "tray": cads("board_tray"), "bin over it": cads("bin10"),
               "base's front wall": (*base[:3], base[2] + build.P.ENCLOSURE_SHELL_MM, *base[4:])}
    for rid, (socket, _, part) in OUTPUTS.items():
        points, r = runs[rid]["points_mm"], runs[rid]["diameter_mm"] / 2
        x0, x1, y0, y1, z0, z1 = board[socket]
        x, y, z = points[0]
        if socket == "E0":                                            # a screw terminal: its wires go in from the front, low
            good = x0 + r <= x <= x1 - r and abs(y - y0) <= 0.5 and z0 + r <= z <= z1 - r and points[1][1] < y
        else:                                                         # a plug-in socket, open at the top
            good = x0 + r <= x <= x1 - r and y0 + r <= y <= y1 - r and z1 - 2.0 <= z <= z1 + 1.0 and points[1][2] > z
        if not good:
            out.append(f"{rid}: does not start at the board's {socket}")
        if part is None:
            continue
        if off(points[-1], box(parts[part])) > 1.6:
            out.append(f"{rid}: does not end at the {part}")
        line = drawn_line(points, 12)
        lo, hi = ([f(p[k] for p in line) for k in range(3)] for f in (min, max))
        own = {f"board's {socket}": points[0], "board": points[0], part: points[-1]}       # what it touches, but only where it ends
        for name, b in beside.items():
            if any(off(p, b) < r and not (name in own and math.dist(p, own[name]) < 3.5) for p in line):
                out.append(f"{rid}: passes through the {name}")
        for other, e in runs.items():
            still = [p for p in e["points_mm"] if isinstance(p, list)] if not (e["rides"] or e["tail"]) else []
            if other != rid and len(still) > 1:
                room = r + e["diameter_mm"] / 2
                way = drawn_line(still + still[:1] * bool(e["closed"]), 8)
                near = [q for leg in zip(way, way[1:]) if all(min(leg[0][k], leg[1][k]) - room < hi[k] and max(leg[0][k], leg[1][k]) + room > lo[k] for k in range(3))
                        for q in leg]                                 # only the legs in the run's own box: the rest cannot touch it
                if near and min(from_line(p, near[i:i + 2]) for i in range(0, len(near), 2) for p in line) < room:
                    out.append(f"{rid}: passes through {other}")
    return out


def test_the_boards_wires_start_at_their_own_sockets():
    """ICD-02 section 8: the pump (W06) at E0's screws, the valve (W07) at FAN0, the lights (W08) at FAN1 behind it."""
    assert board_runs_wrong(DOC) == []
    runs = {e["id"]: e for e in DOC["paths"]}
    table = next((build.ROOT / "docs" / "interfaces").glob("ICD-02*")).read_text()
    for rid, (socket, wire, _) in OUTPUTS.items():
        assert f"| `{wire} {socket}` |" in table and runs[rid]["note"].startswith(wire) and socket in runs[rid]["name"], rid
    note = runs["w-pump"]["note"]
    assert all(w in note for w in ("Vm", "GND", "FG", "NC", "PWM", "not known yet", "B-002 step 3"))      # three of its five wires go to no socket


def test_the_power_and_the_home_switch_go_to_their_own_places_on_the_board():
    """ICD-02 section 8 (T-0610): W01 ends at POWER, in from the front as at E0, and W10 starts in X-STOP, which the model's row calls `X-`. Until
    then both met in the air over POWER."""
    runs, board = {e["id"]: e for e in DOC["paths"]}, on_the_board()
    (x, y, z), (x0, x1, y0, y1, z0, z1) = runs["w-24v"]["points_mm"][-1], board["POWER"]
    assert x0 + 1.5 <= x <= x1 - 1.5 and abs(y - y0) <= 0.5 and z0 + 1.5 <= z <= z1 - 1.5
    (x, y, z), (x0, x1, y0, y1, z0, z1) = runs["w-x-home"]["points_mm"][0], board["X-"]
    assert x0 + 1 <= x <= x1 - 1 and y0 + 1 <= y <= y1 - 1 and z1 - 2 <= z <= z1 + 1
    assert runs["w-24v"]["note"].startswith("W01") and runs["w-x-home"]["note"].startswith("W10")


def test_a_wire_at_another_socket_or_through_something_is_reported():
    def broken(rid, change):
        doc = copy.deepcopy(DOC)
        change(next(e for e in doc["paths"] if e["id"] == rid)["points_mm"])
        return board_runs_wrong(doc)
    board = on_the_board()
    for rid, (socket, *_) in OUTPUTS.items():                         # moved to each other connector of the board in turn, as it stands in its own
        for name, b in board.items():
            by = [b[k] - board[socket][k] for k in (0, 2)]
            found = broken(rid, lambda p: [q.__setitem__(k, q[k] + by[k]) for q in p[:2] for k in (0, 1)])
            assert (f"{rid}: does not start at the board's {socket}" in found) == (name != socket), (rid, name)
    assert any("does not start" in p for p in broken("w-valve", lambda p: p.__setitem__(slice(0, 2), [[340, 75, -38]])))        # as T-0103 had them
    assert any("does not start" in p for p in broken("w-pump", lambda p: p.__setitem__(slice(0, 2), [[320, 60, -38]])))
    old = [[340, 75, -38], [338, 84, -20], [334, 98, -12], [330, 109, -12], [326.1, 111, -15.3]]
    assert "w-valve: passes through w-motor-coil" in broken("w-valve", lambda p: p.__setitem__(slice(1, None), old))
    for rid, k, point, what in (("w-valve", 5, [340, 98, -11], "t-tee-sensor"), ("w-valve", 5, [340, 98, 0], "the bin over it"),
                                ("w-valve", 5, [340, 98, -40], "the deck"), ("w-valve", 2, [357.1, 24, -50], "the board's FAN1"),
                                ("w-pump", 4, [310, 0.5, -31], "the base's front wall"), ("w-pump", 4, [312, 8, -54], "w-24v"),
                                ("w-pump", 3, [320, 15, -50], "the board's HB"), ("w-pump", 6, [262.5, 30, -40], "the pump")):
        assert f"{rid}: passes through {what}" in broken(rid, lambda p: p.__setitem__(k, point)), what
    assert "w-valve: does not end at the valve" in broken("w-valve", lambda p: p.pop())
    assert "w-pump: does not end at the pump" in broken("w-pump", lambda p: p.__delitem__(slice(6, None)))


def test_an_envelope_cad_registers_as_a_placeholder_does_not_make_a_part_designed():
    """T-0134 judgment call: one place, one word. A part in a retriever envelope is designed only while the manifest's
    instance for that same room is designed."""
    assert build.cad_box("envelope:coupler", CAD)[2] == "designed"
    cad = copy.deepcopy(CAD)
    cad["instances"]["coupler"]["fidelity"] = "placeholder"
    assert build.cad_box("envelope:coupler", cad)[2] == "concept"
    doc = copy.deepcopy(DOC)
    build.place_from_cad(doc, cad)
    assert next(e for e in doc["components"] if e["id"] == "lift-coupler")["fidelity"] == "concept"


def test_cad_conflicts_are_what_the_collision_sweep_finds():
    """demo/cad_positions.json's conflicts are collide.py's accepted exceptions, nothing else (T-0271). The sweep fails
    on any other interference and on a listed one that stops happening, so the page lists what cad's parts really run
    into. A coarse sweep of its own used to list the photo station's camera, lens and light strips (T-0217)."""
    import cad_sync
    assert CAD["conflicts"] == cad_sync.accepted()      # in step: changing ACCEPTED without re-running cad_sync fails here
    for c in CAD["conflicts"]:
        assert c["standing"] in CAD["instances"], c        # each names a part cad draws, and its owner task
        assert re.fullmatch(r"T-\d{4}", c["task"]) and c["what"]
    assert not [c for c in CAD["conflicts"] if c["standing"].startswith(("camera", "light_strip"))]


def test_the_page_says_the_wall_as_cad_draws_it():
    """The cap is 82 mm and the wall 850 mm at three columns since T-0191, the rails cut per column since T-0252; the
    twin's ENCLOSURE_ENDCAP_MM (50) is named as the twin's wherever it is still carried (T-0271)."""
    wall = build.drawn_wall()
    cap = CAD["instances"]["cap0"]["box"]
    assert wall["endcap"] == cap[3] - cap[0] and wall["length"] == CAD["wall"]["outside_mm"][0]
    g = build.geometry()
    assert g["enclosure"]["endcap"] == wall["endcap"] and g["enclosure"]["endcap_twin"] == build.P.ENCLOSURE_ENDCAP_MM
    assert g["drawn"] == wall
    page = (build.ROOT / "demo" / "template.html").read_text()
    assert "${G.drawn.length} mm long" in page and "${G.drawn.endcap} mm" in page
    # the inventory's words: the cap's range in the frame, each rail's starter piece, no 800 mm rail
    lo, hi = cap[0], cap[3]
    assert f"the end cap {lo:g} to {hi:g}" in DOC["frame"]["origin"]
    rails = {e["id"]: e for e in DOC["components"] if e["id"] in ("track-rail", "top-guide-rail")}
    for e in rails.values():
        box = CAD["instances"][e["cad"]["ref"][9:]]["box"]
        assert f"{box[3] - box[0]:g} mm piece, x {box[0]:g} to {box[3]:g}" in e["size_tag"], e["id"]
        assert "800 mm" not in e["name"] + e["size_tag"]
    assert "ENCLOSURE_ENDCAP_MM" in DOC["frame"]["assumes_from"]


INDEX = (build.ROOT / "docs" / "interfaces" / "README.md").read_text()


def planted_owner(cell):
    """The interfaces index with ICD-03's owner cell replaced."""
    line = next(l for l in INDEX.splitlines() if l.startswith("| [ICD-03]"))
    assert line.count("| `fw` |") == 1, "ICD-03's row no longer names `fw` as its one owner: plant another row"
    return INDEX.replace(line, line.replace("| `fw` |", f"| {cell} |"))


def test_the_interfaces_index_names_one_owner_for_each_document():
    assert build.blueprint(None)[1] == [] == build.blueprint(None, INDEX)[1]


def test_an_index_row_with_two_owners_fails_the_build():
    """T-0504: the first owner used to be taken and the second dropped without a word (found by T-0458)."""
    for cell in ("`fw`, `app`", "`fw` and `app`", "`fw`, app"):
        found = build.blueprint(None, planted_owner(cell))[1]
        assert len(found) == 1 and "exactly one owner for ICD-03" in found[0], (cell, found)


def test_a_document_with_two_index_rows_fails_the_build():
    second = next(l for l in planted_owner("`app`").splitlines() if l.startswith("| [ICD-03]"))
    found = build.blueprint(None, INDEX + "\n" + second + "\n")[1]
    assert len(found) == 1 and "2 rows for ICD-03" in found[0], found


def test_an_index_row_with_no_owner_still_fails_the_build():
    assert any("no owner lane" in p for p in build.blueprint(None, planted_owner(""))[1])
