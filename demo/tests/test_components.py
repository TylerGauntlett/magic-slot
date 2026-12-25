"""Checks on demo/components.json, the inventory of every bought and electrical part the blueprint draws (T-0103).

CI runs the same checks through `python3 demo/build.py --check` (workflow `demo`); this file also proves that the
checks bite, by breaking a copy of the inventory and expecting each break to be reported.

    python3 -m pytest demo/tests -q
"""
import copy
import json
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
    twice = json.loads((build.ROOT / "demo" / "blueprint.json").read_text())["stated_twice"]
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
    assert {i: ids[i]["bom_id"] for i in ("w-24v", "w-lights", "w-x-home", "w-i2c", "w-usb", "w-track-motor")} == \
        {"w-24v": "S-066", "w-lights": "S-066", "w-x-home": "S-068", "w-i2c": "S-050", "w-usb": "S-059", "w-track-motor": "S-047"}
    assert all(e["bom_id"] in BOM for e in ids.values())
    for i in ("track-motor", "w-track-motor"):
        assert BOM["S-047"]["url"] in ids[i]["size_tag"], i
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


def test_a_different_position_for_a_part_cad_places_fails_the_build():
    doc = copy.deepcopy(DOC)
    mast = next(e for e in doc["components"] if e["id"] == "mast-column")
    mast["position_mm"] = [-37.0, 229, 60]                            # where the manifest placeholder has it, 4 mm off the envelope
    assert any(p.startswith("mast-column: states position_mm") for p in problems(doc))
    mast["position_mm"] = resolved()["components"][[e["id"] for e in DOC["components"]].index("mast-column")]["position_mm"]
    assert problems(doc) == []                                        # restating cad's own value is allowed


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
    next(e for e in doc["paths"] if e["id"] == "reach-belt")["points_mm"][0][2] += 40.0
    assert any(p.startswith("reach-belt: points") for p in problems(doc))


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
    return build.tag_problems(doc, today="2026-12-24")       # the newest page read in the inventory (the cable chains, T-0406)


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
    for rid, stretch in (("w-loop-track", [3, 4]), ("w-loop-mast", [0, 1]), ("w-loop-beam", [0, 2])):
        assert runs[rid]["cad"]["points"] == stretch
    moved = copy.deepcopy(DOC)
    next(e for e in moved["paths"] if e["id"] == "w-loop-mast")["points_mm"][1][1] = 200.0      # out of the chain
    assert any("w-loop-mast: points" in p for p in build.place_from_cad(moved, CAD)[0])
    feed = copy.deepcopy(DOC)
    next(e for e in feed["paths"] if e["id"] == "w-loop-track")["points_mm"][0][1] = 50.0         # the feed may go anywhere
    assert build.place_from_cad(feed, CAD)[0] == []
    bad = copy.deepcopy(DOC)
    next(e for e in bad["paths"] if e["id"] == "w-loop-beam")["cad"]["points"] = [2, 9]
    assert any("is not a stretch" in p for p in build.place_from_cad(bad, CAD)[0])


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
